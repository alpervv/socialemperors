output "cluster" {
  value = google_container_cluster.main.name
}

output "redis_host" {
  value = google_compute_instance.redis.network_interface[0].network_ip
}

output "image_repo" {
  value = "${var.region}-docker.pkg.dev/${var.project_id}/${google_artifact_registry_repository.images.repository_id}"
}

output "static_bucket" {
  value = google_storage_bucket.bucket["static"].name
}

output "source_bucket" {
  value = google_storage_bucket.bucket["source"].name
}

output "uploads_bucket" {
  value = google_storage_bucket.bucket["uploads"].name
}

output "game_service_account" {
  value = google_service_account.game.email
}

output "project_id" {
  value = var.project_id
}

output "zone" {
  value = var.zone
}

output "build_service_account" {
  value = google_service_account.fn["build"].id
}

# Where the game is. Whoever knows it can play, so it must not get into the repository or the report.
output "url" {
  value     = var.lb_enabled ? "http://${google_compute_global_address.lb[0].address}${local.secret}" : null
  sensitive = true
}

output "locust_vm" {
  value = var.locust_enabled ? google_compute_instance.locust[0].name : null
}
