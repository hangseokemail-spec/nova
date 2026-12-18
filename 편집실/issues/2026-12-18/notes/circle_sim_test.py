# Nova 제6호 점 잇기 원판 시험 (기자2 수학부 가)
# 실행: python3 notes/circle_sim_test.py  → 조각 수 정확도 + 휴대폰·PC 화면 조작 + 콘솔 오류 확인, 화면은 figs/_check/circle_sim_*.png
import os, sys, math, json
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ISSUE = os.path.dirname(HERE)
URL = "file://" + os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ISSUE, "final", "circle_sim.html"))
OUT = os.path.join(ISSUE, "figs", "_check"); os.makedirs(OUT, exist_ok=True)
bad = 0
def ok(c, m):
    global bad
    print(("  통과  " if c else "  ★실패 ") + m)
    if not c: bad += 1

with sync_playwright() as p:
    b = p.chromium.launch()
    # 1) 조각 수 정확도
    pg = b.new_page(); errs = []
    pg.on("console", lambda m: errs.append(m.text) if m.type in ("error", "warning") else None)
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL)
    r = pg.evaluate("""() => {
      const C = (a,b) => { if (b<0||b>a) return 0; let r=1; for (let i=0;i<b;i++) r=r*(a-i)/(i+1); return Math.round(r); };
      let seed = 20261218; const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
      const out = {mismatch: [], faceMismatch: 0, tries: 0, regular: [], regularFaces: []};
      for (let n = 1; n <= 8; n++) for (let k = 0; k < 200; k++){
        const A = []; for (let i = 0; i < n; i++) A.push(rnd() * 2 * Math.PI);
        const r = ccCount(A); out.tries++;
        const want = C(n,4) + C(n,2) + 1;
        if (r.lost === 0 && r.F !== want) out.mismatch.push([n, r.F, want]);
        if (n >= 2 && r.faces.length !== r.F) out.faceMismatch++;
      }
      for (let n = 1; n <= 8; n++){ const A = []; for (let i = 0; i < n; i++) A.push(Math.PI/2 + 2*Math.PI*i/n); const r = ccCount(A); out.regular.push(r.F); out.regularFaces.push(n < 2 ? 1 : r.faces.length); }
      const s6 = ccCount([96,148,205,262,330,22].map(d => d*Math.PI/180));
      out.s6 = [s6.F, s6.lines, s6.places.length, s6.faces.length];
      return out;
    }""")
    ok(not r["mismatch"], f"아무렇게나 점 1~8개 {r['tries']}번: 공식과 다른 경우 {len(r['mismatch'])}번 {r['mismatch'][:3]}")
    ok(r["faceMismatch"] == 0, f"오일러 셈 = 면 따라 돌기 조각 수 (다른 경우 {r['faceMismatch']}번)")
    ok(r["regular"] == [1, 2, 4, 8, 16, 30, 57, 88], f"고르게 1~8개: {r['regular']}")
    ok(r["regularFaces"] == r["regular"], f"고르게 색칠 조각 수: {r['regularFaces']}")
    ok(r["s6"] == [31, 15, 15, 31], f"도판 여섯 점(96·148·205·262·330·22도): 조각·선·만나는 곳·색칠 {r['s6']}")
    pg.close()

    # 2) 화면 조작
    for (W, H, tag) in [(390, 844, "phone"), (1280, 900, "pc")]:
        ctx = b.new_context(viewport={"width": W, "height": H}, has_touch=(tag == "phone"))
        pg = ctx.new_page(); errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type in ("error", "warning") else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(URL); pg.evaluate("localStorage.clear()"); pg.reload()
        F = lambda: int(pg.inner_text("#ccF"))
        ok(F() == 1, f"[{tag}] 처음 점 1개 1조각")
        seq = [1]
        for _ in range(4): pg.click("#ccAdd"); seq.append(F())
        ok(seq == [1, 2, 4, 8, 16], f"[{tag}] 점 더하기 1~5개: {seq}")
        pg.fill("#ccPredIn", "32"); pg.click("#ccPredBtn"); pg.click("#ccAdd")
        msg = pg.inner_text("#ccMsg")
        ok(F() == 31 and "32" in msg and "31" in msg, f"[{tag}] 예상 32 → 점 6개 31조각, 알림: {msg[:60]}")
        ok("cc-got" in pg.get_attribute("#ccSt1", "class"), f"[{tag}] 도장 ② 찍힘")
        pg.screenshot(path=os.path.join(OUT, f"circle_sim_{tag}_31.png"), full_page=True)
        pg.click("#ccEven")
        ok(F() == 30 and "cc-got" in pg.get_attribute("#ccSt2", "class"), f"[{tag}] 고르게 놓기 → 30조각, 도장 ③")
        ok(pg.locator("#ccSvg circle[stroke='#C8372D']").count() == 1, f"[{tag}] 가운데 빨간 동그라미 1개")
        pg.screenshot(path=os.path.join(OUT, f"circle_sim_{tag}_30.png"), full_page=True)
        # 고르게 놓은 6개에 점을 더하면 가운데 모임이 남아 56(57이 아님)
        pg.click("#ccAdd"); ok(F() == 56, f"[{tag}] 고르게 6개 + 점 하나 = 56 (가운데 모임 남음) ({F()})")
        pg.click("#ccDel")
        # 예상 맞히기: 처음부터 아무렇게나 6개 → 예상 57 → 점 더하기
        pg.click("#ccReset")
        for _ in range(5): pg.click("#ccAdd")
        pg.fill("#ccPredIn", "57"); pg.click("#ccPredBtn"); pg.click("#ccAdd")
        ok(F() == 57 and "cc-got" in pg.get_attribute("#ccSt0", "class"), f"[{tag}] 예상 57 맞힘 → 도장 ① ({F()})")
        pg.click("#ccAdd"); ok(F() == 99, f"[{tag}] 점 8개 99조각 ({F()})")
        ok(pg.is_disabled("#ccAdd"), f"[{tag}] 8개면 점 더하기 막힘")
        # 둘레 누르기로 점 찍기와 끌기
        pg.click("#ccReset")
        box = pg.locator("#ccSvg").bounding_box(); s = box["width"] / 320
        def at(deg):
            a = math.radians(deg); return box["x"] + (160 + 128 * math.cos(a)) * s, box["y"] + (160 - 128 * math.sin(a)) * s
        for d in (200, 330):
            x, y = at(d); pg.mouse.click(x, y)
        ok(int(pg.inner_text("#ccN")) == 3 and F() == 4, f"[{tag}] 둘레 눌러 점 3개 → 4조각")
        x, y = at(330); x2, y2 = at(10)
        pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.move((x + x2) / 2, (y + y2) / 2, steps=4); pg.mouse.move(x2, y2, steps=4); pg.mouse.up()
        ok(F() == 4, f"[{tag}] 점 끌기 뒤에도 4조각")
        sw = pg.evaluate("document.documentElement.scrollWidth"); ok(sw <= W, f"[{tag}] 가로 넘침 없음 (scrollWidth {sw})")
        pg.reload()
        ok(all("cc-got" in pg.get_attribute(f"#ccSt{k}", "class") for k in range(3)), f"[{tag}] 새로고침 뒤 도장 기억")
        btn = pg.evaluate("Math.min(...[...document.querySelectorAll('.cc-sim button')].map(b => b.getBoundingClientRect().height))")
        ok(btn >= 40, f"[{tag}] 단추 높이 {btn:.0f}px")
        ok(not errs, f"[{tag}] 콘솔 오류 0 {errs[:3]}")
        ctx.close()
    b.close()
print("모두 통과" if bad == 0 else f"실패 {bad}개")
