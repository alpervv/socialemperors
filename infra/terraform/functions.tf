resource "google_storage_bucket" "bucket" {
  for_each                    = toset(["static", "uploads", "source"])
  name                        = "${var.project_id}-${each.key}"
  location                    = var.region
  uniform_bucket_level_access = true
  public_access_prevention    = each.key == "static" && var.static_public ? "inherited" : "enforced"
  force_destroy               = true
  depends_on                  = [google_project_service.api]
}

resource "google_storage_bucket_iam_member" "static_public" {
  count  = var.static_public ? 1 : 0
  bucket = google_storage_bucket.bucket["static"].name
  role   = "roles/storage.objectViewer"
  member = "allUsers"
}

data "archive_file" "fn" {
  for_each    = toset(["avatar", "error_reports"])
  type        = "zip"
  source_dir  = "${path.module}/../functions/${each.key}"
  excludes    = ["__pycache__", "**/__pycache__/**"] # running a function locally must not change its zip
  output_path = "${path.module}/.build/${each.key}.zip"
}

resource "google_storage_bucket_object" "fn" {
  for_each = data.archive_file.fn
  name     = "${each.key}-${each.value.output_md5}.zip"
  bucket   = google_storage_bucket.bucket["source"].name
  source   = each.value.output_path
}

resource "google_service_account" "fn" {
  for_each   = toset(["avatar", "error-reports", "build"])
  account_id = "${var.name}-fn-${each.key}"
  depends_on = [google_project_service.api]
}

resource "google_project_iam_member" "fn_build" {
  project = var.project_id
  role    = "roles/cloudbuild.builds.builder"
  member  = google_service_account.fn["build"].member
}

resource "google_project_iam_member" "fn_avatar_events" {
  project = var.project_id
  role    = "roles/eventarc.eventReceiver"
  member  = google_service_account.fn["avatar"].member
}

resource "google_storage_bucket_iam_member" "avatar_read" {
  bucket = google_storage_bucket.bucket["uploads"].name
  role   = "roles/storage.objectViewer"
  member = google_service_account.fn["avatar"].member
}

resource "google_storage_bucket_iam_member" "avatar_write" {
  bucket = google_storage_bucket.bucket["static"].name
  role   = "roles/storage.objectUser"
  member = google_service_account.fn["avatar"].member
}

# Game pods upload profile pictures as this account, through Workload Identity.
# The Kubernetes service account must be named local.upload_ksa in namespace local.k8s_namespace,
# with the annotation iam.gke.io/gcp-service-account set to the game_service_account output.
locals {
  k8s_namespace = "default"
  upload_ksa    = "village"
}

resource "google_service_account" "game" {
  account_id = "${var.name}-game"
  depends_on = [google_project_service.api]
}

resource "google_service_account_iam_member" "game_workload_identity" {
  service_account_id = google_service_account.game.name
  role               = "roles/iam.workloadIdentityUser"
  member             = "serviceAccount:${var.project_id}.svc.id.goog[${local.k8s_namespace}/${local.upload_ksa}]"
  depends_on         = [google_container_cluster.main] # the cluster creates the identity pool
}

# objectUser, not objectCreator: a second upload overwrites the first, and objectCreator cannot overwrite.
resource "google_storage_bucket_iam_member" "game_uploads" {
  bucket = google_storage_bucket.bucket["uploads"].name
  role   = "roles/storage.objectUser"
  member = google_service_account.game.member
}

# Cloud Storage publishes the upload events that Eventarc delivers.
data "google_storage_project_service_account" "gcs" {
  depends_on = [google_project_service.api]
}

resource "google_project_iam_member" "gcs_pubsub" {
  project = var.project_id
  role    = "roles/pubsub.publisher"
  member  = data.google_storage_project_service_account.gcs.member
}

resource "google_cloudfunctions2_function" "avatar" {
  name     = "${var.name}-avatar"
  location = var.region

  build_config {
    runtime         = "python312"
    entry_point     = "resize"
    service_account = google_service_account.fn["build"].id
    source {
      storage_source {
        bucket = google_storage_bucket.bucket["source"].name
        object = google_storage_bucket_object.fn["avatar"].name
      }
    }
  }

  service_config {
    available_memory      = "512Mi"
    max_instance_count    = 5
    service_account_email = google_service_account.fn["avatar"].email
    environment_variables = { OUTPUT_BUCKET = google_storage_bucket.bucket["static"].name }
  }

  event_trigger {
    trigger_region        = var.region
    event_type            = "google.cloud.storage.object.v1.finalized"
    retry_policy          = "RETRY_POLICY_RETRY"
    service_account_email = google_service_account.fn["avatar"].email
    event_filters {
      attribute = "bucket"
      value     = google_storage_bucket.bucket["uploads"].name
    }
  }

  depends_on = [
    google_project_iam_member.fn_avatar_events,
    google_project_iam_member.fn_build,
    google_project_iam_member.gcs_pubsub,
  ]
}

resource "google_cloud_run_v2_service_iam_member" "avatar_invoker" {
  name     = google_cloudfunctions2_function.avatar.name
  location = var.region
  role     = "roles/run.invoker"
  member   = google_service_account.fn["avatar"].member
}

resource "google_cloudfunctions2_function" "error_reports" {
  name     = "${var.name}-error-reports"
  location = var.region

  build_config {
    runtime         = "python312"
    entry_point     = "report"
    service_account = google_service_account.fn["build"].id
    source {
      storage_source {
        bucket = google_storage_bucket.bucket["source"].name
        object = google_storage_bucket_object.fn["error_reports"].name
      }
    }
  }

  service_config {
    available_memory      = "256Mi"
    max_instance_count    = 3
    ingress_settings      = "ALLOW_INTERNAL_AND_GCLB" # only through the load balancer
    service_account_email = google_service_account.fn["error-reports"].email
  }

  depends_on = [google_project_iam_member.fn_build]
}

resource "google_cloud_run_v2_service_iam_member" "error_reports_public" {
  count    = var.error_reports_public ? 1 : 0
  name     = google_cloudfunctions2_function.error_reports.name
  location = var.region
  role     = "roles/run.invoker"
  member   = "allUsers"
}
