terraform {
  required_version = ">= 1.9"

  # State is shared. Create the bucket once, by hand, then run init with it:
  #   gcloud storage buckets create gs://PROJECT_ID-tfstate --project PROJECT_ID --location europe-west1 \
  #     --uniform-bucket-level-access --public-access-prevention
  #   gcloud storage buckets update gs://PROJECT_ID-tfstate --versioning
  #   terraform init -backend-config=bucket=PROJECT_ID-tfstate
  backend "gcs" {
    prefix = "terraform"
  }

  required_providers {
    google  = { source = "hashicorp/google", version = ">= 6.0, < 8.0" }
    archive = { source = "hashicorp/archive", version = "~> 2.4" }
    random  = { source = "hashicorp/random", version = "~> 3.6" }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
  zone    = var.zone
}
