# Viewer 0.7.7 Work 메뉴 전환 인계서 · 남은 연결, 재시작, 복귀

**r0006 · 2026-12-30 KST · L1-WORKSPACE-RAG-20261111-001 · 업무 GPT 및 Linux 실행 담당자용**

**목표**　기존 주소의 Work 메뉴를 누르면 새 Work 화면이 새 탭으로 열리게 한다. 기존 주소와 메뉴 구성, Today, Knowledge, 기존 Work는 그대로 둔다.

**지금 상태**　설치와 읽기 전용 시험은 사내에서 통과했다. **메뉴는 아직 바뀌지 않았다.** 자동 전환은 세 곳에서 멈췄고, 셋 다 실제 서버 코드를 봐야 풀 수 있다. 그래서 job-list 대신 이 문서로 이어서 한다. 남은 일은 이 문서만 보면 된다. 설치를 처음부터 다시 해야 할 때만 [통합 인계서 r0005](L1_VIEWER_077_INTEGRATED_SWITCH_HANDOFF_r0005_20261230_KST.md)의 §4~5와 §10을 쓴다.

## 1. 업무 GPT에 전달할 요청

```text
저장소 wonhwipark/L1Work · 브랜치 main
handoffs/L1_VIEWER_077_MENU_SWITCH_HANDOFF_r0006_20261230_KST.md 대로 Work 메뉴 전환을 이어서 진행해줘.
설치와 읽기 전용 시험은 끝났으니 다시 하지 말고 §3부터 해줘.
Work 메뉴가 이미 새 화면을 열면 바꾸지 말고 그대로 유지하고 알려줘.
§6까지는 묻지 말고 진행하되, 기존 Viewer를 끄기 직전에 반드시 멈추고
17행 숫자와 "재시작해도 될까요?"를 나에게 물어봐줘. 내가 "재시작 승인"이라고 하면 §7을 해줘.
이상이 있으면 §8대로 바로 되돌려줘.
계정, 원장과 폴더의 권한, 공용 스킬, 메모, 예약은 바꾸지 마.
경로·주소·계정은 업무 환경에만 남기고 17행과 18행 숫자만 회신해줘.
```

## 2. 확인된 것과 막힌 곳

2026-12-30 회신: `P 2 1 1 1 1 1 1 1 · 9`, `S 1 1 2 2 2 3 · 1`, `D 1 2 4 2 4 3 1 0 · 7`. 검산은 모두 맞다.

| 통과한 것 | 근거 |
|---|---|
| 고정 버전 설치와 사전 검사 | P 1·2번 |
| 원장을 기본 위치에서 찾고 bubblewrap으로 읽기 전용 제한 | P 3·4번 |
| 실제 업무(최대 40건)의 목록과 상세가 모두 3초 안에 열림 | P 5·6번 |
| 끄기, 쓰기 요청 차단, 제한 없이 켜면 멈춤 | P 7·8번 |
| 기존 서버는 하나, 로그인 없이 열림, 사용자 서비스 기능 있음 | S 1·2번, D 1·7번 |

| 막힌 곳 | 뜻 | 푸는 곳 |
|---|---|---|
| D 6번 = 3, S 5번 = 2 | 서버 코드가 자동으로 고칠 수 있는 모양이 아니다 | §4 |
| D 4번 = 2, S 4번 = 2 | Work는 탭이나 버튼이고, 보안 규칙(CSP)이 화면 안에 직접 쓴 스크립트를 막는다 | §5 |
| D 5번 = 4, S 3번 = 2 | 서버를 서비스가 아니라 로그인 세션이나 백그라운드에서 직접 띄웠다. 끄면 저절로 다시 켜지지 않는다 | §7 |

D 2번 = 2는 메인 화면 파일이 링크를 거치거나 서버 옆 `index.html`이 아니라는 뜻이다. **링크가 아니라 실제 파일을 고친다.** D 3번 = 4는 이름에 Work가 든 항목이 네 개라는 뜻이다. 그중 메뉴의 Work 하나만 고른다.

**지킬 것**　메뉴 이름, 순서, 개수, 기존 화면은 바꾸지 않는다. 원장, 계정, 권한, 메모, 공용 스킬도 바꾸지 않는다. 전환을 마치기 전에는 공용 Viewer·Workflow·Kernel을 갱신하지 않는다. 사내 전체 공개가 기준이며 기존 주소에 들어올 수 있는 범위는 넓히지 않는다.

## 3. 새 Work 켜기

운영 화면에는 영향이 없다. 설치본 폴더부터 확인한다. 아래 다섯 해시가 모두 `OK`인 폴더를 `T`로 쓴다. 첫 실행이 옆 폴더에 설치했으므로 `0.7.7-job`일 가능성이 높다. 없으면 `0.7.7`, `0.7.7-job2` 순서로 본다.

```sh
T=~/viewer-live/0.7.7-job
cd "$T/link" && sha256sum -c <<'SUMS'
a513d2e0a5ad5b039c57d36e3fc628958c873adb2dffccc19ca7f607307dbdae  viewer_run_link.py
28c29dde40332de397938d051bc2f1afeb7113b56fa32e93cb9bb06d577db36f  work_live.py
c5de7a5b6e294341b079d3f0a44c636a613ca3b8f3871f69b5101f41d87dd94d  work_readonly.py
e4b1040585cd4e3fc38fd91349a5430e4171a2c54ba8826573b5be29f7bb9a75  run_work.py
7aeb108dfcea0dba76b1727e2aff0f2eb2f2a3ba010b0bf06539ef83b5665812  site_policy.py
SUMS
```

`~/viewer-live/job/start_new_work.sh`로 저장한다. 위쪽 네 값만 현장에 맞춘다. `serve_work.py`와 `work_readonly.py`는 job-list가 이미 만들어 두었다.

```sh
#!/bin/sh
# 새 Work 프로세스. bwrap 제한을 빼면 스스로 멈춘다.
set -eu
T="$HOME/viewer-live/0.7.7-job"   # 위에서 확인한 폴더
LEDGER="$HOME/.l1-ledger"         # 운영 원장의 실제 경로
PORT=18770                        # 비어 있는 포트
export WORK_MENU='{}'             # 자기 주소가 있는 기존 메뉴만. 예: {"Today": "/today", "Knowledge": "/knowledge"}
V="$HOME/viewer-live"
R="$T/stage/l1-workspace-viewer/releases/0.7.7"
export PYTHONPATH="$T/link:$R/integration:$T/workflow/l1-fix-workflow:$T/kernel"
export PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
export WORK_LEDGER="$(readlink -f "$LEDGER")" WORK_PROBE="$V/probe" WORK_HTML="$R/dist/work/index.html"
export WORK_PREFIX=/work-new/ OLD_WORK=/work WORK_ON_FILE="$V/ON"
exec bwrap --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp --unshare-pid --cap-drop ALL -- \
  python3 -B "$V/job/serve_work.py" run_work:app "$PORT"
```

`python3`는 3.10 이상이어야 한다. 켜는 방법은 `loginctl show-user "$(id -un)" -p Linger`로 정한다.

- **`Linger=yes`**　사용자 서비스로 등록한다. 로그아웃하거나 서버를 다시 켜도 유지된다.
- **`Linger=no`**　사용자 서비스는 로그아웃할 때 꺼진다. 기존 Viewer를 띄운 방식과 같게 `setsid nohup … >/dev/null 2>&1 &`로 켠다. 서버를 재부팅하면 다시 켜야 한다. Linger 설정은 바꾸지 않는다.

```ini
# ~/.config/systemd/user/l1-viewer-work-077.service
[Unit]
Description=L1 Viewer Work 0.7.7 (read-only)
[Service]
ExecStart=/bin/sh %h/viewer-live/job/start_new_work.sh
Restart=on-failure
RestartSec=5
[Install]
WantedBy=default.target
```

켠 뒤 `~/viewer-live/ON` 파일을 만든다. `http://127.0.0.1:18770/work-new/`가 열리고 `/work-new/api/works`에 업무 목록이 나오면 된다. 이 포트는 서버 안에서만 열린다.

## 4. 기존 서버에 새 경로 하나 추가

실행 중인 `wikiui-live-server.py`와 그 파일이 불러오는 사내 코드를 읽고 **GET 요청을 처음 받는 곳**을 찾는다. 이 단계에서는 원본을 고치지 말고 `~/viewer-live/switch/new/`의 사본에서 작업한다.

어떤 구조든 아래 다섯 가지를 지킨다.

1. 경로가 `/work-new/`로 시작하는 GET만 `127.0.0.1:18770`으로 넘긴다. 경로와 쿼리는 자르거나 바꾸지 않는다.
2. 상태 코드, 머리글, 본문을 그대로 돌려준다. **기존 화면의 보안 머리글(CSP)을 이 경로에 덧붙이지 않는다.** 새 화면이 자기 머리글을 보낸다.
3. 새 Work에 연결되지 않거나 꺼져 있으면 `/work-new/`는 메인 화면으로 302, 나머지는 503으로 답한다.
4. 접속 기록에 이 경로의 쿼리를 남기지 않는다.
5. 다른 경로, 로그인, 메모 저장 코드는 건드리지 않는다.

파이썬 `http.server` 계열이면 아래 함수를 그대로 쓰고, GET 처리의 첫 줄에 `if forward_new_work(self): return`을 넣는다. 처리 클래스가 함수 안에 있거나 다른 모듈에서 상속돼도 같다. 다른 웹 프레임워크라면 같은 규칙으로 경로 하나를 추가한다.

```python
def forward_new_work(self):
    """/work-new/ 아래 GET만 새 Work 프로세스로 넘긴다. 처리했으면 True."""
    import http.client
    path = self.path.split("?", 1)[0]
    if self.command != "GET" or not path.startswith("/work-new/"):
        return False
    link = http.client.HTTPConnection("127.0.0.1", 18770, timeout=20)
    try:
        link.request("GET", self.path)
        got = link.getresponse()
        code, body = got.status, got.read()
        head = [(k, v) for k, v in got.getheaders() if k.lower() not in
                ("connection", "content-length", "date", "server", "transfer-encoding", "location")]
    except (OSError, http.client.HTTPException):
        code, body, head = (302 if path == "/work-new/" else 503), b"", [("Cache-Control", "no-store")]
    finally:
        link.close()
    if code == 302:
        head.append(("Location", "/"))  # 메인 화면 주소가 다르면 그 주소로 바꾼다
    self.log_request = lambda *a, **k: None  # 업무 ID가 접속 기록에 남지 않게 한다
    try:
        self.send_response(code)
    finally:
        del self.log_request
    for key, value in head:
        self.send_header(key, value)
    self.send_header("Content-Length", str(len(body)))
    self.end_headers()
    self.wfile.write(body)
    return True
```

## 5. Work 메뉴 바꾸기

메인 화면 파일도 사본에서 고친다. 바꾸는 것은 두 가지다.

1. 메뉴의 Work 항목 **하나**에 `data-open-new-work` 속성을 더한다. 이름, 클래스, 기존 동작은 그대로 둔다. 화면을 스크립트가 그린다면 그 스크립트에서 Work 항목에만 이 속성을 준다.
2. `<head>` 안에 `<script src="/new-work-menu.js" defer></script>` 한 줄을 넣는다. 주소는 기존 서버가 스크립트를 내보내는 방식에 맞춘다. 정적 파일을 내보내지 않는 서버라면 이 파일 하나를 내보내는 경로를 §4와 함께 추가한다. 형식은 `text/javascript; charset=utf-8`이다.

```js
(function () {
  var to = "/work-new/", on = false;
  // 새 Work가 열릴 때만 새 화면으로 보낸다. 꺼져 있으면 기존 Work가 전처럼 열린다.
  function look() {
    fetch(to, {redirect: "manual", cache: "no-store"}).then(
      function (r) { on = r.status === 200; }, function () { on = false; });
  }
  look();
  window.addEventListener("focus", look);
  window.setInterval(look, 60000);
  window.addEventListener("click", function (ev) {
    var hit = ev.target.closest && ev.target.closest("[data-open-new-work]");
    if (!hit || !on) return;
    ev.preventDefault();
    ev.stopImmediatePropagation();
    window.open(to, "_blank", "noopener");
  }, true);
})();
```

**보안 규칙은 완화하지 않는다.** 메인 화면의 CSP를 보고 아래에서 고른다.

| 지금 CSP | 할 일 |
|---|---|
| `script-src`(없으면 `default-src`)에 `'self'`가 있다 | 위 파일을 그대로 쓴다. 규칙을 바꿀 필요가 없다 |
| 해시나 nonce로만 허용한다 | 기존 서버가 화면의 스크립트마다 해시나 nonce를 자동으로 붙이면 그 방식을 따른다. 아니면 이미 허용된 기존 스크립트 파일에 위 코드를 넣을 수 있는지 본다 |
| 위 두 가지로 안 되거나 규칙에 값을 더해야 한다 | 더할 값 하나를 적어 사용자에게 묻는다. `'unsafe-inline'`은 넣지 않는다 |

`connect-src`가 같은 주소를 막으면 `on`이 켜지지 않아 기존 Work가 열린다. 이때도 규칙을 풀지 말고 사용자에게 묻는다.

## 6. 끄지 않고 할 수 있는 연습

1. **원본 보관**　바꿀 파일의 원본, 소유자·모드, SHA-256을 `~/viewer-live/switch/B0/`에 남긴다. 링크라면 실제 파일의 위치도 적는다.
2. **재시작 방법 기록**　아래로 지금 실행 중인 명령을 남긴다. 환경 변수에는 비밀값이 있을 수 있으므로 화면에 출력하거나 회신하지 않는다.

   ```sh
   umask 077; P=<기존 서버의 PID>; B=~/viewer-live/switch/B0
   tr '\0' '\n' < /proc/$P/cmdline > "$B/cmdline"; cp /proc/$P/environ "$B/environ"
   readlink /proc/$P/cwd /proc/$P/exe /proc/$P/fd/1 /proc/$P/fd/2 > "$B/places"
   grep Umask /proc/$P/status > "$B/umask"; ps -o ppid=,lstart= -p $P > "$B/started"
   ```

   누가 띄우는지도 확인한다(실행 스크립트, `crontab -l`의 `@reboot`나 감시 작업, tmux). 감시 작업이 있으면 재시작 때 두 개가 뜨지 않게 순서를 적는다. 서버가 켜진 뒤 서버 코드나 불러오는 파일이 바뀌었으면 재시작할 때 그 변경도 함께 적용된다. 이때는 멈추고 알린다.
3. **사본으로 연습**　서버 코드를 읽어 두 번째로 띄워도 메모나 파일을 쓰지 않는 것이 확실할 때만, 사본을 다른 포트로 띄워 메뉴 전환과 되돌리기를 해 본다. 확실하지 않으면 띄우지 않고 문법 검사(`python3 -m py_compile`)만 한다.
4. **끄기 연습**　`ON` 파일을 지우면 `/work-new/`가 302, 조회가 503이 되는지 보고 다시 만든다.

17행을 적고 **여기서 멈춘다.**

| 회신 위치 | 확인 | 1 | 2 |
|---|---|---|---|
| 17a | 새 Work가 켜지고 목록과 상세가 열린다. 제한을 빼면 `STOP`으로 멈춘다 | 됨 | 안 됨 |
| 17b | 연습 | 사본 서버에서 전환과 복귀까지 됨 | 문법 검사만 함 |
| 17c | 바뀌는 곳이 새 경로, 메뉴용 스크립트 파일과 이를 부르는 한 줄, Work 항목 하나뿐이다 | 맞음 | 더 있음 |
| 17d | 보안 규칙을 바꾸지 않아도 된다 | 맞음 | 값을 더해야 함 |
| 17e | 기존 서버를 같은 명령으로 다시 켜는 방법을 확인했다 | 확인함 | 확인 못 함 |

b가 2인 것은 실패가 아니다. a·c·d·e 가운데 2가 있으면 재시작하지 않는다.

## 7. 재시작과 전환

> **사용자가 "재시작 승인"이라고 한 뒤에만 한다.** 메뉴 전환은 2026-12-30에 승인됐지만, 기존 Viewer를 껐다 켜는 것은 아직 승인되지 않았다. 이 서버는 저절로 다시 켜지지 않는다. **다시 켜지지 않으면 기존 Viewer 전체(Today, Knowledge 포함)가 멈춘 채 남을 수 있다.** 서버에 접속해 직접 켤 수 있는 사람이 있을 때, 사용이 적은 시간에 한다.

1. 원본의 해시가 B0와 같은지 본다. 다르면 멈추고 §6부터 다시 한다. 새 Work와 `ON`이 켜져 있는지도 본다.
2. 서버 코드와 메뉴 파일을 새 사본으로 바꾼다. 소유자와 모드는 그대로 둔다. 재시작 전까지 메뉴를 누른 사람에게는 기존 Work가 열린다.
3. 기존 서버에 `SIGTERM`을 보내고 포트가 비는 것을 확인한다. 30초 안에 끝나지 않으면 강제로 끄지 말고 §8로 간다.
4. **B0에 적은 같은 명령, 같은 폴더, 같은 환경, 같은 umask**로 다시 켠다. 로그아웃해도 남도록 원래 띄우던 방식을 쓴다.
5. 1분 안에 메인 화면이 열리지 않으면 원인을 찾지 말고 바로 §8을 한다.
6. 브라우저에서 메인 화면을 새로 고치고 확인한 뒤 18행을 회신한다.

| 회신 위치 | 확인 | 통과 기준 |
|---|---|---|
| 18a | Work 메뉴 | Work를 누르면 새 탭에 Viewer 0.7.7이 열린다. 검색과 상세가 된다 |
| 18b | 끄기 | `ON`을 지우고 메인 화면을 새로 고치면 Work가 기존 화면을 연다. 확인 뒤 `ON`을 다시 만든다 |
| 18c | Today·Knowledge | 전과 같이 열린다 |
| 18d | 공개 범위 | 기존 주소에 들어올 수 있는 범위가 전과 같다. 새 포트는 서버 밖에서 열리지 않는다 |
| 18e | 결과 | 1 새 화면 유지, 2 기존 화면으로 복귀함 |

## 8. 복귀

**새 화면만 문제일 때**　`~/viewer-live/ON`을 지운다. 재시작이 필요 없다. 이미 열려 있던 메인 화면도 1분 안에 기존 Work로 돌아간다.

**기존 화면에 문제가 있거나 다시 켜지지 않을 때**

1. 서버 코드와 메뉴 파일을 B0 원본으로 되돌리고 해시를 대조한다.
2. 새로 띄운 서버가 남아 있으면 끄고, B0의 같은 명령으로 원본을 켠다.
3. 메인 화면, Today, Knowledge, 기존 Work가 열리는지 본다. 열리지 않으면 바로 사용자에게 알린다.
4. 새 Work 프로세스만 멈춘다. 설치 폴더와 기록은 남긴다.

사내 밖에서 열리거나 비공개로 표시된 기록이 보이면 묻지 말고 `ON`부터 지운다.

## 9. 회신

`행번호 abcde 검산` 형식이다. 1은 통과, 2는 표의 2번, 0은 하지 않음이다. 검산은 `(6 × 행번호 + a + 2b + 3c + 4d + 5e) % 11`을 두 자리로 적는다.

| 회신 | 뜻 |
|---|---|
| `17 11111 07` | 연습까지 통과. 재시작 승인 대기 |
| `17 12111 09` | 문법 검사까지 통과. 재시작 승인 대기 |
| `18 11111 02` | 전환 완료 |
| `18 11112 07` | 기존 화면으로 복귀함 |

경로, 주소, 계정, 업무 ID, 환경 변수, 오류 원문은 회신하지 않는다. 18행이 통과하면 공용 스킬 업데이트를 이어서 한다.

## 10. 확인한 것과 하지 못한 것

- **PASS · 사내**　설치, 사전 검사, 실제 원장의 읽기 전용 조회(§2의 P 줄).
- **PASS · 가상**　이 문서의 시작 스크립트, `forward_new_work`, `new-work-menu.js`를 그대로 꺼내 가상 원장과 기존 Viewer를 흉내 낸 서버에서 시험했다. `script-src 'self'` 규칙 아래 Chromium에서 Work를 눌러 새 탭이 열리는 것, 다른 탭은 그대로인 것, `ON`을 지우거나 새 Work가 멈추면 기존 Work가 열리는 것을 확인했다.
- **NOT_RUN**　사내 서버의 코드 수정과 재시작, 사용자 서비스 등록, 해시·nonce 방식 CSP, 독립 리뷰.
