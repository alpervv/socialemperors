async (page) => {
  await page.goto("http://127.0.0.1:8799/"); const URL_ = (await page.locator("body").innerText()).trim(), S = URL_.split("/").pop(), hide = t => String(t).split(S).join("<S>");
  const reqs = [], logs = [], popups = [];
  page.on("requestfinished", async r => { const h = await r.allHeaders(); const resp = await r.response(); reqs.push([r.method(), resp ? resp.status() : 0, r.url(), h["referer"] || ""]); });
  page.on("requestfailed", r => reqs.push([r.method(), "FAILED " + (r.failure() || {}).errorText, r.url(), ""]));
  page.on("console", m => logs.push(m.type() + ": " + hide(m.text()).slice(0, 220)));
  await page.setViewportSize({ width: 1000, height: 900 });
  await page.goto(URL_ + "/", { waitUntil: "load" });
  const uid = await page.evaluate(() => { const e = document.querySelector("[name=USERID]"); return e ? (e.value || (e.options && e.options[0] && e.options[0].value)) : null; });
  await page.evaluate(([uid]) => { const f = document.createElement("form"); f.method = "post"; for (const [k, v] of Object.entries({ USERID: uid, GAMEVERSION: "SocialEmpires1.4.07sec_fixed.swf", RUNNER: "RUFFLE" })) { const i = document.createElement("input"); i.type = "hidden"; i.name = k; i.value = v; f.appendChild(i); } document.body.appendChild(f); f.submit(); }, [uid]);
  await page.waitForTimeout(75000);
  const root = await page.evaluate(() => typeof ROOT === "undefined" ? "undefined" : ROOT);
  await page.screenshot({ path: "game.png" });
  const ip = URL_.split("/")[2];
  const ours = reqs.filter(r => r[2].includes(ip)), others = reqs.filter(r => !r[2].includes(ip) && !r[2].startsWith("data:") && !r[2].startsWith("blob:"));
  const count = {}; for (const r of ours) count[r[1]] = (count[r[1]] || 0) + 1;
  const result = {
    uid, page: hide(page.url()), root: hide(root), answers: count,
    outsideSecret: ours.filter(r => !r[2].includes("/" + S)).map(r => hide(r[2])),
    notOk: ours.filter(r => ![200, 302, 304, 206].includes(r[1])).map(r => [r[0], r[1], hide(r[2]).slice(-110)]).slice(0, 15),
    others: [...new Set(others.map(r => r[2].slice(0, 90)))], refererToOthers: others.filter(r => r[3]).map(r => [r[2].slice(0, 60), hide(r[3])]),
    refererToOurs: ours.filter(r => r[3]).length,
    posts: ours.filter(r => r[0] === "POST").map(r => [r[1], hide(r[2]).slice(-60)]).slice(0, 12),
    swf: ours.filter(r => /\.swf/.test(r[2])).map(r => [r[1], hide(r[2]).split("?")[0].slice(-50)]).slice(0, 12),
    logs: logs.slice(-14),
  };
  await page.goto("about:blank");
  return result;
}
