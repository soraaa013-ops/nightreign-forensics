"""Resolved base encounters keep their details without repeating a map label."""
import json
import os
from pathlib import Path
from urllib.parse import urlencode

from playwright.sync_api import expect, sync_playwright

root = Path(__file__).resolve().parents[1]
base = os.environ.get("TEST_BASE_URL", "http://localhost:4173")
records = {r["id"]: r for file in ("map-data", "map-dlc")
           for r in json.loads((root / f"data/{file}.json").read_text())["records"]}

with sync_playwright() as playwright:
    browser = getattr(playwright, os.environ.get("TEST_BROWSER", "chromium")).launch()
    page = browser.new_page(viewport={"width": 390, "height": 844})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    for number, expected in [
        (44, {"Great Church - Fire Monk": "fire", "Ruins - Albinaurics": "holy", "Ruins - Battlemages": "magic"}),
        (1026, {"遗迹 - 出血": "bleed", "血鸦群": None}),
    ]:
        record = records[number]
        query = {k: record[k] for k in ("nightlord", "spawn", "mapType")}
        query["observations"] = [{k: s[k] for k in ("key", "category", "value")}
                                 for s in record["slots"] if s["value"]]
        page.goto(base + "/map.html?" + urlencode({"q": json.dumps(query)}))
        expect(page.locator("#atlas-count")).to_contain_text("已确定")
        for value, affinity in expected.items():
            key = next(s["key"] for s in record["slots"] if s["value"] == value)
            marker = page.locator(f'[data-point="{key}"]')
            expect(marker).to_be_visible()
            if affinity:
                expect(marker).to_have_attribute("data-affinity", affinity)
            label = page.locator(f'.atlas-map-label[data-for="{key}"]')
            expect(label).to_have_count(0)
            toggle = page.get_by_role("button", name="全部名称", exact=True)
            if toggle.is_visible():
                toggle.click()
                expect(label).to_have_count(0)
                page.get_by_role("button", name="精简名称", exact=True).click()
            if value == "血鸦群":
                marker.focus()
                page.keyboard.press("Enter")
                expect(page.locator("#atlas-editor")).to_contain_text(value)
    assert not errors, errors
    browser.close()
    print("PASS fire church, holy/magic ruins, Great Hollow bleed ruin and crow details")
