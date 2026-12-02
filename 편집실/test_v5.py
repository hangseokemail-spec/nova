# template_v4 + build_v5(제3호) 시험: python3 test_v5.py  (test_v4.py를 제3호용으로 복사)
#  - out5/site(새 판)를 저장소의 지난 그림(assets/)과 겹쳐 시험용 폴더에 놓고 로컬 http 서버로 엶
#  - 제3호는 publishAt 전이라 화면 규칙상 숨겨지므로, 시험에서만 editions/index.json 응답을 바꿔(route) 보여 줌
#  - 휴대폰 390×844, PC 1280×900 / 제1호(2026-11-17)·제2호(2026-11-20)·제3호(2026-11-27) / 가로 넘침·콘솔 오류·탭 이동
#  - 그림 파일(figs.img) 시험과 업적 연속·선물 시험은 지난 호(제2호) 자료로 해요(호 내용과 상관없는 화면 규칙이라서)
#  - 스도쿠 축하·왕관(새로 고침 뒤에도), 다 읽음 도장(너무 빨리 훑으면 안 찍힘), 퀴즈 채점, 시뮬레이터, 심리검사, 질문 단추
import asyncio, json, os, shutil, subprocess, sys, time, socket
from playwright.async_api import async_playwright

B = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(B)
SITE = os.path.join(B, "out5", "site"); SHOT = os.path.join(B, "out5", "test_shots")
TMP = os.environ.get("NOVA_TEST_DIR") or os.path.join(B, "out5", "_testroot")
PORT, ASKPORT = 8813, 8799
SEOA_CODE = "별빛 서아7"   # 시험용 서아 확인 암호(진짜 암호는 서버에서 편집인이 넣어요)
ASKDATA = os.path.join(B, "out5", "_askdata")
BASE = f"http://127.0.0.1:{PORT}/"
RESULTS = []
def ok(name, cond, detail=""):
    RESULTS.append((name, bool(cond), detail)); print(("통과 " if cond else "실패 ") + name + (f" | {detail}" if detail else ""), flush=True)

def prepare():
    if os.path.exists(TMP): shutil.rmtree(TMP)
    shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(TMP, "assets"))
    shutil.copytree(SITE, TMP, dirs_exist_ok=True)
    os.makedirs(SHOT, exist_ok=True)

def wait_port(p):
    for _ in range(50):
        try: socket.create_connection(("127.0.0.1", p), .2).close(); return
        except OSError: time.sleep(.1)

CUR = "2026-11-27"   # 이번 호
D3 = json.load(open(os.path.join(SITE, "editions", CUR + ".json"), encoding="utf-8"))
D2 = json.load(open(os.path.join(SITE, "editions", "2026-11-20.json"), encoding="utf-8"))
D1 = json.load(open(os.path.join(SITE, "editions", "2026-11-17.json"), encoding="utf-8"))
IDX = json.load(open(os.path.join(SITE, "editions", "index.json"), encoding="utf-8"))
for x in IDX["issues"]: x["publishAt"] = "2026-11-01T00:00:00+09:00"   # 시험용: 모든 호가 공개된 것처럼

async def new_page(br, vp, ask_url=None, clock=False, idx=None, tz=None, ls=None, touch=False):
    ctx = await br.new_context(viewport=vp, device_scale_factor=2 if vp["width"] < 500 else 1, **({"timezone_id": tz} if tz else {}), **({"has_touch": True, "is_mobile": True} if touch else {}))
    if ls is not None:   # 시험용 기기 기록(localStorage)을 미리 넣어 둠
        await ctx.add_init_script("try { if (!sessionStorage.getItem('__ls')) { localStorage.setItem('nova-1', " + json.dumps(json.dumps(ls, ensure_ascii=False)) + "); sessionStorage.setItem('__ls', '1'); } } catch(e) {}")
    pg = await ctx.new_page()
    errs = []
    def on_console(m):
        if m.type == "error":
            u = (m.location or {}).get("url", "")
            if u and not u.startswith(BASE) and not u.startswith("data:"): return   # 바깥 글꼴·유튜브 등 시험 환경에서 막힌 것은 뺌
            if "Failed to load resource" in m.text and "127.0.0.1" not in u: return
            errs.append(m.text)
    pg.on("console", on_console); pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
    async def idx_route(route): await route.fulfill(status=200, content_type="application/json", body=json.dumps(idx or IDX, ensure_ascii=False))
    await pg.route("**/editions/index.json", idx_route)
    if ask_url is not None:
        async def cfg_route(route): await route.fulfill(status=200, content_type="application/javascript", body=f'window.SEOA_CONFIG = {{ gasUrl: "", askUrl: "{ask_url}" }};')
        await pg.route("**/config.js", cfg_route)
    await pg.route("https://**/*", lambda r: r.abort())   # 바깥 인터넷은 막고 시험
    if clock is True: await pg.clock.install()
    elif clock: await pg.clock.install(time=clock / 1000)   # 밀리초(kst()) → 그 시각에서 시작
    return ctx, pg, errs

async def overflow(pg): return await pg.evaluate("document.documentElement.scrollWidth - window.innerWidth")

async def tabs_tour(br, vp, name, date, data):
    ctx, pg, errs = await new_page(br, vp)
    await pg.goto(BASE + f"?d={date}"); await pg.wait_for_selector(".tab")
    label = await pg.eval_on_selector(".dateline b", "e => e.textContent")
    ok(f"[{name}] {date} 열림", data["issue"]["label"] in label, label)
    body = await pg.evaluate("document.body.innerText + ' ' + document.title")
    ok(f"[{name}] {date} 제호에 '서아가 기획한 주간 과학 교양지' 없음·<title> Nova", "주간 과학 교양지" not in body.replace(" ", "") and "주 간 과 학 교 양 지" not in body and (await pg.title()) == "Nova" and "노바(Nova)" in await pg.content())
    secs = [s["id"] for s in data["sections"]] + ["stampbook"]   # 도장판은 화면이 맨 뒤에 붙여요
    tabs = await pg.eval_on_selector_all(".tab", "es => es.map(e => e.dataset.s)")
    ok(f"[{name}] {date} 탭 목록", tabs == secs, ",".join(tabs))
    worst = 0
    for s in secs:
        await pg.click(f'.tab[data-s="{s}"]'); await pg.wait_for_timeout(250)
        ov = await overflow(pg); worst = max(worst, ov)
        if ov > 1: ok(f"[{name}] {date} {s} 가로 넘침", False, f"{ov}px")
        if date == CUR or s in ("cover", "sudoku", "mind"):
            await pg.screenshot(path=os.path.join(SHOT, f"{name}_{date}_{s}.png"), full_page=False)
    ok(f"[{name}] {date} 모든 탭 가로 넘침 없음", worst <= 1, f"최대 {worst}px")
    if date == CUR:
        await pg.click('.tab[data-s="art"]'); await pg.wait_for_timeout(600)
        await pg.evaluate("Promise.all(Array.from(document.images).map(i => i.complete ? 1 : new Promise(r => { i.onload = i.onerror = r; })))")
        n_art = await pg.eval_on_selector_all(".artimg img", "es => es.filter(i => i.naturalWidth > 0).length")
        n_dt = await pg.eval_on_selector_all(".dt img", "es => es.filter(i => i.naturalWidth > 0).length")
        ok(f"[{name}] 예술 2편 작품 그림·가까이 보기", n_art == 2 and n_dt == len(data["articles"]["art"]["details"]) + len(data["articles"]["art2"]["details"]), f"작품 {n_art}, 조각 {n_dt}")
        await pg.click('.tab[data-s="comic"]'); await pg.wait_for_timeout(300)   # 2026-11-27: 문학(책) 대신 만화 탭 아래 추천 만화 2편
        for _ in range(3): await pg.evaluate("document.querySelectorAll('.book img').forEach(i => i.scrollIntoView())"); await pg.wait_for_timeout(300)
        nb = await pg.eval_on_selector_all("#a-comicrec .book img", "es => es.filter(i => i.complete && i.naturalWidth > 0).length")
        ok(f"[{name}] 추천 만화 표지 2장", nb == 2, str(nb))
        await pg.click('.tab[data-s="people"]'); await pg.wait_for_timeout(300)
        n_pp = await pg.eval_on_selector_all("article.art", "es => es.length"); n_pf = await pg.eval_on_selector_all("article.art figure.infig svg", "es => es.length")
        ok(f"[{name}] 사람 탭 기사 2편·도판 2장, 문학 탭 없음", n_pp == 2 and n_pf == 2 and not await pg.query_selector('.tab[data-s="lit"]'), f"기사 {n_pp}, 도판 {n_pf}")
        arts = await pg.eval_on_selector_all("article.art", "es => es.length")
        await pg.click('.tab[data-s="science"]'); await pg.wait_for_timeout(300)
        n_sci = await pg.eval_on_selector_all("article.art", "es => es.length")
        ok(f"[{name}] 과학 탭 기사 2편", n_sci == 2, str(n_sci))
    ok(f"[{name}] {date} 콘솔 오류 없음", not errs, "; ".join(errs[:3]))
    await ctx.close()

async def solve_sudoku(pg, k, puzzle, solution):
    for r in range(len(puzzle)):
        for c in range(len(puzzle)):
            if puzzle[r][c] == 0:
                await pg.click(f'#sgrid-{k} .scell[data-r="{r}"][data-c="{c}"]')
                await pg.click(f'#spad-{k} button[data-n="{solution[r][c]}"]')

async def test_sudoku(br, vp, name):
    ctx, pg, errs = await new_page(br, vp)
    await pg.add_init_script("""(() => { window.__osc = 0; const AC = window.AudioContext; if (!AC) return;
      const o = AC.prototype.createOscillator; AC.prototype.createOscillator = function(){ window.__osc++; return o.call(this); }; })();""")
    await pg.goto(BASE + "?d=" + CUR + "#sudoku"); await pg.wait_for_selector("#sgrid-1 .scell")
    ov = await overflow(pg); ok(f"[{name}] 9×9 스도쿠 가로 넘침 없음", ov <= 1, f"{ov}px")
    gw = await pg.eval_on_selector("#sgrid-0", "e => e.getBoundingClientRect().width")
    pw = await pg.eval_on_selector("#spad-0", "e => { const r = e.getBoundingClientRect(); return [r.left, r.right]; }")
    ok(f"[{name}] 9×9 판·숫자 단추가 화면 안", gw <= vp["width"] and pw[0] >= 0 and pw[1] <= vp["width"], f"판 {gw:.0f}px, 단추 {pw[0]:.0f}~{pw[1]:.0f}px")
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_sudoku9_start.png"))
    P = D3["sudoku"]["puzzles"]
    # 틀린 답 먼저: 첫 판 마지막 빈칸에 틀린 수
    await solve_sudoku(pg, 0, P[0]["puzzle"], P[0]["solution"])
    await pg.wait_for_timeout(250)
    cele = await pg.query_selector(".cele"); crown = await pg.eval_on_selector("#crown-0", "e => e.classList.contains('ghost') ? 'none' : 'block'")
    fx = await pg.query_selector("canvas.fxcv"); osc = await pg.evaluate("window.__osc")
    ok(f"[{name}] 첫째 판 정답 → 축하·팡파레·왕관", bool(cele) and crown != "none" and bool(fx) and osc > 0, f"축하창 {bool(cele)}, 왕관 {crown}, 색종이 {bool(fx)}, 소리 음 {osc}개")
    await pg.wait_for_timeout(500)
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_sudoku9_celebrate.png"))
    # 둘째 판: 한 칸 틀리게 채운 뒤 '다 채웠어요' → 오답 안내, 고치면 축하
    pz, sol = P[1]["puzzle"], P[1]["solution"]
    blanks = [(r, c) for r in range(9) for c in range(9) if pz[r][c] == 0]
    wrong_sol = [row[:] for row in sol]; r0, c0 = blanks[0]; wrong_sol[r0][c0] = sol[r0][c0] % 9 + 1
    await solve_sudoku(pg, 1, pz, wrong_sol)
    await pg.click('[data-sdcheck="1"]'); await pg.wait_for_timeout(200)
    msg = await pg.inner_text("#sdMsg-1"); nwrong = await pg.eval_on_selector_all("#sgrid-1 .scell.wrong", "es => es.length")
    c1 = await pg.eval_on_selector("#crown-1", "e => e.classList.contains('ghost') ? 'none' : 'block'")
    ok(f"[{name}] 둘째 판 틀리면 왕관 없음·틀린 칸 표시", "다시 보세요" in msg and c1 == "none" and nwrong == 1, f"{msg[:20]} / 틀린 칸 {nwrong}")
    await pg.click(f'#sgrid-1 .scell[data-r="{r0}"][data-c="{c0}"]'); await pg.click(f'#spad-1 button[data-n="{sol[r0][c0]}"]')
    await pg.wait_for_timeout(300)
    c1 = await pg.eval_on_selector("#crown-1", "e => e.classList.contains('ghost') ? 'none' : 'block'")
    ok(f"[{name}] 둘째 판 고치면 왕관", c1 != "none", c1)
    await pg.wait_for_timeout(2800)
    await pg.reload(); await pg.wait_for_selector("#sgrid-1 .scell")
    c0r = await pg.eval_on_selector("#crown-0", "e => e.classList.contains('ghost') ? 'none' : 'block'"); c1r = await pg.eval_on_selector("#crown-1", "e => e.classList.contains('ghost') ? 'none' : 'block'")
    tag = await pg.eval_on_selector("#ctag-0", "e => getComputedStyle(e).display")
    ok(f"[{name}] 새로 고침 뒤에도 왕관 두 개 남음", c0r != "none" and c1r != "none" and tag != "none", f"{c0r}, {c1r}")
    await pg.evaluate("document.querySelector('#crown-0').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(200)
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_sudoku9_crown_after_reload.png"))
    # 제1호 6×6: 그대로 한 판, 다 맞히면 축하(왕관 없음), 기록이 섞이지 않음
    await pg.goto(BASE + "?d=2026-11-17#sudoku"); await pg.wait_for_selector("#sgrid-0 .scell")
    n1 = await pg.eval_on_selector_all("#sgrid-0 .scell", "es => es.length"); nb = await pg.eval_on_selector_all(".sdb", "es => es.length")
    ok(f"[{name}] 제1호 스도쿠는 6×6 한 판", n1 == 36 and nb == 1, f"칸 {n1}, 판 {nb}")
    s1 = D1["sudoku"]; await solve_sudoku(pg, 0, s1["puzzle"], s1["solution"]); await pg.wait_for_timeout(300)
    m = await pg.inner_text("#sdMsg-0"); cele = await pg.query_selector(".cele")
    ok(f"[{name}] 제1호 6×6 정답 → 완성·축하", "완성" in m and bool(cele), m[:20])
    ok(f"[{name}] 스도쿠 콘솔 오류 없음", not errs, "; ".join(errs[:3]))
    await ctx.close()

async def test_read(br, vp, name):
    ctx, pg, errs = await new_page(br, vp, clock=True)
    await pg.goto(BASE + "?d=" + CUR + "#science"); await pg.wait_for_selector("#a-hera .endmark")
    need = await pg.eval_on_selector("#a-hera", "e => +e.dataset.need")
    # 빠르게 훑기: 바로 끝으로 내려가 3초만 머묾
    await pg.evaluate("document.querySelector('#a-hera .endmark').scrollIntoView({block:'center'})")
    await pg.clock.run_for(3000); await pg.wait_for_timeout(100)
    on = await pg.eval_on_selector("#a-hera .rstamp", "e => e.classList.contains('on')")
    ok(f"[{name}] 너무 빨리 훑으면 도장 안 찍힘", not on, f"필요 {need}초 중 3초")
    # 위로 올라가 읽는 시간(기사가 화면에 보이는 동안) → 끝에 닿으면 도장
    await pg.evaluate("window.scrollTo(0, document.querySelector('#a-hera').offsetTop)")
    await pg.clock.run_for(need * 1000); await pg.wait_for_timeout(100)
    on = await pg.eval_on_selector("#a-hera .rstamp", "e => e.classList.contains('on')")
    ok(f"[{name}] 시간이 지나도 끝에 닿기 전에는 안 찍힘", not on)
    await pg.evaluate("document.querySelector('#a-hera .endmark').scrollIntoView({block:'center'})")
    await pg.wait_for_timeout(150); await pg.clock.run_for(1000); await pg.wait_for_timeout(200)
    on = await pg.eval_on_selector("#a-hera .rstamp", "e => e.classList.contains('on')")
    em = await pg.eval_on_selector("#a-hera .endmark", "e => e.classList.contains('done') && !!e.querySelector('.rstamp.press')")
    ok(f"[{name}] 끝까지 읽으면 제목 옆·기사 끝 도장", on and em)
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_read_stamp_end.png"))
    await pg.evaluate("window.scrollTo(0, document.querySelector('#a-hera').offsetTop - 60)"); await pg.wait_for_timeout(100)
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_read_stamp_title.png"))
    await pg.click('.tab[data-s="contents"]'); await pg.wait_for_timeout(200)
    marks = await pg.eval_on_selector_all(".toc-row .tread", "es => es.length"); bar = await pg.inner_text(".readbar")
    ok(f"[{name}] 차례에 읽음 표시", marks == 1 and "1" in bar, f"표시 {marks}개, '{bar.strip()}'")
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_contents_read.png"))
    await pg.reload(); await pg.wait_for_selector(".toc-row")
    marks = await pg.eval_on_selector_all(".toc-row .tread", "es => es.length")
    ok(f"[{name}] 새로 고침 뒤에도 읽음 표시", marks == 1)
    # 제1호에서는 같은 기기라도 제3호 기록이 섞이지 않음(호마다 따로)
    await pg.goto(BASE + "?d=2026-11-17#contents"); await pg.wait_for_selector(".toc-row")
    m1 = await pg.eval_on_selector_all(".toc-row .tread", "es => es.length"); has_bar = await pg.query_selector(".readbar")
    ok(f"[{name}] 제1호 차례: 읽음 기록 따로(0개)·진행 막대 있음", m1 == 0 and bool(has_bar))
    ok(f"[{name}] 도장 시험 콘솔 오류 없음", not errs, "; ".join(errs[:3]))
    await ctx.close()

async def test_quiz(br, vp, name):
    ctx, pg, errs = await new_page(br, vp)
    # 2026-12-02 편집인: 탭 이름은 '생각 산책', 기사 퀴즈·수학 문제는 빼요(제3호). 지난 호 퀴즈는 그대로 열려요
    await pg.goto(BASE + "?d=" + CUR + "#quiz"); await pg.wait_for_selector("#socStart")
    tab = await pg.inner_text('.tab[data-s="quiz"]'); nq = await pg.locator("#quizBox, [data-type]").count()
    ok(f"[{name}] 생각 산책 탭: 이름이 바뀌고 퀴즈가 없어요", "생각 산책" in tab and nq == 0, f"{tab!r} 퀴즈 칸 {nq}")
    D2 = json.load(open(os.path.join(SITE, "editions", "2026-11-20.json"), encoding="utf-8"))
    await pg.goto(BASE + "?d=2026-11-20#quiz"); await pg.wait_for_selector("[data-type]")
    for typ, lv, qs in [("news", "보통", D2["newsQuiz"]["보통"])]:
        await pg.click(f'[data-type="{typ}"]'); await pg.click(f'[data-l="{lv}"]')
        for q in qs:
            if q["type"] in ("mc", "ox"): await pg.click(f'#quizBox [data-a="{q["answer"]}"]')
            else:
                await pg.fill("#tin", str(q["answer"])); await pg.click("#tok")
            await pg.click("#nx")
        res = await pg.inner_text("#quizBox")
        ok(f"[{name}] 지난 호(제2호) 퀴즈 채점 {typ} {lv} 모두 정답", f"{len(qs)} / {len(qs)}" in res, res.split("\n")[1] if "\n" in res else res[:20])
        await pg.click("#again")
    D3 = D2   # 아래 '틀린 답' 시험도 제2호 문제로
    # 틀린 답 한 번
    await pg.click('[data-type="news"]'); await pg.click('[data-l="쉬움"]')
    q = D3["newsQuiz"]["쉬움"][0]
    bad = (q["answer"] + 1) % len(q["options"]) if q["type"] == "mc" else ("X" if q["answer"] == "O" else "O")
    await pg.click(f'#quizBox [data-a="{bad}"]'); t = await pg.inner_text("#fb")
    ok(f"[{name}] 퀴즈 틀린 답 안내", "아쉬워요" in t and "정답" in t)
    ok(f"[{name}] 퀴즈 콘솔 오류 없음", not errs, "; ".join(errs[:3]))
    await ctx.close()

async def test_sims(br, vp, name):
    ctx, pg, errs = await new_page(br, vp)
    await pg.goto(BASE + "?d=" + CUR + "#math"); await pg.wait_for_selector("#mapSim #mcSvg [data-r]")
    # 지도 칠하기: 한 나라 칠하기 → 통계, 넷이 둘러싼 섬은 세 색으로 됨, 다섯이 둘러싼 섬은 안 됨(표에 적힘), 예상해 보기
    await pg.click('#mapSim #mcSvg [data-r="0"]'); st = await pg.inner_text("#mcStat")
    ok(f"[{name}] 지도 칠하기: 나라를 누르면 칠해지고 통계", "칠한 나라 1/" in st and "쓴 색 1" in st.replace("<b>", ""), st)
    await pg.click('#mcMaps [data-m="w4"]'); await pg.click("#mcCount"); c4 = await pg.inner_text("#mcCountBox")
    await pg.click('#mcMaps [data-m="w5"]'); await pg.click("#mcCount"); c5 = await pg.inner_text("#mcCountBox")
    t4 = await pg.inner_text('#mcTab tr[data-row="w4"]'); t5 = await pg.inner_text('#mcTab tr[data-row="w5"]')
    ok(f"[{name}] 지도 칠하기: 넷이 둘러싸면 세 색 된다·다섯이면 안 된다(표)", "할 수 있어요" in c4 and "네 번째 색" in c5 and "된다" in t4 and "안 된다" in t5, f"{t4.split()} / {t5.split()}")
    await pg.click("#mcDots"); dots = await pg.eval_on_selector_all("#mcSvg circle.mc-r", "es => es.length")
    ok(f"[{name}] 지도 칠하기: 점과 선으로 보기", dots >= 6, f"점 {dots}개")
    await pg.click('#mcGuess [data-g="4"]'); g = await pg.inner_text("#mcGuessMsg")
    ok(f"[{name}] 지도 칠하기: 예상해 보기(일곱이 둘러싸면 4가지)", g.startswith("맞아요"), g[:30])
    await pg.evaluate("document.querySelector('#mapSim').scrollIntoView()"); await pg.screenshot(path=os.path.join(SHOT, f"{name}_sim_mapcolor.png"))
    # 기온 그래프: 가장 가파른 내리막, 기간 바꾸기, 물결선, 점 찍기 칸
    await pg.click("#tgSteep"); m = await pg.inner_text("#tgMsg")
    ok(f"[{name}] 기온 그래프: 가장 가파른 내리막 안내", "내려갔어요" in m, m[:50])
    await pg.click('#tgDays [data-p="c"]'); await pg.click("#tgSteep"); m2 = await pg.inner_text("#tgMsg")
    await pg.click("#tgWave"); wv = await pg.inner_text("#tgWave")
    ok(f"[{name}] 기온 그래프: 1~25일 보기·물결선 켜기", "1~25일" in m2 and wv == "물결선 끄기", f"{m2[:30]} / {wv}")
    await pg.click("#tgBar"); nb = await pg.eval_on_selector_all("#tgSvg rect", "es => es.length")
    ok(f"[{name}] 기온 그래프: 막대로 바꾸기", nb >= 25, f"막대 {nb}개")
    chips = await pg.eval_on_selector_all("#tgChips span", "es => es.length")
    ok(f"[{name}] 기온 그래프: 점 찍기 연습 칸(16~25일 열흘)", chips == 10, f"{chips}칸")
    await pg.evaluate("document.querySelector('#tempSim').scrollIntoView()"); await pg.screenshot(path=os.path.join(SHOT, f"{name}_sim_tempgraph.png"))
    ov = await overflow(pg); ok(f"[{name}] 수학 탭(시뮬레이터 둘) 가로 넘침 없음", ov <= 1, f"{ov}px")
    # 지난 호 시뮬레이터도 그대로(제2호 접기, 제1호 연필 돌리기)
    await pg.goto(BASE + "?d=2026-11-20#math"); await pg.wait_for_selector("#foldSim")
    await pg.click("#foldW"); await pg.wait_for_timeout(520); st = await pg.inner_text("#foldStat")
    ok(f"[{name}] 제2호 접기 시뮬레이터", "1번 접음" in st and "2겹" in st, st)
    await pg.goto(BASE + "?d=2026-11-17#math"); await pg.wait_for_selector("#simCv")
    await pg.fill("#simR", "180"); await pg.dispatch_event("#simR", "input"); await pg.wait_for_timeout(100)
    c = await pg.inner_text("#simC")
    ok(f"[{name}] 제1호 연필 돌리기 시뮬레이터", "칸" in c, c)
    ok(f"[{name}] 시뮬레이터 콘솔 오류 없음", not errs, "; ".join(errs[:3]))
    await ctx.close()

async def test_psy(br, vp, name):
    ctx, pg, errs = await new_page(br, vp)
    P3 = D3["articles"]["psytest"]
    for date, D, kick, lab in [(CUR, D3, P3.get("resultKicker", ""), P3.get("partnerLabel") or P3.get("scientistLabel", "")),
                               ("2026-11-20", D2, "나의 짝꿍 유형", "이런 짝과 만나면 좋아요"), ("2026-11-17", D1, "나의 탐구 유형", "닮은 과학자")]:
        await pg.goto(BASE + f"?d={date}#mind"); await pg.wait_for_selector("#psyDone")
        n = len(D["articles"]["psytest"]["questions"])
        for i in range(n): await pg.click(f'.psy[data-q="{i}"] >> nth=0')
        await pg.click("#psyDone"); t = await pg.inner_text("#psyRes")
        ok(f"[{name}] 심리검사 {date} 결과 문구", kick in t and lab in t, t.split("\n")[0])
    ok(f"[{name}] 심리검사 콘솔 오류 없음", not errs, "; ".join(errs[:3]))
    await ctx.close()

async def test_ask(br, vp, name):
    # (가) askUrl 없음(저장소 config.js에는 주소가 있으니 시험에서만 빈 값으로)
    ctx, pg, errs = await new_page(br, vp, ask_url="")
    await pg.goto(BASE + "?d=" + CUR + "#science"); await pg.wait_for_selector("#askBtn")
    await pg.click("#askBtn"); await pg.fill("#qIn", "소행성은 왜 울퉁불퉁해요?"); await pg.click("#qSend")
    t = await pg.inner_text("#qAns")
    ok(f"[{name}] 질문: 서버 없을 때 안내", "아직 답하는 서버가 연결되지 않았어요" in t, t[:30])
    await ctx.close()
    # (나) 가짜 로컬 서버(nova_ask.py, NOVA_FAKE=1)
    ctx, pg, errs = await new_page(br, vp, ask_url=f"http://127.0.0.1:{ASKPORT}/ask")
    seen = {}
    async def slow(route):
        seen["body"] = route.request.post_data; seen["ct"] = route.request.headers.get("content-type")
        await asyncio.sleep(1.2); await route.continue_()
    await pg.route(f"http://127.0.0.1:{ASKPORT}/ask", slow)
    await pg.goto(BASE + "?d=" + CUR + "#science"); await pg.wait_for_selector("#askBtn")
    await pg.click("#askBtn"); await pg.fill("#qIn", "달 흙에서 감자가 자라요?"); await pg.click("#qSend")
    await pg.wait_for_timeout(300); w = await pg.inner_text("#qAns")
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_ask_wait.png"))
    await pg.wait_for_selector("#qAns .ans:not(.wait)", timeout=8000); t = await pg.inner_text("#qAns")
    body = json.loads(seen.get("body") or "{}")
    ok(f"[{name}] 질문: 생각 중 표시 → 답 표시", "생각 중" in w and "시험용 답" in t, t[:40])
    ok(f"[{name}] 질문: text/plain POST, 본문 {{q, issue}}", (seen.get("ct") or "").startswith("text/plain") and body.get("q") and body.get("issue") == 3, json.dumps(body, ensure_ascii=False)[:80])
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_ask_answer.png"))
    # 2000자 제한(화면, 2026-12-02 편집인: 300 → 2000)
    await pg.fill("#qIn", "가" * 2100); v = await pg.eval_on_selector("#qIn", "e => e.value.length")
    ok(f"[{name}] 질문 2000자 제한(화면)", v == 2000, str(v))
    ok(f"[{name}] 질문 콘솔 오류 없음", not errs, "; ".join(errs[:3]))
    await ctx.close()
    # (다) 서버가 꺼져 있을 때
    ctx, pg, errs = await new_page(br, vp, ask_url="http://127.0.0.1:9/ask")
    await pg.goto(BASE + "?d=" + CUR + "#science"); await pg.wait_for_selector("#askBtn")
    await pg.click("#askBtn"); await pg.fill("#qIn", "질문"); await pg.click("#qSend")
    await pg.wait_for_selector("#qAns .ans.err", timeout=8000); t = await pg.inner_text("#qAns")
    ok(f"[{name}] 질문: 서버 실패 시 친절한 오류", "답을 받지 못했어요" in t, t[:40])
    await ctx.close()

async def test_figimg(br):
    """figs의 img: 그림 파일을 보여 주고 '일러스트'·credit 표시, img가 없는 그림은 예전처럼(SVG 있으면 SVG)"""
    ctx, pg, errs = await new_page(br, {"width": 390, "height": 844})
    d = json.loads(json.dumps(D2)); g = d["articles"]["gorilla"]
    g["figs"][0] = {"img": "n2_art_d0", "at": g["figs"][0]["at"], "cap": "시험용 그림 설명", "credit": "그림: Nova 편집부 의뢰, AI 생성 일러스트"}   # GPT 그림이 SVG 자리를 대신하는 경우
    d["cover"]["img"] = "n2_art_0"
    async def ed(route): await route.fulfill(status=200, content_type="application/json", body=json.dumps(d, ensure_ascii=False))
    await pg.route("**/editions/2026-11-20.json", ed)
    await pg.goto(BASE + "?d=2026-11-20#science"); await pg.wait_for_selector("#a-gorilla figure")
    await pg.wait_for_timeout(500)
    r = await pg.evaluate("""() => { const f = document.querySelectorAll('#a-gorilla .body figure');
      return [f.length, !!f[0].querySelector('img') && f[0].querySelector('img').naturalWidth > 0, f[0].querySelector('.illu') && f[0].querySelector('.illu').textContent, (f[0].querySelector('.credit')||{}).textContent, !!f[1].querySelector('svg')]; }""")
    ok("[그림] figs.img(at 자리) → 그림 파일 + 일러스트 표시 + credit, 다음 그림은 SVG", r[0] == 3 and r[1] and r[2] == "일러스트" and "AI 생성" in (r[3] or "") and r[4], str(r))
    await pg.evaluate("document.querySelector('#a-gorilla figure').scrollIntoView()"); await pg.screenshot(path=os.path.join(SHOT, "phone_fig_img_test.png"))
    await pg.click('.tab[data-s="cover"]'); await pg.wait_for_timeout(400)
    cimg = await pg.eval_on_selector(".c-art img.c-img", "e => e.naturalWidth > 0")
    ok("[그림] 표지 그림 파일(cover.img)", cimg)
    ok("[그림] 콘솔 오류 없음", not errs, "; ".join(errs[:3]))
    await ctx.close()

# 만화 칸마다 가리면 안 되는 곳(감·까마귀, 칸 안 %: 왼, 위, 오른, 아래). 그림을 직접 보고 정함
PROTECT = {1: [(55, 3, 70, 20)], 2: [(49, 3, 64, 21), (75, 50, 98, 78)], 3: [(66, 3, 81, 20)], 4: [(59, 3, 74, 20)],
           5: [(62, 3, 78, 20)], 6: [(59, 3, 74, 21)], 7: [(69, 6, 82, 24), (76, 3, 90, 27)]}

async def test_final(br, vp, name):
    """제3호 화면: 표지, 본문 안 도판(있는 것만), 경제 알림, 책 고른 방법, 만화(그림 준비 중), 심리 동점, 스도쿠 규칙, 영상 탭 없음"""
    ctx, pg, errs = await new_page(br, vp)
    await pg.goto(BASE + "?d=" + CUR + "#cover"); await pg.wait_for_selector(".c-art")
    h = await pg.inner_text(".c-head h2"); sv = await pg.query_selector(".c-art svg, .c-art img")
    ok(f"[{name}] 표지: 큰 제목·표지 그림", h.strip() == D3["cover"]["headline"] and bool(sv), h)
    nl = await pg.eval_on_selector_all(".c-lines a, .c-lines [data-go], .c-line", "es => es.length")
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_final_cover.png"))
    # 본문 안 도판: 기사마다 svg가 있는 그림이 at 소제목 바로 뒤에(순서대로)
    bad = []; nfig = 0
    for sid, ids in [("science", ["hera", "potato"]), ("society", ["society_a", "society_b"]), ("math", ["mapcolor", "tempgraph"]), ("economy", ["economy", "economy2"]), ("mind", ["bouba"]), ("art", ["art", "art2"])]:
        await pg.click(f'.tab[data-s="{sid}"]'); await pg.wait_for_timeout(200)
        for i in ids:
            if i not in D3["articles"]: continue
            want = [[f["svg"], f["at"]] for f in D3["articles"][i].get("figs") or [] if f.get("svg") and f.get("at")]
            r = await pg.evaluate("""(i) => Array.from(document.querySelectorAll('#a-' + i + ' figure.infig[data-fig]')).filter(f => f.previousElementSibling && f.previousElementSibling.tagName !== 'P' || true).map(f => { let p = f.previousElementSibling; while (p && p.tagName === 'FIGURE') p = p.previousElementSibling; return [f.dataset.fig, p ? p.textContent : '']; })""", i)
            r = [x for x in r if any(x[0] == w[0] for w in want)]; nfig += len(r)
            if sorted(r) != sorted(want): bad.append((i, r, want))   # 그림마다 바로 앞 소제목이 at과 같은지(원고 figs 순서와 본문 순서는 달라도 됨)
    ok(f"[{name}] 도판마다 at 소제목 바로 뒤에(있는 도판 {nfig}장)", not bad, json.dumps(bad, ensure_ascii=False)[:200])
    allfig = await pg.evaluate("""() => Array.from(document.querySelectorAll('figure.infig svg')).filter(s => s.getBoundingClientRect().width > 0).map(s => Math.round(s.getBoundingClientRect().right))""")
    ok(f"[{name}] 도판이 화면 폭 안", all(x <= vp["width"] for x in allfig), f"{len(allfig)}장, 최대 오른쪽 {max(allfig) if allfig else 0}px")
    # 경제 알림·도판 수
    await pg.click('.tab[data-s="economy"]'); await pg.wait_for_selector("#a-economy")
    an = await pg.query_selector("#a-economy .anote"); nf = await pg.eval_on_selector_all("#a-economy figure.infig, #a-economy2 figure.infig", "es => es.length")
    wf = sum(1 for i in ("economy", "economy2") for f in D3["articles"][i].get("figs") or [] if f.get("svg") or f.get("img"))
    ok(f"[{name}] 경제: 꾸민 대화 알림·도판", bool(an) and nf == wf, f"도판 {nf}/{wf}")
    # 추천 만화(만화 탭 아래 2편: 줄거리·추천 이유·읽기 전에·알라딘 지표)
    await pg.click('.tab[data-s="comic"]'); await pg.wait_for_selector("#a-comicrec .bmethod")
    t = await pg.inner_text("#a-comicrec")
    ok(f"[{name}] 추천 만화: 2편·추천 이유·읽기 전에·어떻게 골랐나요·알라딘 지표", len(D3["articles"]["comicrec"]["books"]) == 2 and t.count("추천 이유") == 2 and t.count("읽기 전에") == 2 and "어떻게 골랐나요?" in t and t.count("알라딘 ★") == 2, t[:60].replace("\n", " "))
    # 만화: 그림이 아직 없으면 '그림 준비 중'과 대사
    await pg.click('.tab[data-s="comic"]'); await pg.wait_for_selector("#a-comic")
    t = await pg.inner_text("#a-comic"); has_img = bool(await pg.query_selector("#a-comic .pnl img"))
    ok(f"[{name}] 만화: 그림이 있으면 그림, 없으면 '그림 준비 중'·콘티", has_img or "준비 중" in t, "그림 있음" if has_img else t[:40].replace("\n", " "))
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_final_comic.png"))
    # 심리검사 동점
    await pg.click('.tab[data-s="mind"]'); await pg.wait_for_selector("#psyDone")
    Q = D3["articles"]["psytest"]["questions"]
    for i in range(len(Q)):
        await pg.click(f'.psy[data-q="{i}"][data-t="{"A" if i < len(Q)//2 else "B"}"]')
    await pg.click("#psyDone"); n_res = await pg.eval_on_selector_all("#psyRes .result", "es => es.length"); t = await pg.inner_text("#psyRes")
    ok(f"[{name}] 심리검사 동점이면 두 유형 다", n_res == 2 and "둘 다 읽어 보세요" in t, f"결과 {n_res}개")
    await pg.evaluate("document.querySelector('#psyRes').scrollIntoView({block:'start'}); window.scrollBy(0, -60)"); await pg.wait_for_timeout(150)
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_final_psy_result.png"))
    # 스도쿠 규칙
    await pg.click('.tab[data-s="sudoku"]'); await pg.wait_for_selector("#sgrid-0")
    t = await pg.inner_text("article.art")
    ok(f"[{name}] 스도쿠 intro·규칙 세 줄", "처음이라면" in t and t.count("1부터 9까지가 한 번씩") >= 3)
    tabs = await pg.eval_on_selector_all(".tab", "es => es.map(e => e.dataset.s)")
    ok(f"[{name}] 제3호: 영상 탭 없음, 사회 탭은 과학 바로 뒤", "video" not in tabs and tabs[tabs.index("science") + 1] == "society", ",".join(tabs))
    # 제1호는 데이터대로 영상 탭이 그대로
    await pg.goto(BASE + "?d=2026-11-17#video"); await pg.wait_for_selector(".vrow")
    nv = await pg.eval_on_selector_all(".vrow", "es => es.length")
    ok(f"[{name}] 제1호 영상 탭은 그대로({len(D1['video']['list'])}편)", nv == len(D1["video"]["list"]), str(nv))
    ok(f"[{name}] 최종 화면 콘솔 오류 없음", not errs, "; ".join(errs[:3]))
    await ctx.close()

async def visible(pg, sel):
    return await pg.evaluate("""(s) => { const e = document.querySelector(s); if (!e) return false; const r = e.getBoundingClientRect(), cs = getComputedStyle(e);
      return cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 0 && r.height > 0 && r.left >= 0 && r.right <= innerWidth + 1 && r.top >= 0 && r.bottom <= innerHeight; }""", sel)

async def test_past(br, vp, name):
    """지난 호 보기: 표지·차례·제호 단추, 호 목록(표지 제목·지금 보는 호), 지난 호 띠, 최신 호로 돌아가기, 호마다 따로 기억, 공개 전 호 숨김"""
    ctx, pg, errs = await new_page(br, vp)
    await pg.goto(BASE); await pg.wait_for_selector(".c-foot")
    a = await visible(pg, ".c-foot [data-past]"); b = await visible(pg, ".c-top .c-past"); bar = await pg.query_selector("#pastBar")
    ok(f"[{name}] 표지에 '지난 호 보기' 단추 둘(위·아래)·최신 호라 띠 없음", a and b and not bar, f"아래 {a}, 위 {b}")
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_past_cover.png"))
    await pg.click(".c-foot [data-past]"); await pg.wait_for_selector("#modal.on .past-row")
    rows = await pg.eval_on_selector_all("#modal .past-row", "es => es.map(e => [e.dataset.d, e.querySelector('.pr-t').textContent, e.classList.contains('cur')])")
    want = sorted([[x["date"], x["title"], x["date"] == CUR] for x in IDX["issues"]], reverse=True)
    ok(f"[{name}] 지난 호 창: 호마다 한 줄(표지 제목, 지금 보는 호 표시)", rows == want, json.dumps(rows, ensure_ascii=False)[:120])
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_past_modal.png"))
    await pg.click("#cc")
    await pg.click('.tab[data-s="science"]'); await pg.wait_for_timeout(200); await pg.evaluate("window.scrollTo(0,0)")
    ok(f"[{name}] 안쪽 쪽에서도 제호 '지난 호 보기' 단추가 보임", await visible(pg, "#calBtn"), await pg.inner_text("#calBtn"))
    await pg.click('.tab[data-s="contents"]'); await pg.wait_for_selector("#pastBox .past-row")
    n = await pg.eval_on_selector_all("#pastBox .past-row", "es => es.length"); cur = await pg.eval_on_selector("#pastBox .past-row.cur", "e => e.dataset.d + ' ' + e.textContent")
    ok(f"[{name}] 차례에 '지난 호 보기' 칸", n == 3 and cur.startswith(CUR) and "지금 보는 호" in cur, cur[:60])
    await pg.evaluate("document.querySelector('#pastBox').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(150)
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_past_contents.png"))
    await pg.click('#pastBox .past-row[data-d="2026-11-17"]'); await pg.wait_for_selector("#pastBar")
    t = await pg.inner_text("#pastBar"); lab = await pg.inner_text(".c-top b")
    ok(f"[{name}] 지난 호로 가면 띠: '지금 제1호(2026년 11월 17일)를 보고 있어요 · 최신 호 보기'", "?d=2026-11-17" in pg.url and "지금 제1호(2026년 11월 17일)를 보고 있어요" in t and "최신 호 보기" in t and "제1호" in lab, t.replace("\n", " "))
    ov = await overflow(pg); ok(f"[{name}] 띠가 있어도 가로 넘침 없음", ov <= 1, f"{ov}px")
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_past_banner_issue1.png"))
    await pg.click("#latestLink"); await pg.wait_for_selector(".c-foot")
    bar = await pg.query_selector("#pastBar"); lab = await pg.inner_text(".c-top b")
    ok(f"[{name}] '최신 호 보기' → ?d 없는 처음 주소, 띠 없음", "?d=" not in pg.url and not bar and "제3호" in lab, pg.url)
    # 호마다 따로 기억(같은 기사 id 'economy'가 두 호에 있음)
    await pg.evaluate("""() => { const S = JSON.parse(localStorage.getItem('nova-1') || '{}'); S.read = Object.assign(S.read || {}, {'2026-11-27:economy': Date.now()});
      S.crown = Object.assign(S.crown || {}, {'2026-11-27:0': Date.now()}); localStorage.setItem('nova-1', JSON.stringify(S)); }""")
    await pg.goto(BASE + "?d=2026-11-17#economy"); await pg.wait_for_selector("#a-economy")
    on1 = await pg.eval_on_selector("#a-economy .rstamp", "e => e.classList.contains('on')")
    await pg.click('.tab[data-s="sudoku"]'); await pg.wait_for_selector("#sgrid-0"); cr1 = await pg.eval_on_selector_all(".crown:not(.ghost)", "es => es.length")
    await pg.goto(BASE + "#economy"); await pg.wait_for_selector("#a-economy")
    on2 = await pg.eval_on_selector("#a-economy .rstamp", "e => e.classList.contains('on')")
    await pg.click('.tab[data-s="sudoku"]'); await pg.wait_for_selector("#sgrid-0"); cr2 = await pg.eval_on_selector("#crown-0", "e => !e.classList.contains('ghost')")
    ok(f"[{name}] 도장·왕관은 호마다 따로(제3호 기록이 제1호에 안 보임)", (not on1) and cr1 == 0 and on2 and cr2, f"제1호 도장 {on1}, 왕관 {cr1} / 제2호 도장 {on2}, 왕관 {cr2}")
    ok(f"[{name}] 지난 호 시험 콘솔 오류 없음", not errs, "; ".join(errs[:3]))
    await ctx.close()
    # 공개 전 호는 목록에 없음 + title이 없는 호도 깨지지 않음
    fut = json.loads(json.dumps(IDX))
    for x in fut["issues"]:
        if x["date"] == CUR: x["publishAt"] = "2099-01-01T22:00:00+09:00"
        x.pop("title", None)
    ctx, pg, errs = await new_page(br, vp, idx=fut)
    await pg.goto(BASE + "#contents"); await pg.wait_for_selector("#pastBox")
    rows = await pg.eval_on_selector_all("#pastBox .past-row", "es => es.map(e => e.dataset.d + '|' + e.querySelector('.pr-t').textContent)")
    bar = await pg.query_selector("#pastBar"); lab = await pg.inner_text(".dateline b")
    ok(f"[{name}] 공개 시각 전 호는 목록에 없음·title 없어도 지금 호는 표지 제목(지난 호는 빈칸이어도 됨)", rows[:1] == ["2026-11-20|" + D2["cover"]["headline"]] and len(rows) == 2 and rows[1].startswith("2026-11-17|") and not bar and "제2호" in lab, json.dumps(rows, ensure_ascii=False)[:100])
    await pg.goto(BASE + "?d=" + CUR); await pg.wait_for_selector(".tab")
    lab = await pg.inner_text(".dateline b")
    ok(f"[{name}] 공개 전 호는 ?d로도 열리지 않음(최신 공개 호로)", "제2호" in lab, lab)
    ok(f"[{name}] 공개 전 시험 콘솔 오류 없음", not errs, "; ".join(errs[:3]))
    await ctx.close()

async def test_society(br, vp, name):
    """제3호 사회 탭: 두 기사(있는 만큼), 국문 요약 단추, 다 읽음 도장, 가로 넘침, 콘솔 오류. 원고가 없으면 탭이 없어야 함"""
    sec = next((x for x in D3["sections"] if x["id"] == "society"), None)
    ids = [i for i in ["society_a", "society_b"] if i in D3["articles"]]
    ctx, pg, errs = await new_page(br, vp, clock=True)
    await pg.goto(BASE + "#contents"); await pg.wait_for_selector(".tab")
    if not ids:
        has = await pg.query_selector('.tab[data-s="society"]')
        ok(f"[{name}] 사회 원고가 없으면 사회 탭 없이 조립", sec is None and not has); await ctx.close(); return
    await pg.click('.tab[data-s="society"]'); await pg.wait_for_selector("article.art")
    got = await pg.eval_on_selector_all("article.art", "es => es.map(e => e.id.replace('a-', ''))")
    ok(f"[{name}] 사회 탭 기사 {len(ids)}편 열림", got == ids and sec["en"] == "SOCIETY" and sec["desc"] == "이번 주 세상 이야기", ",".join(got))
    for i in ids:
        en = sum(1 for x in D3["articles"][i].get("sources", []) if x.get("lang") == "en" and x.get("ko"))
        nb = await pg.eval_on_selector_all(f"#a-{i} .kbtn", "es => es.length")
        if nb:
            await pg.click(f"#a-{i} .kbtn >> nth=0"); shown = await pg.eval_on_selector(f"#a-{i} .ko", "e => e.classList.contains('on')")
        else: shown = True
        ok(f"[{name}] {i} 국문 요약 단추(영어 출처 {en}개)", nb == en and shown, f"단추 {nb}개" + ("" if en else " · 이 기사 출처는 모두 한국어"))
    toc = await pg.evaluate("() => 1")
    i = ids[0]
    need = await pg.eval_on_selector(f"#a-{i}", "e => +e.dataset.need")
    await pg.evaluate(f"window.scrollTo(0, document.querySelector('#a-{i}').offsetTop)")
    await pg.clock.run_for(need * 1000 + 500)
    await pg.evaluate(f"document.querySelector('#a-{i} .endmark').scrollIntoView({{block:'center'}})"); await pg.wait_for_timeout(150)
    await pg.clock.run_for(1000); await pg.wait_for_timeout(200)
    on = await pg.eval_on_selector(f"#a-{i} .rstamp", "e => e.classList.contains('on')")
    ok(f"[{name}] 사회 기사 다 읽음 도장", on)
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_society_stamp.png"))
    await pg.click('.tab[data-s="contents"]'); await pg.wait_for_timeout(200)
    rows = await pg.eval_on_selector_all(".toc-row", "es => es.filter(r => r.dataset.go === 'society').map(r => !!r.querySelector('.tread'))")
    ok(f"[{name}] 차례에 사회 기사 줄·읽음 표시", len(rows) == len(ids) and rows[0], str(rows))
    await pg.click('.tab[data-s="society"]'); await pg.wait_for_timeout(200); await pg.evaluate("window.scrollTo(0,0)")
    ov = await overflow(pg); ok(f"[{name}] 사회 탭 가로 넘침 없음", ov <= 1, f"{ov}px")
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_society_top.png"))
    nq = sum(1 for lv in D3["newsQuiz"].values() for q in lv if q.get("from") in ids)
    cl = [l for l in D3["cover"]["lines"] if l.get("go") == "society"]
    ok(f"[{name}] 사회 기사가 뉴스 퀴즈 풀·표지 목록에", nq >= 3 and len(cl) >= 1, f"퀴즈 {nq}문제, 표지 줄 {len(cl)}")
    ok(f"[{name}] 사회 탭 콘솔 오류 없음", not errs, "; ".join(errs[:3]))
    await ctx.close()

def server_ratings():
    import urllib.request
    with urllib.request.urlopen(f"http://127.0.0.1:{ASKPORT}/ask/ratings", timeout=5) as r:
        return json.loads(r.read().decode("utf-8"))["ratings"]

async def star(pg, sel, n):
    await pg.click(f'{sel} .star[data-v="{n}"]')

async def test_rating(br, vp, name):
    """기사 별점: 다른 기기(이 기기에만 저장), 서아 기기(등록 실패·성공, 전송, 다시 누르면 바뀜), 준비 안 됨, 전송 실패, 두 호"""
    ASK = f"http://127.0.0.1:{ASKPORT}/ask"
    G = '.rate[data-rid2="hera"]'
    # (가) 친구 기기: 처음 누르면 확인 창 → '그냥 이 기기에만 저장'
    before = server_ratings()
    ctx, pg, errs = await new_page(br, vp, ask_url=ASK)
    await pg.goto(BASE + "#science"); await pg.wait_for_selector(G)
    await pg.evaluate(f"document.querySelector('{G}').scrollIntoView({{block:'center'}})")
    await star(pg, G, 3); await pg.wait_for_selector("#modal.on #seoaCode")
    t = await pg.inner_text("#sheet")
    ok(f"[{name}] 별을 처음 누르면 서아 확인 창", "서아만 Nova에 별점을 보낼 수 있어요" in t and "처음 한 번만" in t)
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_rate_modal.png"))
    await pg.click("#seoaLocal"); await pg.wait_for_timeout(150)
    on = await pg.eval_on_selector_all(f"{G} .star.on", "es => es.length"); rs = await pg.inner_text(f"{G} .rs")
    await star(pg, '.rate[data-rid2="potato"]', 5); await pg.wait_for_timeout(150)
    again = await pg.query_selector("#modal.on")
    ok(f"[{name}] 이 기기에만 저장: 별 칠해짐·다시 묻지 않음", on == 3 and "이 기기에 ★3" in rs and not again, rs)
    await pg.reload(); await pg.wait_for_selector(G)
    on = await pg.eval_on_selector_all(f"{G} .star.on", "es => es.length"); badge = await pg.query_selector(".seoa-b")
    srv = server_ratings()
    ok(f"[{name}] 친구 기기 별점은 기기에만(새로 고침 뒤 남음, 서버에 안 감, 서아 표시 없음)", on == 3 and not badge and srv == before, "서버 그대로" if srv == before else json.dumps(srv, ensure_ascii=False)[:80])
    ok(f"[{name}] 친구 기기 콘솔 오류 없음", not errs, "; ".join(errs[:3]))
    await ctx.close()
    # (나) 서아 기기: 틀린 암호 → 맞는 암호 → 전송, 다시 누르면 바뀜
    ctx, pg, errs = await new_page(br, vp, ask_url=ASK)
    await pg.goto(BASE + "#science"); await pg.wait_for_selector(G)
    await pg.evaluate(f"document.querySelector('{G}').scrollIntoView({{block:'center'}})")
    await star(pg, G, 4); await pg.wait_for_selector("#modal.on #seoaCode")
    await pg.fill("#seoaCode", "틀린암호"); await pg.click("#seoaOk"); await pg.wait_for_function("document.querySelector('#seoaMsg').textContent.includes('맞지')")
    m = await pg.inner_text("#seoaMsg")
    ok(f"[{name}] 틀린 암호 → '암호가 맞지 않아요'", "암호가 맞지 않아요" in m, m)
    await pg.fill("#seoaCode", SEOA_CODE); await pg.click("#seoaOk")
    await pg.wait_for_function("!document.querySelector('#modal.on')")
    await pg.wait_for_function("document.querySelector('.rate[data-rid2=\"hera\"] .rs').textContent.includes('보냈어요')")
    rs = await pg.inner_text(f"{G} .rs"); badge = await pg.inner_text("#a-hera > .title .seoa-b")
    tok = await pg.evaluate("JSON.parse(localStorage.getItem('nova-1')).seoa")
    srv = server_ratings()
    ok(f"[{name}] 맞는 암호 → 서아 기기 등록·별점 전송·제목 옆 '서아 별점 ★4'", tok.get("mode") == "seoa" and len(tok.get("token", "")) >= 32 and srv[CUR]["hera"]["stars"] == 4 and "★4" in badge, rs)
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_rate_article_end.png"))
    await star(pg, G, 2); await pg.wait_for_function("document.querySelector('.rate[data-rid2=\"hera\"] .rs').textContent.includes('★2') && document.querySelector('.rate[data-rid2=\"hera\"] .rs').textContent.includes('보냈어요')")
    srv = server_ratings(); badge = await pg.inner_text("#a-hera > .title .seoa-b")
    ok(f"[{name}] 다시 누르면 새 값(★2)으로 바뀜", srv[CUR]["hera"]["stars"] == 2 and "★2" in badge)
    # 추천 만화(한 편마다)·만화·사회
    await pg.click('.tab[data-s="comic"]'); await pg.wait_for_selector(".book .rate")
    bid = await pg.eval_on_selector(".book .rate", "e => e.dataset.rid2")
    await star(pg, f'.rate[data-rid2="{bid}"]', 5); await pg.wait_for_function(f"document.querySelector('.rate[data-rid2=\"{bid}\"] .rs').textContent.includes('보냈어요')")
    nb = await pg.eval_on_selector_all(".book .rate", "es => es.length")
    await pg.click('.tab[data-s="comic"]'); await pg.wait_for_selector('.rate[data-rid2="comic"]')
    await star(pg, '.rate[data-rid2="comic"]', 4); await pg.wait_for_function("document.querySelector('.rate[data-rid2=\"comic\"] .rs').textContent.includes('보냈어요')")
    srv = server_ratings()[CUR]
    ok(f"[{name}] 추천 만화마다·만화 별점 전송", nb == 2 and srv.get(bid, {}).get("stars") == 5 and srv.get("comic", {}).get("stars") == 4, f"추천 만화 칸 {nb}, {bid}")
    secs = {"society": ["society_a", "society_b"], "math": ["mapcolor", "tempgraph"], "economy": ["economy", "economy2"], "art": ["art", "art2"], "people": ["people_a", "people_b"], "mind": ["bouba"]}
    miss = []
    for sid, ids in secs.items():
        if not any(x["id"] == sid for x in D3["sections"]): continue
        await pg.click(f'.tab[data-s="{sid}"]'); await pg.wait_for_timeout(150)
        for i in ids:
            if i in D3["articles"] and not await pg.query_selector(f'.rate[data-rid2="{i}"]'): miss.append(i)
    nopsy = not await pg.query_selector('.rate[data-rid2="psytest"]')
    ok(f"[{name}] 사회·수학·경제·예술·심리 기사마다 별점 칸", not miss and nopsy, f"없음: {miss}")
    await pg.click('.tab[data-s="contents"]'); await pg.wait_for_selector(".toc-row")
    tb = await pg.eval_on_selector_all(".toc-row .seoa-b", "es => es.map(e => e.textContent)"); ss = await pg.inner_text("#seoaSet")
    ok(f"[{name}] 서아 기기 차례에 '서아 별점' 표시·설정 칸", "서아 별점 ★2" in tb and "서아 기기" in ss, json.dumps(tb, ensure_ascii=False))
    # 지난 호(제1호)도 별점 칸이 있고 호마다 따로 저장
    await pg.goto(BASE + "?d=2026-11-17#science"); await pg.wait_for_selector('.rate[data-rid2="voyager"]')
    on1 = await pg.query_selector_all('.rate .star.on')
    await star(pg, '.rate[data-rid2="voyager"]', 5); await pg.wait_for_function("document.querySelector('.rate[data-rid2=\"voyager\"] .rs').textContent.includes('보냈어요')")
    srv = server_ratings()
    ok(f"[{name}] 제1호에서도 별점(호마다 따로)", not on1 and srv["2026-11-17"]["voyager"]["stars"] == 5, "")
    # 보내기 실패해도 화면은 멀쩡
    await pg.route(f"http://127.0.0.1:{ASKPORT}/ask/rate", lambda r: r.abort())
    await star(pg, '.rate[data-rid2="voyager"]', 3); await pg.wait_for_function("document.querySelector('.rate[data-rid2=\"voyager\"] .rs').textContent.includes('못 보냈어요')")
    on = await pg.eval_on_selector_all('.rate[data-rid2="voyager"] .star.on', "es => es.length")
    ok(f"[{name}] 전송 실패해도 별은 기기에 남음", on == 3)
    ok(f"[{name}] 서아 기기 콘솔 오류 없음", not errs, "; ".join(errs[:3]))
    await ctx.close()
    # (다) 서버에 암호가 아직 없을 때
    ctx, pg, errs = await new_page(br, vp, ask_url=ASK)
    async def nr(route): await route.fulfill(status=503, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body='{"error":"not_ready"}')
    await pg.route(f"http://127.0.0.1:{ASKPORT}/ask/seoa/register", nr)
    await pg.goto(BASE + "#science"); await pg.wait_for_selector(G)
    await star(pg, G, 5); await pg.wait_for_selector("#modal.on #seoaCode")
    await pg.fill("#seoaCode", "아무거나"); await pg.click("#seoaOk")
    await pg.wait_for_function("document.querySelector('#seoaMsg') && document.querySelector('#seoaMsg').textContent.includes('준비 중')")
    m = await pg.inner_text("#seoaMsg"); await pg.wait_for_timeout(1900)
    closed = not await pg.query_selector("#modal.on"); on = await pg.eval_on_selector_all(f"{G} .star.on", "es => es.length")
    ok(f"[{name}] 서버 준비 전: '아직 준비 중이에요. 이 기기에만 저장할게요'", "아직 준비 중이에요. 이 기기에만 저장할게요" in m and closed and on == 5, m)
    await ctx.close()

def kst(s):   # "2026-11-21 10:00" (한국 시각) → 밀리초
    import datetime as _d
    return int(_d.datetime.strptime(s, "%Y-%m-%d %H:%M").replace(tzinfo=_d.timezone(_d.timedelta(hours=9))).timestamp() * 1000)

def fake_index(dates, base_arts):
    """가짜 호 목록: 날짜마다 제2호와 같은 기사 구성(업적 계산용). 마지막 호는 진짜 제2호 파일"""
    out = []
    for n, d in enumerate(dates, 1):
        out.append({"no": n, "date": d, "label": f"제{n}호", "dateText": d, "publishAt": d + "T22:00:00+09:00", "title": f"가짜 {n}호", "file": "2026-11-20.json", "arts": base_arts})
    out[-1]["date"] = "2026-11-20"; out[-1]["publishAt"] = "2026-11-20T22:00:00+09:00"
    return {"issues": out}

async def test_ach(br, vp, name):
    """업적: 도장 → 업적 알림, 업적 화면(요약·분류·잠금·진행 막대), 완독·제때 완독, 연속 4호 → 선물 상장, 끊기면 0, 숨은 업적, 두 호"""
    arts2 = next(x for x in IDX["issues"] if x["date"] == "2026-11-20")["arts"]   # (나)~(다) 연속·선물 시험은 제2호 기사 구성으로
    # (가) 처음 도장 → '첫 도장' 알림, 업적 화면
    ctx, pg, errs = await new_page(br, vp, clock=kst("2026-11-27 12:00"))
    await pg.goto(BASE + "?d=" + CUR + "#science"); await pg.wait_for_selector("#a-hera .endmark")
    need = await pg.eval_on_selector("#a-hera", "e => +e.dataset.need")
    await pg.evaluate("window.scrollTo(0, document.querySelector('#a-hera').offsetTop)"); await pg.clock.run_for(need * 1000 + 500)
    await pg.evaluate("document.querySelector('#a-hera .endmark').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(150)
    await pg.clock.run_for(1200); await pg.wait_for_timeout(200)
    await pg.wait_for_selector("#achToast.on", timeout=5000); t = await pg.inner_text("#achToast")
    got = await pg.evaluate("Object.keys(JSON.parse(localStorage.getItem('nova-1')).ach || {})")
    ok(f"[{name}] 첫 도장 → 업적 알림(화면 아래)", "첫 도장" in t and "st1" in got and "lg1" in got and "tab_science" in got, t.replace("\n", " "))
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_ach_toast.png"))
    await pg.click("#achBtn"); await pg.wait_for_selector("#achv.on .badge")
    n_todo = await pg.eval_on_selector_all("#achv .badge", "es => es.length"); got_in_todo = await pg.eval_on_selector_all("#achv .badge.got", "es => es.length")
    hid = await pg.eval_on_selector_all("#achv .badge.lock .bn", "es => es.filter(e => e.textContent === '???').length")
    data_vis = await pg.query_selector('#achv [data-aid="quiz_correct_20"]')
    bars = await pg.eval_on_selector_all("#achv .badge.lock .bnum", "es => es.length")
    sm = await pg.inner_text("#achv .achsum")
    ov = await pg.evaluate("Math.max(document.documentElement.scrollWidth, document.querySelector('#achv').scrollWidth) - innerWidth")
    await pg.click('[data-achview="hall"]'); await pg.wait_for_selector("#achv .badges.hall")
    ng = await pg.eval_on_selector_all("#achv .badge", "es => es.length"); lock_in_hall = await pg.eval_on_selector_all("#achv .badge.lock", "es => es.length")
    n = n_todo + ng
    await pg.click('[data-achview="todo"]'); await pg.wait_for_selector("#achv .badge.lock")
    ok(f"[{name}] 업적 화면: {n}개 = 도전 중 {n_todo} + 명예의 전당 {ng}, 숨은 업적 ???, 진행 막대, 요약", n == 60 and ng >= 3 and got_in_todo == 0 and lock_in_hall == 0 and hid >= 4 and bars > 20 and "모은 도장" in sm and "꾸준히" in sm, f"숨은 {hid}, 막대 {bars}, 넘침 {ov}px")
    ok(f"[{name}] 데이터 업적은 since(11/27 22:00) 전에는 안 보임", not data_vis)
    ok(f"[{name}] 업적 화면 가로 넘침 없음", ov <= 1, f"{ov}px")
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_ach_screen.png"))
    await pg.evaluate("document.querySelector('#achv').scrollTo(0, document.querySelector('.achcat:nth-of-type(4)') ? document.querySelector('.achcat:nth-of-type(4)').offsetTop : 600)"); await pg.wait_for_timeout(100)
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_ach_screen2.png"))
    await pg.click("#achClose")
    # 표지·차례 단추
    await pg.click('.tab[data-s="cover"]'); await pg.wait_for_timeout(150)
    b1 = await visible(pg, ".c-foot [data-ach]"); b2 = await visible(pg, ".c-top [data-ach]")
    await pg.click('.tab[data-s="contents"]'); await pg.wait_for_selector(".achbox [data-ach]")
    ok(f"[{name}] '업적' 단추: 표지 위·아래, 제호, 차례", b1 and b2, f"{b1} {b2}")
    ov = await overflow(pg); ok(f"[{name}] 업적 단추가 있어도 가로 넘침 없음(표지·차례)", ov <= 1, f"{ov}px")
    ok(f"[{name}] 업적 (가) 콘솔 오류 없음", not errs, "; ".join(errs[:3]))
    await ctx.close()
    # (나) 연속 4호 제때 완독 → 선물 상장(가짜 날짜 4호: 11/02 · 11/06 · 11/13 · 11/20)
    dates = ["2026-10-30", "2026-11-06", "2026-11-13", "2026-11-20"]
    read = {}
    for d in dates:
        for i in arts2: read[f"{d}:{i}"] = kst(d.replace("-", "-") + " 22:00") + 3600_000 * 20   # 공개 다음 날 저녁
    ctx, pg, errs = await new_page(br, vp, idx=fake_index(dates, arts2), ls={"read": read})
    await pg.goto(BASE); await pg.wait_for_selector("#cert.on .cert", timeout=8000)
    ct = await pg.inner_text("#cert"); st = await pg.evaluate("JSON.parse(localStorage.getItem('nova-1'))")
    ok(f"[{name}] 연속 4호 제때 완독 → '부모님께 선물 받기'·상장(날짜·확인 번호)", "네 번의 Nova를 한 번도 빠짐없이 다 읽었어요" in ct and "부모님께 보여 드리고" in ct and "확인 번호" in ct and "NOVA-" in ct and "1번째 선물" in ct and "sk4" in st["ach"] and len(st["gifts"]) == 1, ct.replace("\n", " ")[:120])
    await pg.wait_for_timeout(400); await pg.screenshot(path=os.path.join(SHOT, f"{name}_ach_gift.png"))
    ov = await overflow(pg); ok(f"[{name}] 상장 화면 가로 넘침 없음", ov <= 1, f"{ov}px")
    await pg.click("#certClose"); await pg.click('.tab[data-s="contents"]'); await pg.wait_for_selector(".achbox")
    sm = await pg.inner_text(".achbox")
    ok(f"[{name}] 요약: 꾸준히 4주, 받은 선물 1", "4주" in sm.replace("\n", "") and "받은 선물" in sm, sm.replace("\n", " "))
    await pg.reload(); await pg.wait_for_selector(".tab"); await pg.wait_for_timeout(1200)
    again = await pg.query_selector("#cert.on")
    ok(f"[{name}] 같은 선물은 한 번만 알림(새로 고침해도 다시 안 뜸)", not again)
    ok(f"[{name}] 업적 (나) 콘솔 오류 없음", not errs, "; ".join(errs[:3]))
    await ctx.close()
    # (다) 8호 연속이면 두 번째 선물, 그 뒤 한 호를 놓치면 연속 0(받은 업적·선물은 남음)
    d8 = ["2026-09-04", "2026-09-11", "2026-09-18", "2026-09-25", "2026-10-02", "2026-10-09", "2026-10-16", "2026-10-23", "2026-10-30", "2026-11-20"]
    read = {}
    for d in d8[:8]:
        for i in arts2: read[f"{d}:{i}"] = kst(d + " 22:00") + 3600_000 * 30
    for i in list(arts2)[:3]: read[f"2026-10-30:{i}"] = kst("2026-10-30 22:00") + 3600_000   # 10/30 호는 일부만 → 7일이 지나 연속이 끊김
    ctx, pg, errs = await new_page(br, vp, idx=fake_index(d8, arts2), ls={"read": read})
    await pg.goto(BASE + "#contents"); await pg.wait_for_selector(".achbox"); await pg.wait_for_timeout(1500)
    st = await pg.evaluate("JSON.parse(localStorage.getItem('nova-1'))"); sm = await pg.inner_text(".achbox")
    gifts = st.get("gifts", [])
    ok(f"[{name}] 8호 연속 → 선물 2번(4호마다), 끊긴 뒤 지금 연속 0주, 업적은 남음", len(gifts) == 2 and gifts[1]["run"] == 8 and "0주" in sm.replace("\n", "") and "sk8" in st["ach"] and "sk4" in st["ach"], f"선물 {len(gifts)}, " + sm.replace("\n", " "))
    if await pg.query_selector("#cert.on"): await pg.click("#certClose")
    await pg.click("#achBtn"); await pg.wait_for_selector("#achv.on"); await pg.click('[data-achview="hall"]'); await pg.wait_for_selector("#achv.on .giftrow")
    ng = await pg.eval_on_selector_all("#achv .giftrow", "es => es.length")
    await pg.click("#achv .giftrow >> nth=1"); await pg.wait_for_selector("#cert.on"); ct = await pg.inner_text("#cert")
    ok(f"[{name}] 업적 화면에서 지난 선물 상장 다시 보기", ng == 2 and "2번째 선물" in ct, f"선물 줄 {ng}")
    ok(f"[{name}] 업적 (다) 콘솔 오류 없음", not errs, "; ".join(errs[:3]))
    await ctx.close()
    # (라) 숨은 업적: 밤 9시 넘어 읽기, 주말 아침, 공개 첫날 / 지난 호 여행자 / 제1호에서도 업적 화면
    read = {"2026-11-20:gorilla": kst("2026-11-21 21:30"), "2026-11-20:merger": kst("2026-11-22 08:10"), "2026-11-20:society_a": kst("2026-11-20 23:00"),
            "2026-11-17:voyager": kst("2026-11-21 10:00")}
    real = json.loads(json.dumps(IDX))   # 공개 시각을 진짜 값으로(첫날 독자 계산)
    for x in real["issues"]: x["publishAt"] = {"2026-11-17": "2026-11-17T20:00:00+09:00", "2026-11-20": "2026-11-20T22:00:00+09:00"}.get(x["date"], x["publishAt"])
    ctx, pg, errs = await new_page(br, vp, tz="Asia/Seoul", ls={"read": read}, idx=real)
    await pg.goto(BASE + "?d=2026-11-17#contents"); await pg.wait_for_selector(".achbox"); await pg.wait_for_timeout(1500)
    st = await pg.evaluate("JSON.parse(localStorage.getItem('nova-1')).ach")
    await pg.click(".achbox [data-ach]"); await pg.wait_for_selector("#achv.on"); await pg.click('[data-achview="hall"]'); await pg.wait_for_selector("#achv .badges.hall")
    names = await pg.eval_on_selector_all('#achv .badge.got[data-aid^="hd_"] .bn', "es => es.map(e => e.textContent)")
    ok(f"[{name}] 숨은 업적(달빛 한 편·주말 아침 신문·첫날 독자) 달성 뒤 이름이 보임", all(k in st for k in ("hd_night", "hd_wkm", "hd_first")) and "달빛 한 편" in names, json.dumps(names, ensure_ascii=False))
    ok(f"[{name}] 지난 호 여행자(새 호가 나온 뒤 제1호 읽기)·제1호에서도 업적 화면", "past1" in st and "iss3" not in st, "")
    ok(f"[{name}] 업적 (라) 콘솔 오류 없음", not errs, "; ".join(errs[:3]))
    await ctx.close()

async def test_ach_data(br, vp, name):
    """데이터 업적(editions/achievements.json): since 뒤 보임·'새 업적' 띠지, 퀴즈 정답 누적(quizCorrect)으로 달성, 명예의 전당, 업적 단추 숫자"""
    AD = json.load(open(os.path.join(SITE, "editions", "achievements.json"), encoding="utf-8"))["achievements"]
    import datetime as _d
    ctx, pg, errs = await new_page(br, vp, ls={"cnt": {"quizCorrect": 19}, "read": {"2026-11-20:gorilla": kst("2026-11-21 10:00")}})
    await pg.clock.install(time=_d.datetime(2026, 11, 28, 10, 0, tzinfo=_d.timezone(_d.timedelta(hours=9))))
    await pg.goto(BASE + "?d=2026-11-20#quiz"); await pg.wait_for_selector("[data-type]")   # 제3호는 퀴즈를 뺐으니 제2호 퀴즈로(2026-12-02)
    await pg.clock.run_for(1500)
    await pg.click("#achBtn"); await pg.wait_for_selector("#achv.on .badge")
    vis = await pg.eval_on_selector_all("#achv .badge[data-aid]", "es => es.map(e => e.dataset.aid)")
    newtag = await pg.eval_on_selector_all("#achv .badge .newach", "es => es.length")
    total = len(vis) + len(await pg.evaluate("Object.keys(JSON.parse(localStorage.getItem('nova-1')).ach || {})"))
    ADv = [a for a in AD if a.get("since", "") <= "2026-11-28T10:00:00+09:00"]   # 시험 시계(11/28 10시)보다 since가 늦은 업적(12/2 소크라테스)은 아직 안 보여요
    ok(f"[{name}] since가 지나면 데이터 업적 {len(ADv)}개가 보이고(늦은 since {len(AD) - len(ADv)}개는 숨음) '새 업적' 띠지", all(a["id"] in vis for a in ADv) and not any(a["id"] in vis for a in AD if a not in ADv) and newtag >= len(ADv) and total == 60 + len(ADv), f"보이는 것 {len(vis)}, 띠지 {newtag}, 전체 {total}")
    await pg.evaluate("document.querySelector('[data-aid=\"quiz_correct_20\"]').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(100)
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_ach_new.png"))
    prog = await pg.inner_text('[data-aid="quiz_correct_20"] .bnum')
    await pg.click("#achClose")
    # 퀴즈 '쉬움'을 모두 맞혀 정답 19 → 30개
    await pg.click('[data-type="news"]'); await pg.click('[data-l="쉬움"]')
    QE = json.load(open(os.path.join(SITE, "editions", "2026-11-20.json"), encoding="utf-8"))["newsQuiz"]["쉬움"]
    for q in QE:
        await pg.click(f'#quizBox [data-a="{q["answer"]}"]'); await pg.click("#nx")
    await pg.clock.run_for(800)
    st = await pg.evaluate("JSON.parse(localStorage.getItem('nova-1'))")
    ok(f"[{name}] quizCorrect 누적(19 → {st['cnt'].get('quizCorrect')})으로 '정답 스무 고개' 달성", st["cnt"].get("quizCorrect") == 19 + len(QE) and "quiz_correct_20" in st["ach"] and "quiz_correct_50" not in st["ach"] and prog.strip() == "19 / 20", f"진행 {prog.strip()}")
    await pg.clock.run_for(3000)
    cnt = await pg.eval_on_selector("#achBtn .achn", "e => +e.textContent")
    ok(f"[{name}] 업적 단추 옆 달성 개수", cnt == len(st["ach"]), f"{cnt} / {len(st['ach'])}")
    await pg.click("#achBtn"); await pg.wait_for_selector("#achv.on"); await pg.click('[data-achview="hall"]'); await pg.wait_for_selector("#achv .badges.hall")
    hall = await pg.eval_on_selector_all("#achv .badges.hall .badge", "es => es.map(e => [e.dataset.aid, e.classList.contains('got')])")
    todo_has = None
    hc = await pg.inner_text("#achv .hallcount")
    ok(f"[{name}] 명예의 전당: 달성한 것만({len(hall)}개), 분류별 개수", len(hall) == len(st["ach"]) and all(g for _, g in hall) and "두뇌 놀이" in hc, hc.replace("\n", " ")[:80])
    ov = await pg.evaluate("Math.max(document.documentElement.scrollWidth, document.querySelector('#achv').scrollWidth) - innerWidth")
    ok(f"[{name}] 명예의 전당 가로 넘침 없음", ov <= 1, f"{ov}px")
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_ach_hall.png"))
    await pg.click('[data-achview="todo"]'); await pg.wait_for_selector("#achv .badge")
    got_in_todo = await pg.eval_on_selector_all("#achv .badge.got", "es => es.length")
    ok(f"[{name}] 도전 중인 업적에는 달성한 것이 없음", got_in_todo == 0)
    ok(f"[{name}] 데이터 업적 콘솔 오류 없음", not errs, "; ".join(errs[:3]))
    await ctx.close()

async def test_inline(br):
    ctx = await br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2); pg = await ctx.new_page()
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    await pg.route("https://**/*", lambda r: r.abort())
    await pg.goto("file://" + os.path.join(B, "out5", "index.html")); await pg.wait_for_selector(".tab")
    worst = 0
    for s in [x["id"] for x in D3["sections"]]:
        await pg.click(f'.tab[data-s="{s}"]'); await pg.wait_for_timeout(150); worst = max(worst, await overflow(pg))
    await pg.click('.tab[data-s="art"]'); await pg.wait_for_timeout(300)
    n = await pg.eval_on_selector_all(".artimg img", "es => es.filter(i => i.src.startsWith('data:')).length")
    ok("[아티팩트 한 파일] 모든 탭·그림 내장·오류 없음", worst <= 1 and n == 2 and not errs, f"넘침 {worst}px, 작품 {n}, 오류 {errs[:2]}")
    await pg.click('.tab[data-s="math"]'); await pg.wait_for_timeout(300)
    sims = await pg.evaluate("[!!document.querySelector('#mapSim'), !!document.querySelector('#tempSim'), Object.keys(window.__NOVA_SIMS__ || {}).length]")
    await pg.click('#mapSim #mcSvg [data-r="0"]'); st = await pg.inner_text("#mcStat")
    await pg.click("#tgSteep"); m = await pg.inner_text("#tgMsg")
    ok("[아티팩트 한 파일] 시뮬레이터(eval 없이 내장 스크립트)", sims == [True, True, 2] and "칠한 나라 1/" in st and "내려갔어요" in m, f"{sims} {st}")
    await pg.click('.tab[data-s="cover"]'); await pg.wait_for_timeout(200); await pg.screenshot(path=os.path.join(SHOT, "inline_phone_cover.png"))
    await ctx.close()

async def test_stampbook(br, vp, name):
    """도장판: 맨 뒤 탭, 달 고르기, 호마다 카드와 기사 수만큼 칸, 읽음/아직 도장, 100점 환산 채점, 칸 눌러 기사로 가기"""
    arts1 = next(x for x in IDX["issues"] if x["date"] == "2026-11-17")["arts"]; arts2 = next(x for x in IDX["issues"] if x["date"] == "2026-11-20")["arts"]; arts3 = next(x for x in IDX["issues"] if x["date"] == CUR)["arts"]
    ok(f"[{name}] 도장판: index.json 기사 요약에 제목(t)", all(a.get("t") for a in list(arts1.values()) + list(arts2.values()) + list(arts3.values())))
    t0 = kst("2026-11-21 10:00")
    ls = {"read": {CUR + ":hera": t0, CUR + ":potato": t0, "2026-11-20:gorilla": t0, "2026-11-17:voyager": t0}}
    ctx, pg, errs = await new_page(br, vp, ls=ls)
    await pg.goto(BASE + "#stampbook"); await pg.wait_for_selector("#sbBox .sb-card")
    tabs = await pg.eval_on_selector_all(".tab", "es => es.map(e => e.dataset.s)")
    ok(f"[{name}] 도장판: 맨 뒤 탭", tabs[-1] == "stampbook" and (await pg.inner_text('.tab[data-s="stampbook"]')).strip() == "도장판", ",".join(tabs[-3:]))
    n_card = await pg.eval_on_selector_all(".sb-card:not(.soon)", "es => es.length"); n_soon = await pg.eval_on_selector_all(".sb-card.soon", "es => es.length")
    n_cell = await pg.eval_on_selector_all(".sb-cell", "es => es.length"); n_on = await pg.eval_on_selector_all(".sb-cell.on", "es => es.length")
    ok(f"[{name}] 도장판: 11월 카드(호마다 한 장)와 칸 수", n_card == 3 and n_cell == len(arts1) + len(arts2) + len(arts3) and n_on == 4, f"카드 {n_card}, 다음 호 자리 {n_soon}, 칸 {n_cell}, 도장 {n_on}")
    first = await pg.eval_on_selector(".sb-card .no", "e => e.textContent")
    ok(f"[{name}] 도장판: 오래된 호부터", first.startswith("제1호"), first)
    want = round(4 / (len(arts1) + len(arts2) + len(arts3)) * 100)
    lab = await pg.eval_on_selector(".sb-pen", "e => e.getAttribute('aria-label')"); head = await pg.inner_text(".sb-score")
    ok(f"[{name}] 도장판: 100점 환산 점수", lab.startswith(f"{want}점") and f"{len(arts1) + len(arts2) + len(arts3)}편 가운데 4편" in head, lab + " | " + head[:60])
    ok(f"[{name}] 도장판: 아직 안 읽은 칸은 '아직' 도장", await pg.eval_on_selector_all(".sb-cell:not(.on) svg text", "es => es.some(t => t.textContent === '아직')"))
    ov = await overflow(pg); ok(f"[{name}] 도장판 가로 넘침 없음", ov <= 1, f"{ov}px")
    await pg.wait_for_timeout(1500); await pg.screenshot(path=os.path.join(SHOT, f"{name}_stampbook.png"), full_page=True)
    await pg.click("#sbMonth"); await pg.wait_for_timeout(150)
    pick = await pg.eval_on_selector("#sbPick", "e => getComputedStyle(e).display !== 'none' ? e.innerText : ''")
    ok(f"[{name}] 도장판: 달 고르기(2026.11)", "2026.11" in pick, pick.replace("\n", " ")[:40])
    await pg.click('[data-sbm="2026-11"]'); await pg.wait_for_timeout(150)
    await pg.click('.sb-cell[data-sbd="' + CUR + '"][data-sbi="hera"]'); await pg.wait_for_selector("#sbGo")
    pop = await pg.inner_text(".sb-pop")
    ok(f"[{name}] 도장판: 칸 누르면 제목·도장 날짜", "헤라" in pop and "도장을 받았어요" in pop, pop[:60])
    await pg.click("#sbGo"); await pg.wait_for_timeout(300)
    on = await pg.eval_on_selector(".tab.on", "e => e.dataset.s")
    ok(f"[{name}] 도장판: '읽으러 가기' → 그 기사 탭", on == "science", on)
    await pg.click('.tab[data-s="stampbook"]'); await pg.wait_for_selector(".sb-card")
    await pg.click('.sb-cell[data-sbd="2026-11-17"][data-sbi="leonid"]'); await pg.wait_for_selector("#sbGo")
    await pg.click("#sbGo"); await pg.wait_for_url("**?d=2026-11-17#science/leonid"); await pg.wait_for_selector(".tab.on"); await pg.wait_for_timeout(400)
    lbl = await pg.eval_on_selector(".dateline b", "e => e.textContent"); on = await pg.eval_on_selector(".tab.on", "e => e.dataset.s")
    ok(f"[{name}] 도장판: 지난 호 칸 → 그 호의 기사로", "제1호" in lbl and on == "science", lbl + " " + on)
    ok(f"[{name}] 도장판 콘솔 오류 없음", not errs, "; ".join(errs[:3]))
    await ctx.close()
    # 모두 읽으면 100점과 완독 도장, 지난 달로 넘기기
    fi = fake_index(["2026-10-30", "2026-11-20"], arts2)
    ls2 = {"read": {f"{d}:{i}": t0 for d in ("2026-10-30", "2026-11-20") for i in arts2}}
    ctx, pg, errs = await new_page(br, vp, idx=fi, ls=ls2)
    await pg.goto(BASE + "#stampbook"); await pg.wait_for_selector("#sbBox .sb-card")
    lab = await pg.eval_on_selector(".sb-pen", "e => e.getAttribute('aria-label')"); seals = await pg.eval_on_selector_all(".sb-done", "es => es.length")
    ok(f"[{name}] 도장판: 모두 읽으면 100점·완독 도장", lab.startswith("100점") and seals == 1, f"{lab}, 완독 {seals}")
    await pg.wait_for_timeout(1500); await pg.screenshot(path=os.path.join(SHOT, f"{name}_stampbook_100.png"), full_page=False)
    await pg.click('[data-sbstep="-1"]'); await pg.wait_for_timeout(200)
    m = await pg.inner_text("#sbMonth"); nc = await pg.eval_on_selector_all(".sb-card:not(.soon)", "es => es.length"); ns = await pg.eval_on_selector_all(".sb-card.soon", "es => es.length")
    ok(f"[{name}] 도장판: 이전 달(2026년 10월)", m.strip() == "2026년 10월" and nc == 1 and ns == 0, f"{m} 카드 {nc} 자리 {ns}")
    ok(f"[{name}] 도장판(100점) 콘솔 오류 없음", not errs, "; ".join(errs[:3]))
    await ctx.close()

async def test_sbpic(br, vp, name):
    """도장판 캐릭터 바꾸기: 사진함(휴대폰은 카메라 단추도) → 끌어 맞추기·크기 → 저장(이 기기) → 다시 열어도 그대로 → 원래 캐릭터로"""
    from PIL import Image as _I
    pth = os.path.join(SHOT, "sbpic_in.png")
    im = _I.new("RGB", (900, 600), (31, 58, 95)); im.paste((242, 166, 94), (300, 100, 600, 500)); im.save(pth)
    phone = vp["width"] < 500
    ctx, pg, errs = await new_page(br, vp, touch=phone)
    await pg.goto(BASE + "#stampbook"); await pg.wait_for_selector("#sbBox .sb-card")
    await pg.click("#sbPicBtn"); await pg.wait_for_selector("#sbpCv")
    cam = await pg.evaluate("(() => { const c = document.querySelector('#sbpCam'); return c ? c.getAttribute('capture') + '|' + c.accept : ''; })()")
    ok(f"[{name}] 캐릭터: 사진함 단추" + (", 카메라 단추(capture)" if phone else ""), await pg.locator("#sbpFile").count() == 1 and (cam == "environment|image/*" if phone else cam == ""), cam)
    await pg.set_input_files("#sbpFile", pth); await pg.wait_for_function("!document.querySelector('#sbpSave').disabled")
    box = await pg.locator("#sbpCv").bounding_box()
    await pg.mouse.move(box["x"] + 100, box["y"] + 100); await pg.mouse.down(); await pg.mouse.move(box["x"] + 60, box["y"] + 100); await pg.mouse.up()
    await pg.fill("#sbpZoom", "1.5"); await pg.dispatch_event("#sbpZoom", "input")
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_sbpic_modal.png"))
    await pg.click("#sbpSave"); await pg.wait_for_timeout(300)
    n = await pg.eval_on_selector_all(".sb-card .mas img", "es => es.filter(i => i.src.startsWith('data:image/jpeg') && i.naturalWidth === 256).length")
    nc = await pg.eval_on_selector_all(".sb-card", "es => es.length")
    sz = await pg.evaluate("(JSON.parse(localStorage.getItem('nova-1')).sbPic || {src: ''}).src.length")
    ok(f"[{name}] 캐릭터: 모든 카드에 바뀐 사진, 기기에 저장", n == nc and 1000 < sz < 80000, f"사진 {n}/{nc}, {sz}자")
    await pg.reload(); await pg.wait_for_selector("#sbBox .sb-card")
    n2 = await pg.eval_on_selector_all(".sb-card .mas img", "es => es.length")
    ok(f"[{name}] 캐릭터: 다시 열어도 그대로", n2 == nc, str(n2))
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_sbpic_after.png"))
    await pg.click(".sb-card .mas"); await pg.wait_for_selector("#sbpReset"); await pg.click("#sbpReset"); await pg.wait_for_timeout(200)
    n3 = await pg.eval_on_selector_all(".sb-card .mas svg", "es => es.length"); has = await pg.evaluate("'sbPic' in JSON.parse(localStorage.getItem('nova-1'))")
    ok(f"[{name}] 캐릭터: 원래 캐릭터로 되돌리기", n3 == nc and not has, f"{n3}/{nc}")
    ov = await overflow(pg); ok(f"[{name}] 캐릭터 바꾸기 뒤 가로 넘침 없음", ov <= 1, f"{ov}px")
    ok(f"[{name}] 캐릭터 바꾸기 콘솔 오류 없음", not errs, "; ".join(errs[:3]))
    await ctx.close()

async def test_version(br, vp, name):
    """버전 표시: 맨 아래에 호·버전(조립 시각), 지난 호는 화면 버전, 새 화면 버전이 올라오면 '새로고침' 단추"""
    ver = json.load(open(os.path.join(SITE, "editions", CUR + ".json"), encoding="utf-8")).get("build", "")
    ctx, pg, errs = await new_page(br, vp)
    await pg.goto(BASE); await pg.wait_for_selector("#verBar b")
    v = await pg.inner_text("#verBar")
    ok(f"[{name}] 버전: 맨 아래 '제3호 · 버전'", ver and "제3호" in v and f"버전 {ver}" in v, v)
    await pg.click('.tab[data-s="science"]'); await pg.wait_for_timeout(200)
    vis = await pg.evaluate("(() => { const r = document.querySelector('#verBar').getBoundingClientRect(); return r.height > 10 && document.querySelector('#page').getBoundingClientRect().bottom <= r.top + 1; })()")
    ok(f"[{name}] 버전: 기사 쪽 맨 아래에 보임", vis)
    await pg.goto(BASE + "?d=2026-11-17"); await pg.wait_for_selector("#verBar b")
    v1 = await pg.inner_text("#verBar")
    ok(f"[{name}] 버전: 제1호는 화면 버전", "제1호" in v1 and f"버전 {ver}" in v1, v1)
    ok(f"[{name}] 버전 콘솔 오류 없음", not errs, "; ".join(errs[:3]))
    await ctx.close()
    ctx, pg, errs = await new_page(br, vp)
    async def newer(route): await route.fulfill(status=200, content_type="text/html", body='<script>window.NOVA_HTML_BUILD = "2099.01.01-0000";</script>')
    await pg.route("**/?v=*", newer)
    await pg.goto(BASE); await pg.wait_for_selector("#verBar b")
    try: await pg.wait_for_selector("#verNew", timeout=6000); got = await pg.inner_text("#verNew")
    except Exception: got = ""
    ok(f"[{name}] 버전: 새 버전이 올라오면 새로고침 단추", "2099.01.01-0000" in got, got)
    await ctx.close()

async def test_mascot(br, vp, name):
    # 마스코트(2026-11-27): 보임·질문 단추와 안 겹침, 메뉴 → 탭 이동, 다섯 친구 고르기(새로 고침 뒤에도), 잠깐 숨기기·부르기, 다 읽으면 날아가 도장
    ctx, pg, errs = await new_page(br, vp, clock=True)
    await pg.goto(BASE + "?d=" + CUR + "#science"); await pg.wait_for_selector("#mascot .msc-btn svg")
    vis = await pg.eval_on_selector("#mascot", "e => !e.classList.contains('off') && e.getBoundingClientRect().width > 40")
    ok(f"[{name}] 마스코트: 처음엔 노바가 보임", vis and (await pg.get_attribute("#mascot", "data-ch")) == "nova")
    ov = await pg.evaluate("(() => { const a = document.querySelector('#mascot').getBoundingClientRect(), b = document.querySelector('#askBtn').getBoundingClientRect(); return !(a.bottom <= b.top || a.top >= b.bottom || a.right <= b.left || a.left >= b.right); })()")
    ok(f"[{name}] 마스코트: 질문 단추와 안 겹침", not ov)
    await pg.click("#mscBtn"); await pg.wait_for_selector("#mscMenu.on")
    n = await pg.eval_on_selector_all("#mscMenu [data-mgo]", "l => l.length")
    ok(f"[{name}] 마스코트 메뉴: 모든 탭 단추", n == len(D3["sections"]) + 1, f"{n}개")
    inview = await pg.eval_on_selector("#mscMenu", "e => { const r = e.getBoundingClientRect(); return r.top >= 0 && r.left >= 0 && r.right <= innerWidth && r.bottom <= innerHeight; }")
    ok(f"[{name}] 마스코트 메뉴: 화면 안에 들어옴", inview)
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_mascot_menu.png"))
    await pg.click('#mscMenu [data-mgo="math"]'); await pg.wait_for_timeout(100)
    on = await pg.eval_on_selector(".tab.on", "e => e.dataset.s")
    ok(f"[{name}] 마스코트 메뉴 → 수학 탭으로", on == "math" and not await pg.eval_on_selector("#mscMenu", "e => e.classList.contains('on')"), on)
    await pg.click("#mscBtn"); await pg.click("#mscMenu [data-mnext]"); await pg.wait_for_timeout(100)
    ok(f"[{name}] 마스코트 메뉴: 안 읽은 기사로 가기", (await pg.eval_on_selector(".tab.on", "e => e.dataset.s")) == "math")
    await pg.click("#mscBtn"); await pg.click("#mscMenu [data-mpick]")
    k = await pg.eval_on_selector_all("#mscMenu .mp", "l => l.length")
    ok(f"[{name}] 마스코트: 열세 친구 가운데 고르기", k == 13, f"{k}명")
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_mascot_pick.png"))
    await pg.click('#mscMenu [data-mch="peng"]'); await pg.wait_for_timeout(50)
    ok(f"[{name}] 마스코트: 펭으로 바뀜", (await pg.get_attribute("#mascot", "data-ch")) == "peng")
    await pg.reload(); await pg.wait_for_selector("#mascot .msc-btn svg")
    ok(f"[{name}] 마스코트: 새로 고침 뒤에도 펭", (await pg.get_attribute("#mascot", "data-ch")) == "peng")
    await pg.click("#mscBtn"); await pg.click("#mscMenu [data-mhide]"); await pg.click('#mscMenu [data-mh="10"]')
    await pg.clock.run_for(1500); await pg.wait_for_timeout(100)
    off = await pg.eval_on_selector("#mascot", "e => e.classList.contains('off')")
    pk = await pg.eval_on_selector("#mscPeek", "e => e.classList.contains('on') && e.getBoundingClientRect().width > 20")
    ok(f"[{name}] 마스코트: 10분 숨기기 → 숨고 '부르기'만", off and pk)
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_mascot_hidden.png"))
    await pg.reload(); await pg.wait_for_selector("#mascot")
    ok(f"[{name}] 마스코트: 새로 고침해도 숨어 있음", await pg.eval_on_selector("#mascot", "e => e.classList.contains('off')"))
    await pg.clock.run_for(10 * 60 * 1000 + 2000); await pg.wait_for_timeout(100)
    ok(f"[{name}] 마스코트: 10분 지나면 다시 나옴", not await pg.eval_on_selector("#mascot", "e => e.classList.contains('off')"))
    await pg.click("#mscBtn"); await pg.click("#mscMenu [data-mhide]"); await pg.click('#mscMenu [data-mh="day"]')
    await pg.clock.run_for(1500); await pg.click("#mscPeek"); await pg.wait_for_timeout(50)
    ok(f"[{name}] 마스코트: '오늘은 그만' 뒤 부르기로 바로 돌아옴", not await pg.eval_on_selector("#mascot", "e => e.classList.contains('off')"))
    # 다 읽으면 날아가 도장
    await pg.click('.tab[data-s="science"]'); await pg.wait_for_selector("#a-hera .endmark")
    need = await pg.eval_on_selector("#a-hera", "e => +e.dataset.need")
    await pg.evaluate("window.scrollTo(0, document.querySelector('#a-hera').offsetTop)")
    await pg.clock.run_for(need * 1000 + 500); await pg.wait_for_timeout(100)
    await pg.evaluate("document.querySelector('#a-hera .endmark').scrollIntoView({block:'center'})")
    await pg.wait_for_timeout(150); await pg.clock.run_for(900); await pg.wait_for_timeout(100)
    fly = await pg.eval_on_selector("#mascot", "e => e.classList.contains('fly')")
    wait = await pg.eval_on_selector("#a-hera .endmark .rstamp.press", "e => e.classList.contains('mwait')")
    ok(f"[{name}] 마스코트: 다 읽으면 기사 끝으로 날아감(도장은 아직)", fly and wait)
    await pg.clock.run_for(500); await pg.wait_for_timeout(250)
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_mascot_stamp.png"))
    shown = await pg.eval_on_selector("#a-hera .endmark .rstamp.press", "e => !e.classList.contains('mwait')")
    near = await pg.evaluate("(() => { const a = document.querySelector('#mascot .msc-prop').getBoundingClientRect(), b = document.querySelector('#a-hera .endmark .rstamp.press').getBoundingClientRect(); return Math.hypot((a.left+a.width/2)-(b.left+b.width/2), a.bottom-(b.top+b.height/2)); })()")
    ok(f"[{name}] 마스코트: 쾅 찍으면 도장이 나타나고 도장 자리 가까이", shown and near < 60, f"거리 {near:.0f}px")
    await pg.clock.run_for(2500); await pg.wait_for_timeout(700)
    back = await pg.eval_on_selector("#mascot", "e => !e.classList.contains('fly')")
    ok(f"[{name}] 마스코트: 도장 찍고 제자리로", back)
    ok(f"[{name}] 마스코트: 가로 넘침 없음", await overflow(pg) <= 0)
    ok(f"[{name}] 마스코트: 콘솔 오류 없음", not errs, "; ".join(errs[:3]))
    await pg.goto(BASE); await pg.wait_for_selector("#mascot .msc-btn svg"); await pg.wait_for_timeout(300)
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_mascot_cover.png"))
    await ctx.close()

async def test_mascot_move(br, vp, name):
    # 마스코트 움직임(2026-11-27): 잡지 위로 폴짝 → 애교 → 제자리, 바닥 산책, 애교, 읽는 중(화면 내림)엔 바로 제자리, GPT 그림이 있으면 그림으로
    ctx, pg, errs = await new_page(br, vp, clock=True)
    await pg.goto(BASE + "?d=" + CUR + "#science"); await pg.wait_for_selector("#mascot .msc-btn svg")
    await pg.evaluate("window.NOVA_MSC_CALM = true")   # 시험 중에는 저절로 돌아다니기를 끄고, 움직임을 하나씩 불러 확인
    await pg.clock.run_for(20000); await pg.wait_for_timeout(400)
    P = "JSON.parse(JSON.stringify(window.__NOVA_MSC__.pos()))"
    p0 = await pg.evaluate(P)
    ok(f"[{name}] 마스코트 움직임: 인사 뒤 제자리(질문 단추 옆 바닥)", abs(p0["x"] - p0["home"]["x"]) < 4 and abs(p0["y"] - p0["home"]["y"]) < 4, str(p0))
    await pg.evaluate("void window.__NOVA_MSC__.wander('perch', {home: true})"); await pg.clock.run_for(1100); await pg.wait_for_timeout(900)
    p1 = await pg.evaluate(P)
    ok(f"[{name}] 마스코트 움직임: 제목·그림 위로 폴짝 올라감", p1["y"] < p0["y"] - 60, f"{p0['y']:.0f} → {p1['y']:.0f}")
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_mascot_perch.png"))
    await pg.clock.run_for(2600); await pg.wait_for_timeout(200)
    cls = await pg.get_attribute("#mascot", "class")
    await pg.clock.run_for(30000); await pg.wait_for_timeout(3500)
    p2 = await pg.evaluate(P)
    ok(f"[{name}] 마스코트 움직임: 놀다가 제자리로 돌아옴", abs(p2["x"] - p2["home"]["x"]) < 4 and abs(p2["y"] - p2["home"]["y"]) < 4 and not p2["busy"], str(p2))
    await pg.evaluate("void window.__NOVA_MSC__.wander('walk', {home: true})"); await pg.clock.run_for(150); await pg.wait_for_timeout(100)
    _c, _p = await pg.get_attribute("#mascot", "class"), await pg.get_attribute("#mascot", "data-pose")
    ok(f"[{name}] 마스코트 움직임: 바닥을 따라 걸음", "walk" in _c.split() and _p == "walk", f"{_c} / {_p} / {await pg.evaluate(P)}")
    await pg.clock.run_for(30000); await pg.wait_for_timeout(3500)
    await pg.evaluate("void window.__NOVA_MSC__.wander('aegyo', {home: true})"); await pg.clock.run_for(400); await pg.wait_for_timeout(150)
    c = await pg.get_attribute("#mascot", "class")
    ok(f"[{name}] 마스코트 움직임: 애교 동작", any(k.startswith("a-") for k in c.split()), c)
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_mascot_aegyo.png"))
    await pg.clock.run_for(30000); await pg.wait_for_timeout(3500)
    # 화면 어디든(처음 설정): 책 한가운데로 폴짝폴짝, 하트 뿅뿅, 화면을 내려도 그 자리에서 기다림
    await pg.evaluate("void window.__NOVA_MSC__.wander('mid', {home: false})"); await pg.clock.run_for(700); await pg.wait_for_timeout(100)
    nh = await pg.evaluate("document.querySelectorAll('.msc-heart').length")
    await pg.clock.run_for(20000); await pg.wait_for_timeout(7500)   # 폴짝·걷기(실제 시간 애니메이션)가 다 끝난 뒤
    pm = await pg.evaluate(P)
    ok(f"[{name}] 마스코트 움직임: 화면 어디든 → 책 한가운데로 이동", pm["y"] < pm["home"]["y"] - 40 or abs(pm["x"] - pm["home"]["x"]) > 40, str(pm))
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_mascot_mid.png"))
    await pg.evaluate("window.scrollBy(0, 300)"); await pg.wait_for_timeout(100); await pg.clock.run_for(3000); await pg.wait_for_timeout(500)
    ps = await pg.evaluate(P)
    ok(f"[{name}] 마스코트 움직임: 화면 어디든 → 화면을 내려도 그 자리", abs(ps["x"] - pm["x"]) < 4 and abs(ps["y"] - pm["y"]) < 4, f"{pm} → {ps}")
    await pg.click("#mscBtn"); await pg.clock.run_for(450); await pg.wait_for_timeout(100)
    nh2 = await pg.evaluate("document.querySelectorAll('.msc-heart').length")
    ok(f"[{name}] 마스코트: 하트 뿅뿅(누르면 여러 개)", nh2 >= 3, f"움직일 때 {nh}, 누를 때 {nh2}")
    # 아래쪽에서만: 옵션을 켜면 바닥에서만, 화면을 내리면 바로 제자리
    await pg.check("#mscMenu [data-mbottom]"); await pg.clock.run_for(12000); await pg.wait_for_timeout(1500)
    pb = await pg.evaluate(P)
    ok(f"[{name}] 마스코트: '아래쪽에서만 움직이기' 켜면 바닥 제자리로", pb["bottom"] and abs(pb["y"] - pb["home"]["y"]) < 4 and abs(pb["x"] - pb["home"]["x"]) < 4, str(pb))
    await pg.keyboard.press("Escape")
    await pg.evaluate("void window.__NOVA_MSC__.wander('perch', {home: true})"); await pg.clock.run_for(1500); await pg.wait_for_timeout(600)
    pb2 = await pg.evaluate(P)
    ok(f"[{name}] 마스코트: 아래쪽에서만 → 위로 올라가지 않음", abs(pb2["y"] - pb2["home"]["y"]) < 4, str(pb2))
    await pg.clock.run_for(20000); await pg.wait_for_timeout(1500)
    await pg.evaluate("void window.__NOVA_MSC__.wander('walk', {home: true})"); await pg.clock.run_for(200); await pg.wait_for_timeout(100)
    await pg.evaluate("window.scrollBy(0, 300)"); await pg.wait_for_timeout(100); await pg.clock.run_for(15000); await pg.wait_for_timeout(3500)
    p3 = await pg.evaluate(P)
    ok(f"[{name}] 마스코트 움직임: 아래쪽에서만 → 화면을 내리면(읽는 중) 바로 제자리", abs(p3["x"] - p3["home"]["x"]) < 4 and abs(p3["y"] - p3["home"]["y"]) < 4, str(p3))
    ok(f"[{name}] 마스코트 움직임: 가로 넘침·콘솔 오류 없음", await overflow(pg) <= 0 and not errs, "; ".join(errs[:3]))
    await ctx.close()
    # GPT 그림(6동작)이 있으면 그림으로 그림
    from PIL import Image as _I, ImageDraw as _D
    import io as _io
    def png(col):
        im = _I.new("RGBA", (256, 256), (0, 0, 0, 0)); _D.Draw(im).ellipse((40, 40, 216, 248), fill=col); b = _io.BytesIO(); im.save(b, "PNG"); return b.getvalue()
    ctx, pg, errs = await new_page(br, vp, clock=True)
    poses = ["idle", "walk", "jump", "aegyo", "sleep", "stamp", "sit", "read"]
    man = {"ver": "t", "chars": {"nova": {p: f"t_{p}.png" for p in poses}}}
    async def r_man(route): await route.fulfill(status=200, content_type="application/json", body=json.dumps(man))
    async def r_png(route): await route.fulfill(status=200, content_type="image/png", body=png((255, 160, 90, 255)))
    await pg.route("**/assets/img/mascot/manifest.json", r_man); await pg.route("**/assets/img/mascot/t_*.png*", r_png)
    await pg.goto(BASE + "?d=" + CUR + "#science"); await pg.wait_for_selector("#mascot.img img.p-idle")
    vis = await pg.eval_on_selector("#mascot img.p-idle", "e => getComputedStyle(e).display !== 'none' && e.naturalWidth === 256")
    ok(f"[{name}] 마스코트: GPT 그림이 있으면 그림으로 그림(8동작)", vis and len(await pg.query_selector_all("#mascot img")) == 8)
    await pg.evaluate("void window.__NOVA_MSC__.wander('walk')"); await pg.clock.run_for(150); await pg.wait_for_timeout(100)
    ok(f"[{name}] 마스코트: 그림판 걷기 동작", (await pg.get_attribute("#mascot", "data-pose")) == "walk")
    ok(f"[{name}] 마스코트: 그림판 콘솔 오류 없음", not errs, "; ".join(errs[:3]))
    await ctx.close()

async def test_mascot_drag(br, vp, name):
    # 끌어서 옮기기(2026-11-27): 컴퓨터는 마우스로, 휴대폰은 꾹 눌러 끌기. 놓은 곳이 새 제자리(새로 고침 뒤에도), '처음 자리로 되돌리기'
    touch = vp["width"] < 500
    ctx, pg, errs = await new_page(br, vp, clock=True, touch=touch)
    await pg.goto(BASE + "?d=" + CUR + "#science"); await pg.wait_for_selector("#mascot .msc-btn svg")
    await pg.evaluate("window.NOVA_MSC_CALM = true"); await pg.clock.run_for(20000); await pg.wait_for_timeout(3500)   # 인사 움직임(실제 시간 애니메이션)이 끝날 때까지
    P = "JSON.parse(JSON.stringify(window.__NOVA_MSC__.pos()))"
    b = await pg.eval_on_selector("#mascot", "e => { const r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }")
    tx, ty = vp["width"] * .4, vp["height"] * .45
    if touch:
        cdp = await ctx.new_cdp_session(pg)
        await cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": b[0], "y": b[1], "id": 1}]})
        for i in range(1, 13):
            await cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": b[0] + (tx - b[0]) * i / 12, "y": b[1] + (ty - b[1]) * i / 12, "id": 1}]}); await pg.wait_for_timeout(20)
        await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    else:
        await pg.mouse.move(b[0], b[1]); await pg.mouse.down()
        for i in range(1, 13): await pg.mouse.move(b[0] + (tx - b[0]) * i / 12, b[1] + (ty - b[1]) * i / 12)
        await pg.mouse.up()
    await pg.wait_for_timeout(100); await pg.clock.run_for(1500); await pg.wait_for_timeout(300)
    p = await pg.evaluate(P)
    cx, cy = p["x"] + (b[0] - p["home"]["x"]) * 0, p["y"]
    menu_open = await pg.eval_on_selector("#mscMenu", "e => e.classList.contains('on')")
    ok(f"[{name}] 마스코트: {'꾹 눌러' if touch else '마우스로'} 끌어 옮김(메뉴는 안 열림)", abs(p["x"] + 30 - tx) < 40 and abs(p["y"] + 32 - ty) < 45 and not menu_open, str(p))
    ok(f"[{name}] 마스코트: 놓은 곳이 새 제자리", abs(p["home"]["x"] - p["x"]) < 4 and abs(p["home"]["y"] - p["y"]) < 4, str(p))
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_mascot_drag.png"))
    await pg.reload(); await pg.wait_for_selector("#mascot .msc-btn svg"); await pg.evaluate("window.NOVA_MSC_CALM = true"); await pg.clock.run_for(20000); await pg.wait_for_timeout(3500)
    p2 = await pg.evaluate(P)
    ok(f"[{name}] 마스코트: 새로 고침 뒤에도 옮긴 자리", abs(p2["x"] - p["x"]) < 6 and abs(p2["y"] - p["y"]) < 6, f"{p} → {p2}")
    await pg.click("#mscBtn"); await pg.click("#mscMenu [data-mhome]"); await pg.clock.run_for(6000); await pg.wait_for_timeout(2500)
    p3 = await pg.evaluate(P)
    ask = await pg.eval_on_selector("#askBtn", "e => e.getBoundingClientRect().left")
    ok(f"[{name}] 마스코트: '처음 자리로 되돌리기' → 질문 단추 옆", abs(p3["x"] - p3["home"]["x"]) < 4 and p3["home"]["x"] < ask and ask - p3["home"]["x"] < 80, str(p3))
    # 아래쪽에서만이면 끌어 놓은 뒤 바닥으로 톡
    await pg.check("#mscMenu [data-mbottom]"); await pg.keyboard.press("Escape"); await pg.clock.run_for(4000); await pg.wait_for_timeout(3500)
    b = await pg.eval_on_selector("#mascot", "e => { const r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }")
    await pg.mouse.move(b[0], b[1]); await pg.mouse.down()
    for i in range(1, 9): await pg.mouse.move(b[0] - 120 * i / 8, b[1] - 250 * i / 8)
    await pg.mouse.up(); await pg.wait_for_timeout(100); await pg.clock.run_for(1500); await pg.wait_for_timeout(800)
    p4 = await pg.evaluate(P)
    ok(f"[{name}] 마스코트: 아래쪽에서만이면 놓은 뒤 바닥으로", abs(p4["y"] - p4["home"]["y"]) < 4 and p4["bottom"], str(p4))
    ok(f"[{name}] 마스코트 끌기: 가로 넘침·콘솔 오류 없음", await overflow(pg) <= 0 and not errs, "; ".join(errs[:3]))
    await ctx.close()

FAKE_SR = """window.SpeechRecognition = window.webkitSpeechRecognition = class { start(){ const s = this; setTimeout(() => { const r = [[{transcript: window.__say || '오래 써서 정이 들었어요'}]]; r[0].isFinal = true; s.onresult && s.onresult({results: r}); setTimeout(() => s.onend && s.onend(), 20); }, 40); } stop(){} abort(){} };
window.NOVA_SOC_FAST = true;"""

async def test_socrates(br, vp, name):
    # 노바와 생각 산책(2026-12-02 개편): 노바가 글로 묻고 아이는 말로(가짜 음성 인식)·고르기·글로 대답, 서버가 다음 질문, 생각 지도, 업적
    #   + 무엇이든 물어보세요 말로 묻기·새 아이콘
    for mode, url in (("서버", f"http://127.0.0.1:{ASKPORT}/ask"), ("서버 없음", "")):
        ctx, pg, errs = await new_page(br, vp, ask_url=url)
        await ctx.add_init_script(FAKE_SR)
        await pg.goto(BASE + "?d=" + CUR + "#quiz"); await pg.wait_for_selector("#socStart")
        await pg.evaluate("window.NOVA_MSC_CALM = true")
        if mode == "서버":
            faces = await pg.evaluate("""Promise.all(Object.values(window.__NOVA_SOC__.data.img).map(u => new Promise(r => { const i = new Image(); i.onload = () => r(i.naturalWidth > 0); i.onerror = () => r(false); i.src = u; })))""")
            ok(f"[{name}] 생각 산책: 노바 표정 그림 10장 모두 열림, 녹음 없음", len(faces) == 10 and all(faces) and not await pg.evaluate("'audio' in window.__NOVA_SOC__.data"), f"{len(faces)}장, {faces.count(False)}장 안 열림")
        if mode == "서버 없음":   # 마스코트를 바꾸면 질문 친구도 바뀌어요(2026-12-02): 탕탕은 동작 그림, 펭은 편집부 그림(SVG)
            await pg.click("#mscBtn"); await pg.click("#mscMenu [data-mpick]"); await pg.click('#mscMenu [data-mch="tang"]'); await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300)
            himg = await pg.get_attribute(".soc-stage .soc-img", "src"); hk = await pg.inner_text(".soc-head .kicker")
            ok(f"[{name}] 생각 산책: 첫 화면에서 친구를 바꾸면 그림·이름이 바로 바뀜", "tang_" in (himg or "") and "탕탕과" in hk, f"{(himg or '')[-22:]} {hk!r}")
        await pg.click("#socStart"); await pg.wait_for_selector(".soc-msg.nova .soc-q")
        if mode == "서버 없음":
            av = await pg.get_attribute(".soc-msg.nova.cur .soc-av", "src"); hello = await pg.inner_text(".soc-msg.nova.cur .soc-react")
            peng = await pg.evaluate("(() => { const m = window.__NOVA_MSC__; const o = m.chat; m.chat = () => Object.assign(o(), {id: 'peng', name: '펭', ye: '이에요', im: null}); const r = window.__NOVA_SOC__.face('think'); m.chat = o; return r.slice(0, 30); })()")
            ok(f"[{name}] 생각 산책: 마스코트를 바꾸면 질문 친구도(탕탕 그림·이름, 그림 없는 친구는 편집부 그림)", "tang_" in (av or "") and "탕탕" in hello and "노바" not in hello and peng.startswith("data:image/svg+xml"), f"{(av or '')[-24:]} {hello[:20]!r} {peng}")
        q1 = await pg.inner_text(".soc-msg.nova.cur .soc-q"); nchip = await pg.locator("#socChips button").count()
        ok(f"[{name}] 생각 산책({mode}): 첫 질문을 글로 보여 주고 고를 대답 4개", "배달 오토바이" in q1 and nchip == 4, f"{q1!r} {nchip}")
        await pg.evaluate("window.__say = '어 아이들이 다칠 수 있으니까 막아야 해요'")
        await pg.click("#socMic"); await pg.wait_for_function("window.__NOVA_SOC__.st.turns.length === 1 && !window.__NOVA_SOC__.st.busy", timeout=8000)
        me1 = await pg.inner_text(".soc-msg.me .soc-bub"); q2 = await pg.inner_text(".soc-msg.nova.cur")
        want = "왜 그렇게 생각했어요?" if mode == "서버" else "누가 무엇을 잃게"
        ok(f"[{name}] 생각 산책({mode}): 말한 내용이 글로 남고, 그 말에 이어 다음 질문", "다칠 수 있으니까" in me1 and want in q2, f"{me1!r} / {q2[:60]!r}")
        await pg.locator("#socChips button").first.click(); await pg.wait_for_function("window.__NOVA_SOC__.st.turns.length === 2 && !window.__NOVA_SOC__.st.busy", timeout=8000)
        await pg.evaluate("document.querySelector('#socPick').open = true")
        await pg.fill("#socTxt", "천천히 다니기로 약속하면 될 것 같아요"); await pg.click("#socSend")
        await pg.wait_for_function("window.__NOVA_SOC__.st.turns.length === 3 && !window.__NOVA_SOC__.st.busy", timeout=8000)
        await pg.evaluate("window.__say = '기사님은 힘들고 속상할 것 같아요'"); await pg.click("#socMic")
        await pg.wait_for_function("window.__NOVA_SOC__.st.turns.length === 4 && !window.__NOVA_SOC__.st.busy", timeout=8000)
        await pg.evaluate("window.__say = '정문에 보관함을 두면 좋겠어요'"); await pg.click("#socMic")
        await pg.wait_for_selector(".soc-map", timeout=10000)
        turns = await pg.evaluate("window.__NOVA_SOC__.st.turns.map(t => t.k || '-')")
        nme = await pg.locator(".soc-msg.me").count(); mp = await pg.inner_text(".soc-map")
        saved = await pg.evaluate("(() => { try { const v = JSON.parse(localStorage.getItem('nova-1') || '{}').soc || {}; return Object.values(v).map(x => Array.isArray(x) ? x.length : 0).reduce((a, b) => a + b, 0) } catch(e) { return -1 } })()")
        ok(f"[{name}] 생각 산책({mode}): 다섯 대답이 대화로 남고 생각 지도(걸어온 길·잘한 점·생각해 볼 곳·도구·알게 된 것·질문)·기기에 저장",
           nme == 5 and "보관함" in mp and all(k in mp for k in ("잘한 점", "한 번 더 생각해 볼 곳", "오늘의 생각 도구", "오늘 알게 된 것", "집에서 이야기해 볼 질문")) and saved >= 1
           and (mode == "서버" or turns[0] == "b"), f"대답 {nme} {turns} 저장 {saved}")
        if mode == "서버":
            ok(f"[{name}] 생각 산책: 생각 지도를 질문 서버가 씀(시험 서버의 가짜 답)", "(시험)" in mp, mp[:80].replace("\n", " "))
        await pg.screenshot(path=os.path.join(SHOT, f"{name}_soc_{'srv' if mode == '서버' else 'local'}.png"), full_page=False)
        await pg.wait_for_timeout(400)
        ach = await pg.evaluate("(() => { try { const s = JSON.parse(localStorage.getItem('nova-1') || '{}'); return JSON.stringify(s.ach || s.achDone || {}).includes('soc_walk1') } catch(e) { return false } })()")
        ok(f"[{name}] 생각 산책({mode}): 업적 '첫 생각 산책'", ach)
        await pg.click("#socArt"); await pg.wait_for_timeout(400)
        on = await pg.evaluate("location.hash")
        ok(f"[{name}] 생각 산책({mode}): '기사 읽으러 가기' → 사회 탭, 콘솔 오류 없음", "society" in on and not errs, f"{on} {errs[:2]}")
        if mode == "서버":   # 무엇이든 물어보세요: 새 아이콘, 말로 묻기 → 저절로 보내고 답
            icon = await pg.eval_on_selector("#askBtn .ask-img", "i => i.complete && i.naturalWidth > 0")
            await pg.evaluate("window.__say = '별은 왜 반짝반짝 빛나 보여요'")
            await pg.click("#askBtn"); await pg.click("#qMic"); await pg.wait_for_selector("#qAns .ans:not(.wait)", timeout=8000)
            qv = await pg.input_value("#qIn"); ans = await pg.inner_text("#qAns")
            mx = await pg.get_attribute("#qIn", "maxlength")
            ok(f"[{name}] 물어보세요: 말하기 그림 아이콘, 말로 물으면 저절로 보내 답, 2000자까지", icon and "반짝반짝" in qv and len(ans) > 10 and mx == "2000", f"{icon} {qv!r} {ans[:30]!r} {mx}")
        await ctx.close()

async def test_mascot_trait(br, vp, name):
    # 성격 있는 그림 친구(2026-11-27): 몰리(수줍음)·몽글(다정한 응원)·탕탕(넘치는 에너지)
    ctx, pg, errs = await new_page(br, vp, clock=True)
    await pg.goto(BASE + "?d=" + CUR + "#science"); await pg.wait_for_selector("#mascot .msc-btn svg")
    await pg.evaluate("window.NOVA_MSC_CALM = true"); await pg.clock.run_for(20000); await pg.wait_for_timeout(300)
    P = "JSON.parse(JSON.stringify(window.__NOVA_MSC__.pos()))"
    async def pick(cid):
        await pg.click("#mscBtn"); await pg.click("#mscMenu [data-mpick]"); await pg.click(f'#mscMenu [data-mch="{cid}"]'); await pg.keyboard.press("Escape")
        await pg.clock.run_for(8000); await pg.wait_for_timeout(200)
    await pick("molli")
    img = await pg.eval_on_selector("#mascot", "e => e.classList.contains('img') && e.dataset.trait === 'shy' && [...e.querySelectorAll('img')].some(i => i.naturalWidth > 0 && getComputedStyle(i).display !== 'none')")
    ok(f"[{name}] 마스코트 성격: 몰리는 그림으로, 수줍음 성격", img)
    await pg.evaluate("void window.__NOVA_MSC__.wander('hesitate', {home: true})"); await pg.clock.run_for(200); await pg.wait_for_timeout(80)
    c1 = await pg.get_attribute("#mascot", "class")
    await pg.clock.run_for(2500); await pg.wait_for_timeout(80)
    seen = c1 + " " + await pg.get_attribute("#mascot", "class")
    for _ in range(4):   # 넓은 화면에선 걷는 길이 길어 멈칫이 늦게 와요(2026-12-02: 표본을 더 봄)
        await pg.clock.run_for(2000); await pg.wait_for_timeout(80); seen += " " + await pg.get_attribute("#mascot", "class")
    ok(f"[{name}] 마스코트 성격: 몰리는 조심조심(멈칫·두 손 모으기)", "walk" in c1 and ("a-startle" in seen or "a-fidget" in seen), seen)
    await pg.clock.run_for(30000); await pg.wait_for_timeout(300)
    await pick("mongle")
    await pg.mouse.move(vp["width"] * .5, vp["height"] * .4)
    p0 = await pg.evaluate(P)
    await pg.evaluate("void window.__NOVA_MSC__.wander('approach', {home: false})"); await pg.clock.run_for(2600); await pg.wait_for_timeout(80)
    p1 = await pg.evaluate(P); c = await pg.get_attribute("#mascot", "class"); bub = await pg.eval_on_selector("#mscBub", "e => e.classList.contains('on') ? e.textContent : ''")
    await pg.clock.run_for(1200); await pg.wait_for_timeout(80); c += " " + await pg.get_attribute("#mascot", "class")
    bub = bub or await pg.eval_on_selector("#mscBub", "e => e.classList.contains('on') ? e.textContent : ''")
    ok(f"[{name}] 마스코트 성격: 몽글은 다가와 고개 끄덕이며 응원", p1["y"] < p0["y"] - 40 and ("a-wave" in c or "a-nod" in c) and len(bub) > 2, f"{p1} {c} '{bub}'")
    await pg.clock.run_for(30000); await pg.wait_for_timeout(300)
    await pick("tang")
    await pg.evaluate("void window.__NOVA_MSC__.wander('aegyo', {home: true})"); await pg.clock.run_for(300); await pg.wait_for_timeout(80)
    c = await pg.get_attribute("#mascot", "class")
    ok(f"[{name}] 마스코트 성격: 탕탕은 팔 번쩍·빙그르르·춤·실룩·마법", any(k in c.split() for k in ["a-pump", "a-spin", "a-dance", "a-wiggle", "a-magic"]), c)
    # 2026-11-27 동작 그림 12장: 지금 동작에 맞는 그림이 보여요(춤=춤, 빙그르르·팔 번쩍=빙그르르 발차기, 마법=마법 빔)
    want = {"a-dance": "dance", "a-spin": "spin", "a-pump": "spin", "a-magic": "magic"}
    ks = await pg.eval_on_selector_all("#mascot .msc-fig img.on", "es => es.map(e => e.dataset.k)")
    exp = next((v for k, v in want.items() if k in c.split()), None)
    ok(f"[{name}] 마스코트 그림: 동작에 맞는 그림({exp or '그 밖의 애교=손 흔들기 그림'})", (exp in ks) if exp else bool(ks), f"{c} → {ks}")
    await pg.screenshot(path=os.path.join(SHOT, f"{name}_mascot_tang.png"))
    ok(f"[{name}] 마스코트 성격: 콘솔 오류 없음", not errs, "; ".join(errs[:3]))
    await ctx.close()

async def main():
    prepare()
    web = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1"], cwd=TMP, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    shutil.rmtree(ASKDATA, ignore_errors=True)
    env = dict(os.environ, NOVA_FAKE="1", NOVA_ALLOW_LOCAL="1", NOVA_PORT=str(ASKPORT), NOVA_SEOA_CODE=SEOA_CODE, NOVA_DATA_DIR=ASKDATA); env.pop("ANTHROPIC_API_KEY", None)
    ask = subprocess.Popen([sys.executable, os.path.join(B, "site", "ask_server", "nova_ask.py")], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    wait_port(PORT); wait_port(ASKPORT)
    try:
        async with async_playwright() as p:
            br = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
            for name, vp in [("phone", {"width": 390, "height": 844}), ("pc", {"width": 1280, "height": 900})]:
                await tabs_tour(br, vp, name, CUR, D3)
                await tabs_tour(br, vp, name, "2026-11-20", D2)
                await tabs_tour(br, vp, name, "2026-11-17", D1)
                await test_sudoku(br, vp, name)
                await test_read(br, vp, name)
                await test_sims(br, vp, name)
                if name == "phone":
                    await test_quiz(br, vp, name); await test_psy(br, vp, name)
                await test_ask(br, vp, name)
                await test_final(br, vp, name)
                await test_past(br, vp, name)
                await test_society(br, vp, name)
                await test_rating(br, vp, name)
                await test_ach(br, vp, name)
                await test_ach_data(br, vp, name)
                await test_stampbook(br, vp, name)
                await test_sbpic(br, vp, name)
                await test_version(br, vp, name)
                await test_mascot(br, vp, name)
                await test_mascot_move(br, vp, name)
                await test_mascot_drag(br, vp, name)
                await test_mascot_trait(br, vp, name)
                await test_socrates(br, vp, name)
            await test_figimg(br)
            await test_inline(br)
            await br.close()
    finally:
        web.terminate(); ask.terminate()
    bad = [r for r in RESULTS if not r[1]]
    print(f"\n결과: {len(RESULTS) - len(bad)} / {len(RESULTS)} 통과" + ("" if not bad else "\n실패: " + "\n  ".join(f"{n} | {d}" for n, _, d in bad)))
    sys.exit(1 if bad else 0)

asyncio.run(main())
