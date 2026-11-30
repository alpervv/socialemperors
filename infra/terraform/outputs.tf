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

output "uploads_bucket" {
  value = google_storage_bucket.bucket["uploads"].name
}

output "game_service_account" {
  value = google_service_account.game.email
}
