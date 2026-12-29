"""Quality evidence on fictional data. Requires Playwright, Chrome and axe-core."""
import json
import os
from pathlib import Path
from statistics import median
from playwright.sync_api import sync_playwright, expect

base = os.getenv("PPDK_URL", "http://127.0.0.1:8046")
axe = Path(os.getenv("AXE_JS", "node_modules/axe-core/axe.min.js"))
output = Path(os.getenv("EVIDENCE_DIR", "docs/member2"))
output.mkdir(parents=True, exist_ok=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=os.getenv("BROWSER_CHANNEL", "chrome"))
    context = browser.new_context(viewport={"width": 1024, "height": 768}, reduced_motion="reduce")
    page = context.new_page()
    page.set_default_timeout(15000)
    report = {"chrome": browser.version, "screens": {}}

    def button(name):
        return page.get_by_role("button", name=name, exact=True)

    def link(name):
        return page.get_by_role("link", name=name, exact=True)

    def audit(name):
        result = page.evaluate("""async () => {
          await document.fonts.ready;
          const {violations, passes, incomplete} = await axe.run(document, {
            runOnly: {type: 'tag', values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}
          });
          return {passes:passes.length, manualReview:incomplete.map(x => x.id),
            violations:violations.map(v => [v.id,v.nodes.map(n=>n.target)])}
        }""")
        print(name, result, flush=True)
        report["screens"][name] = result

    page.goto(base + "/login")
    page.locator("#username").wait_for()
    page.add_script_tag(path=str(axe))
    report["axe"] = page.evaluate("axe.version")
    audit("login")
    page.screenshot(path=output / "login.png", full_page=True)
    page.fill("#username", "teacher1")
    page.fill("#password", "Teach@12345")
    button("Sign in").click()
    page.locator("button").filter(has_text="classroom session").first.click()
    button("Select Aiman").wait_for()
    page.mouse.move(0,0)
    audit("avatars")
    page.screenshot(path=output / "avatars.png", full_page=True)
    button("Select Aiman").click()
    link("Play & learn").wait_for()
    audit("home")
    button("Talk").click()
    button("Water").click()
    audit("communication")
    page.get_by_role("dialog").get_by_role("button", name="Break").click()
    expect(page.get_by_role("timer")).to_be_visible()
    audit("break")
    button("I'm ready").click()
    expect(page.get_by_role("dialog")).to_have_count(0)
    expect(button("Quiet")).to_have_attribute("aria-pressed", "false")
    if button("Quiet").get_attribute("aria-pressed") == "true":
        button("Quiet").click()
    link("Play & learn").click()
    page.locator('.cards [data-art="2"]').wait_for()
    page.wait_for_load_state("networkidle")
    page.evaluate("window.scrollTo(0,0)")
    assert page.locator(".cards .lesson-art").evaluate_all("""async tiles =>
        tiles.length >= 8 && (await Promise.all(tiles.map(async el => {
          const url = getComputedStyle(el).backgroundImage;
          if (!url.startsWith("url(")) return false;
          const img = new Image();
          img.src = url.slice(5,-2);
          await img.decode();
          return img.naturalWidth === 1536 && el.getBoundingClientRect().height > 50;
        }))).every(Boolean)""")
    page.mouse.move(0,0)
    page.screenshot(path=output / "activities.png", full_page=True)
    page.locator('.cards [data-art="2"]').click()
    choices = page.locator(".garden .choices button")
    choices.first.wait_for()
    audit("exercise")
    # Log the next frame with selected state and the oscillator scheduling call.
    # Neither timestamp measures light or sound leaving the device.
    page.evaluate("""() => {
      window.samples = [];
      const start = OscillatorNode.prototype.start;
      OscillatorNode.prototype.start = function(...args) {
        const value = start.apply(this, args);
        const current = window.samples.at(-1);
        if (current) current.schedule = performance.now() - current.click;
        return value;
      };
      document.addEventListener('click', event => {
        const el = event.target.closest('.garden .choices button');
        if (!el) return;
        const row = {click: performance.now()};
        window.samples.push(row);
        requestAnimationFrame(() => {
          if (el.getAttribute('aria-pressed') === 'true') row.frame = performance.now()-row.click;
        });
      }, true);
    }""")
    # Alternate two wrong answers to exercise visual and audio feedback.
    for i in range(10):
        choices.nth(2 if i % 2 else 0).click()
        page.wait_for_function("window.samples.at(-1)?.frame !== undefined")
    samples = page.evaluate("window.samples")

    for key in ["frame", "schedule"]:
        values = [round(row[key], 2) for row in samples]
        report[key + "Ms"] = {"samples": values, "median": round(median(values), 2), "max": max(values)}
    context.set_offline(True)
    expect(page.get_by_text("Connection lost.", exact=False)).to_be_visible()
    button("Talk").click()
    button("Help").click()
    expect(page.get_by_role("dialog")).to_contain_text("Please help me.")
    button("Back").click()
    link("Home").click()
    expect(page).to_have_url(base + "/activities")
    for i in [1, 2, 0]:
        choices.nth(i).click()
        button("Finish" if i == 0 else "Next").click()
    keys = "() => Object.keys(localStorage).filter(k=>k.startsWith('ppdk.activity.pending.v1.'))"
    page.wait_for_function("("+keys+")().length === 1")
    queued = page.evaluate(keys)[0]
    with page.expect_response("**/api/activities/complete") as saved:
        context.set_offline(False)
    assert saved.value.ok
    receipt = saved.value.json()
    assert queued.endswith(receipt["attempt_id"])
    page.wait_for_function("("+keys+")().length === 0")
    link("Home").click()
    with page.expect_response("**/api/progress/me*") as progress:
        link("My progress").click()
    matches = [r for r in progress.value.json()["records"] if r["completion_id"] == receipt["attempt_id"]]
    assert len(matches) == 1 and matches[0]["score"] == 67
    report["offline"] = {"queued": 1, "pendingAfterReconnect": 0, "matchingResults": 1, "score": 67}
    page.locator(".practised").wait_for()
    page.screenshot(path=output / "progress.png", full_page=True)
    audit("progress")
    (output / "quality.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
    browser.close()
    assert not any(s["violations"] for s in report["screens"].values())
    print("PASS: accessibility scans, feedback timing and offline recovery")
