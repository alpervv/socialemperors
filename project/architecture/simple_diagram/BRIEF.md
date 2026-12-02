# Brief: a simple architecture diagram for the Social Empires cloud project

## Goal

Draw ONE architecture diagram that someone who has never seen this game or its code can understand in under a minute. It goes into a short course report (CMPE 48A Cloud Computing, Phase 1) that the instructor and classmates will read.

The current diagram is too detailed: it lists file names, database key names and code internals. Yours must not.

## What the system is

- Social Empires is an old Facebook/Flash strategy game. Each player builds a village, collects resources, trains soldiers and can attack other players' villages. We use an open-source server for it (Python/Flask). The old Flash game runs in the browser through Ruffle, a Flash emulator.
- We are moving this server to Google Cloud. The course requires: Kubernetes containers that scale, virtual machines (VMs) that do a real job, Cloud Functions (serverless) and load tests with Locust.

## The parts (this is the full list; do not add others)

### Main player path

1. **Players**: a web browser running the game.
2. **Load balancer**: Google Cloud external Application Load Balancer (Layer 7). One public address. It looks at the URL path of each request and sends it to the right place.
3. **Game files storage**: a Cloud Storage bucket with the game's pictures, animations and sounds (~1.3 GB). The load balancer sends file requests here.
4. **Game servers**: on a Kubernetes cluster (GKE Standard). One program, run as 4 separate groups, one per request type. Each group grows or shrinks on its own as load changes (Kubernetes Deployments + autoscaling). The groups:
   - **Player actions**: build, collect, train. The busiest group; players send these all the time while playing.
   - **Login & villages**: login, loading your village, visiting other villages, rankings.
   - **Game rules**: one big (~2.3 MB) rules file sent once per login (prices, units, shop).
   - **Attacks**: player-vs-player: find an opponent, start and finish an attack.
5. **Player database**: Redis on a VM (Compute Engine). It holds every player's saved game, and all game servers read and write here. Because of this, any game server copy can serve any player.
6. **Error reports function**: Cloud Function. The game sends status and error reports. The load balancer sends those requests to this function, which writes them to the logs.

### Testing path

7. **Load tester**: Locust on a VM in another region. It pretends to be thousands of players and sends traffic to the load balancer, just like real players.
8. **Test results storage**: a Cloud Storage bucket (raw results). After each run, Locust uploads its result files here.
9. **Results summary function**: Cloud Function. It runs automatically when a new result file arrives and writes a summary plus charts into a second bucket (**summaries**).

### Watching the system

10. **Monitoring**: Google Cloud Monitoring + Managed Prometheus. It collects CPU, memory, request counts and latency from the game servers, the database VM and the load balancer.

Leave out these optional parts: Redis read replica, Grafana, nightly backup job, redis-exporter. You may add one short footnote saying "Optional parts not shown."

## Connections to draw

- Players → Load balancer
- Load balancer → Game files storage ("pictures, sounds")
- Load balancer → Game servers (to the right group, by request type)
- Load balancer → Error reports function
- Game servers → Player database ("read / write saves")
- Load tester → Load balancer ("fake players")
- Load tester → Test results storage → Results summary function → summaries bucket
- Monitoring watches the game servers, database VM and load balancer. Use one light or dashed line, or just a note; keep it calm.

## Design rules

- Put the plain-language label first and the Google Cloud product name on a smaller second line. Example: "Player database" / "Redis on a VM".
- No file names, code paths, key names, port numbers, or acronyms without explanation.
- Color each box by service type and include a legend: Load balancer, Kubernetes (containers), Virtual machine, Cloud Function (serverless), Cloud Storage, Monitoring/other.
- Make the main player path visually dominant. Keep the testing path visually separate (for example a band at the bottom or side labeled "Testing").
- Arrow labels: 1–4 words.
- Under the diagram, add a 4–6 sentence plain-English caption, "How a request flows". Walk through what happens when a player opens the game and plays, then add one line on how testing works.
- Language: English.

## Output

- A single self-contained HTML file at the path given to you. Use inline SVG and no external resources (no CDN, no web fonts, no images). Give it a page title.
- Use a viewBox of roughly 1200×700. The diagram must scale to the page width and stay readable when pasted into a report (text at least ~13px at 1200px wide).
- No overlapping text or boxes, and arrows must not cross boxes.
- Check it visually if you can. Chrome is at `C:\Program Files\Google\Chrome\Application\chrome.exe`; a headless screenshot works like this:
  `"C:\Program Files\Google\Chrome\Application\chrome.exe" --headless --disable-gpu --screenshot=<out.png> --window-size=1400,1100 file:///<path-to-html>`
  Look at the screenshot and fix any overlaps. If you can't check it, say so.
- When done, reply with the file path, 2–3 sentences about your layout choices, and whether you checked it visually.

This brief is the full source of truth. Don't read other files in the project folder, and don't open the other diagram folders.
