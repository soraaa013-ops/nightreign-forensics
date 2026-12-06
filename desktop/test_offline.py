"""Exercise the extracted ZIP through file://, with external HTTP disabled."""
from pathlib import Path
import sys
from playwright.sync_api import expect, sync_playwright

root = Path(sys.argv[1]).resolve()
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    context = browser.new_context(viewport={"width": 390,"height": 844},offline=True)
    page = context.new_page()
    errors, http = [], []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("request", lambda req: http.append(req.url) if req.url.startswith(("http:","https:")) else None)
    page.goto((root/"打开网页.html").as_uri())
    expect(page.locator(".atlas-point").first).to_be_visible()
    autozoom = page.get_by_role("checkbox", name="点击密集处放大")
    expect(autozoom).to_be_in_viewport(ratio=1)
    autozoom.uncheck()
    page.reload()
    expect(autozoom).to_be_enabled()
    expect(autozoom).not_to_be_checked()
    page.locator("#open-map-settings").click()
    page.locator("#nightlord").select_option("Gladius")
    expect(page.locator("#candidate-count")).to_have_text("50")
    page.locator('[data-close-drawer="map-settings"]').click()
    page.locator('#open-merchant').click()
    expect(page.locator("#merchant-count")).to_have_text("21 组候选")
    page.locator('#merchant-search').fill('王室巨剑')
    page.locator('.merchant-suggestion').filter(has_text='王室巨剑').click()
    expect(page.locator('#merchant-count')).to_have_text('2 组候选')
    page.locator('#close-merchant').click()
    page.get_by_role("link",name="遗物检测").click()
    page.get_by_role("button",name="填入示例").click()
    expect(page.locator("#report")).to_have_class("report valid")
    page.reload()
    expect(page.locator("#report")).to_have_class("report valid")
    assert not errors and not http,(errors,http)
    browser.close()
print("Extracted file:// ZIP passed map, filters, store, relic, reload; zero HTTP requests")
