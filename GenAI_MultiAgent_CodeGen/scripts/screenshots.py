"""Capture application screenshots with Playwright (Streamlit must be running).

    streamlit run app.py --server.headless true --server.port 8501 &
    python scripts/screenshots.py
"""
import os
import sys

from playwright.sync_api import sync_playwright

URL = os.environ.get("APP_URL", "http://localhost:8501")
OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "screenshots")
TASK = sys.argv[1] if len(sys.argv) > 1 else "HumanEval/0"
SYSTEM = sys.argv[2] if len(sys.argv) > 2 else "Planner–Coder–Tester + RAG memory"
os.makedirs(OUT, exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={"width": 1400, "height": 1000}, device_scale_factor=2)
    page.goto(URL)
    page.get_by_text("Run agents").wait_for(timeout=120_000)
    page.get_by_text(SYSTEM, exact=True).click()
    if TASK != "HumanEval/0":
        page.locator("div[data-baseweb=select]").first.click()
        page.keyboard.type(TASK)
        page.keyboard.press("Enter")
    page.screenshot(path=os.path.join(OUT, "app_home.png"), full_page=True)
    page.get_by_text("Run agents").click()
    page.get_by_text("Final solution").wait_for(timeout=900_000)
    page.wait_for_timeout(1500)
    page.screenshot(path=os.path.join(OUT, "app_run.png"), full_page=True)
    page.get_by_role("tab", name="📊 Benchmark results").click()
    page.wait_for_timeout(2500)
    page.screenshot(path=os.path.join(OUT, "app_results.png"), full_page=True)
    b.close()
print("saved to", OUT)
