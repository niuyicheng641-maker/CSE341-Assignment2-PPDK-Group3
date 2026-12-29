"""Run with Playwright against a local demo database. Adds one fictional attempt."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

base = os.getenv("PPDK_URL", "http://127.0.0.1:8046")
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=os.getenv("BROWSER_CHANNEL", "chrome"))
    page = browser.new_page(viewport={"width": 390, "height": 844}, has_touch=True)
    page.set_default_timeout(12000)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
    def capture(name):
        if directory := os.getenv("EVIDENCE_DIR"):
            page.screenshot(path=Path(directory) / (name + ".png"), full_page=True)

    def button(name):
        return page.get_by_role("button", name=name, exact=True)
    def link(name):
        return page.get_by_role("link", name=name, exact=True)
    def check_size(selector):
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        for item in page.locator(selector).all():
            box = item.bounding_box()
            assert box and min(box["width"], box["height"]) >= 44, box

    page.goto(base + "/login")
    page.keyboard.press("Tab")
    expect(link("Skip to content")).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.get_by_role("main")).to_be_focused()
    page.fill("#username", "teacher1")
    page.fill("#password", "Teach@12345")
    button("Sign in").click()
    page.locator("button").filter(has_text="classroom session").first.click()
    button("Select Aiman").wait_for()
    check_size(".avatar-button")
    button("Select Aiman").tap()
    link("Play & learn").wait_for()
    check_size(".child-home a, .support nav > *")
    for width in (320, 768, 1024, 390):
        page.set_viewport_size({"width": width, "height": 844})
        check_size(".child-home a, .support nav > *")
    capture("home")
    button("Talk").focus()
    page.keyboard.press("Enter")
    talk = page.get_by_role("dialog")
    button("Help").tap()
    expect(talk).to_contain_text("Please help me.")
    button("Repeat").tap()
    expect(talk).to_contain_text("Please say that again.")
    check_size("dialog button")
    capture("aac")
    page.keyboard.press("Escape")
    expect(button("Talk")).to_be_focused()
    if button("Quiet").get_attribute("aria-pressed") == "false":
        button("Quiet").tap()
    link("Play & learn").tap()
    page.locator('.cards [data-art="2"]').tap()
    expect(button("Listen")).to_have_count(0)
    page.locator(".garden .choices button").nth(1).tap()
    button("Break").tap()
    expect(page.get_by_role("timer")).not_to_have_text("60 s")
    capture("break")
    button("I'm ready").tap()
    expect(button("Quiet")).to_have_attribute("aria-pressed", "true")
    button("Next").click()
    page.locator(".garden .choices button").nth(2).tap()
    button("Next").click()
    page.locator(".garden .choices button").nth(0).tap()
    with page.expect_response("**/api/activities/complete") as result:
        button("Finish").tap()
    receipt = result.value.json()
    assert receipt["stars"] == 3, receipt
    link("Home").tap()
    with page.expect_response("**/api/progress/me*") as progress:
        link("My progress").tap()
    assert receipt["attempt_id"] in progress.value.text()
    expect(page.locator(".m4-stats")).to_be_visible()
    page.set_viewport_size({"width": 1024, "height": 768})
    link("Home").click()
    link("Count the dots").click()
    expect(page.locator("#counting-question")).to_be_visible()
    link("Home").click()
    link("My picture").click()
    button("Teacher sign in").click()
    page.fill("#username", "teacher1")
    page.fill("#password", "Teach@12345")
    button("Sign in").click()
    link("Teacher dashboard").click()
    expect(page.locator(".m4-stats")).to_be_visible()
    assert not errors, errors
    print("PASS: touch, keyboard, AAC, break, quiet, lesson, progress, counting and dashboard")
    browser.close()
