# One dashboard for the whole system, in the order in which a slow request is best explained: what the players see, then
# the game servers, then the database and the machines. It is also what the demo video and the report's charts show.

locals {
  # without the requests that did not have the secret path
  lb_filter  = "resource.type=\"https_lb_rule\" resource.label.url_map_name=\"${var.name}\" resource.label.backend_target_name!=\"${var.name}-nothing\""
  pod_filter = "resource.type=\"k8s_container\" resource.label.cluster_name=\"${var.name}\" resource.label.container_name=\"game\""
  redis      = "resource.type=\"gce_instance\" metadata.system_labels.name=\"${var.name}-redis\""

  # title, unit, one or more data sets
  charts = [
    # what the players see
    {
      title = "Response time by server group, p95 (load balancer)", unit = "ms", target = 300
      sets = [{
        filter = "metric.type=\"loadbalancing.googleapis.com/https/backend_latencies\" ${local.lb_filter}"
        align  = "ALIGN_DELTA", reduce = "REDUCE_PERCENTILE_95", by = ["resource.label.backend_target_name"], plot = "LINE"
      }]
    },
    {
      title = "Requests by server group", unit = "per second", target = null
      sets = [{
        filter = "metric.type=\"loadbalancing.googleapis.com/https/request_count\" ${local.lb_filter}"
        align  = "ALIGN_RATE", reduce = "REDUCE_SUM", by = ["resource.label.backend_target_name"], plot = "STACKED_AREA"
      }]
    },
    {
      title = "Errors by server group and class", unit = "per second", target = null
      sets = [{
        filter = "metric.type=\"loadbalancing.googleapis.com/https/request_count\" ${local.lb_filter} metric.label.response_code_class>=400"
        align  = "ALIGN_RATE", reduce = "REDUCE_SUM", by = ["resource.label.backend_target_name", "metric.label.response_code_class"], plot = "STACKED_BAR"
      }]
    },

    # the game servers
    { title = "Copies of each group", unit = "copies", target = null, sets = [{ promql = "count by (group) (game_worker_slots)" }] },
    {
      title = "CPU per pod, share of its limit", unit = "share", target = 0.6
      sets = [{
        filter = "metric.type=\"kubernetes.io/container/cpu/limit_utilization\" ${local.pod_filter}"
        align  = "ALIGN_MEAN", reduce = "REDUCE_MEAN", by = ["resource.label.pod_name"], plot = "LINE"
      }]
    },
    {
      title = "Memory per pod, share of its limit", unit = "share", target = null
      sets = [{
        filter = "metric.type=\"kubernetes.io/container/memory/limit_utilization\" ${local.pod_filter} metric.label.memory_type=\"non-evictable\""
        align  = "ALIGN_MEAN", reduce = "REDUCE_MEAN", by = ["resource.label.pod_name"], plot = "LINE"
      }]
    },
    {
      title = "Busy workers per pod, share of its threads", unit = "share", target = 1
      sets  = [{ promql = "sum by (group, pod) (game_requests_busy) / sum by (group, pod) (game_worker_slots)" }]
    },
    {
      title = "Response time per pod, average (game server)", unit = "s", target = null
      sets  = [{ promql = "sum by (group, pod) (rate(game_request_seconds_sum[2m])) / sum by (group, pod) (rate(game_request_seconds_count[2m]))" }]
    },
    {
      title = "Database time per request, by pod", unit = "s", target = null
      sets  = [{ promql = "sum by (group, pod) (rate(game_redis_request_seconds_sum[2m])) / sum by (group, pod) (rate(game_redis_request_seconds_count[2m]))" }]
    },
    {
      title = "Transactions that lost to another request and ran again", unit = "per second", target = null
      sets  = [{ promql = "sum by (flow) (rate(game_transaction_conflicts_total[2m]))" }]
    },
    {
      title = "Transactions by result", unit = "per second", target = null
      sets  = [{ promql = "sum by (result) (rate(game_transactions_total[2m]))" }]
    },
    {
      # more than one value for long means that copies do not agree on the config
      title = "Config versions in use", unit = "versions", target = null
      sets  = [{ promql = "count(count by (hash) (game_config_info == 1))" }]
    },

    # the database and the machines
    {
      title = "Redis commands", unit = "per second", target = null
      sets = [{
        filter = "metric.type=\"workload.googleapis.com/redis.commands.processed\" ${local.redis}"
        align  = "ALIGN_RATE", reduce = "REDUCE_SUM", by = [], plot = "LINE"
      }]
    },
    {
      # Redis runs commands on one thread, so 1 is its limit
      title = "Redis CPU", unit = "cores", target = 1
      sets = [{
        filter = "metric.type=\"workload.googleapis.com/redis.cpu.time\" ${local.redis} metric.label.state=one_of(\"sys\", \"user\")"
        align  = "ALIGN_RATE", reduce = "REDUCE_SUM", by = [], plot = "LINE"
      }]
    },
    {
      title = "Redis memory and clients", unit = "bytes", target = null
      sets = [
        {
          filter = "metric.type=\"workload.googleapis.com/redis.memory.used\" ${local.redis}"
          align  = "ALIGN_MEAN", reduce = "REDUCE_SUM", by = [], plot = "LINE"
        },
        {
          filter = "metric.type=\"workload.googleapis.com/redis.clients.connected\" ${local.redis}"
          align  = "ALIGN_MEAN", reduce = "REDUCE_SUM", by = [], plot = "LINE", axis = "Y2"
        },
      ]
    },
    {
      # nodes, database and load generator. When Locust's machine is at its limit, the run says nothing about the system.
      title = "CPU per machine", unit = "share", target = null
      sets = [{
        filter = "metric.type=\"compute.googleapis.com/instance/cpu/utilization\" resource.type=\"gce_instance\""
        align  = "ALIGN_MEAN", reduce = "REDUCE_MEAN", by = ["metric.label.instance_name"], plot = "LINE"
      }]
    },
    {
      title = "Nodes", unit = "nodes", target = null
      sets = [{
        filter = "metric.type=\"kubernetes.io/node/cpu/allocatable_cores\" resource.type=\"k8s_node\" resource.label.cluster_name=\"${var.name}\""
        align  = "ALIGN_MEAN", reduce = "REDUCE_COUNT", by = [], plot = "LINE"
      }]
    },
    {
      # what the test traffic costs
      title = "Data sent to the players", unit = "bytes per second", target = null
      sets = [{
        filter = "metric.type=\"loadbalancing.googleapis.com/https/response_bytes_count\" ${local.lb_filter}"
        align  = "ALIGN_RATE", reduce = "REDUCE_SUM", by = ["resource.label.backend_target_name"], plot = "STACKED_AREA"
      }]
    },
  ]
}

# Google does not store zeros and empty lists, so they are left out here. Otherwise every plan would show a change.
resource "google_monitoring_dashboard" "main" {
  dashboard_json = jsonencode({
    displayName = var.name
    mosaicLayout = {
      columns = 48
      tiles = [for i, chart in local.charts : merge({ for k, v in { xPos = (i % 3) * 16, yPos = floor(i / 3) * 14 } : k => v if v != 0 }, {
        width  = 16
        height = 14
        widget = {
          title = chart.title
          xyChart = merge({
            dataSets = [for set in chart.sets : {
              plotType   = try(set.plot, "LINE")
              targetAxis = try(set.axis, "Y1")
              timeSeriesQuery = { for k, v in {
                prometheusQuery = try(set.promql, null)
                timeSeriesFilter = try({
                  filter = set.filter
                  aggregation = { for k, v in {
                    alignmentPeriod    = "60s"
                    perSeriesAligner   = set.align
                    crossSeriesReducer = set.reduce
                    groupByFields      = set.by
                  } : k => v if try(length(v) > 0, true) }
                }, null)
              } : k => v if v != null }
            }]
            yAxis = { label = chart.unit, scale = "LINEAR" }
          }, chart.target == null ? null : { thresholds = [{ value = chart.target, targetAxis = "Y1" }] })
        }
      })]
    }
  })
  depends_on = [google_project_service.api]
}
