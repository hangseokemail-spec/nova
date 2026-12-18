# SVG를 PNG로 찍어 figs/_check/에 두기 (deviceScaleFactor 1)
import sys, os
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    for f in sys.argv[1:]:
        pg = b.new_page(device_scale_factor=1); pg.goto("file://" + os.path.abspath(f)); pg.wait_for_timeout(300)
        out = os.path.join(os.path.dirname(os.path.abspath(f)), "_check", os.path.basename(f).replace(".svg", ".png"))
        pg.query_selector("svg").screenshot(path=out); print(out)
    b.close()
