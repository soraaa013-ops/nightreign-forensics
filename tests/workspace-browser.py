"""Exercise both tools, their share URLs and in-memory state in one document."""
import os

from playwright.sync_api import expect, sync_playwright

base = os.environ.get("TEST_BASE_URL", "http://localhost:4173").rstrip("/")

with sync_playwright() as playwright:
    browser = playwright.chromium.launch()
    for width in (320, 1280):
        page = browser.new_page(viewport={"width": width, "height": 850})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(base + "/")
        expect(page.get_by_role("heading", name="地图查询", exact=True)).to_be_visible()
        expect(page.locator(".atlas-point").first).to_be_visible()
        assert not page.evaluate("performance.getEntriesByType('resource').some(r => /game-data[.]json|merchants[.]json/.test(r.name))")
        page.evaluate("window.originalDocument = document")
        page.get_by_role("navigation").get_by_role("link", name="遗物检测").click()
        page.get_by_role("button", name="填入示例").click()
        expect(page.locator("#report")).to_have_class("report valid")
        relic_url = page.url
        page.locator("#effect-query").fill("回血")

        page.get_by_role("navigation").get_by_role("link", name="地图查询").click()
        expect(page.locator("#atlas-count")).to_contain_text("520")
        page.locator("#open-map-settings").click()
        page.locator("#nightlord").select_option("Gladius")
        page.locator('[data-close-drawer="map-settings"]').click()
        page.locator("#atlas-in").click()
        zoom = page.locator("#atlas-viewport").get_attribute("data-zoom")
        map_url = page.url
        assert "q=" in map_url
        page.locator("#open-merchant").click()
        expect(page.locator("#merchant-count")).to_contain_text("候选")
        page.locator("#close-merchant").click()

        page.get_by_role("navigation").get_by_role("link", name="遗物检测").click()
        expect(page.locator("#effect-query")).to_have_value("回血")
        expect(page.locator("#report")).to_have_class("report valid")
        assert page.url == relic_url
        page.go_back()
        expect(page.locator("#atlas-viewport")).to_be_visible()
        assert page.url == map_url
        expect(page.locator("#atlas-viewport")).to_have_attribute("data-zoom", zoom)
        page.go_forward()
        expect(page.locator("#effect-query")).to_have_value("回血")
        assert page.evaluate("window.originalDocument === document")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        # Existing report URLs used the site root; existing map URLs used map.html.
        page.goto(relic_url.replace("relic.html?", "?") + "#selected-panel")
        expect(page.locator("#report")).to_have_class("report valid")
        assert page.url == relic_url + "#selected-panel" or page.url == relic_url
        page.goto(base + "/map.html?" + map_url.split("?", 1)[1])
        expect(page.locator("#candidate-count")).to_have_text("50")
        assert not errors, errors
        page.close()
    page = browser.new_page()
    delayed = []
    page.route("**/map-runtime-v2.json*", lambda route: delayed.append(route))
    page.goto(base + "/relic.html")
    page.get_by_role("button", name="填入示例").click()
    expect(page.locator("#report")).to_have_class("report valid")
    report_url = page.url
    with page.expect_request("**/map-runtime-v2.json*"):
        page.get_by_role("link", name="地图查询").click()
    expect(page.locator(".map-main")).to_be_visible()
    page.locator(".map-page [data-switch=relic]").last.click()
    assert delayed
    delayed[0].continue_()
    expect(page.locator("#candidate-count")).to_have_text("520")
    assert page.url == report_url
    page.get_by_role("link", name="地图查询").click()
    expect(page.locator(".atlas-point").first).to_be_visible()
    page.close()
    browser.close()
print("Workspace switching, history, shares, merchant panel and mobile layout passed")
