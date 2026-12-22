# Nova '무엇이든 물어보세요' 답하는 서버 설치 안내

정식 사이트(깃허브 페이지)에서 서아가 질문하면 바로 답이 나오게 하는 작은 서버예요.
AWS Lightsail 우분투 서버(서울, 고정 IP `3.34.169.45`)에 한 번만 설치하면 돼요.

- 서버 프로그램: `nova_ask.py` (파이썬 기본 기능만 씀, 서버 안쪽 `127.0.0.1:8787`에서만 기다림)
- 바깥 주소(https): `https://3-34-169-45.sslip.io/ask` (Caddy가 인증서를 자동으로 받아 `/ask`만 안쪽으로 넘겨 줌)
- API 키: 서버의 `/etc/nova-ask.env` 파일에만 있어요(권한 600, root만 읽기). 저장소·화면·사이트에는 남지 않아요.
- 남용 막기: 질문 300자까지, 답 길이 상한 700토큰, 한 IP당 한 시간 20번, 하루 전체 300번(바꿀 수 있음), Nova 사이트와 claude.ai 미리보기에서 온 요청만 받음.
- 답하는 규칙(4학년 눈높이)은 서버에 고정돼 있어요. 브라우저가 보낸 다른 지시는 쓰지 않아요.
- 메모리: 서버 프로그램 약 20MB, Caddy 약 30~50MB. 1GB 서버에서 다른 일과 함께 돌려도 괜찮아요.

---

## 가장 쉬운 방법: 한 줄로 설치하기

1. Lightsail 콘솔 → 인스턴스 → **Networking(네트워킹)** 탭 → IPv4 방화벽에 **HTTP**, **HTTPS** 규칙 추가(아래 2단계).
2. **Connect** 탭 → **Connect using SSH**로 검은 창을 열고, 아래 한 줄을 붙여 넣고 Enter.

```bash
curl -fsSL "https://raw.githubusercontent.com/hangseokemail-spec/nova/main/%ED%8E%B8%EC%A7%91%EC%8B%A4/site/ask_server/setup_all.sh" -o /tmp/nova_setup.sh && sudo bash /tmp/nova_setup.sh
```

3. 중간에 'y 또는 n'을 물으면 y를 누르고 API 키를 붙여 넣어요(화면에 안 보이는 게 정상). 키가 아직 없으면 n.
4. 마지막 화면을 복사해 Claude에게 보내요.

아래 1~7단계는 같은 일을 한 단계씩 하는 방법이에요.

---

## 갱신 한 줄이 '80·443을 MainThread가 쓰고 있어요'로 멈췄을 때 (2026-12-02)

서버에 남아 있던 옛 install.sh가 80번을 다른 프로그램이 쓰는 것을 보고 멈춘 거예요(443은 이미 Caddy가 맡고 있어 https는 괜찮아요). 새 `nova_ask.py`와 허용 주소는 이미 들어가 있으니, 아래 한 줄로 설치 스크립트를 새것으로 바꾸고 서버 프로그램만 바꿔 다시 켜요. Caddy·80번 프로그램은 건드리지 않아요.

```bash
B="https://seoks.app/nova/%ED%8E%B8%EC%A7%91%EC%8B%A4/site/ask_server"; sudo curl -fsSL "$B/install.sh?v=$(date +%s)" -o /tmp/nova_install.sh && grep -qF 'NOVA_NO_HTTPS=1; o80=' /tmp/nova_install.sh && sudo cp /tmp/nova_install.sh /opt/nova-ask-src/install.sh; sudo install -m 644 /opt/nova-ask-src/nova_ask.py /opt/nova-ask/nova_ask.py && sudo systemctl restart nova-ask && sleep 2 && curl -s -X POST https://3-34-169-45.sslip.io/ask/socrates -H 'Origin: https://seoks.app' -H 'Content-Type: text/plain' -d '{"mode":"pick","q":"바꾸겠니?","a":"정들어서 안 바꿔요","options":[{"k":"a","label":"바꿀래요","hint":"바꾼다"},{"k":"b","label":"정들어서 안 바꿔요","hint":"정 추억"}]}'; echo
```

## 키를 서버 공용 키로 바꾸기 (2026-12-17 — Nova 전용 키를 따로 넣지 않게)

석스님: "api키 만료가 거의 다 돼서… 키 매번 넣기 귀찮은데." → Nova 질문 서버가 **서버 공용 키**(`/etc/seoks/secrets.env`의 `ANTHROPIC_API_KEY`·`ANTHROPIC_API_KEY_B`, 전략실이 관리하고 key-health가 매일 살펴요)를 같이 쓰게 했어요. 공용 키 한 번만 바꾸면 Nova도 저절로 새 키로 다시 켜져요(`nova-ask-keys.path`가 파일이 바뀌는 걸 지켜봐요). 첫 키가 거절되면(401·403·429·잔액 부족) 둘째 키로 넘어가요. 공용 파일에서 키 두 줄만 뽑아 넘기고, 다른 비밀값은 Nova에 넘기지 않아요.

```bash
B="https://raw.githubusercontent.com/hangseokemail-spec/nova/main/%ED%8E%B8%EC%A7%91%EC%8B%A4/site/ask_server"; for f in nova_ask.py nova-ask.service nova-ask-keys.path nova-ask-keys.service install.sh; do sudo curl -fsSL "$B/$f?v=$(date +%s)" -o "/tmp/na_$f" || echo "받기 실패: $f"; done && grep -q _api_keys /tmp/na_nova_ask.py && grep -q nova-ask-keys /tmp/na_nova-ask.service && sudo install -m 644 /tmp/na_nova_ask.py /opt/nova-ask-src/nova_ask.py && sudo install -m 644 /tmp/na_nova_ask.py /opt/nova-ask/nova_ask.py && sudo install -m 644 /tmp/na_install.sh /opt/nova-ask-src/install.sh && for u in nova-ask.service nova-ask-keys.path nova-ask-keys.service; do sudo install -m 644 "/tmp/na_$u" "/opt/nova-ask-src/$u" && sudo install -m 644 "/tmp/na_$u" "/etc/systemd/system/$u"; done && sudo systemctl daemon-reload && sudo systemctl enable --now nova-ask-keys.path && sudo systemctl restart nova-ask && sleep 2 && echo "공용 키 줄 수: $(sudo grep -cE '^ANTHROPIC_API_KEY(_B)?=.' /etc/seoks/secrets.env)" && curl -s http://127.0.0.1:8787/ask/health; echo
```

- 끝에 `공용 키 줄 수: 2`와 `{"ok": true, … "keys": 2 …}`가 보이면 성공이에요. 이 화면을 Claude에게 보내 주세요.
- 2026-12-17 확인: seoks.app은 이제 .py 파일을 내주지 않아요(가판대 화면이 나옴). 그래서 공개 저장소(raw.githubusercontent.com)에서 받아요. `grep`에서 멈추면 5분쯤 뒤 다시 붙여 넣어요.
- `공용 키 줄 수: 0`이면 공용 키가 다른 곳에 있는 것이라 Nova는 지금처럼 `/etc/nova-ask.env`의 옛 키를 써요(망가지지 않아요). 그때는 Claude에게 알려 주세요.
- 이제 `install.sh set-key`로 Nova 전용 키를 넣을 필요가 없어요(공용 키가 없을 때만 예비로 쓰여요).

## 서버 갱신하기 (2026-12-23: 이어 묻기 — 앞 대화 최근 3쌍)

화면이 `turns`를 함께 보내면 앞 대화를 이어서 답해요. 옛 서버는 이 칸을 그냥 지나치므로 화면이 먼저 올라가도 탈이 없어요(서버를 갱신해야 이어 묻기가 켜져요).

```bash
B="https://seoks.app/nova/%ED%8E%B8%EC%A7%91%EC%8B%A4/site/ask_server"; sudo curl -fsSL "$B/nova_ask.py?v=$(date +%s)" -o /tmp/nova_ask.py && grep -q clean_history /tmp/nova_ask.py && sudo install -m 644 /tmp/nova_ask.py /opt/nova-ask-src/nova_ask.py && sudo install -m 644 /tmp/nova_ask.py /opt/nova-ask/nova_ask.py && sudo systemctl restart nova-ask && sleep 2 && curl -s https://3-34-169-45.sslip.io/ask/health; echo
```

## 서버 갱신하기 (2026-12-02 저녁: 노바와 생각 산책 새 방식 · 질문 2000자)

노바가 아이 말을 보고 다음 질문을 그때그때 만드는 기능(`/ask/socrates` mode `next`)과 질문 2000자를 켜는 한 줄이에요. 새 `nova_ask.py`를 seoks.app에서 받아 바꾸고 서비스만 다시 켜요(Caddy·API 키·별점은 그대로).

```bash
B="https://seoks.app/nova/%ED%8E%B8%EC%A7%91%EC%8B%A4/site/ask_server"; sudo curl -fsSL "$B/nova_ask.py?v=$(date +%s)" -o /tmp/nova_ask.py && grep -q soc_next /tmp/nova_ask.py && sudo install -m 644 /tmp/nova_ask.py /opt/nova-ask-src/nova_ask.py && sudo install -m 644 /tmp/nova_ask.py /opt/nova-ask/nova_ask.py && sudo systemctl restart nova-ask && sleep 2 && curl -s -X POST https://3-34-169-45.sslip.io/ask/socrates -H 'Origin: https://seoks.app' -H 'Content-Type: text/plain' -d '{"mode":"next","topic":"아파트 단지 안에 배달 오토바이가 들어가도 될까?","brief":"","step":1,"total":5,"turns":[],"q":"배달 오토바이를 단지 안까지 들어오게 할 거예요, 막을 거예요?","a":"어 아이들이 다칠 수 있으니까 막아야 해요"}'; echo
```

- 마지막 줄에 `{"heard": ..., "react": ..., "q": ...}`가 보이면 성공이에요. `grep`에서 멈추면(아무것도 안 나옴) seoks.app에 새 파일이 아직 안 올라온 것이니 10분쯤 뒤 다시 붙여 넣어요.
- 새 주소: `POST /ask/socrates` mode `next`(다음 질문), `map`(생각 지도). 횟수 상한은 질문과 따로(`NOVA_SOC_PER_IP_HOUR` 기본 60, `NOVA_SOC_DAILY_MAX` 기본 600). 대화 내용은 기록에 남기지 않아요(글자 수·단계·표정만).

## (지난 안내) 서버 갱신하기 (2026-12-02 오후: 소크라테스와 생각 산책 첫판)

아래 **한 줄**을 브라우저 SSH 창에 붙여 넣으면 새 `nova_ask.py`를 받아(저장소가 비공개라 seoks.app에서 받아요) 서비스를 다시 켜요. 새 사이트 주소(seoks.app)에서 오는 질문·별점도 받게 `/etc/nova-ask.env`에 허용 주소를 한 줄 더해요(이미 그 줄이 있으면 그대로 둬요). API 키·서아 확인 암호·별점은 그대로 남아요.

```bash
B="https://seoks.app/nova/%ED%8E%B8%EC%A7%91%EC%8B%A4/site/ask_server"; sudo curl -fsSL "$B/nova_ask.py?v=$(date +%s)" -o /tmp/nova_ask.py && grep -q soc_pick /tmp/nova_ask.py && sudo cp /tmp/nova_ask.py /opt/nova-ask-src/nova_ask.py && (sudo grep -q '^NOVA_ALLOWED_ORIGINS=' /etc/nova-ask.env || echo 'NOVA_ALLOWED_ORIGINS=https://seoks.app,https://www.seoks.app' | sudo tee -a /etc/nova-ask.env >/dev/null) && sudo bash /opt/nova-ask-src/install.sh && curl -s -X POST https://3-34-169-45.sslip.io/ask/socrates -H 'Origin: https://seoks.app' -H 'Content-Type: text/plain' -d '{"mode":"pick","q":"바꾸겠니?","a":"정들어서 안 바꿔요","options":[{"k":"a","label":"바꿀래요","hint":"바꾼다"},{"k":"b","label":"정들어서 안 바꿔요","hint":"정 추억"}]}'; echo
```

- 마지막 줄에 `{"k": "b", ...}`가 보이면 성공이에요. 이 화면을 복사해 Claude에게 보내 주세요.
- `[멈춤] 80·443을 'MainThread'가 쓰고 있어요`가 나오면 아래 '갱신 한 줄이 … 멈췄을 때' 절의 한 줄을 넣어요.
- 새 주소: `POST /ask/socrates` (대답 고르기 `pick`, 생각 지도 `mode: map`). 횟수 상한은 질문과 따로예요(`NOVA_SOC_PER_IP_HOUR` 기본 60, `NOVA_SOC_DAILY_MAX` 기본 600). 대화 내용은 기록에 남기지 않아요(글자 수와 고른 갈래만).

## 서버 갱신하기 (이미 설치한 서버에 새 기능 넣기: 서아 별점)

이미 설치한 서버는 아래 **한 줄**을 브라우저 SSH 창에 붙여 넣으면 돼요. 새 `nova_ask.py`·`install.sh`·서비스 파일을 받고, 서비스를 다시 켠 뒤, 서아 확인 암호를 물어봐요(화면에 보이지 않게 두 번 입력).

```bash
B="https://raw.githubusercontent.com/hangseokemail-spec/nova/main/%ED%8E%B8%EC%A7%91%EC%8B%A4/site/ask_server"; sudo install -d -m 755 /opt/nova-ask-src && for f in nova_ask.py nova-ask.service install.sh; do sudo curl -fsSL "$B/$f" -o "/opt/nova-ask-src/$f" || echo "받기 실패: $f"; done && sudo bash /opt/nova-ask-src/install.sh && sudo bash /opt/nova-ask-src/install.sh set-seoa-code
```

- API 키와 다른 설정(`/etc/nova-ask.env`)은 그대로 남아요. 질문 답하기도 그대로예요.
- **서아 확인 암호**는 서아 기기에서 별을 처음 누를 때 한 번만 넣는 암호예요. 서아와 편집인만 알게 정하고, 저장소·채팅에 적지 마세요. 바꾸려면 `sudo bash /opt/nova-ask-src/install.sh set-seoa-code`를 다시 하면 돼요(이미 등록한 서아 기기는 그대로 보낼 수 있어요).
- 서아 별점은 서버의 `/var/lib/nova-ask/ratings.json`(권한 600)에 쌓여요. 서아 기기 토큰은 해시로만 `seoa_tokens.json`에 남아요.
- 별점 확인: `curl -s https://3-34-169-45.sslip.io/ask/ratings; echo` (별점 숫자만 나와요)
- 서아 기기를 모두 다시 등록하게 하려면: `sudo rm /var/lib/nova-ask/seoa_tokens.json && sudo systemctl restart nova-ask`

## 1단계. Lightsail에 접속하기

Lightsail 콘솔 → 인스턴스 → **'브라우저를 사용하여 연결'(Connect using SSH)** 을 눌러 검은 창을 엽니다.
아래 명령을 **한 덩어리씩** 복사해 붙여 넣고 Enter를 누르세요.

먼저 보안 업데이트를 권해요(몇 분 걸릴 수 있어요. 커널이 바뀌었다고 나오면 Lightsail 콘솔에서 '재부팅').

```bash
sudo apt update && sudo apt upgrade -y
```

## 2단계. Lightsail 방화벽에서 80·443 열기 (콘솔에서 한 번)

https 인증서를 받고 사이트가 질문을 보내려면 두 문이 열려 있어야 해요.

1. Lightsail 콘솔 → 해당 인스턴스 → **네트워킹(Networking)** 탭
2. **IPv4 방화벽** → **규칙 추가(+ Add rule)**
   - 애플리케이션: **HTTP** (TCP 80) → 저장
   - 다시 규칙 추가 → 애플리케이션: **HTTPS** (TCP 443) → 저장
3. IPv6 방화벽이 켜져 있으면 같은 두 규칙을 거기에도 추가해요.

(이미 다른 웹사이트를 운영 중이라 열려 있으면 그대로 두면 돼요.)

## 3단계. 파일 받기

```bash
mkdir -p ~/nova-ask && cd ~/nova-ask
B="https://raw.githubusercontent.com/hangseokemail-spec/nova/main/%ED%8E%B8%EC%A7%91%EC%8B%A4/site/ask_server"
for f in nova_ask.py nova-ask.service install.sh; do curl -fsSLO "$B/$f" || echo "받기 실패: $f"; done
ls -l
```

`nova_ask.py`, `nova-ask.service`, `install.sh` 세 파일이 보이면 됩니다.

## 4단계. 설치

```bash
cd ~/nova-ask && sudo bash install.sh
```

설치 스크립트가 하는 일:
- 서버 프로그램을 `/opt/nova-ask/`에 넣고, 시스템 서비스 `nova-ask`로 켜요(서버를 다시 켜도 자동으로 켜짐).
- `/etc/nova-ask.env`(설정 파일, 권한 600)를 만들어요. 키 칸은 비어 있어요.
- 80·443 포트가 **비어 있으면** Caddy를 설치해 `3-34-169-45.sslip.io` 인증서를 자동으로 받고 `/ask`를 서버 프로그램으로 넘겨요.
- 80·443을 **이미 nginx나 apache가 쓰고 있으면** Caddy를 깔지 않고 멈춰요. 그때는 아래 '이미 nginx나 apache를 쓰고 있다면'을 보세요.
- 서버 안 방화벽(ufw)이 켜져 있으면 80·443을 열어요.

## 5단계. API 키 넣기 (편집인이 직접)

```bash
cd ~/nova-ask && sudo bash install.sh set-key
```

"Anthropic API 키를 붙여 넣고…"가 나오면 키를 붙여 넣고 Enter를 누르세요.
**입력한 키는 화면에 보이지 않는 게 정상**이에요. 키는 `/etc/nova-ask.env`에만 저장되고, 명령 기록(history)에도 남지 않아요.
(브라우저 SSH 창에서 붙여 넣기가 안 되면 창 오른쪽 아래의 클립보드 아이콘에 키를 넣은 뒤, 창 안에서 마우스 오른쪽 단추나 Ctrl+Shift+V로 붙여 넣어요.)

키를 바꾸고 싶을 때도 같은 명령을 다시 쓰면 돼요. 키는 채팅, 이메일, 저장소 어디에도 적지 마세요.

## 6단계. 동작 확인

```bash
cd ~/nova-ask && sudo bash install.sh check
```

다음처럼 나오면 성공이에요.
- `nova-ask 켜져 있음`
- `{"ok": true, "fake": false, "key": true, ...}`
- 마지막 줄에 `{"a": "하늘이 파란 까닭은 ..."}` 처럼 답이 나옴

직접 확인하고 싶으면:

```bash
curl -s https://3-34-169-45.sslip.io/ask/health; echo
curl -s -X POST https://3-34-169-45.sslip.io/ask -H 'Origin: https://hangseokemail-spec.github.io' -H 'Content-Type: text/plain' --data '{"q":"별은 왜 반짝여요?","issue":2}'; echo
```

https가 안 열리면(방화벽을 막 연 경우) 1~2분 기다렸다가 다시 해 보세요. 그래도 안 되면 `sudo journalctl -u caddy -n 50`을 보세요.

## 7단계. 사이트에 주소 넣기 (진행 담당 또는 편집인)

저장소 맨 위 `config.js`의 `askUrl`에 주소를 넣고 커밋·push 하면 정식 사이트에서 바로 답이 나와요.

```js
window.SEOA_CONFIG = { gasUrl: "", askUrl: "https://3-34-169-45.sslip.io/ask" };
```

---

## 설정 바꾸기

`sudo nano /etc/nova-ask.env` 로 열어 숫자를 바꾼 뒤 `sudo systemctl restart nova-ask`.
(이 파일에는 키가 있으니 화면을 다른 사람에게 보여 주지 마세요.)

| 이름 | 기본값 | 뜻 |
|---|---|---|
| `NOVA_MODEL` | `claude-sonnet-5-6` | 답하는 모델 |
| `NOVA_MAX_TOKENS` | `700` | 답 길이 상한 |
| `NOVA_PER_IP_HOUR` | `20` | 한 IP가 한 시간에 물을 수 있는 횟수 |
| `NOVA_DAILY_MAX` | `300` | 하루(한국 시각) 전체 질문 상한. 요금이 걱정되면 줄여요 |
| `NOVA_FAKE` | `0` | `1`이면 API를 부르지 않고 '시험용 답'만 돌려줘요 |
| `NOVA_ALLOWED_ORIGINS` | (비어 있음) | 더 허용할 사이트 주소(쉼표로 구분) |
| `NOVA_SEOA_CODE` | (비어 있음) | 서아 확인 암호. `install.sh set-seoa-code`로 넣어요. 비어 있으면 서아 기기 등록을 받지 않아요 |

- 키 없이 연결만 시험하기: `sudo bash install.sh fake on` → 확인 뒤 `sudo bash install.sh fake off`
- 기록 보기: `sudo journalctl -u nova-ask -n 50` (질문 내용은 기록하지 않고 글자 수와 걸린 시간만 남겨요)
- 잠시 끄기: `sudo systemctl stop nova-ask` / 다시 켜기: `sudo systemctl start nova-ask`
- 횟수 기록은 서버 프로그램을 다시 켜면 처음부터 다시 세요.
- Anthropic 콘솔에서 이 키에 **월 사용 한도**를 걸어 두면 더 안전해요.

## 이미 nginx나 apache를 쓰고 있다면

설치 스크립트가 멈췄다면, 서버 프로그램만 먼저 깔아요.

```bash
cd ~/nova-ask && sudo NOVA_NO_HTTPS=1 bash install.sh
```

그다음 이미 https가 붙은 사이트(예: `example.com`) 설정에 아래 줄을 넣어요. 그러면 주소는 `https://example.com/ask`가 되고, `config.js`의 `askUrl`에 그 주소를 넣어요.
(https 인증서가 없는 사이트라면 Caddy 쪽이 더 쉬워요. 이때는 Caddy를 다른 포트로 돌리기보다, 기존 웹서버에 인증서를 붙이는 편이 좋아요. 예: `sudo apt install certbot python3-certbot-nginx && sudo certbot --nginx`)

**nginx** (`/etc/nginx/sites-available/<사이트 파일>`의 `server { listen 443 ssl; ... }` 안):

```nginx
location /ask {
    proxy_pass http://127.0.0.1:8787;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_read_timeout 60s;
    client_max_body_size 16k;
}
```

```bash
sudo nginx -t && sudo systemctl reload nginx
```

**apache** (`<VirtualHost *:443>` 안. 먼저 `sudo a2enmod proxy proxy_http`):

```apache
ProxyPass        /ask http://127.0.0.1:8787/ask
ProxyPassReverse /ask http://127.0.0.1:8787/ask
ProxyTimeout 60
```

```bash
sudo apachectl configtest && sudo systemctl reload apache2
```

## 지우기

```bash
sudo systemctl disable --now nova-ask
sudo rm -f /etc/systemd/system/nova-ask.service /etc/nova-ask.env
sudo rm -rf /opt/nova-ask
sudo systemctl daemon-reload
```
Caddy까지 지우려면 `/etc/caddy/Caddyfile`에서 `# Nova 질문 서버` 아래 덩어리를 지우거나 `sudo apt remove caddy`.

## 파일

- `nova_ask.py` 서버 프로그램 / `nova-ask.service` 시스템 서비스 / `install.sh` 설치·키 넣기·확인
- `test_nova_ask.py` 키 없이 하는 시험(CORS, 글자 수, 횟수 제한): `python3 test_nova_ask.py`
