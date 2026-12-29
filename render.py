#!/usr/bin/env python3
"""Renderiza storyboard.html -> storyboard.png (1900 px de largura, página inteira)."""
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = Path(__file__).parent
HTML = (BASE / "storyboard.html").resolve()
OUT = BASE / "storyboard.png"

with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 1900, "height": 1200}, device_scale_factor=1)
    pg.goto(HTML.as_uri())
    pg.wait_for_timeout(700)
    pg.screenshot(path=str(OUT), full_page=True)
    h = pg.evaluate("document.documentElement.scrollHeight")
    b.close()

print("storyboard.png", OUT.stat().st_size, "bytes | altura", h, "px")
