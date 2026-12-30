"""Optional browser integration test; run on a fresh demo database and local Vite.
Requires playwright and Chromium (not runtime dependencies). Uses synthetic
fixture learners only. Set BASE_URL and CHROMIUM_PATH as needed. For a local
production preview, set CHECK_PRODUCTION_CACHE=1. CHECK_SCREENSHOTS names an
existing directory for screenshots and a sample report PDF.
"""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

base = os.environ.get("BASE_URL", "http://127.0.0.1:5173")
with sync_playwright() as p:
    launch = {"headless": True, "args": ["--no-sandbox"]}
    if os.environ.get("CHROMIUM_PATH"):
        launch["executable_path"] = os.environ["CHROMIUM_PATH"]
    browser = p.chromium.launch(**launch)
    context = browser.new_context(viewport={"width":1440,"height":1000},accept_downloads=True)
    page = context.new_page()
    expect.set_options(timeout=15000)
    page.on("pageerror", lambda error: print("PAGE ERROR:", error))
    page.goto(base)
    expect(page.get_by_role("heading", name="Teacher sign in")).to_be_visible()
    page.keyboard.press("Tab")
    expect(page.get_by_role("link", name="Skip to content")).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.get_by_role("main")).to_be_focused()
    if os.environ.get("CHECK_PRODUCTION_CACHE"):
        page.wait_for_function("navigator.serviceWorker.controller !== null")

    def login():
        page.get_by_label("Username").fill("teacher1")
        page.get_by_label("Password", exact=True).fill("Teach@12345")
        page.get_by_role("button",name="Sign in",exact=True).click()
        expect(page.get_by_text("Signed in as",exact=False)).to_be_visible(timeout=15000)
    def open_offline_demo():
        page.get_by_text("Teacher tools", exact=True).click()
        page.get_by_role("link", name="Offline progress demo").click()
        expect(page.get_by_role("heading", name="Offline progress demo")).to_be_visible()
    login()
    page.get_by_role("link",name="Teacher dashboard").click()
    expect(page.get_by_role("heading",name="Learning dashboard")).to_be_visible()
    expect(page.get_by_text("Aiman",exact=True)).to_be_visible()
    print("PASS teacher dashboard without active classroom session")
    page.get_by_role("link",name="Teacher account").click()
    page.get_by_role("button",name="Open authorised classroom session").click()
    page.get_by_role("button",name="Select Aiman").click()
    open_offline_demo()
    context.set_offline(True)
    expect(page.get_by_text("Offline — results save on this device")).to_be_visible()
    page.get_by_role("button",name="Save sample result").click()
    expect(page.get_by_text("1 pending · 0 require review")).to_be_visible()
    expect(page.get_by_text("Saved to local storage.",exact=False)).to_be_visible()
    print("PASS actual IndexedDB save with browser offline")
    context.set_offline(False)
    expect(page.get_by_text("0 pending · 0 require review")).to_be_visible(timeout=30000)
    expect(page.get_by_text("Last synchronized:",exact=False)).to_be_visible()
    print("PASS automatic synchronization after reconnect")
    page.get_by_role("link",name="My progress").click()
    page.get_by_text("View detailed results").click()
    expect(page.get_by_text("Practice demo",exact=True)).to_be_visible()
    expect(page.get_by_text("80%",exact=True).first).to_be_visible()
    print("PASS child progress shows persisted sample")
    page.get_by_role("link",name="Back",exact=True).click()
    page.get_by_text("Teacher tools", exact=True).click()
    page.get_by_role("button",name="Teacher sign in").click()
    login()
    page.get_by_role("link",name="Teacher dashboard").click()
    row=page.get_by_role("row").filter(has_text="Aiman")
    expect(row.get_by_text("80%",exact=True)).to_be_visible()
    if os.environ.get("CHECK_SCREENSHOTS"):
        page.screenshot(path=os.environ["CHECK_SCREENSHOTS"]+"/dashboard.png",full_page=True)
    row.get_by_role("link",name="View").click()
    expect(page.get_by_text("Practice demo",exact=True)).to_be_visible()
    expect(page.get_by_text("Garden stars",exact=True)).to_be_visible()
    expect(page.locator(".m4-stat").filter(has_text="Garden stars").locator("strong")).to_have_text("0")
    print("PASS synced practice adds no unearned Garden stars")
    page.get_by_label("Font size").fill("22")
    page.get_by_role("button",name="Save preferences").click()
    expect(page.get_by_text("Preferences saved.",exact=True)).to_be_visible()
    print("PASS preference update via Member 3 API")
    with page.expect_download() as download:
        page.get_by_role("button",name="Export CSV").click()
    path=download.value.path()
    contents=Path(path).read_text(encoding="utf-8-sig")
    assert "member4-demo-math" in contents and "Aiman" in contents
    print("PASS CSV download includes persisted record")
    if os.environ.get("CHECK_SCREENSHOTS"):
        page.screenshot(path=os.environ["CHECK_SCREENSHOTS"]+"/report.png",full_page=True)
    # Revoke the original child session while another result is queued offline.
    page.get_by_role("link",name="Back to dashboard").click()
    page.get_by_role("link",name="Teacher account").click()
    page.get_by_role("button",name="Enter avatar selection").click()
    page.get_by_role("button",name="Select Aiman").click()
    open_offline_demo()
    context.set_offline(True)
    expect(page.get_by_text("Offline — results save on this device")).to_be_visible()
    page.get_by_role("button",name="Save sample result").click()
    expect(page.get_by_text("1 pending · 0 require review")).to_be_visible()
    # Independent teacher API client remains online as the learner device is offline.
    teacher_api=p.request.new_context(base_url=base)
    response=teacher_api.post("/api/auth/teacher-login",data={"username":"teacher1","password":"Teach@12345"})
    assert response.ok
    token=response.json()["access"]
    closed=teacher_api.post("/api/auth/close-classroom-session",headers={"Authorization":"Bearer "+token})
    assert closed.ok
    teacher_api.dispose()
    context.set_offline(False)
    expect(page.get_by_role("heading",name="Teacher sign in")).to_be_visible(timeout=30000)
    login()
    page.get_by_role("button",name="Open authorised classroom session").click()
    page.get_by_role("button",name="Select Siti").click()
    open_offline_demo()
    expect(page.get_by_text("0 pending · 0 require review")).to_be_visible()
    page.get_by_role("link",name="My progress").click()
    page.get_by_text("View detailed results").click()
    expect(page.get_by_text("No completed activities yet.")).to_be_visible()
    print("PASS queued result not visible or sent for another learner")
    page.get_by_role("link",name="Back",exact=True).click()
    page.get_by_text("Teacher tools", exact=True).click()
    page.get_by_role("button",name="Teacher sign in").click()
    login()
    page.get_by_role("button",name="Enter avatar selection").click()
    page.get_by_role("button",name="Select Aiman").click()
    page.get_by_role("link",name="My progress").click()
    page.get_by_text("View detailed results").click()
    expect(page.get_by_text("Practice demo",exact=True)).to_have_count(2,timeout=30000)
    expect(page.get_by_text("1 pending · 0 require review")).to_have_count(0)
    print("PASS same learner reauthorization resumes durable queued result")

    page.get_by_role("link", name="Back", exact=True).click()
    expect(page.get_by_role("main")).to_have_css("font-size", "22px")
    page.get_by_text("Teacher tools", exact=True).click()
    page.get_by_role("button", name="Teacher sign in").click()
    login()
    page.get_by_role("link", name="Teacher dashboard").click()
    page.get_by_role("link", name="View report for Aiman").click()
    page.get_by_label("Font size").fill("28")
    page.get_by_label("High contrast").check()
    page.get_by_role("button", name="Save preferences").click()
    expect(page.get_by_text("Preferences saved.", exact=True)).to_be_visible()
    page.get_by_role("link", name="Back to dashboard").click()
    page.get_by_role("link", name="Teacher account").click()
    page.get_by_role("button", name="Enter avatar selection").click()
    page.get_by_role("button", name="Select Aiman").click()
    expect(page.get_by_role("heading", name="Hello, Aiman")).to_be_focused()
    expect(page.get_by_role("main")).to_have_css("font-size", "28px")
    expect(page.locator(".app-shell")).to_have_css("background-color", "rgb(17, 17, 17)")
    page.get_by_role("link", name="Count the dots").click()
    expect(page.get_by_role("main")).to_have_css("font-size", "28px")
    expect(page.get_by_role("heading", name="How many dots?")).to_be_visible()
    assert page.get_by_role("button", name="2", exact=True).bounding_box()["height"] >= 48
    for width, height in [(320, 750), (768, 1024), (1920, 1080)]:
        page.set_viewport_size({"width": width, "height": height})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    print("PASS learner display preferences, keyboard focus and responsive activity")
    page.set_viewport_size({"width": 768, "height": 1024})
    if os.environ.get("CHECK_SCREENSHOTS"):
        page.screenshot(path=os.environ["CHECK_SCREENSHOTS"]+"/counting-tablet.png", full_page=True)

    context.set_offline(True)
    expect(page.get_by_text("Offline — results save on this device")).to_be_visible()
    page.get_by_role("button", name="2", exact=True).click()
    expect(page.get_by_role("button", name="Next question")).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.get_by_role("heading", name="How many dots?")).to_be_focused()
    page.get_by_role("button", name="3", exact=True).click()
    page.get_by_role("button", name="Next question").click()
    page.get_by_role("button", name="5", exact=True).click()
    page.get_by_role("button", name="Finish practice").click()
    expect(page.get_by_role("heading", name="Practice complete")).to_be_focused()
    expect(page.get_by_text("You got 2 out of 3 correct.")).to_be_visible()
    expect(page.get_by_text("1 pending · 0 require review")).to_be_visible()
    expect(page.get_by_text("Result saved on this device.")).to_be_visible()
    context.set_offline(False)
    expect(page.get_by_text("0 pending · 0 require review")).to_be_visible(timeout=30000)
    page.get_by_role("link", name="My progress").click()
    page.get_by_text("View detailed results").click()
    result = page.get_by_role("row").filter(has_text="Count the dots")
    expect(result.get_by_text("67%", exact=True)).to_be_visible()
    print("PASS counted answers create one real 67% result after offline synchronization")

    page.get_by_role("link", name="Back", exact=True).click()
    page.get_by_text("Teacher tools", exact=True).click()
    page.get_by_role("button", name="Teacher sign in").click()
    expect(page.locator(".learner-display")).to_have_count(0)
    login()
    page.get_by_role("link", name="Teacher dashboard").click()
    page.get_by_role("link", name="View report for Aiman").click()
    expect(page.get_by_role("row").filter(has_text="Count the dots").get_by_text("67%")).to_be_visible()
    for width, height in [(320, 750), (768, 1024), (1920, 1080)]:
        page.set_viewport_size({"width": width, "height": height})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert page.get_by_role("button", name="Print / PDF").bounding_box()["height"] >= 48
    print("PASS persisted practice in teacher report and responsive report controls")

    if os.environ.get("CHECK_SCREENSHOTS"):
        page.emulate_media(media="print")
        expect(page.get_by_role("heading", name="Interaction preferences")).to_be_hidden()
        expect(page.get_by_role("heading", name="Activity records")).to_be_visible()
        page.pdf(
            path=os.environ["CHECK_SCREENSHOTS"]+"/report.pdf",
            prefer_css_page_size=True, print_background=True, format="A4", tagged=True,
        )
        page.emulate_media(media="screen")
        print("PASS browser produced a print PDF with the learner report")

    if os.environ.get("CHECK_PRODUCTION_CACHE"):
        urls = page.evaluate("""async () => {
          const keys = (await caches.keys()).filter(key => key.startsWith('ppdk-static-member4-'));
          return (await Promise.all(keys.map(async key =>
            (await (await caches.open(key)).keys()).map(request => request.url)
          ))).flat();
        }""")
        assert urls and all(url.startswith(base + "/assets/") for url in urls), urls
        style = next(url for url in urls if "CountingActivityView-" in url and url.endswith(".css"))
        # A fresh document has never loaded this stylesheet, so this request
        # cannot reuse the style node Vite added during the activity route.
        cache_page = context.new_page()
        cache_page.goto(base)
        cache_page.wait_for_function("navigator.serviceWorker.controller !== null")
        cache_page.on("requestfailed", lambda request: print("Cache request failed:", request.failure) if request.url == style else None)
        cdp = context.new_cdp_session(cache_page)
        cdp.send("Network.enable")
        cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
        context.set_offline(True)
        responses = []
        cache_page.on("response", lambda response: responses.append(response) if response.url == style else None)
        loaded = cache_page.evaluate("""url => new Promise(resolve => {
          const link = Object.assign(document.createElement('link'), {
            rel: 'stylesheet', href: url, crossOrigin: 'anonymous'
          });
          link.onload = () => resolve(true);
          link.onerror = () => resolve(false);
          document.head.append(link);
        })""", style)
        assert loaded, "The cached stylesheet did not load offline"
        assert any(response.ok and response.from_service_worker for response in responses), "The stylesheet did not come from the worker"
        context.set_offline(False)
        cache_page.close()
        print("PASS production worker serves a cached built asset offline and stores only asset URLs")
    browser.close()
