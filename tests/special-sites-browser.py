"""Verify locked overlays and the optional Gnoster layer on a small phone."""
import json
import os
from pathlib import Path
from urllib.parse import urlencode

from playwright.sync_api import expect, sync_playwright

root = Path(__file__).resolve().parents[1]
base = os.environ.get("TEST_BASE_URL", "http://localhost:4173")
layouts = {}
for name in ("map-data", "map-dlc"):
    for record in json.loads((root / "data" / f"{name}.json").read_text())["records"]:
        layouts[record["id"]] = record


def locked(page, number):
    record = layouts[number]
    query = {key: record[key] for key in ("mapType", "spawn", "nightlord")}
    query["observations"] = [
        {key: slot[key] for key in ("key", "value", "category")}
        for slot in record["slots"] if slot["value"]
    ]
    page.goto(base + "/map.html?" + urlencode({"q": json.dumps(query)}))
    expect(page.locator("#atlas-count")).to_have_text(f"已确定 · #{number}")


with sync_playwright() as playwright:
    browser = getattr(playwright, os.environ.get("TEST_BROWSER", "chromium")).launch()
    page = browser.new_page(viewport={"width": 320, "height": 568}, has_touch=True)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    toggle = page.locator("#atlas-special")
    woods = page.locator('[data-symbol="wood"]')
    plague = page.locator('[data-symbol="plague"]')
    locked(page, 151)
    expect(woods).to_have_count(1)
    expect(plague).to_have_count(0)
    toggle.tap()
    expect(plague).to_have_count(8)
    expect(woods).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    toggle.tap()
    expect(plague).to_have_count(0)
    toggle.tap()
    page.locator("#open-map-settings").click()
    page.get_by_role("button", name="清空全部条件").click()
    expect(page.locator("#atlas-count")).to_contain_text("520")
    expect(toggle).to_be_hidden()
    expect(woods).to_have_count(0)
    expect(plague).to_have_count(0)
    locked(page, 31)
    expect(toggle).to_be_hidden()
    expect(woods).to_have_count(1)
    locked(page, 122)
    expect(toggle).to_be_visible()
    expect(woods).to_have_count(0)
    locked(page, 1037)
    expect(toggle).to_be_disabled()
    expect(page.locator("#atlas-event")).to_contain_text("位置未收录")
    expect(plague).to_have_count(0)
    assert not errors, errors
    browser.close()
    print("PASS locked special markers, toggle, unlock, missing data and mobile width")
