"""Exercise the actual offline report at desktop and mobile widths."""
import base64
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path("results").resolve()
with sync_playwright() as p:
    browser = p.chromium.launch()
    for name, width, height in [("desktop", 1366, 900), ("mobile", 390, 844)]:
        page = browser.new_page(viewport={"width": width, "height": height})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.route("http**/*", lambda route: route.abort())
        page.goto((root / "experiment.html").as_uri())
        assert page.locator("#sample").inner_text() == "90,189 assigned players"
        assert page.locator("#hero").inner_text() == "-0.82 pp"
        page.get_by_role("button", name="Allocation", exact=True).click()
        assert page.locator("#effects").is_hidden()
        assert page.locator("#allocation-plot circle").count() == 1
        assert "flagged" in page.locator("#allocation-result").inner_text()
        page.locator("#allocation").select_option("0.504")
        assert "not flagged" in page.locator("#allocation-result").inner_text()
        page.locator("#allocation").select_option("0.5")
        page.get_by_role("button", name="Retention", exact=True).click()
        assert page.locator("#allocation-view").is_hidden()
        assert "Material difference not established" in page.locator("#results").inner_text()
        page.locator("#margin").fill("0")
        assert "Entire interval below margin" in page.locator("#results").inner_text()
        page.locator("#coverage").select_option("family")
        assert "-1.40 pp" in page.locator("#results").inner_text()
        page.locator("#margin").fill("0.5")
        page.locator("#coverage").select_option("nominal")
        assert page.locator("#pattern-table tr").count() == 4
        assert page.locator("#engagement-table tr").count() == 5
        assert "49,854" in page.locator("#outlier").inner_text()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
        assert not errors, errors
        for view, label in [("retention","Retention"),("allocation","Allocation"),("patterns","Return patterns"),("gameplay","Gameplay")]:
            page.get_by_role("button", name=label, exact=True).click()
            assert page.get_by_role("button", name=label, exact=True).get_attribute("aria-pressed") == "true"
            assert page.evaluate("document.querySelectorAll('.view:not([hidden])').length") == 1
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
            if view == "gameplay":
                assert page.locator("#rounds-plot circle").count() == 20
            page.evaluate("document.activeElement.blur()")
            page.evaluate("window.scrollTo(0, 0)")
            shot = page.screenshot(full_page=True, type="jpeg", quality=85)
            (root / f"experiment_{name}_{view}.jpg").write_bytes(shot)
            encoded = base64.b64encode(shot).decode()
            for i in range(0, len(encoded), 6000):
                print(f"COOKIE_SHOT_{name}_{view}_{i//6000} "+encoded[i:i+6000], flush=True)
        assert not errors, errors
        page.close()
    browser.close()
print("COOKIE_BROWSER_PASS")
