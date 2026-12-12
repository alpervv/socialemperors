# Running the game on Google Cloud

| | |
|---|---|
| `terraform/` | the network, the cluster, the Redis VM, the Locust VM, the buckets, the functions, the load balancer, the dashboard |
| `k8s/` | the four server groups. `template` is one group, `base` is all four, `setups` has every setup we tested ([list](k8s/setups/README.md)) |
| `functions/` | the code of the two functions |
| `deploy.sh` | builds the image and puts the game on the cluster |
| `upload_assets.sh` | copies the game files to the static bucket |
| `loadtest.sh` | runs one load test |
| `sample_usage.sh` | during a run, writes each pod's CPU, the nodes and the copies of each group every 15 seconds |
| `seed_players.sh` | puts the load test's players into the database |

Everything from `terraform apply` on costs money. By the prices on our bill, the system at rest costs about $0.36 an
hour (two nodes, the Redis VM, the cluster fee and the load balancer rule) and $0.43 with a third node. A load test
adds nodes and the Locust VM: about $0.40 to $0.45 for 30 minutes under load.

## What you need

A Google Cloud project with billing, and `gcloud`, `terraform` (1.9 or newer), `kubectl`, `gke-gcloud-auth-plugin` and
`openssl`. Cloud Shell has all of them. On Windows, use Git Bash.

```
gcloud auth login
gcloud auth application-default login
```

With the default `node_max = 4`, the project needs a quota of 12 vCPUs (`CPUS_ALL_REGIONS`): four nodes, Redis and
Locust. Most of our tests used `node_max = 6` (set it in `terraform.tfvars`), which needs 16 vCPUs and 8 external IP
addresses in the region. 8 was our project's limit, so more than six nodes were not possible (test 8 in the test log).

## Setting it up

**1. The bucket for Terraform's state.** Once, by hand:

```
gcloud storage buckets create gs://PROJECT_ID-tfstate --project PROJECT_ID --location europe-west1 \
  --uniform-bucket-level-access --public-access-prevention
gcloud storage buckets update gs://PROJECT_ID-tfstate --versioning
```

**2. Everything but the load balancer.** It needs the pods' endpoint groups, which the cluster makes in step 3.

```
cd infra/terraform
cp terraform.tfvars.example terraform.tfvars      # and change project_id in it
terraform init -backend-config=bucket=PROJECT_ID-tfstate
terraform apply
```

In a new project, `gcloud services enable compute.googleapis.com cloudresourcemanager.googleapis.com` may be needed
first. An apply that fails because an API was only just enabled, or because a service account is not known yet, works
when it is run again.

**3. The game.**

```
infra/deploy.sh
```

**4. The load balancer.** Set `lb_enabled = true` in `terraform.tfvars`, then:

```
cd infra/terraform
terraform apply
terraform output -raw url
```

It takes a few minutes until the address answers. The first apply can fail once on the account
`service-...@https-lb.iam.gserviceaccount.com`, which Google makes together with the first backend bucket. Run it again.

Check that the game is not public before the next step. All of these must answer 404:

```
curl -s -o /dev/null -w "%{http_code}\n" http://ADDRESS/
curl -s -o /dev/null -w "%{http_code}\n" http://ADDRESS/play
curl -s -o /dev/null -w "%{http_code}\n" http://ADDRESS/default01.static.socialpointgames.com/static/socialempires/flash/SELoader.swf
```

**5. The game files.** `infra/upload_assets.sh`. The bucket is private and only the load balancer can read it.

## The secret address

The game must not be on the public internet, so it is served under a path that nobody can guess, 32 random characters:
`http://ADDRESS/SECRET/`. Everything else on that address is a 404. `terraform -chdir=infra/terraform output -raw url`
shows it.

- Give it only to those who need it, in private. It must not be in the repository, the report, the slides or the video.
  The browser shows it in the address bar, and Cloud Logging and the load balancer's page in the console show it too.
- It is not encrypted on its way (HTTP), so avoid open Wi-Fi.
- To change it, for example after the demo: `terraform apply -replace=random_password.path`. The old one stops working
  after about three minutes. The new one is reliable after about ten, as Google's servers do not all learn it at once.
  Nothing has to be deployed again, but do not do it right before a load test or a demo.

## After a change

`infra/deploy.sh` again. Pods are replaced one by one and no request is lost. `infra/deploy.sh sha256:...` goes back to
an earlier image, its digest is in Artifact Registry.

A deploy needs room for the old and the new pods, so there are four nodes for a while. About ten minutes later the
cluster removes the extra ones, and the pods on them move. A group with only one copy can be away for some seconds then.

## Load tests

Set `locust_enabled = true` and apply. Two minutes later:

```
infra/loadtest.sh c500-w1-m1
```

One run takes about 40 minutes, 30 of them under load. The results land in `loadtest/results`, and the first file to
read is `summary.md`. [The setups](k8s/setups/README.md) differ in CPU per copy, workers per copy and the most
copies. Each run starts with new pods and the same 4,000 players in the database. It brings the cluster down to two
nodes first, but GKE's own pods can make a third one necessary, so the number of nodes at the start varied.

A run has five steps of six minutes. In each step, new players log in for about 200 seconds (1, 2, 4, 5 and 8 per
second), and afterwards everyone plays: 200, 600, 1,400, 2,400 and 4,000 players. The summary judges the two parts of a
step separately, because logging in is far more work for the servers than playing.

That is the default load. Later tests set theirs with options after the setup name, for example
`VILLAGES=varied infra/loadtest.sh p250-village-c1000-m4 --login-rates 2,4,6,8,10,12 --step-seconds 300 --settle 10`.
The test log gives the setup and options of every test.

Afterwards run `infra/deploy.sh` with the last digest (it is in the run's `run.txt`) to have the normal setup back, and
set `locust_enabled = false`.

The load test also runs from any other machine, as long as its players are in the database:

```
pip install locust==2.47.0
locust -f loadtest/locustfile.py --headless --only-summary --processes -1 --host http://ADDRESS/SECRET
```

`--processes` does not work on Windows, leave it out there. A slower machine or connection then limits the load, which
Locust reports as a CPU warning. A run sends each of the 4,000 players about 4 MB, so try it with `--peak 100` first.

`infra/seed_players.sh` puts the players into the database, and `infra/seed_players.sh 0` removes them again. They show
up in the game's login list like everyone else.

## The dashboard

Cloud Monitoring, Dashboards, `cmpe48a`. From top to bottom: what the players see (load balancer), the game servers
(copies, CPU, memory, busy workers, database time, transactions), and the database and machines. When the "CPU per
machine" of the Locust VM is at its limit, the run says nothing about the system.

"Database time per request" is the time a request waits for Redis, as the pod sees it. When the pod itself is out of
CPU, this goes up too, because the pod is late in reading the answer. It points to the database only when "Redis CPU"
is high as well.

## Saving money between sessions

In `terraform.tfvars`, then `terraform apply`:

```
node_max      = 0
redis_running = false
```

The game is down, the saves and the address stay. What still costs money is the load balancer ($0.025 an hour) and the
disks. To come back, remove both lines and apply. If the nodes do not come back on their own:

```
gcloud container clusters resize cmpe48a --node-pool game --num-nodes 2 --zone europe-west1-b
```

## Taking it down

In this order, because the cluster made the endpoint groups and has to remove them before it goes away:

```
terraform -chdir=infra/terraform apply -var lb_enabled=false     # the load balancer
KUBECONFIG=infra/k8s/.generated/kubeconfig kubectl delete service -l app=game
gcloud compute network-endpoint-groups list                      # wait until the cmpe48a-... groups are gone
terraform -chdir=infra/terraform destroy
gcloud storage rm --recursive gs://PROJECT_ID-tfstate            # the state, last of all
```

This deletes the players' saves.
