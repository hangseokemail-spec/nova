# 제5호 사실 확인 B (2026-12-11 오후, 공개 전 마지막 대조)

대상: economy, economy2, art, art2, people_a, people_b, wrinkle, psytest(사실 문장), comic(after 정전기 줄), comicrec(지표·내용·읽기 전에)
표시: ✔ 출처를 직접 열어 확인 / ✎ 고침(fact_fixes_B.json) / ○ 출처를 직접 다시 열지 못함(기자 1차 확인 기록만)

## 고친 것 (fact_fixes_B.json)

| 꼭지 | 원문 | 고친 글 | 까닭 |
|---|---|---|---|
| people_a | 길에서 말다툼이 벌어진 장면이었어요. | 길에서 다툼이 벌어진 장면이었어요. | 논문은 'public conflicts'(말싸움부터 몸싸움까지). '말다툼'은 범위를 좁힘. 출처 국문 요약('다툼')과 맞춤 |
| people_a | 할머니는 병원에서 치료를 받았어요. | 구급대가 할머니를 응급 처치하고 병원으로 모셔 갔어요. | 기사: '응급처치한 뒤 인근 병원으로 이송'. 병원 치료 여부는 기사에 없음 |
| people_a | 이 어린이 곁에는 대신 전화해 줄 사람이 없었어요. 그래서 스스로 걸었어요. | 이 어린이는 누가 대신 해 주기를 기다리지 않고 스스로 전화를 걸었어요. | '대신 전화해 줄 사람이 없었다'는 기사에 없는 내용(추측) |
| people_b | (두 심리학자)가 짧은 영상을 찍었어요. | …가 짧은 영상으로 한 실험을 발표했어요. | 1999년은 논문 발표 해(Perception 1999). 영상을 찍은 해는 출처에 없음 |
| art2 | 한 폭은 세로 약 34cm, 가로 약 28cm예요. | 한 폭은 세로 33~34cm, 가로 28~29cm쯤이에요. | 백과의 34×28.5cm는 같은 병풍의 '수박과 쥐' 폭 사진 설명. 박물관 표기는 폭마다 세로 32.8~34.2, 가로 28.0~29.3cm |
| art2 | (artworks.size) 한 폭 세로 약 34cm × 가로 약 28.5cm (한국민족문화대백과사전 기준) | 폭마다 조금씩 달라 세로 약 32.8~34.2cm × 가로 약 28.0~29.3cm (국립중앙박물관 표기) | 위와 같음 |

SVG는 고친 것 없음.

## 확인한 것

| 꼭지 | 사실 문장 | 결과 | 출처 |
|---|---|---|---|
| economy | 2025년 5,182만 → 2030년 5,194만 → 2075년 3,691만(1978년 수준), 고위 4,419만·저위 3,032만 | ✔ | 보도자료 PDF 요약·표 1-1 https://eiec.kdi.re.kr/policy/materialView.do?num=291135 |
| economy | 연령 구성 2025 530/3,599/1,053만, 2075 249/1,733/1,710만 → 100칸 10/70/20, 71칸 5/33/33 | ✔ (python 재계산 4.8/33.4/33.0) | 표 1-7, 요약 |
| economy | 초등 6~11세 233→149(2050)→101만(2075), 30명→13명 | ✔ (101÷233×30=13.0) | 표 1-7 |
| economy | 총부양비 44.0→113.0명, '두 배 반쯤' | ✔ (2.57배) | 요약 |
| economy | 예측이 아니라는 안내, 정책 기초자료, 2~3년 주기, 다음 추계 2028년 12월 | ✔ | 일러두기·부록3 Q2·Q8·Q9 |
| economy | 봄 신문의 AI 돌봄·외국인 인력·일자리 질 지적 | ✔ | https://v.daum.net/v/20260426174500689 |
| economy | 도판 s1(아이콘 수 10/70/20, 5/33/33, 빈칸 29, 85·59명), s2(13/17, 233·149·101) | ✔ 본문과 같음 | figs/n5_economy_s1·s2.svg |
| economy2 | 12월 9일 발표, 10월까지 6만 1천여 건, 지난해 3만 6천 건, 14개사(아랍에미리트·중국), 보관창고 특정, 현지 수사당국과 4차례 단속, 8천여 점 | ✔ | 보도자료 PDF https://eiec.kdi.re.kr/policy/materialView.do?num=290986 |
| economy2 | 한 달 3,000건 → 6,100건 '두 배쯤' | ✔ (python 2.03) | 편집부 계산 |
| economy2 | 지식재산처장 발언 간접 인용, '위조 수법 지능화·다양화' | ✔ | 같은 보도자료 |
| economy2 | 도판 막대 높이(3.6만·6.1만 눈금 비례) | ✔ | figs/n5_economy2_s1.svg |
| economy2 | 상표법 제1·2조(소리·냄새·색채), 속지주의 | ✔ (조문 내용 일치, 법령 쪽은 이번에 다시 열지 않음) | https://www.law.go.kr/법령/상표법 |
| art | 「가바라: 밤눈」 c.1833/34, 히로시게 1797~1858, 시카고 소장본 24.1×36.8cm, 퍼블릭 도메인 | ✔ | https://api.artic.edu/api/v1/artworks/25613 |
| art | 55장(53역참+니혼바시·산조 대교), 1833년부터 | ✔ | https://nippon.com/en/japan-topics/g02416 |
| art | 메트: 발소리만 고요를 깸, 여름에 지났다는 기록, 상상의 장면 | ✔ (WebFetch) | https://metmuseum.org/toah/works-of-art/JP2492 |
| art | 미시간: 첫 판은 하늘 위쪽 짙게, 닦아 내 점점 옅게 | ✔ (WebFetch, '나중 판' 문장은 기자 기록) | https://umma.umich.edu/objects/hoeido-tokaido-series-night-snow-at-kambara-second-state-1948-1-123 |
| art | 보스턴판 위쪽 짙음 / 시카고판 산 뒤 짙음 | ✔ 밝기 측정: 보스턴 위 67→아래 180, 시카고 위 205→산 뒤 128 | img_src/art_0.jpg, artic IIIF c287562e… |
| art | 가까이 보기 4칸(나그네 1·2, 지붕, 하늘·붉은 칸 夜之雪) | ✔ 잘라 보고 확인(나막신·지팡이·도롱이·삿갓·고개 숙임) | img_src/art_0.jpg |
| art | 「세한도」(제4호), 호쿠사이 파도(제3호) | ✔ | editions/2026-12-04.json, 2026-11-27.json |
| art2 | 국립중앙박물관 소장, 신수3550, 여덟 폭 병풍 중 하나, 신사임당 1504~1551, 이이의 어머니, 시·글씨·그림·자수 | ✔ | https://www.museum.go.kr/site/main/relic/search/view?relicId=2061 |
| art2 | 초충도를 제일 잘 그린 이는 신사임당, 날고·번뜩이고·울고·뛰는 모습, 나비만 날개부터 | ✔ | https://encykorea.aks.ac.kr/Article/E0057070 |
| art2 | '전(傳)', 진위 가리기 힘듦 | ✔ | https://encykorea.aks.ac.kr/Article/E0033040 |
| art2 | 5만 원권 앞면 초상과 초충도수병 가지 그림 | ✔ | https://www.korea.kr/news/policyNewsView.do?newsId=148663015 |
| art2 | 벌레 9마리 | ✔ 다시 셈: 흰 나비1·주홍 날개1·벌 같은 벌레2·줄기 빨간 벌레1·잎 끝 까만 벌레1·방아깨비1(분홍 줄무늬는 같은 몸)·개미 같은 벌레2 = 9. 가까이 보기 5칸 좌표와 설명 일치 | img_src/art_1.jpg |
| art2 | 보라 가지 2·흰 가지 1, 붉은 알갱이 꽃, 점으로 찍은 땅 | ✔ 그림 확인 | img_src/art_1.jpg |
| people_a | 1968 연기 실험: 남자 대학생, '도시 생활' 설문, 환기구, 6분 안에 짙어짐, 혼자 75%, 셋 무리 38%, 가짜 참가자 10%, 처음 머뭇거린 뒤 환기구 살핌 | ✔ | https://www.bvtpublishing.com/files/excerpts/1200/SocPsy9e_Ch%2012.pdf |
| people_a | 한쪽만 보이는 거울, 셋 무리 4분 안 12%, 8개 가운데 3개 | ✔ | https://saylordotorg.github.io/text_principles-of-social-psychology/s12-03-how-the-social-context-influen.html , https://en.wikipedia.org/wiki/Bystander_effect |
| people_a | 1-0.25³=0.984 | ✔ python | 편집부 계산 |
| people_a | 119 신고: 12월 8일 발표, 11월 26일 밤 논산 10살, 주소 모름, 끊지 않고 건물·간판·골목, 로드뷰 대조 | ✔ (병원·곁의 사람 문장은 ✎) | https://n.news.naver.com/article/055/0001408852 |
| people_a | Philpot 2020: 영국·네덜란드·남아공 219건, 10번 중 9번, 사람 많을수록 나설 가능성 큼 | ✔ | https://pubmed.ncbi.nlm.nih.gov/31157529/ |
| people_a | 도판 4개 가운데 3개(75%)·8개 가운데 3개(38%)·4분 1개 | ✔ 본문과 같음 | figs/n5_people_a_s1.svg |
| people_b | 하버드 대학교 심리학과, 1999 Perception, 대상·과제 난도·유사성 | ✔ | https://pubmed.ncbi.nlm.nih.gov/10694957/ |
| people_b | 고릴라 9초 멈춰 가슴 두드림, 약 절반이 못 봄, 검은 팀을 셀 때 더 잘 봄 | ✔(방향) | https://www.apa.org/monitor/apr01/blindness |
| people_b | 228명→192명, 46%, 75초, 44~48초, 5초, 엘리베이터, 58%·27%, 12명 중 50% | ○ 원문 PDF(chabris.com)가 이번엔 막혀(HTML·권한 시간 초과) 다시 열지 못함. 기자 facts 기록과 PubMed 초록·APA 기사 내용과 어긋나는 점은 없음 | https://www.chabris.com/Simons1999.pdf |
| people_b | 외바퀴 광대: 웨스턴워싱턴대, 통화 25%·혼자 51% | ✔ | https://www.bps.org.uk/research-digest/talking-mobile-phone-youre-less-likely-notice-unicycling-clown , https://www.sciencedaily.com/releases/2009/10/091019172628.htm |
| people_b | 도판 54%/46%, 5초 | ✔ 본문과 같음 | figs/n5_people_b_s1.svg |
| wrinkle | 뉴캐슬대, 20명 21~34살, 45개(구슬 39+추 6), 40도 물 30분, 순서 바꿈, 가설 미리 알리지 않음, 물속 17% 더 걸림→117초, 주름 12% 덜 걸림→88초, 마른 물건 차이 없음, 적응일 수 있음 | ✔ | https://pmc.ncbi.nlm.nih.gov/articles/PMC3639753/ , https://pubmed.ncbi.nlm.nih.gov/23302867/ |
| wrinkle | 2014 독일 40명, 솜씨·촉감 차이 없음 | ✔ | https://pubmed.ncbi.nlm.nih.gov/24416318/ |
| wrinkle | 도판(타이어 비유, 숫자 없음) | ✔ | figs/n5_wrinkle_s1.svg |
| psytest | 가리키는 꼭지(초충도, 자음 암호 '글자를 세면 풀린다', 패스 세기, 해넘이 '가장 일찍 지는 때', 겨울 장마 '12월 기록', 토스트 영상, 생각 산책 '칭찬과 상', 고둥 '조개껍데기는 드물었어요') | ✔ 이번 호 final 원고와 일치 | final/*.json |
| comic | after: 건조한 겨울 정전기, 털이 일어서고 가벼운 물건이 달라붙음, 양말은 과장 | ✔ 일반 과학과 출처 요약에 맞음(사이언스타임즈·SciAm은 이번에 다시 열지 않음) | 원고 sources |
| comicrec | 피터와 에르네스토: 보물창고 2020-12-10, 128쪽, 별점 9.8, 세일즈포인트 110, 2022 어린이도서연구회 추천도서, 초등5~6학년 분류 | ✔ (리뷰 20은 기자 기록) | https://www.aladin.co.kr/shop/wproduct.aspx?ItemId=255390522 |
| comicrec | 도그맨 1: 위즈덤하우스 2022-04-30, 244쪽, 별점 10.0, 세일즈포인트 660, 초등3~4학년 분류 | ✔ (리뷰 44, 목차·미리보기 내용은 기자 기록) | https://www.aladin.co.kr/shop/wproduct.aspx?ItemId=293012564 |

## 확인 못 한 것 (○)
- people_b 원 논문 숫자(228·192·46%·58%·27%·44~48초·12명 50%): 원문 PDF를 이번에 다시 열지 못함. 기자 기록·PubMed 초록·APA 기사와 어긋나는 점은 없음.
- art 미시간 미술관의 '나중 판은 짙은 곳을 산 뒤로 옮겼다' 문장: 쪽이 Cloudflare로 막혀 일부만 읽음. 시카고·보스턴 그림 밝기를 재어 보니 같은 방향.
- art 히로시게가 '반쯤 접은' 우산이라는 표현: 그림에서 우산이 원뿔 모양으로 기울어 있어 그대로 둠(사실 오류는 아님).
- comicrec 알라딘 리뷰 수(20·44), 도그맨 미리보기 장면: 다시 읽지 않음(1·2회차 기자 기록).
