"""Renderiza vários HTML em PNG abrindo o navegador uma vez só (bem mais rápido que um por vez).
Uso: python lote_png_worker.py lista.json   — lista de {"html": caminho, "png": caminho, "w": int, "h": int, "scale": int}"""
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright


def main() -> int:
    tarefas = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--disable-dev-shm-usage", "--disable-gpu", "--no-zygote"])
        paginas = {}
        for t in tarefas:
            chave = (t["w"], t["h"], t["scale"])
            if chave not in paginas:
                paginas[chave] = browser.new_page(viewport={"width": t["w"], "height": t["h"]}, device_scale_factor=t["scale"])
            pg = paginas[chave]
            pg.set_content(Path(t["html"]).read_text(encoding="utf-8"), wait_until="load")
            try:
                pg.wait_for_function("document.fonts.status === 'loaded'", timeout=15000)
            except Exception:
                pass
            pg.wait_for_timeout(300)
            pg.screenshot(path=t["png"], type="png", full_page=False, animations="disabled")
            print("ok", t["png"], flush=True)
        browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
