variable "project_id" {
  description = "Dedicated GCP project for CMPE 48A. No default on purpose, so an apply cannot land in the wrong project."
  type        = string
}

variable "region" {
  type    = string
  default = "europe-west1"
}

variable "zone" {
  description = "Zonal on purpose: the GKE free tier covers one zonal cluster."
  type        = string
  default     = "europe-west1-b"
}

variable "name" {
  description = "Also the start of the NEG names in ../k8s/base/*/kustomization.yaml."
  type        = string
  default     = "cmpe48a"
}

variable "node_machine_type" {
  type    = string
  default = "e2-standard-2"
}

variable "redis_machine_type" {
  type    = string
  default = "e2-standard-2"
}

variable "locust_machine_type" {
  type    = string
  default = "e2-standard-2"
}

variable "node_min" {
  type    = number
  default = 2
}

variable "node_max" {
  description = "0 parks the node pool (zero nodes, autoscaling off) between sessions."
  type        = number
  default     = 4

  validation {
    condition     = var.node_max == 0 || var.node_max >= var.node_min
    error_message = "node_max must be 0 (parked) or at least node_min."
  }
}

variable "redis_running" {
  description = "false stops the Redis VM and keeps its disk. Must be true on the first apply."
  type        = bool
  default     = true
}

variable "locust_enabled" {
  description = "Create the Locust VM. It holds no state, so it exists only while tests run."
  type        = bool
  default     = false
}

variable "error_reports_public" {
  description = "Let the load balancer call the error-report function without authentication (grants allUsers, which an org policy may block)."
  type        = bool
  default     = false
}

variable "lb_enabled" {
  description = "Create the load balancer. Only after deploy.sh has run once. Turning it off gives its address back."
  type        = bool
  default     = false
}

variable "lb_log_sample_rate" {
  description = "Share of the game requests that the load balancer logs, 0 to 1."
  type        = number
  default     = 1
}
