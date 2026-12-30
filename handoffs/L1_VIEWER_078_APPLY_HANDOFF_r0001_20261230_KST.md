# Viewer 0.7.8 적용 인계서 · 한 번 붙여 넣고 마지막에 한 번 회신

**r0001 · 2026-12-30 KST · L1-WORKSPACE-RAG-20261111-001 · 업무 GPT 및 Linux 실행 담당자용**

**목표**　새 Work 화면을 0.7.7에서 0.7.8로 바꾼다. 같은 요청으로 남아 있던 공개 범위 확인(18행 d)과 Knowledge 연동 확인(19행)도 끝낸다.

**지금 상태**　Work 메뉴는 0.7.7 새 화면을 연다(회신 `18 11101 09`). Viewer 0.7.8, Workflow 1.6.86, Kernel 0.7.53은 [Release](https://github.com/wonhwipark/L1Work/releases/tag/public-skills-20261230-record-quality-078)로 게시했다. 사내에는 아직 적용하지 않았다.

## 1. 업무 GPT에 전달할 요청

```text
저장소 wonhwipark/L1Work · 브랜치 main
handoffs/L1_VIEWER_078_APPLY_HANDOFF_r0001_20261230_KST.md 의 §3부터 §7까지 순서대로 끝까지 진행해줘.
중간에 묻거나 보고하지 말고, 막히면 문서 기준 안에서 스스로 원인을 찾아 고치고 계속해줘.
새 Work 화면을 0.7.7에서 0.7.8로 바꾸는 것은 승인할게. 문제가 있으면 바로 0.7.7로 되돌려줘.
기존 Viewer는 재시작하지 말고, 메뉴·보안 규칙·계정·권한·원장·메모·예약은 바꾸지 마.
확인하지 못한 것은 추측하지 말고 0으로 적어줘.
다 끝나면 마지막에 18행, 19행, 20행 세 줄과, 내가 꼭 결정해야 할 일이 있으면 그것만 한 번에 알려줘.
회신에는 경로·주소·계정·업무 내용·오류 원문을 넣지 마.
```

## 2. 바뀌는 것

| 구성 | 바뀌는 것 | 적용하는 곳 |
|---|---|---|
| Viewer 0.7.8 | 업무 상세 맨 위에 상태, 한 줄 결론, 남은 일 하나를 크게 보여 준다. README에 있던 기술적 결정과 이유도 나온다. [운영 구조]를 누르면 연관 스킬을 그림으로 보여 준다 | `~/viewer-live/0.7.8` 새 폴더. §5 |
| Workflow 1.6.86 · Kernel 0.7.53 | “SOC-1234 빈 기록 알려줘”라고 하면 비어 있는 원인과 이유를 최대 3개 묻고, 승인받은 답만 저장한다 | 공용 스킬 폴더. Skill Updater가 Release에서 가져간다. §6 |

두 곳은 따로 움직인다. 새 Work 화면은 자기 폴더에 든 Workflow와 Kernel 사본을 쓰므로, 공용 스킬이 아직 갱신되지 않았어도 §5를 진행한다. 기존 기록은 고치지 않고 자동으로 채우지도 않는다.

## 3. 공개 범위 확인 · 18행 d

읽기만 한다.

1. `ss -ltnH 'sport = :18770'`의 주소가 `127.0.0.1` 하나뿐인지 본다. 시작 파일에서 포트를 바꿨다면 그 번호로 본다.
2. 기존 서버가 듣는 주소와 포트가 전환 전 기록(B0)과 같은지 본다.
3. 메인 화면의 `Content-Security-Policy` 응답 머리글과 서버 코드의 해당 부분이 B0 원본과 같은지 본다.

셋 다 맞으면 1이다. 비교할 B0 기록이 없으면 0이다. **1번 주소가 `127.0.0.1`이 아니면** `~/viewer-live/ON`을 지우고 새 Work만 멈춘 뒤 2로 적고, §5는 하지 않는다. 2번이나 3번이 다르면 고치지 말고 2로 적은 뒤 계속한다. 기존 주소의 공개 범위를 되돌리는 일은 사용자가 정한다.

## 4. Knowledge 연동 확인 · 19행

[Knowledge 연동 구조 r0002](https://github.com/wonhwipark/L1Work/blob/main/handoffs/L1_KNOWLEDGE_VIEWER_LINK_STRUCTURE_HANDOFF_r0002_20261230_KST.md)의 §5를 그대로 한다. 결과 문서 하나를 만드는 것 말고는 읽기만 한다. 10번과 11번은 지금 켜져 있는 새 Work로 본다. 막힌 번호는 0으로 두고 §5로 넘어간다. 19행은 마지막에 함께 회신한다.

## 5. 새 Work 화면 0.7.8 적용

§9의 코드를 `~/viewer-live/job/apply_078.sh`로 저장하고 해시를 확인한다.

```sh
cd ~/viewer-live/job
echo "836db0837361d43e87d15b2c490946808b1393f2a5a6ac471b684c961cc76462  apply_078.sh" | sha256sum -c
sh apply_078.sh install && sh apply_078.sh try && sh apply_078.sh swap
```

| 단계 | 하는 일 | 성공 표시 |
|---|---|---|
| `install` | 세 ZIP을 받아 해시를 확인하고 새 폴더에 설치한다. 연결 파일은 0.7.7 것을 복사해 지원 버전 목록만 고친다. 운영 화면에는 영향이 없다 | `INSTALL PASS` |
| `try` | 지금 쓰는 시작 파일에서 버전과 포트만 바꾼 사본을 만들어 비어 있는 다른 포트에서 켠다. 목록, 상세 5건, 쓰기 차단을 확인하고 끈다 | `TRY PASS` |
| `swap` | 0.7.7 새 Work를 끄고 같은 포트에서 0.7.8을 켠다. 확인에 실패하면 스스로 0.7.7로 되돌린다. 바꾸는 몇 초 동안 Work를 누르면 기존 Work가 열린다 | `SWAP PASS` |
| `back` | 0.7.7로 되돌린다. 문제가 있을 때만 쓴다 | `BACK PASS` |

`STOP`이 나오면 그 단계에서 멈춘 것이고, 운영 화면은 0.7.7이다. `SWAP_FAILED_CHECK_NOW`만 예외다.

| 표시 | 할 일 |
|---|---|
| `DOWNLOAD …` | Skill Updater가 Release를 받는 방식으로 ZIP 세 개를 받아 `~/viewer-live/zip-078`에 두고 `install`을 다시 한다 |
| `ZIP_HASH` | 그 폴더의 해당 ZIP을 지우고 다시 받는다. 해시 확인을 빼지 않는다 |
| `NO_077`, `LINK_CODE` | 0.7.7 설치 폴더의 이름이나 연결 파일이 문서와 다르다. 실행 중인 새 Work의 폴더를 찾아 스크립트의 폴더 목록에 넣는다. 연결 파일의 해시가 다르면 [통합 인계서 r0005](https://github.com/wonhwipark/L1Work/blob/main/handoffs/L1_VIEWER_077_INTEGRATED_SWITCH_HANDOFF_r0005_20261230_KST.md) §10의 코드를 쓴다 |
| `PREFLIGHT` | `~/viewer-live/0.7.8/preflight.json`에서 이유를 본다 |
| `NO_PORT`, `START_FILE` | 현장의 시작 파일 모양이 다르다. 폴더, 버전, 포트 세 값만 바꾼 `start_new_work_078.sh`를 직접 만든다. 포트 줄은 `PORT="${TRY_PORT:-18770}"`로 쓴다. 원장 경로, 메뉴, bwrap 제한은 그대로 둔다. `try`의 확인은 직접 한다 |
| `TRY` | `~/viewer-live/job/try_078.err`를 본다. 특정 업무의 상세만 실패하면 0.7.7에서도 실패하는지 비교한다 |
| `PORT_BUSY` | 새 Work가 30초 안에 꺼지지 않았다. 강제로 끄지 말고 누가 다시 켜는지 찾는다. 다른 이름의 서비스로 등록했다면 스크립트의 `UNIT`을 그 이름으로 바꾼다 |
| `SWAP_FAILED_CHECK_NOW` | 0.7.7도 확인되지 않았다. `~/viewer-live/ON`을 지워 메뉴가 기존 Work를 열게 하고, `start_new_work_077.sh`로 0.7.7을 켠다. 켜지면 `ON`을 다시 만든다 |

스크립트를 고쳤으면 `sh -n`으로 문법을 보고 `try`부터 다시 한다. 읽기 전용 제한, 해시 확인, `127.0.0.1`은 빼거나 바꾸지 않는다. 같은 단계가 세 번 실패하면 0.7.7로 둔 채 §6으로 넘어간다. 0.7.7 폴더는 지우지 않는다.

## 6. 공용 스킬과 화면 확인 · 20행

| 회신 위치 | 확인 | 적는 숫자 |
|---|---|---|
| 20a | 브라우저에서 메뉴의 Work를 누른다. 머리글에 Viewer 0.7.8이 있고, 업무 상세가 열리고, [운영 구조]가 열리고 닫힌다 | 1 모두 됨, 2 안 되는 것이 있음 |
| 20b | 공용 폴더의 Workflow와 Kernel 버전 | 1 1.6.86과 0.7.53, 2 둘 중 하나만 바뀜, 0 아직 갱신 전 |
| 20c | 20b가 1일 때, 업무 하나에 “빈 기록 알려줘”라고 한다. 질문만 받고 **답하거나 저장하지 않는다** | 1 질문이 나오거나 빈 기록이 없다고 나옴, 2 오류 |
| 20d | Today, Knowledge, 기존 Work가 전과 같이 열린다 | 1 같음, 2 다름 |
| 20e | 마지막 상태 | 1 0.7.8 사용 중, 2 0.7.7 사용 중 |

- 20b가 0이면 기다리거나 직접 설치하지 않는다. Skill Updater가 다음에 가져간다.
- 20b가 2면 Skill Updater의 정상 갱신을 한 번 더 실행한다. 그래도 하나만 바뀌어 있으면 2로 적는다. 둘은 함께 쓰는 버전이다.
- 20a나 20d가 2이고 원인이 0.7.8이면 `sh apply_078.sh back`을 하고 20e를 2로 적는다.

## 7. 마지막 회신

세 줄을 한 번에 보낸다. 확인하지 못한 자리는 0이다.

```text
18 111d1 검산
19 답 11개 · 합의 끝자리
20 abcde 검산
```

18행과 20행의 검산은 `(6 × 행번호 + a + 2b + 3c + 4d + 5e) % 11`을 두 자리로 적은 것이다. 모두 통과하면 `18 11111 02`와 `20 11111 03`이고, 공용 스킬이 아직 갱신 전이면 `20 10011 09`다.

회신한 뒤 사용자는 평소처럼 업무 하나를 열어 상태, 결론, 남은 일이 3초 안에 들어오는지만 보면 된다. 어렵게 느껴질 때만 알려 주면 된다.

## 8. 확인한 것과 하지 못한 것

- **PASS · 가상 원장**　[r0006](https://github.com/wonhwipark/L1Work/blob/main/handoffs/L1_VIEWER_077_MENU_SWITCH_HANDOFF_r0006_20261230_KST.md) §3의 시작 파일을 bubblewrap으로 켠 0.7.7에서 §9 스크립트를 그대로 실행했다. Release 다운로드, 설치, 다른 포트 시험, 교체, 복귀, 다시 교체, 교체 실패 때 자동 복귀를 확인했다. 원장 파일은 하나도 바뀌지 않았고 포트는 `127.0.0.1`에서만 열렸다.
- **PASS · 패키지**　지원하는 다섯 버전 조합, 섞인 조합 차단, 숨긴 기록과 권한 회수, Chrome 화면 시험. Workflow와 Kernel은 이전 게시본과 비교해 새로 실패한 시험이 없다. 0.7.53이 쓴 원장을 0.7.7 화면과 Kernel 0.7.52도 읽는다.
- **NOT_RUN**　사내 적용, 사용자 서비스로 켠 새 Work의 교체, 기존 Work가 새 Kernel의 기록을 읽는지, 사람이 3초 안에 파악하는지, 독립 리뷰.
- [운영 구조] 그림에서 기존 화면이 Knowledge를 읽는 방식은 “확인 중”으로 나온다. 19행 회신으로 다음 버전에서 채운다.

## 9. `apply_078.sh`

UTF-8, BOM 없음, LF, 마지막 줄바꿈 한 개 기준 **7,428 bytes**, SHA-256 `836db0837361d43e87d15b2c490946808b1393f2a5a6ac471b684c961cc76462`.

```sh
#!/bin/sh
# 새 Work 화면을 0.7.7에서 0.7.8로 바꾼다. 기존 Viewer, 원장, 권한, 공용 스킬은 건드리지 않는다.
#   sh apply_078.sh install | try | swap | back
set -eu
V="$HOME/viewer-live"
N="$V/0.7.8"
START="$V/job/start_new_work.sh"
OLD="$V/job/start_new_work_077.sh"
NEW="$V/job/start_new_work_078.sh"
UNIT=l1-viewer-work-077.service
URL=https://github.com/wonhwipark/L1Work/releases/download/public-skills-20261230-record-quality-078
stop() { echo "STOP $1"; exit 1; }

port() { sed -n 's/^PORT="\{0,1\}\(\${TRY_PORT:-\)\{0,1\}\([0-9][0-9]*\).*/\2/p' "$1" | head -1; }

pids() { pgrep -u "$(id -u)" -f "serve_work\.py run_work:app $1\$" || true; }

halt() {  # 이 포트의 새 Work만 끈다
  p=$(pids "$1"); [ -z "$p" ] || kill -TERM $p 2>/dev/null || true
  i=0; while [ -n "$(pids "$1")" ]; do i=$((i+1)); [ $i -le 30 ] || stop "PORT_BUSY"; sleep 1; done
}

look() {  # 포트, 버전: 화면, 목록, 상세 5건, 쓰기 차단
  python3 -B - "$1" "$2" "$V" <<'PY'
import json, sys, time, urllib.error, urllib.parse, urllib.request
port, ver, home = sys.argv[1:]
base = f"http://127.0.0.1:{port}/work-new/"
web = urllib.request.build_opener(urllib.request.ProxyHandler({}))
def get(path="", method="GET"):
    try:
        with web.open(urllib.request.Request(base + path, method=method), timeout=20) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, b""
    except OSError:
        return 0, b""
for _ in range(40):
    code, page = get()
    if code == 200:
        break
    time.sleep(.5)
if code != 200 or f"Viewer {ver}".encode() not in page:
    sys.exit("CHECK page FAIL")
code, body = get("api/works")
data = json.loads(body) if code == 200 else {}
works = data.get("items") or []
if not works:
    sys.exit("CHECK list FAIL")
good, slow = 0, 0
for w in works[:5]:
    t = time.time()
    c, b = get("api/detail?" + urllib.parse.urlencode({"work_id": w["id"], "scope": data["scope"]}))
    good += c == 200
    slow = max(slow, time.time() - t)
if good != len(works[:5]) or get("api/works", "POST")[0] != 405:
    sys.exit("CHECK detail FAIL")
print(f"CHECK PASS {ver} works={len(works)} detail={good} slowest={slow:.1f}s")
PY
}

run() {  # 새 Work를 켠다
  if systemctl --user is-enabled "$UNIT" >/dev/null 2>&1; then systemctl --user restart "$UNIT"
  else setsid nohup /bin/sh "$START" >/dev/null 2>&1 </dev/null & fi
}

put() {  # 시작 파일을 한 번에 바꾼다
  cp -p "$1" "$START.new" && mv -f "$START.new" "$START"
}

change() {  # 시작 파일, 버전
  P=$(port "$START"); [ -n "$P" ] || stop "NO_PORT"
  systemctl --user stop "$UNIT" >/dev/null 2>&1 || true
  halt "$P" && put "$1" && run && look "$P" "$2"
}

case "${1:-}" in
install)
  [ ! -f "$N/INSTALLED" ] || { echo "INSTALL PASS (already)"; exit 0; }
  [ ! -e "$N" ] || mv "$N" "$N-failed-$(date +%s)"   # 중간에 멈춘 설치는 지우지 않고 옮긴다
  T=
  for d in 0.7.7-job 0.7.7 0.7.7-job2; do
    f="$V/$d/link/viewer_run_link.py"
    [ -f "$f" ] || continue
    [ "$(sha256sum "$f" | cut -d' ' -f1)" = a513d2e0a5ad5b039c57d36e3fc628958c873adb2dffccc19ca7f607307dbdae ] || continue
    T="$V/$d"; break
  done
  [ -n "$T" ] || stop "NO_077"
  Z="${ZIP_DIR:-$V/zip-078}"; mkdir -p "$Z"; cd "$Z"
  for z in l1-workspace-viewer_v0_7_8_1229.zip l1-fix-workflow_v1_6_86_1229.zip work-ledger-kernel_v0_7_53_1229.zip; do
    [ -f "$z" ] || { curl -fsSL -o "$z.part" "$URL/$z" && mv "$z.part" "$z"; } || stop "DOWNLOAD $z"
  done
  sha256sum -c <<'SUMS' || stop "ZIP_HASH"
1fc1c13cd4aae6014232912775438407760fe8572fcff2cd23d0448f038026dc  l1-workspace-viewer_v0_7_8_1229.zip
93aa50f04897e76bb395e21c5507299ec08c00cd6723289213a0fe24f15214d4  l1-fix-workflow_v1_6_86_1229.zip
aee63a124ff6b1ed96b8d3323510bed7c60c2245ba467852a1d39305b32d0849  work-ledger-kernel_v0_7_53_1229.zip
SUMS
  mkdir "$N" "$N/pkg" "$N/workflow" "$N/kernel" "$N/link" "$N/stage" "$N/entry"
  mkdir "$N/stage/l1-workspace-viewer" "$N/entry/l1-workspace-viewer"
  python3 - "$Z" "$N" <<'PY'
import sys, zipfile
z, n = sys.argv[1:]
for name, to in (("l1-workspace-viewer_v0_7_8_1229", "pkg"), ("l1-fix-workflow_v1_6_86_1229", "workflow"),
                 ("work-ledger-kernel_v0_7_53_1229", "kernel")):
    zipfile.ZipFile(f"{z}/{name}.zip").extractall(f"{n}/{to}")
PY
  python3 -B "$N/pkg/l1-workspace-viewer_v0_7_8_1229/install.py" \
    --dest "$N/stage/l1-workspace-viewer" --entry "$N/entry/l1-workspace-viewer"
  cp -p "$T"/link/*.py "$N/link/"; chmod u+w "$N/link/viewer_run_link.py"
  python3 - "$N/link/viewer_run_link.py" <<'PY'
import sys
p = sys.argv[1]
s = open(p, encoding="utf-8", newline="").read()
OLD = '''    pairs = {"0.7.5": ["1.6.84", "0.7.52"], "0.7.6": ["1.6.85", "0.7.52"],
             "0.7.7": ["1.6.85", "0.7.52"]}
'''
NEW = '''    pairs = {"0.7.5": [["1.6.84", "0.7.52"]], "0.7.6": [["1.6.85", "0.7.52"]], "0.7.7": [["1.6.85", "0.7.52"]],
             "0.7.8": [["1.6.85", "0.7.52"], ["1.6.86", "0.7.53"]]}
'''
for a, b in ((OLD, NEW),
             ("!= pairs[release.name]:", "not in pairs[release.name]:")):
    if s.count(a) != 1:
        sys.exit("STOP LINK_CODE")
    s = s.replace(a, b)
open(p, "w", encoding="utf-8", newline="").write(s)
PY
  cd "$N/link"; sha256sum -c <<'SUMS' || stop "LINK_HASH"
30ea0817484f7bec27e5e2c7e8bc2aa6c7693de1468187eaee26298b1ee6dc4b  viewer_run_link.py
28c29dde40332de397938d051bc2f1afeb7113b56fa32e93cb9bb06d577db36f  work_live.py
c5de7a5b6e294341b079d3f0a44c636a613ca3b8f3871f69b5101f41d87dd94d  work_readonly.py
e4b1040585cd4e3fc38fd91349a5430e4171a2c54ba8826573b5be29f7bb9a75  run_work.py
7aeb108dfcea0dba76b1727e2aff0f2eb2f2a3ba010b0bf06539ef83b5665812  site_policy.py
SUMS
  R="$N/stage/l1-workspace-viewer/releases/0.7.8"
  PYTHONPATH="$N/link:$R/integration:$N/workflow/l1-fix-workflow:$N/kernel" python3 -B "$R/integration/preflight.py" >"$N/preflight.json" || stop "PREFLIGHT"
  python3 - "$N/preflight.json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
if d["status"] != "PASS" or d["checks"]["combination"]["loaded"] != ["1.6.86", "0.7.53"]:
    sys.exit("STOP PREFLIGHT")
PY
  touch "$N/INSTALLED"; echo "INSTALL PASS" ;;
try)
  [ -f "$N/INSTALLED" ] || stop "RUN_INSTALL_FIRST"
  P=$(port "$START"); [ -n "$P" ] || stop "NO_PORT"
  # 현장에서 맞춘 원장 경로, 메뉴, bwrap 제한은 그대로 두고 세 줄만 바꾼다
  sed -e 's|^T=.*|T="$HOME/viewer-live/0.7.8"|' -e '/^R=/s|releases/0\.7\.7|releases/0.7.8|' \
      -e "s|^PORT=.*|PORT=\"\${TRY_PORT:-$P}\"|" "$START" >"$NEW"
  [ "$(grep -c -e '^T="$HOME/viewer-live/0.7.8"' -e '^R=.*releases/0\.7\.8' -e '^PORT="${TRY_PORT' "$NEW")" = 3 ] || stop "START_FILE"
  grep -q '0\.7\.7' "$NEW" && stop "START_FILE"
  Q=$(python3 -c 'import socket;s=socket.socket();s.bind(("127.0.0.1",0));print(s.getsockname()[1])')
  TRY_PORT=$Q setsid nohup /bin/sh "$NEW" >/dev/null 2>"$V/job/try_078.err" </dev/null &
  ok=0; look "$Q" 0.7.8 || ok=1
  halt "$Q"; [ $ok = 0 ] || stop "TRY"
  echo "TRY PASS" ;;
swap)
  [ -f "$NEW" ] || stop "RUN_TRY_FIRST"
  cmp -s "$START" "$NEW" && stop "ALREADY_078"
  cp -p "$START" "$OLD"
  if (change "$NEW" 0.7.8); then echo "SWAP PASS"
  else (change "$OLD" 0.7.7) && stop "SWAP_FAILED_BACK_TO_077"; stop "SWAP_FAILED_CHECK_NOW"; fi ;;
back)
  [ -f "$OLD" ] || stop "NO_077_START"
  change "$OLD" 0.7.7 && echo "BACK PASS" ;;
*) stop "install | try | swap | back" ;;
esac
```
