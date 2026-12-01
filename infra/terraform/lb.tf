# The load balancer. Apply it (lb_enabled = true) after deploy.sh, not before: GKE makes the network endpoint group
# (NEG) of each server group when its Service is deployed. Terraform must not make them, as GKE refuses to use a NEG
# that it did not make.

locals {
  game_groups = toset(var.lb_enabled ? ["village", "command", "config", "pvp"] : [])
  lb          = var.lb_enabled ? 1 : 0

  # the paths that the game client calls
  api    = "/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires"
  static = "/default01.static.socialpointgames.com"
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

resource "google_compute_url_map" "lb" {
  count           = local.lb
  name            = var.name
  default_service = google_compute_backend_service.game["village"].id

  host_rule {
    hosts        = ["*"]
    path_matcher = "game"
  }

  path_matcher {
    name            = "game"
    default_service = google_compute_backend_service.game["village"].id

    path_rule {
      paths   = ["${local.api}/command.php"]
      service = google_compute_backend_service.game["command"].id
    }
    path_rule {
      paths   = ["${local.api}/get_game_config.php"]
      service = google_compute_backend_service.game["config"].id
    }
    path_rule {
      paths   = ["${local.api}/pvp/web/app.php/pvp/*"]
      service = google_compute_backend_service.game["pvp"].id
    }
    path_rule {
      paths   = ["${local.api}/track_game_status.php", "${local.api}/sync_error_track.php"]
      service = google_compute_backend_service.error_reports[0].id
    }
    path_rule {
      paths   = ["${local.static}/*", "/avatars/*"]
      service = google_compute_backend_bucket.static[0].id
    }
  }

  # A wrong route fails the apply instead of breaking the game.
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
      host    = "game"
      path    = test.key
      service = test.value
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
