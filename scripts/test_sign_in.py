"""Chrome regression check for the fictional teacher. Use a local demo server."""
import os
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import expect, sync_playwright

base = os.getenv("PPDK_URL", "http://127.0.0.1:8046")
assert urlparse(base).hostname in {"127.0.0.1", "localhost"}
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel=os.getenv("BROWSER_CHANNEL", "chrome"))
    page = browser.new_page(viewport={"width": 1080, "height": 622})
    page.set_default_timeout(20000)
    expect.set_options(timeout=20000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))

    def button(text):
        return page.get_by_role("button", name=text, exact=True)

    def check_layout():
        for width in (320, 390, 768, 1080):
            page.set_viewport_size({"width": width, "height": 622})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    page.goto(base + "/login")
    user = page.get_by_label("Username", exact=True)
    password = page.locator("#password")
    user.wait_for()
    check_layout()
    button("Sign in").click()
    expect(user).to_be_focused()
    expect(page.get_by_role("alert")).to_have_text("Enter both username and password.")
    user.fill("teacher1")
    password.fill("invalid-demo-value")
    button("Show password").click()
    expect(password).to_have_attribute("type", "text")
    button("Hide password").click()
    expect(password).to_have_attribute("type", "password")
    password.press("Enter")
    expect(page.get_by_role("alert")).to_have_text("Invalid username or password.")
    expect(password).to_be_focused()
    # Losing connectivity after successful authentication must not open or
    # replace a classroom. Retrying should use the existing teacher credential.
    page.route("**/api/auth/current-session", lambda route: route.abort(), times=1)
    password.fill("Teach@12345")
    password.press("Enter")
    expect(button("Try again")).to_be_visible()
    expect(page.locator(".continue")).to_have_count(0)
    button("Try again").click()
    expect(page.get_by_role("heading", name="Your classroom")).to_be_visible()
    expect(page.get_by_role("status")).to_contain_text("Signed in as")
    expect(password).to_have_count(0)
    check_layout()
    if button("Open authorised classroom session").is_visible():
        button("Open authorised classroom session").click()
        button("Select Siti").wait_for()
        page.goto(base + "/login")
    button("Enter avatar selection").wait_for()
    page.reload()
    button("Enter avatar selection").wait_for()
    expect(page.get_by_role("heading", name="Your classroom")).to_be_visible()
    expect(button("Open a new classroom session")).to_have_count(0)
    if directory := os.getenv("EVIDENCE_DIR"):
        page.wait_for_load_state("networkidle")
        page.screenshot(path=Path(directory) / "signed-in.png", full_page=True)
    button("Enter avatar selection").click()
    button("Select Siti").click()
    expect(page.get_by_role("link", name="Play & learn")).to_be_visible()
    assert not errors, errors
    browser.close()
    print("PASS: validation, visibility, retry, signed-in classroom, reload and learner entry")
