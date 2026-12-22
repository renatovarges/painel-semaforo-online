import sys
from pathlib import Path

from playwright.sync_api import sync_playwright


def main() -> int:
    if len(sys.argv) != 6:
        print("Uso: png_export_worker.py <html_path> <png_path> <width> <height> <scale>", file=sys.stderr)
        return 2

    html_path = Path(sys.argv[1]).resolve()
    png_path = Path(sys.argv[2]).resolve()
    width = int(sys.argv[3])
    height = int(sys.argv[4])
    scale = int(sys.argv[5])

    html_content = html_path.read_text(encoding="utf-8")

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(
            viewport={"width": width, "height": height},
            device_scale_factor=scale,
        )
        page.set_content(html_content, wait_until="load")
        # wait for the web fonts (Protest Strike, Barlow Condensed) before the screenshot
        try:
            page.wait_for_function("document.fonts.status === 'loaded'", timeout=15000)
        except Exception:
            pass
        page.wait_for_timeout(500)
        page.screenshot(
            path=str(png_path),
            type="png",
            full_page=False,
            animations="disabled",
        )
        browser.close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
