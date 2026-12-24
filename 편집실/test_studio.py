import asyncio, sys, json
from playwright.async_api import async_playwright
URL = "file:///home/claude/work/demo7/편집실/out8/index.html"
async def run(vp, name):
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport=vp, device_scale_factor=1, has_touch=name=="phone")
        pg = await ctx.new_page(); errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.add_init_script("window.__NOVA_STORY_OFF=true; try{localStorage.setItem('nova-msc-off','1')}catch(e){}")
        await pg.goto(URL); await pg.wait_for_timeout(1500)
        await pg.click('.tab[data-s="studio"]'); await pg.wait_for_timeout(800)
        await pg.screenshot(path=f"/home/claude/work/studio/shots/{name}_0.jpg", full_page=False, quality=80, type="jpeg")
        # 얼굴 스티커, 몸짓, 말풍선
        await pg.click('.wt-tabs button[data-wt="몸짓"]'); await pg.click('.wt-tray [data-s="b_yay"]')
        st = await pg.query_selector('#wtStage'); bx = await st.bounding_box()
        it = await pg.query_selector('.wt-it.sel'); ib = await it.bounding_box()
        await pg.mouse.move(ib["x"]+ib["width"]/2, ib["y"]+ib["height"]/2); await pg.mouse.down(); await pg.mouse.move(bx["x"]+bx["width"]*.3, bx["y"]+bx["height"]*.62, steps=6); await pg.mouse.up()
        await pg.click('.wt-tabs button[data-wt="소품"]'); await pg.click('.wt-tray [data-p="snowball"]')
        await pg.click('.wt-sel [data-a="-"]')
        await pg.click('.wt-tabs button[data-wt="말풍선"]'); await pg.click('.wt-tray [data-b="shout"]')
        await pg.fill('#wtIn', '우리 행성엔 눈이 없어!')
        await pg.dispatch_event('#wtIn', 'input')
        await pg.click('.wt-tabs button[data-wt="가족"]'); await pg.click('.wt-tray [data-s="j_jiu"]')
        it = await pg.query_selector('.wt-it.sel'); ib = await it.bounding_box()
        await pg.mouse.move(ib["x"]+ib["width"]/2, ib["y"]+ib["height"]/2); await pg.mouse.down(); await pg.mouse.move(bx["x"]+bx["width"]*.75, bx["y"]+bx["height"]*.6, steps=6); await pg.mouse.up()
        await pg.click('.wt-tabs button[data-wt="그리기"]')
        await pg.mouse.move(bx["x"]+bx["width"]*.1, bx["y"]+bx["height"]*.9); await pg.mouse.down(); await pg.mouse.move(bx["x"]+bx["width"]*.5, bx["y"]+bx["height"]*.85, steps=10); await pg.mouse.up()
        await pg.wait_for_timeout(300)
        await st.scroll_into_view_if_needed()
        await pg.screenshot(path=f"/home/claude/work/studio/shots/{name}_1.jpg", quality=80, type="jpeg")
        await pg.click('#wtOpen'); await pg.wait_for_timeout(3500)
        await pg.screenshot(path=f"/home/claude/work/studio/shots/{name}_2.jpg", quality=80, type="jpeg")
        await pg.click('.wt-th [data-x]'); await pg.wait_for_timeout(300)
        sh = await pg.query_selector('#wtShelf'); await sh.scroll_into_view_if_needed()
        await pg.screenshot(path=f"/home/claude/work/studio/shots/{name}_3.jpg", quality=80, type="jpeg")
        n = await pg.evaluate("document.querySelectorAll('.wt-book').length")
        ov = await pg.evaluate("document.documentElement.scrollWidth - innerWidth")
        saved = await pg.evaluate("(()=>{const s=JSON.parse(localStorage.getItem('nova-1'));const v=Object.values(s.studio||{})[0]||{};return [ (v.items||[]).length, !!v.pen, (v.strip||'').length ]})()")
        # 새로 열어도 남아 있나
        await pg.reload(); await pg.wait_for_timeout(1200); await pg.click('.tab[data-s="studio"]'); await pg.wait_for_timeout(600)
        kept = await pg.evaluate("document.querySelectorAll('.wt-it').length")
        print(name, "책장", n, "가로넘침", ov, "저장", saved, "다시열기 항목", kept, "오류", [e for e in errs if 'textfit' not in e and 'Failed to load' not in e])
        await br.close()
async def main():
    await run({"width": 1366, "height": 1024}, "ipad")
    await run({"width": 390, "height": 844}, "phone")
asyncio.run(main())
