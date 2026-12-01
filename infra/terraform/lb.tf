# The load balancer. Apply it (lb_enabled = true) after deploy.sh, not before: GKE makes the network endpoint group
# (NEG) of each server group when its Service is deployed. Terraform must not make them, as GKE refuses to use a NEG
# that it did not make.
#
# The game must not be on the public internet. It is served under a secret path, http://ADDRESS/SECRET/, and everything
# else gets a 404, on any host name: the pages, the APIs, the game files and the pictures. The secret is only in the
# state and in the load balancer. "terraform output -raw url" shows the address, and
# "terraform apply -replace=random_password.path" changes it.

locals {
  game_groups = toset(var.lb_enabled ? ["village", "command", "config", "pvp"] : [])
  lb          = var.lb_enabled ? 1 : 0

  # the paths that the game client calls
  api    = "/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires"
  static = "/default01.static.socialpointgames.com"

  secret = "/${random_password.path.result}"

  # What is served, and where. A path that ends in * is everything that begins with it, and the longest match wins.
  # The secret is put in front of every path here, and taken out again before the request goes on.
  routes = var.lb_enabled ? {
    ""                                   = google_compute_backend_service.game["village"].id # the address without the last slash
    "/*"                                 = google_compute_backend_service.game["village"].id
    "${local.api}/command.php"           = google_compute_backend_service.game["command"].id
    "${local.api}/get_game_config.php"   = google_compute_backend_service.game["config"].id
    "${local.api}/pvp/web/app.php/pvp/*" = google_compute_backend_service.game["pvp"].id
    "${local.api}/track_game_status.php" = google_compute_backend_service.error_reports[0].id
    "${local.api}/sync_error_track.php"  = google_compute_backend_service.error_reports[0].id
    "${local.static}/*"                  = google_compute_backend_bucket.static[0].id
    "/avatars/*"                         = google_compute_backend_bucket.static[0].id
  } : {}
}

resource "random_password" "path" {
  length  = 32
  upper   = false
  special = false
}

resource "google_compute_global_address" "lb" {
  count      = local.lb
  name       = "${var.name}-lb"
  depends_on = [google_project_service.api]
}

# Game servers ------------------------------------------------------------------

resource "google_compute_health_check" "game" {
  count               = local.lb
  name                = "${var.name}-game"
  check_interval_sec  = 5
  timeout_sec         = 5
  healthy_threshold   = 1
  unhealthy_threshold = 4

  http_health_check {
    port_specification = "USE_SERVING_PORT"
    request_path       = "/healthz"
  }

  depends_on = [google_project_service.api]
}

resource "google_compute_backend_service" "game" {
  for_each                        = local.game_groups
  name                            = "${var.name}-${each.key}"
  load_balancing_scheme           = "EXTERNAL_MANAGED"
  protocol                        = "HTTP"
  timeout_sec                     = 30
  connection_draining_timeout_sec = 30
  health_checks                   = [google_compute_health_check.game[0].id]

  backend {
    # By name and not as a data source, so that a plan also works while the NEG does not exist.
    group                 = "https://www.googleapis.com/compute/v1/projects/${var.project_id}/zones/${var.zone}/networkEndpointGroups/${var.name}-${each.key}"
    balancing_mode        = "RATE"
    max_rate_per_endpoint = 100 # a target for spreading requests, not a limit
  }

  log_config {
    enable      = true
    sample_rate = var.lb_log_sample_rate
  }
}

# Game files and profile pictures -----------------------------------------------

resource "google_compute_backend_bucket" "static" {
  count       = local.lb
  name        = "${var.name}-static"
  bucket_name = google_storage_bucket.bucket["static"].name
}

data "google_project" "main" {
  project_id = var.project_id
}

# The bucket is private. Google makes this account together with the project's first backend bucket, so the very
# first apply can fail here with "service account does not exist". Wait a minute and apply again.
resource "google_storage_bucket_iam_member" "lb_static" {
  count      = local.lb
  bucket     = google_storage_bucket.bucket["static"].name
  role       = "roles/storage.objectViewer"
  member     = "serviceAccount:service-${data.google_project.main.number}@https-lb.iam.gserviceaccount.com"
  depends_on = [google_compute_backend_bucket.static]
}

# Error reports -----------------------------------------------------------------

resource "google_compute_region_network_endpoint_group" "error_reports" {
  count                 = local.lb
  name                  = "${var.name}-error-reports"
  region                = var.region
  network_endpoint_type = "SERVERLESS"

  cloud_run {
    service = google_cloudfunctions2_function.error_reports.name
  }
}

resource "google_compute_backend_service" "error_reports" {
  count                 = local.lb
  name                  = "${var.name}-error-reports"
  load_balancing_scheme = "EXTERNAL_MANAGED"
  protocol              = "HTTPS"

  backend {
    group = google_compute_region_network_endpoint_group.error_reports[0].id
  }
}

check "error_reports_reachable" {
  assert {
    condition     = !var.lb_enabled || var.error_reports_public
    error_message = "The load balancer calls the error-reports function without a login, so it needs error_reports_public = true. Until then those requests get a 403."
  }
}

# Routes ------------------------------------------------------------------------

# Where everything goes that is not under the secret path. It has no machines behind it, so that even without the
# 404 below there would be nothing to see.
resource "google_compute_backend_service" "nothing" {
  count                 = local.lb
  name                  = "${var.name}-nothing"
  load_balancing_scheme = "EXTERNAL_MANAGED"
  protocol              = "HTTP"
  health_checks         = [google_compute_health_check.game[0].id]
}

resource "google_compute_url_map" "lb" {
  count           = local.lb
  name            = var.name
  default_service = google_compute_backend_service.nothing[0].id

  host_rule {
    hosts        = ["*"]
    path_matcher = "game"
  }

  path_matcher {
    name            = "game"
    default_service = google_compute_backend_service.nothing[0].id

    default_route_action {
      fault_injection_policy {
        abort {
          http_status = 404
          percentage  = 100
        }
      }
    }

    dynamic "path_rule" {
      for_each = local.routes
      content {
        paths   = ["${local.secret}${path_rule.key}"]
        service = path_rule.value
        route_action {
          url_rewrite {
            path_prefix_rewrite = coalesce(trimsuffix(path_rule.key, "*"), "/")
          }
        }
      }
    }

    header_action {
      # The game puts it in front of its links.
      request_headers_to_add {
        header_name  = "X-Forwarded-Prefix"
        header_value = local.secret
        replace      = true
      }
      # Other sites must not learn the address from a link, and search engines must not list it.
      response_headers_to_add {
        header_name  = "Referrer-Policy"
        header_value = "no-referrer"
        replace      = true
      }
      response_headers_to_add {
        header_name  = "X-Robots-Tag"
        header_value = "noindex, nofollow"
        replace      = true
      }
    }
  }

  # A wrong route fails the apply instead of breaking the game, or showing it to everyone.
  dynamic "test" {
    for_each = {
      "/"                                                                 = google_compute_backend_service.game["village"].id
      "/play/ruffle"                                                      = google_compute_backend_service.game["village"].id
      "/avatar"                                                           = google_compute_backend_service.game["village"].id
      "/pvp/ranking"                                                      = google_compute_backend_service.game["village"].id
      "${local.api}/get_player_info.php"                                  = google_compute_backend_service.game["village"].id
      "${local.api}/get_up_data.php"                                      = google_compute_backend_service.game["village"].id
      "${local.api}/graph.facebook.com/1/picture"                         = google_compute_backend_service.game["village"].id
      "${local.api}/command.php"                                          = google_compute_backend_service.game["command"].id
      "${local.api}/get_game_config.php"                                  = google_compute_backend_service.game["config"].id
      "${local.api}/pvp/web/app.php/pvp/enemy"                            = google_compute_backend_service.game["pvp"].id
      "${local.api}/pvp/web/app.php/pvp/attack/end"                       = google_compute_backend_service.game["pvp"].id
      "${local.api}/sync_error_track.php"                                 = google_compute_backend_service.error_reports[0].id
      "${local.static}/static/socialempires/swf/05122012_projectiles.swf" = google_compute_backend_bucket.static[0].id
      "/avatars/00000000-0000-4000-8000-000000000000.png"                 = google_compute_backend_bucket.static[0].id
    }
    content {
      host                = "game"
      path                = "${local.secret}${test.key}"
      service             = test.value
      expected_output_url = test.key
    }
  }

  # the same addresses without the secret, and with a wrong one
  dynamic "test" {
    for_each = toset([for path in setproduct(["", "/0123456789abcdefghijklmnopqrstuv"], [
      "/",
      "/play/ruffle",
      "${local.api}/command.php",
      "${local.api}/get_game_config.php",
      "${local.api}/pvp/web/app.php/pvp/enemy",
      "${local.api}/sync_error_track.php",
      "${local.static}/static/socialempires/flash/SELoader.swf",
      "/avatars/00000000-0000-4000-8000-000000000000.png",
    ]) : join("", path)])
    content {
      host    = "game"
      path    = test.key
      service = google_compute_backend_service.nothing[0].id
    }
  }
}

resource "google_compute_target_http_proxy" "lb" {
  count   = local.lb
  name    = var.name
  url_map = google_compute_url_map.lb[0].id
}

resource "google_compute_global_forwarding_rule" "lb" {
  count                 = local.lb
  name                  = var.name
  load_balancing_scheme = "EXTERNAL_MANAGED"
  ip_address            = google_compute_global_address.lb[0].id
  target                = google_compute_target_http_proxy.lb[0].id
  port_range            = "80"
}
