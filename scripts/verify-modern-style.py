import os
from pathlib import Path
from playwright.sync_api import sync_playwright


OUT = Path(os.getenv("PREVIEW_DIR", "dist/style-check"))
OUT.mkdir(parents=True, exist_ok=True)


with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    errors = []
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)

    page.goto(os.getenv("SITE_URL", "http://127.0.0.1:5173"), wait_until="networkidle")
    assert page.locator("#home h1").is_visible()
    assert page.locator("#home nav a").count() == 5
    assert page.evaluate("localStorage.theme") == "light"
    page.locator(".utility-panel-construct button").first.click()
    page.wait_for_timeout(1300)
    assert page.locator("html.dark").count() == 1
    assert "impression" in page.locator(".ink").evaluate("node => getComputedStyle(node).maskImage")
    dark_accent = page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--klein').trim()")
    page.screenshot(path=str(OUT / "modern-dark-home.png"), full_page=False)
    page.locator("#projects").scroll_into_view_if_needed()
    page.wait_for_timeout(1400)
    dark_preview = {
        "background": page.locator(".site-preview").evaluate(
            "node => getComputedStyle(node).backgroundColor"
        ),
        "color": page.locator(".site-preview").evaluate(
            "node => getComputedStyle(node).color"
        ),
    }
    page.locator(".site-preview").screenshot(path=str(OUT / "modern-dark-site-preview.png"))

    page.evaluate("localStorage.setItem('theme', 'light'); scrollTo(0, 0)")
    page.reload(wait_until="networkidle")
    page.evaluate("scrollTo(0, 0)")
    page.wait_for_timeout(1200)
    light_accent = page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--klein').trim()")
    page.screenshot(path=str(OUT / "modern-light-home.png"), full_page=False)
    page.locator("#about").scroll_into_view_if_needed()
    page.wait_for_timeout(900)
    about_columns = page.locator("#about .bio-copy").evaluate(
        "node => getComputedStyle(node).gridTemplateColumns"
    )
    page.screenshot(path=str(OUT / "modern-light-about.png"), full_page=False)
    page.locator("#projects").scroll_into_view_if_needed()
    page.wait_for_timeout(900)
    metric_colors = page.locator(".javis-metric__value").evaluate_all(
        "nodes => [...new Set(nodes.map(node => getComputedStyle(node).color))]"
    )
    preview = page.locator(".site-preview")
    modern_preview = {
        "count": preview.count(),
        "greeting_visible": page.locator(".site-preview__greeting").is_visible(),
        "module_columns": page.locator(".site-preview__modules").evaluate(
            "node => getComputedStyle(node).gridTemplateColumns"
        ),
        "legacy_image_count": page.locator('img[src*="portfolio"]').count(),
    }
    preview.screenshot(path=str(OUT / "modern-light-site-preview.png"))
    page.screenshot(path=str(OUT / "modern-light-projects.png"), full_page=False)

    page.evaluate("localStorage.setItem('skin', 'literary')")
    page.reload(wait_until="networkidle")
    page.locator("#projects").scroll_into_view_if_needed()
    page.wait_for_timeout(900)
    literary_preview = {
        "count": page.locator(".site-preview").count(),
        "greeting_visible": page.locator(".site-preview__greeting").is_visible(),
        "routes_visible": page.locator(".site-preview__routes").is_visible(),
        "module_columns": page.locator(".site-preview__modules").evaluate(
            "node => getComputedStyle(node).gridTemplateColumns"
        ),
    }
    page.locator(".site-preview").screenshot(path=str(OUT / "literary-light-site-preview.png"))
    page.screenshot(path=str(OUT / "literary-light-projects.png"), full_page=False)

    page.evaluate("localStorage.setItem('skin', 'glass')")
    page.reload(wait_until="networkidle")
    page.locator("#blog").scroll_into_view_if_needed()
    page.wait_for_timeout(900)
    page.screenshot(path=str(OUT / "modern-light-blog.png"), full_page=False)
    timeline_heading_gap = page.locator(".experience-section").evaluate(
        "node => node.querySelector('.section-heading-construct').getBoundingClientRect().top - node.getBoundingClientRect().top"
    )
    assert timeline_heading_gap < 100, f"Timeline heading gap regressed: {timeline_heading_gap}px"

    page.set_viewport_size({"width": 390, "height": 844})
    page.wait_for_timeout(750)
    page.evaluate("window.scrollTo({top: 0, behavior: 'instant'})")
    page.locator(".utility-panel-construct button").last.click()
    page.wait_for_timeout(500)
    assert page.locator("html").get_attribute("lang") == "zh"
    assert page.evaluate("window.scrollY") == 0
    page.screenshot(path=str(OUT / "mobile-zh.png"))
    print({
        "about_columns": about_columns,
        "metric_colors": metric_colors,
        "modern_preview": modern_preview,
        "literary_preview": literary_preview,
        "dark_accent": dark_accent,
        "dark_preview": dark_preview,
        "light_accent": light_accent,
        "timeline_heading_gap": timeline_heading_gap,
        "console_errors": errors,
    })
    browser.close()
