# 제7호 수학 시뮬레이터 시험(기자2). 실행: python3 notes/수학_시뮬시험.py → 화면은 figs/_check/
import os, datetime as D, calendar as C
from playwright.sync_api import sync_playwright
ISSUE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = ISSUE + "/figs/_check"; os.makedirs(OUT, exist_ok=True)
SRC = ISSUE + ("/final" if os.path.exists(ISSUE + "/final/dots_sim.html") else "/drafts")
bad = 0
def ok(c, m):
    global bad
    print(("  통과  " if c else "  ★실패 ") + m); bad += (not c)
W = "월화수목금토일"
def wd(y, m, d): return W[D.date(y, m, d).weekday()]
def enc(r):
    o = []; c = "."; n = 0
    for x in r:
        if x == c: n += 1
        else: o.append(n); c = x; n = 1
    return o + [n]
with sync_playwright() as p:
    EX = '/opt/pw-browsers/chromium'; b = p.chromium.launch(executable_path=EX if os.path.isfile(EX) else None)
    for (w, h, tag) in [(380, 800, "380"), (390, 844, "phone"), (400, 860, "400"), (1280, 900, "pc")]:
        touch = tag != "pc"; ctx = b.new_context(viewport={"width": w, "height": h}, has_touch=touch, is_mobile=touch); errs = []
        def page(sim):
            pg = ctx.new_page()
            pg.on("console", lambda m: errs.append(m.text) if m.type in ("error", "warning") else None); pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto("file://" + SRC + "/" + sim); return pg
        over = lambda pg, r: pg.evaluate("r=>{const R=document.querySelector(r);const L=R.getBoundingClientRect();return document.documentElement.scrollWidth>innerWidth||[...R.querySelectorAll('*')].some(e=>{const b=e.getBoundingClientRect();return b.width&&(b.right>L.right+.5||b.left<L.left-.5||(e.scrollWidth>e.clientWidth+1&&e.clientWidth&&e.tagName!='SELECT'))})}", r)
        small = lambda pg, r: pg.evaluate("r=>[...document.querySelectorAll(r+' button,'+r+' select')].map(e=>e.getBoundingClientRect()).filter(b=>b.height&&(b.height<40||b.width<40)).length", r)
        def press(pg, s):
            if touch: pg.wait_for_timeout(120); pg.tap(s); pg.wait_for_timeout(80)   
            else: pg.click(s)
        # ---- 도트 ----
        pg = page("dots_sim.html"); T = lambda s: pg.inner_text(s)
        cell = pg.evaluate("document.querySelector('.dph-c').getBoundingClientRect().width")
        ok("12개" in T("#dphSum"), f"[{tag}] 도트 처음 숫자 12개, 칸 크기 {cell:.1f}px")
        press(pg, "#dphHeart"); ok("33개" in T("#dphSum"), f"[{tag}] 하트 {T('#dphSum')}")
        press(pg, ".dph-list button[data-r='2']"); ok(T("#dphNv") == "1 · 4 · 2 · 4 · 1", f"[{tag}] 3번째 줄 {T('#dphNv')}")
        pg.screenshot(path=f"{OUT}/dots_{tag}_heart.png", full_page=True)
        press(pg, "#dphCheck"); ok("150개" in T("#dphSum") and "더 많아" in T("#dphSum"), f"[{tag}] 체크무늬 150개"); ok(not over(pg, "#dphSim"), f"[{tag}] 체크무늬 넘침 없음")
        pg.screenshot(path=f"{OUT}/dots_{tag}_check.png", full_page=True)
        tops = pg.evaluate("[...document.querySelectorAll('.dph-list button')].map(b=>{b.click();return document.querySelector('#dphBoard').offsetTop})"); press(pg, '#dphHeart'); tops += pg.evaluate("[...document.querySelectorAll('.dph-list button')].map(b=>{b.click();return document.querySelector('#dphBoard').offsetTop})")
        ok(len(set(tops)) == 1, f"[{tag}] 줄이 바뀌어도 모눈 자리가 흔들리지 않음")
        press(pg, "#dphClear")
        cdp = ctx.new_cdp_session(pg) if touch else None
        def pos(r, c):
            q = pg.evaluate("i=>{const b=document.querySelectorAll('.dph-c')[i].getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2]}", r * 12 + c); return q
        def view(): pg.evaluate("document.querySelector('#dphBoard').scrollIntoView({block:'center'})")
        def drag(r, c0, c1):
            view(); x, y = pos(r, c0); X, Y = pos(r, c1)
            if touch:
                s = cdp; P = lambda t, x, y: s.send("Input.dispatchTouchEvent", {"type": t, "touchPoints": [] if t == "touchEnd" else [{"x": x, "y": y}]})
                P("touchStart", x, y)
                for k in range(1, 7 if c0 != c1 else 1): P("touchMove", x + (X - x) * k / 6, y)   # 진짜 손가락처럼 여러 번 나눠 끎
                P("touchEnd", X, Y); pg.wait_for_timeout(60)
            else: pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.move(X, Y); pg.mouse.up()
        drag(3, 0, 11); ok(T(".dph-list button[data-r='3'] b") == "0·12" and "0부터" in T("#dphMsg"), f"[{tag}] 끌어서 한 줄 칠하기: {T('#dphMsg')}")
        drag(3, 5, 5); ok(T(".dph-list button[data-r='3'] b") == "0·5·1·6", f"[{tag}] 다시 눌러 지우기")
        before = T("#dphList"); pg.reload(); ok(T("#dphList") == before, f"[{tag}] 새로 열어도 그림이 남음")
        press(pg, "#dphM1"); src = pg.evaluate("DPH_Q.map(q=>[q.name,q.g])")
        for qi, (name, g) in enumerate(src):
            press(pg, f"#dphQ{qi}"); rows = g.split("|"); ok(len(rows) == 12 and all(len(r) == 12 for r in rows), f"[{tag}] 숨은 그림 {name} 12×12")
            ok([T(f".dph-list button[data-r='{r}'] b") for r in range(12)] == ["·".join(map(str, enc(x))) for x in rows], f"[{tag}] {name} 숫자 = python 셈({sum(len(enc(x)) for x in rows)}개)")
            ok(name not in T("#dphSim"), f"[{tag}] 풀기 전에는 이름이 안 보임")
            press(pg, "#dphTest"); ok("달라요" in T("#dphMsg"), f"[{tag}] 오답(빈 판): {T('#dphMsg')}")
            for r, x in enumerate(rows):
                c = 0
                for i, n in enumerate(enc(x)):
                    if i % 2 and n: drag(r, c, c + n - 1)
                    c += n
                if r == 5:
                    ok(pg.is_hidden("#dphDone"), f"[{tag}] {name} 반만 그렸을 때 축하 없음")
            ok("맞아요" in T("#dphMsg") and name in T("#dphMsg"), f"[{tag}] 정답: {T('#dphMsg')}")
            ok(pg.is_visible("#dphDone") == (qi == 1), f"[{tag}] 축하 한 줄은 두 그림을 다 맞힌 뒤에만")
        pg.screenshot(path=f"{OUT}/dots_{tag}_win.png", full_page=True)
        press(pg, "#dphQ0"); drag(0, 0, 0); press(pg, "#dphTest"); ok("1번째 줄이 숫자와 달라요" in T("#dphMsg"), f"[{tag}] 한 칸 틀림: {T('#dphMsg')}")
        drag(0, 0, 0); ok("맞아요" in T("#dphMsg"), f"[{tag}] 고치면 다시 정답")
        ok(not over(pg, "#dphSim") and not small(pg, "#dphSim"), f"[{tag}] 도트 넘침 없음, 40px 안 되는 단추 {small(pg, '#dphSim')}개")
        pg.evaluate("bindDotPhone()"); pg.close()
        # ---- 요일 ----
        pg = page("weekday_sim.html")
        if tag == "phone":
            r = pg.evaluate("""()=>{const o={};for(let y=2026;y<=2030;y++)for(let m=1;m<=12;m++)for(let d=1;d<=wdmLast(y,m);d++){const s=wdmWalk(y,m,d);o[y+'-'+m+'-'+d]=[WDM_W[s[s.length-1].w],s[s.length-1].d,s.length]}return o}""")
            n = 0; x = 0; day = D.date(2026, 1, 1)
            while day.year < 2031:
                k = f"{day.year}-{day.month}-{day.day}"; n += 1; x += r.get(k, [0, 0])[:2] != [W[day.weekday()], day.day]; day += D.timedelta(1)
            ok(x == 0 and n == len(r), f"2026~2030년 {n}일 모두 python 달력과 같음(다른 날 {x}), 가장 긴 걸음 {max(v[2] for v in r.values()) - 1}번")
        def ask(y, m, d, right=True):
            press(pg, f"#wdmYears button[data-y='{y}']"); pg.select_option("#wdmM", str(m)); pg.select_option("#wdmD", str(d))
            a = "일월화수목금토".index(wd(y, m, d)); press(pg, f"#wdmDays button[data-w='{a if right else (a + 1) % 7}']")
            pg.wait_for_selector(".wdm-ans", timeout=8000); return T("#wdmMsg")
        pg.screenshot(path=f"{OUT}/weekday_{tag}_0.png", full_page=True)
        press(pg, "#wdmHint"); ok("5월 9일, 일요일" in T("#wdmMsg"), f"[{tag}] 도움: {T('#wdmMsg')}")
        s = ask(2027, 5, 5); ok("맞아요, 수요일" in s and "4일 앞" in s, f"[{tag}] {s}")
        s = ask(2027, 12, 25); ok("맞아요, 토요일" in s and "13일 뒤" in s and "6일이 남아요" in s, f"[{tag}] {s}"); ok(pg.is_hidden("#wdmDone"), f"[{tag}] 두 번째까지 축하 없음")
        s = ask(2027, 12, 25); ok("그대로" in s and pg.is_hidden("#wdmDone"), f"[{tag}] 같은 날짜는 횟수에 안 들어감")
        s = ask(2027, 6, 6, False); ok("답은 일요일" in s and "0개" in T("#wdmCnt"), f"[{tag}] 오답: {s} / {T('#wdmCnt')}")
        for q in [(2028, 2, 29), (2026, 12, 25), (2030, 1, 31)]: s = ask(*q); print("       ", s)
        ok(pg.is_visible("#wdmDone") and "3개" in T("#wdmCnt"), f"[{tag}] 세 번 연속 → {T('#wdmDone')}")
        ok(not over(pg, "#wdmSim") and not small(pg, "#wdmSim"), f"[{tag}] 요일 넘침 없음, 40px 안 되는 단추 {small(pg, '#wdmSim')}개")
        pg.screenshot(path=f"{OUT}/weekday_{tag}_win.png", full_page=True)
        press(pg, "#wdmNext"); ok(not pg.is_disabled("#wdmDays button") and T("#wdmWalk") == "", f"[{tag}] 다음 날짜: {T('#wdmQ')}")
        ask(2028, 2, 29); press(pg, "#wdmYears button[data-y='2027']"); ok("2월 28일" in T("#wdmQ"), f"[{tag}] 2월 29일 → 2027년이면 28일로")
        press(pg, "#wdmDays button[data-w='0']"); press(pg, "#wdmRand"); pg.wait_for_timeout(900); ok(T("#wdmWalk") == "", f"[{tag}] 걷는 중에 날짜를 바꿔도 섞이지 않음")
        pg.evaluate("bindWeekdayMagic()"); pg.close()
        ok(not errs, f"[{tag}] 콘솔 오류 {len(errs)} {errs[:2]}"); ctx.close()
    b.close()
print("모두 통과" if not bad else f"실패 {bad}개")
