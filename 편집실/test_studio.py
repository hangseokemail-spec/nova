import asyncio, sys, json
from playwright.async_api import async_playwright
import os
# 쓰는 법: python3 편집실/test_studio.py [조립한 index.html] [캡처 폴더]   (기본: 편집실/out9/index.html)
URL = "file://" + os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "out9", "index.html"))
CHROME = "/opt/pw-browsers/chromium"
SHOTS = sys.argv[2] if len(sys.argv) > 2 else "/tmp/nova-studio-shots"; os.makedirs(SHOTS, exist_ok=True)
async def run(vp, name):
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path=CHROME if os.path.exists(CHROME) else None)
        ctx = await br.new_context(viewport=vp, device_scale_factor=1, has_touch=name=="phone")
        pg = await ctx.new_page(); errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.add_init_script("window.__NOVA_STORY_OFF=true")
        await pg.goto(URL); await pg.wait_for_timeout(1500)
        await pg.click('.tab[data-s="studio"]'); await pg.wait_for_timeout(800)
        await pg.screenshot(path=f"{SHOTS}/{name}_0.jpg", full_page=False, quality=80, type="jpeg")
        # 행동 예시: 모두 놓아 보고, 다른 예시를 누르면 앞 예시가 치워지는지(손댄 것만 남음) 본 뒤 비우기
        for b in await pg.query_selector_all('.wt-tray [data-sc]'): await pg.evaluate("i => document.querySelector(`.wt-tray [data-sc='${i}']`).click()", await b.get_attribute("data-sc"))
        if await pg.query_selector('.wt-tray [data-sc]'):
            want = await pg.evaluate("document.querySelectorAll('.wt-tray [data-sc]:last-of-type .wt-it').length"); got = await pg.evaluate("document.querySelectorAll('.wt-stage .wt-it').length")
            assert want == got, f"행동 예시가 겹쳐 쌓임: {got}개(기대 {want}개)"
            # 예시로 온 지우를 고친 뒤 다른 예시를 누르면 지우는 한 명만, 되돌리기를 누르면 고친 지우가 돌아오는지
            items = "(()=>{const s=JSON.parse(localStorage.getItem('nova-1'));return Object.values(s.studio)[0].items})()"
            jiu = lambda L: [x for x in L if x["k"].startswith("j_")]
            await pg.click('.wt-tray [data-sc="0"]')
            k = await pg.evaluate(items + ".findIndex(x => x.k.startsWith('j_'))")
            jb = await (await pg.query_selector(f'.wt-stage .wt-it[data-i="{k}"]')).bounding_box()
            await pg.mouse.move(jb["x"]+jb["width"]/2, jb["y"]+jb["height"]*.3); await pg.mouse.down(); await pg.mouse.move(jb["x"]+jb["width"]/2+25, jb["y"]+jb["height"]*.3, steps=4); await pg.mouse.up()
            mine = await pg.evaluate(items); assert jiu(mine)[0].get("ex") == 2, "지우를 옮긴 표시가 없음"
            await pg.click('.wt-tray [data-sc="5"]'); assert len(jiu(await pg.evaluate(items))) == 1, "지우가 둘이 됨"
            await pg.click('#wtUndo'); assert await pg.evaluate(items) == mine, "되돌리기가 고친 장면을 돌려주지 못함"
            assert await pg.is_hidden('#wtUndo')
            await pg.click('#wtClr'); await pg.click('#wtClr')
        # 얼굴 스티커, 몸짓, 말풍선
        await pg.click('.wt-tabs button[data-wt="몸짓"]'); await pg.click('.wt-tray [data-s="b_yay"]')
        st = await pg.query_selector('#wtStage'); bx = await st.bounding_box()
        it = await pg.query_selector('.wt-it.sel'); ib = await it.bounding_box()
        await pg.mouse.move(ib["x"]+ib["width"]/2, ib["y"]+ib["height"]/2); await pg.mouse.down(); await pg.mouse.move(bx["x"]+bx["width"]*.3, bx["y"]+bx["height"]*.62, steps=6); await pg.mouse.up()
        await pg.click('.wt-tabs button[data-wt="prop"]'); await pg.click('.wt-tray [data-p="snowball"]')
        await pg.click('.wt-sel [data-a="-"]')
        await pg.click('.wt-tabs button[data-wt="bb"]'); await pg.click('.wt-tray [data-b="shout"]')
        await pg.fill('#wtIn', '우리 행성엔 눈이 없어!')
        await pg.dispatch_event('#wtIn', 'input')
        await pg.click('.wt-tabs button[data-wt="가족"]'); await pg.click('.wt-tray [data-s="j_jiu"]')
        it = await pg.query_selector('.wt-it.sel'); ib = await it.bounding_box()
        await pg.mouse.move(ib["x"]+ib["width"]/2, ib["y"]+ib["height"]/2); await pg.mouse.down(); await pg.mouse.move(bx["x"]+bx["width"]*.75, bx["y"]+bx["height"]*.6, steps=6); await pg.mouse.up()
        await pg.click('.wt-tabs button[data-wt="pen"]')
        # 팔레트: 열고 고르면 닫히고, 고른 색이 '내가 고른 색'에 남고 그 색으로 그려지는지
        await pg.click('.wt-tray [data-pal="1"]'); assert await pg.locator('.wt-pal button').count() == 49
        await pg.screenshot(path=f"{SHOTS}/{name}_pal.jpg", quality=80, type="jpeg")
        await pg.click('.wt-pal [data-c="#9A78DB"]'); assert await pg.locator('.wt-pal').count() == 0 and await pg.locator('.wt-cols button.on[data-c="#9A78DB"]').count() == 1, "고른 색이 남지 않음"
        await st.scroll_into_view_if_needed(); bx = await st.bounding_box()
        await pg.mouse.move(bx["x"]+bx["width"]*.1, bx["y"]+bx["height"]*.9); await pg.mouse.down(); await pg.mouse.move(bx["x"]+bx["width"]*.5, bx["y"]+bx["height"]*.85, steps=10); await pg.mouse.up()
        await pg.wait_for_timeout(300)
        assert await pg.evaluate("(()=>{const c=document.querySelector('#wtPen'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;for(let i=0;i<d.length;i+=4)if(d[i+3]>250&&d[i]===0x9A&&d[i+1]===0x78&&d[i+2]===0xDB)return true;return false})()"), "고른 색으로 그려지지 않음"
        await st.scroll_into_view_if_needed()
        await pg.screenshot(path=f"{SHOTS}/{name}_1.jpg", quality=80, type="jpeg")
        await pg.click('#wtOpen'); await pg.wait_for_timeout(3500)
        await pg.screenshot(path=f"{SHOTS}/{name}_2.jpg", quality=80, type="jpeg")
        await pg.click('.wt-th [data-x]'); await pg.wait_for_timeout(300)
        sh = await pg.query_selector('#wtShelf'); await sh.scroll_into_view_if_needed()
        await pg.screenshot(path=f"{SHOTS}/{name}_3.jpg", quality=80, type="jpeg")
        n = await pg.evaluate("document.querySelectorAll('.wt-book').length")
        ov = await pg.evaluate("document.documentElement.scrollWidth - innerWidth")
        saved = await pg.evaluate("(()=>{const s=JSON.parse(localStorage.getItem('nova-1'));const v=Object.values(s.studio||{})[0]||{};return [ (v.items||[]).length, !!v.pen, (v.strip||'').length ]})()")
        # 새로 열어도 남아 있나
        await pg.reload(); await pg.wait_for_timeout(1200); await pg.click('.tab[data-s="studio"]'); await pg.wait_for_timeout(600)
        kept = await pg.evaluate("document.querySelectorAll('.wt-stage .wt-it').length")
        print(name, "책장", n, "가로넘침", ov, "저장", saved, "다시열기 항목", kept, "오류", [e for e in errs if 'textfit' not in e and 'Failed to load' not in e])
        await br.close()
async def main():
    await asyncio.gather(run({"width": 1366, "height": 1024}, "ipad"), run({"width": 390, "height": 844}, "phone"))   # 마스코트는 켠 채로 시험(도구 상자를 가리면 여기서 멈춰요)
asyncio.run(main())
