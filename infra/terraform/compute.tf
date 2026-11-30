resource "google_service_account" "node" {
  account_id = "${var.name}-node"
  depends_on = [google_project_service.api]
}

resource "google_project_iam_member" "node" {
  for_each = toset(["roles/container.defaultNodeServiceAccount", "roles/artifactregistry.reader"])
  project  = var.project_id
  role     = each.value
  member   = google_service_account.node.member
}

resource "google_container_cluster" "main" {
  name                     = var.name
  location                 = var.zone
  network                  = google_compute_network.main.id
  subnetwork               = google_compute_subnetwork.main.id
  remove_default_node_pool = true
  initial_node_count       = 1
  deletion_protection      = false

  # GKE creates this pool, then removes it in favor of the one below.
  node_config {
    machine_type    = var.node_machine_type
    disk_size_gb    = 30
    disk_type       = "pd-standard"
    service_account = google_service_account.node.email
    oauth_scopes    = ["https://www.googleapis.com/auth/cloud-platform"]
  }

  ip_allocation_policy {
    cluster_secondary_range_name  = "pods"
    services_secondary_range_name = "services"
  }

  workload_identity_config {
    workload_pool = "${var.project_id}.svc.id.goog"
  }

  monitoring_config {
    enable_components = ["SYSTEM_COMPONENTS"]
    managed_prometheus {
      enabled = true
    }
  }

  lifecycle {
    ignore_changes = [node_config]
  }

  depends_on = [google_project_iam_member.node]
}

resource "google_container_node_pool" "game" {
  name       = "game"
  cluster    = google_container_cluster.main.id
  location   = var.zone
  node_count = var.node_max == 0 ? 0 : null

  # Without this the pool starts empty: GKE does not raise a pool to its minimum on its own.
  # The same is true when leaving node_max = 0. Pending pods bring nodes back, but for an exact count run
  #   gcloud container clusters resize NAME --node-pool game --num-nodes 2 --zone ZONE
  initial_node_count = var.node_max == 0 ? null : var.node_min

  dynamic "autoscaling" {
    for_each = var.node_max == 0 ? [] : [1]
    content {
      min_node_count = var.node_min
      max_node_count = var.node_max
    }
  }

  # The project allows 12 vCPUs: 4 nodes (8) + Redis (2) + Locust (2). No room for a surge node.
  upgrade_settings {
    max_surge       = 0
    max_unavailable = 1
  }

  node_config {
    machine_type    = var.node_machine_type
    disk_size_gb    = 30
    disk_type       = "pd-standard"
    service_account = google_service_account.node.email
    oauth_scopes    = ["https://www.googleapis.com/auth/cloud-platform"]
    tags            = ["gke-node"]
    workload_metadata_config {
      mode = "GKE_METADATA"
    }
  }

  # Only used at creation. Any later change would replace the pool.
  lifecycle {
    ignore_changes = [initial_node_count]
  }
}

resource "google_service_account" "vm" {
  account_id = "${var.name}-vm"
  depends_on = [google_project_service.api]
}

resource "google_project_iam_member" "vm" {
  for_each = toset(["roles/logging.logWriter", "roles/monitoring.metricWriter"])
  project  = var.project_id
  role     = each.value
  member   = google_service_account.vm.member
}

# Player saves live on their own disk, so replacing the VM does not delete them.
resource "google_compute_disk" "redis_data" {
  name       = "${var.name}-redis-data"
  zone       = var.zone
  type       = "pd-balanced" # pd-standard at 10 GiB allows only 15 write IOPS and 1.2 MiB/s
  size       = 10
  depends_on = [google_project_service.api]
}

resource "google_compute_instance" "redis" {
  name                      = "${var.name}-redis"
  zone                      = var.zone
  machine_type              = var.redis_machine_type
  tags                      = ["redis"]
  desired_status            = var.redis_running ? "RUNNING" : "TERMINATED"
  allow_stopping_for_update = true

  # Not metadata_startup_script: changing that argument replaces the VM.
  # An edited script runs at the next boot.
  metadata = {
    startup-script = file("${path.module}/startup/redis.sh")
  }

  boot_disk {
    initialize_params {
      image = "debian-cloud/debian-12"
      size  = 10
      type  = "pd-balanced"
    }
  }

  attached_disk {
    source      = google_compute_disk.redis_data.id
    device_name = "redis-data" # startup/redis.sh finds it as /dev/disk/by-id/google-redis-data
  }

  network_interface {
    subnetwork = google_compute_subnetwork.main.id
    network_ip = "10.10.0.10"
    access_config {} # for outbound installs; no firewall rule admits internet traffic
  }

  service_account {
    email  = google_service_account.vm.email
    scopes = ["cloud-platform"]
  }
}

resource "google_compute_instance" "locust" {
  count                   = var.locust_enabled ? 1 : 0
  name                    = "${var.name}-locust"
  zone                    = var.zone
  machine_type            = var.locust_machine_type
  tags                    = ["locust"]
  metadata_startup_script = file("${path.module}/startup/locust.sh")

  boot_disk {
    initialize_params {
      image = "debian-cloud/debian-12"
      size  = 10
    }
  }

  network_interface {
    subnetwork = google_compute_subnetwork.main.id
    access_config {}
  }

  service_account {
    email  = google_service_account.vm.email
    scopes = ["cloud-platform"]
  }
}
