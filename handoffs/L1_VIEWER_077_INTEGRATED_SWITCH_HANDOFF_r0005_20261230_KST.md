# Viewer 0.7.7 통합 인계서 · 설치, Linux 연결, Work 메뉴 전환, 복귀

**r0005 · 2026-12-30 KST · L1-WORKSPACE-RAG-20261111-001 · 업무 GPT 및 Linux 실행 담당자용**

**목표**　기존 주소의 Work 메뉴를 누르면 새 Work 화면이 열리게 한다. 기존 주소와 메뉴 구성, Today, Knowledge 기능은 그대로 쓴다. 문제가 생기면 Work 메뉴의 연결만 되돌린다.

**r0004에서 바뀐 것**　[r0004](L1_VIEWER_077_INTEGRATED_SWITCH_HANDOFF_r0004_20261230_KST.md)를 대체한다. job-list 0.4.59의 첫 실행은 설치와 읽기 전용 시험을 모두 통과했으나 기존 서버의 주소나 화면 파일을 확정하지 못해 메뉴를 바꾸지 않고 멈췄다(`P: 3 1 1 1 1 1 1 1`, `S: 1 3 0 0 0 3`). **job-list 0.4.60이 이어서 진행한다**(§0). 사용자 승인은 그대로다. **메뉴 전환까지 하고, 이미 바뀌었으면 유지**한다. §2의 버전과 §10의 코드는 바뀌지 않았다.

이 문서 하나로 끝까지 진행한다. [0.7.7 인계](L1_VIEWER_077_WORK_OVERVIEW_HANDOFF_r0001_20261229_KST.md)와 [별도 설치 절차](L1_VIEWER_073_SEPARATE_INSTALL_PROCEDURE_r0001_20261229_KST.md)에서 필요한 내용을 옮겨 왔다.

| 단계 | 하는 일 | 운영 화면 | 시작 조건 | 회신 |
|---|---|---|---|---|
| 1. 확인 (§3) | 새 프로세스를 읽기 전용으로 제한할 방법을 고르고 확인 | 그대로 | Job 실행 또는 §1 요청 | 16행 |
| 2. 설치·연결·연습 (§4~6) | 별도 폴더에 설치하고 새 경로에 연결한 뒤 복귀까지 연습 | 그대로 | 16행 모두 통과 | 17행 |
| 3. 전환 (§7) | Work 메뉴의 연결 한 곳을 바꿈 | **바뀜** | 17행 모두 통과. 사용자 승인 완료(2026-12-30 KST) | 18행 |
| 복귀 (§8) | 메뉴 연결을 되돌림 | 원래대로 | 이상이 보이면 바로 | 18행 |

## 0. job-list가 자동으로 하는 일

`JOB-20261230-VIEWER-MENU-01`은 예약된 Skill Updater가 job-list 0.4.60을 설치한 뒤 한 번 실행된다. 전달문은 필요 없다.

1. **이미 바뀌었는지 본다.** Work 메뉴가 새 화면을 열면 그대로 두고 끝낸다.
2. **기존 서버를 알아본다.** 링크를 거친 폴더, 여러 포트, 다른 이름의 화면 파일, 탭·버튼·스크립트 메뉴, 여러 모양의 처리부를 다룬다. 한 곳에서 막혀도 나머지 질문은 답한다.
3. **설치본을 다시 시험한다.** 실제 원장의 목록과 상세를 읽기 전용으로 연다.
4. **전환한다.** 원본을 보관하고, 새 Work 서비스를 켜고, 새 경로를 넣어 기존 서버를 한 번 다시 시작하고, 메뉴를 바꿨다가 되돌리는 연습을 한 뒤 바꾼다.
5. **확인한다.** 새 목록과 상세가 열리고 기존 화면 응답이 그대로인지 본다. 다르면 원본으로 되돌리고 새 서비스를 지운다.

**탭이나 버튼 메뉴:** 메인 화면에 작은 스크립트 하나를 넣는다. Work를 누르면 새 화면이 새 탭에서 열린다. 새 Work가 꺼져 있으면 기존 Work가 전처럼 열린다. 이 Job은 화면을 누르지 못하므로 결과는 S 6번이 6이며 사람이 한 번 눌러 확인한다.

**하지 않는 일:** 원장 쓰기, 계정·권한 변경, 공용 스킬·메모·예약 변경, 기존 Work 화면 제거. 다시 살아난다는 보장이 없는 서버는 끄지 않는다.

결과는 P·S·D 세 줄의 숫자다(§9.1). S 6번이 1이나 2면 전환이 끝난 것이다. 6이면 Work 메뉴를 한 번 눌러 확인한다. 3이면 메뉴는 그대로이고 S·D의 다른 숫자가 이유다. 4면 원래대로 되돌린 것이다. 5면 현장 확인이 필요하다.

## 1. 사내에서 이어서 할 때 전달할 요청

Job이 전환까지 끝냈으면 필요 없다. S 6번이 3·4·5일 때만 쓴다.

```text
저장소 wonhwipark/L1Work · 브랜치 main
handoffs/L1_VIEWER_077_INTEGRATED_SWITCH_HANDOFF_r0005_20261230_KST.md
JOB-20261230-VIEWER-MENU-01의 P·S·D 줄을 먼저 확인하고, Job이 끝낸 설치와 시험은 재사용한다.
남은 연결과 연습을 §5.3과 §6대로 한다. 공개 기준은 사내 전체 공개다.
17행이 모두 통과하면 §7의 Work 메뉴 전환까지 한다. 이미 새 화면으로 바뀌어 있으면 유지한다.
이상이 있으면 §8대로 기존 Work로 되돌린다.
기존 계정, 원장과 폴더의 권한, 공용 스킬, 메모, 예약은 바꾸지 않는다.
경로·주소·계정은 업무 환경에만 남기고 17행과 18행 숫자만 회신한다.
```

## 2. 지킬 것과 고정 버전

| 유지할 것 | 방법 |
|---|---|
| 기존 주소 | 프로토콜, 호스트, 포트를 바꾸지 않는다. 새 Work는 같은 주소 아래 새 경로로만 추가한다 |
| 메뉴 | 이름, 순서, 개수를 바꾸지 않는다. Work가 여는 곳만 바꾼다 |
| Today | 화면과 기능을 그대로 둔다. Today 안의 업무 링크는 기존 Work로 간다 |
| Knowledge | 화면, 주소, Work로 가는 역링크를 그대로 둔다 |
| 기존 Work | 주소와 서비스를 끄지 않는다. 복귀할 곳이다 |
| 공용 스킬 | 18행을 회신하기 전에는 Viewer·Workflow·Kernel 공용 설치본을 갱신하지 않는다. 스킬 업데이트는 전환 뒤에 한다 |
| 계정과 원장 권한 | 소유자, 그룹, 모드, ACL을 바꾸지 않는다. 기존 서비스는 지금처럼 원장에 쓴다 |
| 공개 범위 | 사내 사용자에게 모두 공개한다. 기존 주소에 들어올 수 있는 범위는 넓히지 않는다. 사내 밖 공개와 원장 쓰기 허용은 포함하지 않는다 |
| 메모 | 열거나 옮기거나 바꾸지 않는다. 데이터 보존 확인은 사용자 결정으로 제외했다 |

**버전은 이 표의 조합만 쓴다.** 섞이면 새 화면이 스스로 닫힌다.

| 구성 | 버전 | SHA-256 |
|---|---|---|
| [Viewer](https://github.com/wonhwipark/L1Work/releases/download/public-skills-20261229-viewer-077/l1-workspace-viewer_v0_7_7_1229.zip) | 0.7.7 | `32062e5d00de058c9892310167062b75e87b79fb68916b65dea778c5f68bf17e` |
| [Workflow](https://github.com/wonhwipark/L1Work/releases/download/public-skills-20261229-viewer-077/l1-fix-workflow_v1_6_85_1229.zip) | 1.6.85 | `e9c5b27a54e858c2f38ecadba06c1ffbd77cc07420bfaf9cc14c8e2ca73719b8` |
| [Kernel](https://github.com/wonhwipark/L1Work/releases/download/public-skills-20261229-viewer-077/work-ledger-kernel_v0_7_52_1229.zip) | 0.7.52 | `c04183764296b94b76ab45f2ea5bac9b767ae29a6d2c01cab836f51c4139c40a` |
| `viewer_run_link.py` · 연결부 | §10 | `a513d2e0a5ad5b039c57d36e3fc628958c873adb2dffccc19ca7f607307dbdae` |
| `work_live.py` · 운영용 덧씌움 | §10 | `28c29dde40332de397938d051bc2f1afeb7113b56fa32e93cb9bb06d577db36f` |
| `work_readonly.py` · 읽기 전용 제한과 검사 | §10 | `c5de7a5b6e294341b079d3f0a44c636a613ca3b8f3871f69b5101f41d87dd94d` |
| `run_work.py` · 시작 파일 | §10 | `e4b1040585cd4e3fc38fd91349a5430e4171a2c54ba8826573b5be29f7bb9a75` |
| `site_policy.py` · 사내 전체 공개 설정 | §10 | `7aeb108dfcea0dba76b1727e2aff0f2eb2f2a3ba010b0bf06539ef83b5665812` |

## 3. 1단계 · 확인

| 회신 위치 | 확인할 것 | 1 | 2 |
|---|---|---|---|
| 16a | 제외(기존 메모 데이터 보존 확인) | 항상 1 | 쓰지 않음 |
| 16b | Work 메뉴가 여는 곳만 바꿀 수 있고, 기존 Work 주소는 그대로 열리는가 | 통과함 | |
| 16c | 새 Work를 기존 서비스와 다른 프로세스로 띄우고 기존 주소 아래 새 경로로 연결할 수 있는가. Python 3.10 이상인가 | 통과함 | |
| **16d** | **§3.1의 방법 하나로 새 프로세스를 띄우면 원장을 읽을 수 있고 쓸 수는 없는가** | `PASS read-only` | 쓸 수 있는 방법이 없음 |
| 16e | 기존 Work에만 있는 기능(편집, 담당자·필터 등)을 기존 화면 링크로 계속 쓸 수 있는가 | 통과함 | |

이번에는 16d만 확인한다. 1이면 `16 11111 01`을 적고 §4로 간다. 아니면 멈추고 16행만 회신한다.

- **프로세스를 나누는 이유**　한 프로세스는 Workflow와 Kernel을 한 버전씩만 불러온다. 기존 서비스가 다른 버전을 쓸 수 있으므로 섞지 않는다.
- **메인 화면 안의 탭이라면**　기존 메인 화면에서 Work가 내부 탭이면 그 항목 하나를 링크로 바꾸게 된다. 바꿀 줄과 되돌릴 줄을 미리 적어 둔다. 이 단계에서는 고치지 않는다.

### 3.1 새 프로세스만 읽기 전용으로 제한하기

파일 권한은 계정 단위라서 같은 계정을 쓰면 새 프로세스도 원장에 쓸 수 있다. 아래 방법은 **그 프로세스와 자식에게만** 제한을 건다. 위에서부터 환경에 맞는 첫 번째를 고른다.

| 방법 | 쓸 수 있는 조건 | 관리자 권한 | 막는 범위 |
|---|---|---|---|
| A. systemd 서비스 | 서비스를 systemd로 관리하고 새 서비스를 등록할 수 있다 | 필요 | 전체 파일 시스템 쓰기 |
| B. bubblewrap | `bwrap --version`이 나온다 | 보통 불필요 | 전체 파일 시스템 쓰기 |
| C. Landlock | 커널 6.2 이상이고 Landlock이 켜져 있다. 설치할 것이 없다 | 불필요 | 파일 쓰기, 자르기, 만들기, 지우기, 옮기기. 자기 파일의 권한·시각 변경은 막지 못한다 |

**준비**　서비스 계정으로 원장 밖에 확인용 폴더를 만들고, §10의 `work_readonly.py`를 저장해 해시를 대조한다.

```sh
umask 077
V=~/viewer-live
mkdir -p "$V/readonly" "$V/probe" "$V/tmp"
echo sample > "$V/probe/sample"
# $V/readonly/work_readonly.py 를 저장한다
```

**A. systemd**　아래 항목을 새 서비스 파일에 넣는다. 기존 서비스 파일은 고치지 않는다. `ExecStart`에는 처음에 확인 명령을, §5.3에서는 서버 실행 명령을 넣는다.

```ini
[Service]
User=<기존 서비스 계정>
ProtectSystem=strict
PrivateTmp=yes
PrivateDevices=yes
NoNewPrivileges=yes
CapabilityBoundingSet=
ExecStart=/usr/bin/python3 -B <$V/readonly/work_readonly.py의 전체 경로> check <$V/probe의 전체 경로> <운영 원장의 전체 경로>
```

사용자 단위 서비스(`systemctl --user`)라면 `User`, `PrivateDevices`, `CapabilityBoundingSet`을 빼고 `PrivateUsers=yes`를 넣는다. systemd는 환경이 지원하지 않는 제한을 **오류 없이 건너뛸 수 있다.** 서비스가 켜졌다는 것만으로 통과로 적지 않고 확인 명령의 결과로 판단한다.

**B. bubblewrap**

```sh
V=~/viewer-live
bwrap --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp --unshare-pid --die-with-parent --cap-drop ALL -- \
  python3 -B "$V/readonly/work_readonly.py" check "$V/probe" "$LEDGER"
```

**C. Landlock**

```sh
V=~/viewer-live
python3 -B "$V/readonly/work_readonly.py" landlock "$V/tmp" -- \
  python3 -B "$V/readonly/work_readonly.py" check "$V/probe" "$LEDGER"
```

`LEDGER`는 운영 원장의 실제 경로다. **`PASS read-only`가 나오면 16d는 1이다.** 검사는 확인용 폴더에서 쓰기가 막힌 것을 먼저 본다. 거기서 막히지 않으면 원장은 건드리지 않고 멈춘다. 그다음 원장 파일이 쓰기용으로 열리는지만 보고, 쓰거나 자르거나 만들지 않는다.

| 결과 | 뜻 | 할 일 |
|---|---|---|
| `STOP this process can create files`, `can write files` | 제한이 걸리지 않았다 | 다음 방법으로 간다 |
| `STOP ledger is writable` | 원장만 제한 밖에 있다 | 원장이나 그 안의 별도 마운트를 쓰기 허용 목록에서 뺀다 |
| `STOP landlock unavailable`, `bwrap: …` 오류 | 이 서버에서 쓸 수 없는 방법이다 | 다음 방법으로 간다. 커널이나 보안 설정을 바꾸지 않는다 |
| `STOP probe not prepared`, `probe must be outside the ledger` | 준비가 덜 됐다 | 준비를 다시 한다 |
| `STOP ledger is empty`, `ledger not readable` | 원장 경로가 틀렸거나 읽을 수 없다 | 경로를 확인한다 |

세 방법이 모두 안 되면 16d에 2를 적고 멈춘다. `chmod`, `chown`, ACL, 새 계정으로 우회하지 않는다. 이 제한은 실수나 결함으로 원장에 쓰는 일을 막는다. 같은 계정으로 돌던 다른 프로그램까지 막지는 않는다.

## 4. 2단계 · 공식 Viewer 설치

세 ZIP을 `$T/zip`에 받아 둔다. `~/viewer-live`는 예시 경로다. **운영 폴더, 자동 갱신 폴더, `~/.claude/skills` 밖의 새 폴더**를 쓴다. 전체 경로에 심볼릭 링크가 없어야 한다. 격리 시험 때 만든 폴더는 그대로 두고 새로 설치한다.

```sh
set -eu
T=~/viewer-live/0.7.7
cd "$T/zip"
sha256sum -c <<'SUMS'
32062e5d00de058c9892310167062b75e87b79fb68916b65dea778c5f68bf17e  l1-workspace-viewer_v0_7_7_1229.zip
e9c5b27a54e858c2f38ecadba06c1ffbd77cc07420bfaf9cc14c8e2ca73719b8  l1-fix-workflow_v1_6_85_1229.zip
c04183764296b94b76ab45f2ea5bac9b767ae29a6d2c01cab836f51c4139c40a  work-ledger-kernel_v0_7_52_1229.zip
SUMS
mkdir "$T/pkg" "$T/workflow" "$T/kernel" "$T/link"
mkdir -p "$T/stage/l1-workspace-viewer" "$T/entry/l1-workspace-viewer"
unzip -q l1-workspace-viewer_v0_7_7_1229.zip -d "$T/pkg"
unzip -q l1-fix-workflow_v1_6_85_1229.zip -d "$T/workflow"
unzip -q work-ledger-kernel_v0_7_52_1229.zip -d "$T/kernel"
python3 "$T/pkg/l1-workspace-viewer_v0_7_7_1229/install.py" \
  --dest "$T/stage/l1-workspace-viewer" --entry "$T/entry/l1-workspace-viewer"
```

설치 결과가 `"package": "STAGED", "active": "UNCHANGED"`여야 한다. 파일만 놓인 상태이고 운영 화면은 바뀌지 않는다. `STOP`이 나오면 폴더를 비우거나 표식을 만들어 우회하지 않는다.

| STOP 코드 | 뜻 | 할 일 |
|---|---|---|
| `UNMANAGED_DEST`, `UNMANAGED_ENTRY` | 대상 폴더에 다른 파일이 있다 | 비어 있는 새 폴더를 쓴다 |
| `LIVE_ROOT_BLOCKED` | 운영 폴더다 | 설치하지 않는다 |
| `LINK_BLOCKED` | 경로에 심볼릭 링크가 있다 | 실제 경로로 지정한다 |
| `HASH_MISMATCH`, `BAD_MANIFEST` | 패키지가 손상됐다 | 다시 받는다 |
| 그 밖의 코드 | 대상이나 버전이 맞지 않는다 | 멈추고 코드를 현장 기록에 남긴다 |

**새 프로세스를 실행할 서비스 계정으로** 사전 검사를 한다.

```sh
T=~/viewer-live/0.7.7
R=$T/stage/l1-workspace-viewer/releases/0.7.7
export PYTHONPATH=$T/link:$R/integration:$T/workflow/l1-fix-workflow:$T/kernel
python3 -B "$R/integration/preflight.py"
```

`status`가 `PASS`이고 `combination.loaded`가 `["1.6.85", "0.7.52"]`여야 한다.

## 5. 2단계 · Linux 연결부 적용

### 5.1 파일

§10의 네 파일을 `$T/link`에 저장하고 SHA-256을 §2와 대조한다. UTF-8, BOM 없음, LF, 마지막 줄바꿈 한 개다. 크기는 `viewer_run_link.py` 16,664 bytes, `work_live.py` 3,196 bytes, `work_readonly.py` 4,253 bytes, `run_work.py` 888 bytes다.

`viewer_run_link.py`는 격리 시험에 쓴 파일과 같다. 이것만 운영 원장에 붙이면 **서비스를 켠 뒤 만든 업무 중 실행 기록이 없는 업무의 상세가 열리지 않고, Today와 Knowledge 링크도 나오지 않는다.** `work_live.py`가 이 두 가지를 해결하고 켜고 끄는 값을 더한다.

### 5.2 사내 전체 공개 설정 `site_policy.py`

§10의 `site_policy.py`를 `$T/link`에 저장한다(1,803 bytes). r0002에 따라 사내에서 만든 `site_policy.py`가 있으면 보관해 두고 이 파일로 바꾼다. 코드를 새로 쓸 필요가 없고 값은 §5.3의 환경 변수로 넣는다.

- **모두 같은 내용을 본다.** 업무 목록, 근거, 이벤트, 문서 링크를 사용자별로 거르지 않는다.
- **로그인은 기존 서버가 맡는다.** 기존 주소에 로그인이 있으면 로그인한 요청만 새 프로세스로 넘긴다. 로그인이 없으면 지금처럼 그대로 넘긴다. 어느 쪽이든 들어올 수 있는 사람의 범위는 바뀌지 않는다.
- **비공개로 표시된 기록은 계속 숨는다.** 원장에 비공개나 인사·평가로 표시된 업무와 기록은 공식 Viewer가 걸러 낸다. 이 부분은 바꾸지 않는다.
- 업무 목록은 10초 동안 재사용한다. 새 업무는 최대 10초 뒤에 보인다.

### 5.3 실행과 연결

`run_work:app`은 WSGI 앱이다. 기존에 쓰는 서버 실행 방식으로 **별도 프로세스**를 띄우되, **§3.1에서 통과한 방법을 그대로 씌운다.** A는 새 서비스의 `ExecStart`를 서버 실행 명령으로 바꾸고 환경 변수를 `Environment=`로 넣는다. B와 C는 `--` 뒤의 확인 명령을 서버 실행 명령으로 바꾼다. 서버를 먼저 띄운 뒤 제한을 거는 순서는 안 된다. §4의 `PYTHONPATH`에 아래 값을 더한다.

| 환경 변수 | 값 |
|---|---|
| `WORK_LEDGER` | 운영 원장의 실제 경로 |
| `WORK_PROBE` | §3.1에서 만든 확인용 폴더(`~/viewer-live/probe`)의 실제 경로 |
| `WORK_HTML` | `$R/dist/work/index.html`의 실제 경로 |
| `WORK_PREFIX` | 새 Work 경로. 예: `/work-new/`. `/`로 시작하고 끝난다 |
| `OLD_WORK` | 기존 Work 경로. 새 경로와 달라야 한다 |
| `WORK_MENU` | 기존 메뉴 경로. 예: `{"Today": "/…", "Knowledge": "/…", "Viewer": "/…"}`. 값은 `/`로 시작하는 같은 서버 경로만 된다. `Viewer`는 기존 화면이다 |
| `WORK_ON_FILE` | 새 화면을 켜는 파일의 경로. 파일이 있으면 켜지고, 지우면 재시작 없이 꺼진다. 원장과 `/tmp` 밖에 둔다 |
| `WORK_DOCS_ROOT`, `WORK_DOCS_URL` | 선택. 게시된 Work 문서의 최상위 폴더(아래에 `works/<Work ID>/`가 있다)와 그 폴더가 열리는 기존 주소. 없으면 문서 링크만 빠진다 |

- 기존 서버는 `WORK_PREFIX` 아래 요청만 새 프로세스로 넘긴다. 경로를 잘라 내지 말고 그대로 전달한다. 다른 경로 설정은 고치지 않는다. 새 프로세스가 서버 밖에서 직접 열리지 않게 한다.
- `run_work.py`는 켤 때마다 §3.1과 같은 검사를 하고, 쓸 수 있으면 멈춘다. 이 검사를 빼거나 원장을 쓰기 허용 목록에 넣지 않는다. 원장 저장소를 다시 마운트했으면 새 프로세스를 다시 켠다.
- 서버는 TCP(`127.0.0.1`)로 받고 기록은 표준 출력으로 낸다. 새 프로세스는 사내 로그인 함수를 부르지 않는다.
- `STOP ledger not found`나 `live ledger not confirmed`가 나오면 원장 경로를 다시 본다. 빈 폴더나 실행 기록을 만들어 통과시키지 않는다. `old Work must keep its own path`는 두 Work 경로가 같거나 형식이 틀렸다는 뜻이다.
- 새 프로세스에 원장 쓰기용 환경 변수를 넣지 않는다. 설정, 코드, 원장 폴더를 웹에 공개하지 않는다.
- 접속 기록에서 쿼리 문자열을 뺀다. 로그아웃할 때 `window.L1Workspace.clear()`를 부른다.
- 서버 보안 정책이 HTML 안의 스크립트를 막으면 이 경로에 한해 해시 허용을 따로 승인받는다. 정책 전체를 풀지 않는다.

이때까지 새 경로는 메뉴에 없다. 시험 담당자만 주소를 직접 연다.

## 6. 2단계 · 복귀까지 연습

1. **기준 B0 기록**　기존 메인 화면, 메뉴 설정, 연결 코드, 기동 방법의 사본과 SHA-256을 남긴다. 되돌릴 때 쓸 원본이다.
2. **새 경로 확인**　메뉴를 거치지 않고 새 경로를 열어 17a·17d·17e를 확인한다.
3. **메뉴 연습**　메뉴 설정의 **시험용 사본**에서 Work 연결을 새 경로로 바꾸고, 확인하고, 되돌린다. 걸린 시간과 손으로 한 일을 적는다. 운영 메뉴와 운영 메모 저장소는 연결하지 않는다.
4. **끄기 연습**　`WORK_ON_FILE`의 파일을 지운다. 새 주소가 기존 Work로 넘어가고 조회가 503이면 정상이다. 파일을 다시 만든다.

| 회신 위치 | 확인 | 통과 기준 |
|---|---|---|
| 17a | 설치와 조회 | `STAGED`, 사전 검사 `PASS`, 머리글 Viewer 0.7.7. 기존 업무와 프로세스를 켠 뒤 만들어진 업무의 상세가 모두 열린다. 확인용 업무를 운영 원장에 새로 만들지 않는다 |
| 17b | 전환과 복귀 | 기존 → 새 화면 → 기존에 성공하고, 되돌린 메뉴 설정의 해시가 B0와 같다. 끄기 연습도 통과 |
| 17c | 다른 메뉴 | 연습 전후로 로그인, Today, Knowledge가 같게 열린다. 새 화면의 Today·Knowledge 링크도 열린다 |
| 17d | 공개 범위와 쓰기 | 계정 두 개로 열어도 같은 목록과 상세가 보인다. 계정이 하나뿐이면 하나로 확인한다. 기존 주소에 로그인이 있으면 로그인하지 않은 요청은 기존 서버가 막는다. POST 405. 새 프로세스는 서버 밖에서 직접 열리지 않는다. 새 프로세스가 제한을 씌운 상태에서만 켜지고, 제한 없이 켜면 `STOP`으로 멈춘다. 기존 서비스의 원장 쓰기는 전과 같이 된다 |
| 17e | 속도 | 실제 업무 수에서 목록과 상세가 각각 3초 안에 열린다 |

17e가 느리면 멈추지 말고 걸린 시간과 업무 수를 현장 기록에 남기고 17e에 2를 적는다. 화면은 15초가 지나면 조회를 포기한다.

연습이 끝나면 새 프로세스는 켜 두어도 된다. 메뉴는 기존 그대로 둔다. 16·17행을 회신하고 멈춘다.

## 7. 3단계 · 운영 전환

17행이 모두 통과한 뒤에 한다. 전환은 2026-12-30 KST에 승인됐다. **이미 새 화면으로 바뀌어 있으면 되돌리지 말고 4번의 확인만 한다.** 사람이 할 때는 사용이 적은 시간을 고르고, 되돌릴 담당자가 자리에 있어야 한다. Job이 할 때는 실패하면 스스로 되돌린다.

1. 기존 화면과 메뉴 설정의 해시가 B0와 같은지 본다. 다르면 멈추고 §6의 1번부터 다시 한다.
2. 새 프로세스와 `WORK_ON_FILE`이 켜져 있는지, 새 경로의 목록과 상세가 열리는지 본다.
3. **Work 메뉴의 연결 한 곳만** 새 경로로 바꾸고 새 탭으로 열리게 한다. Today에 입력 중이던 내용이 화면 이동으로 사라지지 않게 하기 위해서다.
4. 아래를 확인하고 18행을 회신한다.

| 회신 위치 | 확인 | 통과 기준 |
|---|---|---|
| 18a | Work 메뉴 | 기존 주소에서 Work를 누르면 새 화면이 열린다. 검색, 상세, 뒤로 가기가 된다 |
| 18b | 제외(기존 메모 데이터 보존 확인) | 항상 1 |
| 18c | Today·Knowledge | 전과 같이 열린다. Today의 업무 링크는 기존 Work로 간다 |
| 18d | 공개 범위 | 사내 사용자가 같은 업무를 볼 수 있고, 기존 주소에 들어올 수 있는 범위는 전과 같다 |
| 18e | 유지 여부 | 1 새 화면 유지, 2 기존 화면으로 복귀함 |

## 8. 복귀

이전 버전을 다시 설치하지 않는다. **사내 밖에서 열리거나 비공개로 표시된 기록이 보이면 묻지 말고 1번부터 바로 한다.** 사내의 다른 사람 업무가 보이는 것은 정상이다.

1. `WORK_ON_FILE`의 파일을 지운다. 재시작이 필요 없다. 새 주소를 열면 기존 Work로 넘어가고 새 조회는 503으로 닫힌다.
2. Work 메뉴 연결을 B0로 되돌리고 해시를 대조한다.
3. 기존 Work, Today, Knowledge가 열리는지 본다.
4. 새 프로세스만 멈춘다. systemd를 썼다면 새로 만든 서비스만 멈춘다. 다른 프로세스, 원장, 메모는 건드리지 않는다. 설치 폴더와 기록은 원인을 찾을 때까지 남긴다.

| 증상 | 할 일 |
|---|---|
| 사내 밖에서 열림, 비공개 표시 기록이 보임, Today·Knowledge 이상 | 바로 복귀 |
| 새 화면 전체가 안 열림 | 바로 복귀 |
| 업무 하나의 상세만 안 열림 | 그 업무는 기존 Work로 열고 원인을 기록. 전환은 유지 |
| 문서 링크만 틀림 | `WORK_DOCS_ROOT`를 빼고 새 프로세스를 다시 켠다. 전환은 유지 |

원인을 고치기 전에는 다시 전환하지 않는다.

## 9. 회신과 다음 버전

`행번호 abcde 검산` 형식이다. 검산은 `(6 × 행번호 + a + 2b + 3c + 4d + 5e) % 11`을 두 자리로 적는다. 1은 통과, 2는 실패, 0은 미확인 또는 미실행이다.

| 행 | 단계 | 모두 통과 |
|---|---|---|
| 16 | 1 확인 | `16 11111 01` |
| 17 | 2 설치·연결·연습 | `17 11111 07` |
| 18 | 3 전환 | `18 11111 02` |

15행은 따로 보내지 않는다. 남아 있던 설치와 권한 확인은 17a와 17d에 넣었다. 회신에 경로, 주소, 계정, 업무 ID, 메모 내용, 오류 원문을 넣지 않는다. 버전, 해시, 항목별 결과, 복귀에 걸린 시간은 현장 기록에 남긴다.

회신한 `16 11121 05`에서 16d만 바뀌면 `16 11111 01`이다.

### 9.1 현재 상태 질문 · 숫자 객관식

Job 결과는 `P:`, `S:`, `D:` 세 줄이다. CK는 줄마다 숫자 합의 끝자리다. 설치 상태인 A 줄은 언제든 아래 명령으로 다시 본다. 읽기만 하고 아무것도 저장하지 않는다. job-list가 설치된 계정으로 실행한다.

```console
python3 -B ~/l1sw-private-skills/job-list/scripts/viewer_state_linux_job.py --print
```

**A 줄 · 지금 상태**

| A | 질문 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| 1 | Viewer 0.7.7 설치 위치 | 새 폴더에만 | 기존 스킬 폴더에만 | 둘 다 | 못 찾음 |
| 2 | 게시본과 같은가 | 같음 | 다른 파일 있음 | 다른 버전만 있음 | 설치 없음 |
| 3 | 기존 스킬 폴더의 Viewer | 0.7.7 | 더 낮음 | 더 높음 | 없음 |
| 4 | 기존 스킬 폴더의 Workflow / Kernel | 1.6.85 / 0.7.52 | 1.6.84 / 0.7.52 | 그 밖의 조합 | 하나라도 없음 |
| 5 | §10의 연결 파일 다섯 개 | 모두 같음 | 공개 설정만 없거나 다름 | 그 밖도 없거나 다름 | 없음 |
| 6 | 관리자 권한 없이 쓸 읽기 전용 방법 | bubblewrap | Landlock | 둘 다 | 둘 다 안 됨 |
| 7 | 새 Work 프로세스 | 실행 중 | 안 보임 | — | — |

**P 줄 · 설치와 읽기 전용 시험**

| P | 질문 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| 1 | 새 폴더 설치 | 새로 설치 | 같은 설치본이 있어 재사용 | 다른 내용이 있어 옆 폴더에 설치 | 실패 |
| 2 | 사전 검사 | 통과 | 실패 | — | — |
| 3 | 원장 | 기본 위치에서 찾음 | 다른 위치에서 하나 찾음 | 여러 개라 멈춤 | 이 계정에서 못 찾음 |
| 4 | 읽기 전용 제한 | bubblewrap으로 됨 | Landlock으로 됨 | 되는 방법 없음 | — |
| 5 | 실제 업무 열기(최대 40건) | 목록과 상세 모두 열림 | 일부 상세가 안 열림 | 안 열림 | — |
| 6 | 속도 | 3초 안 | 더 걸림 | — | — |
| 7 | 끄기와 쓰기 요청 차단 | 됨 | 안 됨 | — | — |
| 8 | 제한 없이 켜면 스스로 멈춤 | 됨 | 안 됨 | — | — |

**S 줄 · 기존 서버와 메뉴 전환**

| S | 질문 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| 1 | 기존 서버 프로세스 | 하나 찾음 | 못 찾음 | 여러 개 | — | — | — |
| 2 | 메인 화면 | 로그인 없이 열림 | 로그인 필요 | 열지 못함 | — | — | — |
| 3 | 다시 시작하는 방법 | 사용자 서비스 | 자동으로 못 함 | 항상 되살아나는 시스템 서비스 | — | — | — |
| 4 | Work 메뉴 | 주소가 있는 링크 하나 | 탭이나 버튼 | 스크립트가 그림 | 못 찾음 | — | — |
| 5 | 새 경로를 넣을 곳 | 있음 | 모르는 구조 | 이미 연결돼 있음 | — | — | — |
| 6 | **메뉴 전환** | **전환하고 확인함** | **이미 바뀌어 있어 유지** | 전환하지 않음 | 시도했다가 되돌림 | 되돌렸으나 확인 필요 | **전환함, 한 번 눌러 확인 필요** |

**D 줄 · 멈춘 이유**

| D | 질문 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| 1 | 접속 주소 | 하나 | 여러 개 중 하나로 정함 | 자식이나 부모 프로세스에서 찾음 | 없음 | 여러 개라 못 정함 | 분리된 네트워크 | 열리지 않음(HTTPS 등) |
| 2 | 메인 화면 파일 | 서버 옆 `index.html` | 링크를 거치거나 다른 파일 | 일부 값만 다른 파일 | 다른 소유자나 권한 때문에 못 바꿈 | 못 찾음 | — | — |
| 3 | 이름에 Work가 든 메뉴 수 | 개수(9는 9개 이상, 0은 없거나 못 봄) | | | | | | |
| 4 | 화면에 작은 스크립트를 넣을 수 있는가 | 됨 | 보안 규칙이 막음 | — | — | — | — | — |
| 5 | 서버 실행 방식 | 사용자 서비스 | 항상 되살아나는 시스템 서비스 | 그 밖의 시스템 서비스 | 로그인 세션이나 백그라운드 | 예약 작업 | 그 밖 | — |
| 6 | 서버 코드 | 처리부 하나 | 처리부 여러 개 | 다른 모양 | 웹 프레임워크 | 켜진 뒤 파일이 바뀜 | 이미 연결됨 | — |
| 7 | 사용자 서비스 기능 | 쓸 수 있음 | 못 씀 | — | — | — | — | — |
| 8 | 멈추거나 되돌린 단계(0은 없음) | 원본 저장 | 새 Work 시작 | 새 경로 연결 | 기존 화면 확인 | 메뉴 바꾸기 | 마지막 확인 | 되돌리기 |

0은 앞에서 멈춰 하지 않았거나 확인하지 못함이다.

**전환 뒤 스킬을 업데이트할 때**　공용 스킬을 갱신해도 새 Work는 `~/viewer-live/0.7.7`의 고정된 사본으로 계속 돈다. 기존 Work가 공용 설치본을 직접 읽는다면 복귀할 곳이 영향을 받으므로 먼저 확인한다. 새 Viewer로 바꿀 때는 새 버전 폴더와 새 프로세스에 §4~6을 다시 하고, 사용자 승인 뒤 새 Work 경로가 가리키는 프로세스만 바꾼다. 메뉴는 다시 고치지 않는다. 새 연결부의 `make_app` 호출 형식이 같으면 나머지 네 파일은 그대로 쓴다.

## 10. 저장할 파일

<details>
<summary>viewer_run_link.py 전체 코드 · 격리 시험과 같은 연결부</summary>

```python
"""격리 시험용 Linux 연결부. 공식 패키지 밖에 두며 쓰기·기동 기능은 없다."""
import hashlib
import json
import re
import stat
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import parse_qs, quote

import attempt_read
import boundary
import preflight
from viewer_read import _id, _public
from l1_fix_workflow.analysis_execution import read_run

WORK = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}")
NONE = "NO_ANALYSIS_RUN"
TEXT = {
    "QUEUED": "분석 대기 중입니다.", "RUNNING": "분석 진행 중입니다.",
    "FAILED": "최근 분석 실행이 실패했습니다.", "FLA_FAILED": "최근 로그 분석이 실패했습니다.",
    "TIMED_OUT": "최근 분석 실행이 시간 초과됐습니다.", "STALE": "최근 분석이 응답하지 않습니다.",
    "PREFLIGHT_BLOCKED": "로그 분석 전 검사에서 실행이 중단됐습니다.",
    "FLA_REVIEW_REQUIRED": "로그 분석 결과가 검토를 기다립니다.",
    "EVIDENCE_PARTIAL": "분석 근거가 일부만 확보됐습니다. 완료 판단을 보류하세요.",
    "FOLLOWUP_RECORDED": "추가 분석이 기록됐습니다. 확정 여부를 확인하세요.",
    "SUCCEEDED": "분석 실행이 끝났습니다. 최종안 채택 여부는 별도로 확인하세요.",
}
HEADERS = (("Content-Type", "application/json; charset=utf-8"),
           ("Cache-Control", "private, no-store, max-age=0"),
           ("Vary", "Cookie, Authorization"), ("X-Content-Type-Options", "nosniff"))


DOCS = (("요약", "README", "README.md"), ("요약", "문서 안내", "문서안내.md"), ("요약", "이슈 개요", "ISSUE_OVERVIEW.md"),
        ("설계", "현재 설계", "DESIGN_CURRENT.md"), ("설계", "수정 설계", "수정설계.md"),
        ("설계", "구현 설계", "IMPLEMENTATION.md"), ("설계", "MSC", "MSC_VIEW.md"), ("설계", "요구사항", "REQUIREMENTS.md"),
        ("분석", "논의와 원인", "WORK_DISCUSSION.md"), ("분석", "수정 논의", "수정논의.md"), ("분석", "코드 사실", "CODE_FACTS.md"),
        ("검증", "시도 이력", "시도이력.md"), ("검증", "수정 노트", "CODE_CHANGE_NOTE.md"))
FOLDERS = {"design": "설계", "analysis": "분석", "verification": "검증"}


class Changed(Exception):
    pass


def _check(ok):
    if not ok:
        raise ValueError("inconsistent input")


def _exists(path, is_dir=False):
    try:
        mode = path.lstat().st_mode
    except FileNotFoundError:
        return False
    _check(stat.S_ISDIR(mode) if is_dir else stat.S_ISREG(mode))
    return True


def _unique(pairs):
    data = dict(pairs)
    _check(len(data) == len(pairs))
    return data


def _run(path, wid):
    _check(_exists(path))
    r = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique)
    _check(isinstance(r, dict) and r.get("work_id") == wid and r.get("state") in TEXT)
    _check(_id(r.get("run_id")) and r["run_id"] != NONE)
    ids = r.get("evidence_ids", [])
    _check(isinstance(ids, list) and all(map(_id, ids)) and len(ids) == len(set(ids)))
    return r


def _records(root, wid):
    base = root / "analysis_runs"
    _check(_exists(base, True))
    path = base / (wid + ".json")
    now = _run(path, wid) if _exists(path) else None
    past = base / "history"
    runs = {}
    if _exists(past, True) and _exists(past / wid, True):
        for p in (past / wid).iterdir():
            if p.suffix != ".json":
                continue
            row = _run(p, wid)
            _check(p.stem == row["run_id"] and p.stem not in runs)
            runs[p.stem] = row
    if now is not None:
        name = now["run_id"]
        if name in runs:
            _check(json.dumps(runs[name], sort_keys=True) == json.dumps(now, sort_keys=True))
        runs[name] = now
        # 공식 조회가 시간 초과를 STALE로 계산하는 경우만 상태 차이를 허용한다.
        live = read_run(root, wid)
        expected = dict(now)
        if now["state"] in ("QUEUED", "RUNNING") and live.get("state") == "STALE":
            expected.update(state="STALE", reason=live.get("reason"))
        if live != expected:
            raise Changed()
        now = live
    return now, runs


def _same(row, wid, rev):
    return _public(row) and all(
        d.get("work_id", wid) == wid and type(d.get("revision", rev)) is type(rev)
        and d.get("revision", rev) == rev for d in (row, row.get("metadata") or {}))


def resolve_viewer_run(kernel, wid, can_read, verified_empty, selected_run_id=None):
    """서버 전용. verified_empty는 원본과 사본 모두 현재·이력이 없다고 확인한 Work 집합."""
    _check(WORK.fullmatch(wid))
    record = kernel.viewer_reader().load_record(wid)
    rev = record["revision"]
    _check((type(rev) is int and rev >= 0) or _id(rev))
    if not _public(record):
        raise PermissionError
    now, runs = _records(kernel.storage.root, wid)
    if not now and not runs:
        _check(wid in verified_empty)
    owners = defaultdict(set)
    for rid, row in runs.items():
        for eid in row.get("evidence_ids", []):
            owners[eid].add(rid)
    diag = kernel.work_resume(wid, "diagnostic", journal_limit=2000)
    stale = {x["id"] for x in diag["lifecycle"]["stale_evidence"]}
    rows = record["evidence_index"]
    counts = Counter(x["id"] for x in rows)
    _check(all(_id(i) and n == 1 for i, n in counts.items()))
    superseded = {x.get("supersedes") for x in rows if x.get("confidence_state") == "HUMAN_CONFIRMED"}
    keys, visible, excluded, conflict = set(), defaultdict(set), set(), set()
    for row in rows:
        key, eid = row.get("run_id"), row["id"]
        if key is not None:
            _check(_id(key) and key != NONE)
            keys.add(key)
        links = owners.get(eid, set())
        if len(links) > 1 or (key and links and key not in links):
            conflict.add(eid)
            excluded.update(links)
            if key:
                excluded.add(key)
            continue
        owner = key or next(iter(links), None)
        if not owner:
            continue
        good = (_same(row, wid, rev) and row.get("confidence_state") == "HUMAN_CONFIRMED"
                and eid not in stale and eid not in superseded and not row.get("stale")
                and not row.get("invalidated") and row.get("evidence_id", eid) == eid
                and (not record.get("spec_digest") or row.get("spec_digest") == record["spec_digest"])
                and can_read(eid))
        if good:
            visible[owner].add(eid)
        else:
            excluded.add(owner)

    # 후보를 특정할 수 없으면 실행 ID를 응답에 싣지 않는다.
    if selected_run_id is not None:
        if selected_run_id not in runs and not (not runs and visible.get(selected_run_id)):
            return {"status": "NOT_FOUND"}
        rid = selected_run_id
    elif now:
        rid = now["run_id"]
    elif runs or len(keys) > 1:
        return {"status": "AMBIGUOUS"}
    elif keys:
        if not visible:
            return {"status": "UNBOUND"}
        rid = next(iter(visible))
    else:
        rid = NONE

    source = now if now and now["run_id"] == rid else runs.get(rid)
    state = source["state"] if source else None
    ids = visible.get(rid, set())
    listed = set((source or {}).get("evidence_ids", []))
    complete = bool(source and rid not in excluded and listed <= ids
                    and state != "EVIDENCE_PARTIAL")
    events = []
    for event in diag["context_events"]:
        md = event.get("metadata") or {}
        tags = {d[k] for d in (event, md) for k in ("run_id", "source_run_id") if k in d}
        if tags and (rid == NONE or tags != {rid}):
            continue
        refs = {d["evidence_id"] for d in (event, md) if "evidence_id" in d}
        eid = event["event_id"]
        if _id(eid) and _same(event, wid, rev) and refs <= ids and can_read(eid):
            events.append(eid)
        else:
            complete = False
    note = TEXT.get(state, "외부 근거에서 확인한 실행입니다. 실행 상태는 미확인입니다.")
    if rid == NONE:
        note = "분석 실행 기록이 없습니다. 허용된 시도와 진행 이력을 표시합니다."
    return dict(status="NO_RUN" if rid == NONE else "SELECTED", run_id=rid, state=state,
                revision=rev, revision_source=record["revision_source"], read_digest=record["read_digest"],
                evidence_ids=sorted(ids), event_ids=sorted(events), complete=complete,
                analysis=note, conflicts=conflict,
                run_digest=hashlib.sha256(json.dumps(runs, sort_keys=True).encode()).hexdigest())


def work_documents(docs_root, base_url, wid, can_open, can_read):
    """기존 업무 문서의 링크. 파일을 만들거나 옮기거나 읽어서 내보내지 않는다.

    docs_root: 게시된 Work 문서 사본의 최상위 폴더(works/<Work ID>/ 포함).
    base_url: 그 폴더가 열리는 기존 주소. 같은 서버 경로(/...) 또는 https 주소.
    can_open(rel): 이 사용자가 그 문서를 열 수 있으면 True. can_read(id): 근거 ID 권한.
    """
    _check(WORK.fullmatch(wid) and ".." not in wid)
    folder = Path(docs_root) / "works" / wid
    base = base_url.rstrip("/") + "/works/" + quote(wid) + "/"

    def usable(rel):
        parts = Path(rel).parts
        if not parts or Path(rel).is_absolute() or ".." in parts:
            return False
        steps = [folder.joinpath(*parts[:n]) for n in range(len(parts) + 1)]
        return not any(p.is_symlink() for p in steps) and steps[-1].is_file() and can_open(rel) is True

    out = [dict(group=g, label=label, path=base + quote(rel)) for g, label, rel in DOCS if usable(rel)]
    mapping = folder / "state" / "artifact_publish_map.json"
    if not mapping.is_symlink() and mapping.is_file():
        data = json.loads(mapping.read_text(encoding="utf-8"))
        _check(data.get("work_id") == wid and isinstance(data.get("entries"), list))
        count = Counter()
        for row in sorted(data["entries"], key=lambda x: str(x.get("published_path"))):
            rel, eid = row.get("published_path"), row.get("evidence_id")
            if not isinstance(rel, str) or not _id(eid):
                continue
            parts = Path(rel).parts
            group = FOLDERS.get(parts[1]) if len(parts) == 3 and parts[0] == "artifacts" else None
            # 사람이 읽는 보고서만 싣는다. 원시 JSON은 README에서 계속 열 수 있다.
            if not group or count[group] >= 4 or Path(rel).suffix.lower() not in (".md", ".html", ".pdf"):
                continue
            if can_read(eid) and usable(rel):
                count[group] += 1
                out.append(dict(group=group, label=Path(rel).stem.split("__")[0][:60], path=base + quote(rel)))
    return out


def _reply(code, status):
    return code, HEADERS, json.dumps({"status": status}).encode()


def _detail(mount, kernel, policy, user, wid, scope, query, inventory, verified_empty):
    def authorized():
        g = inventory()
        if g["scope"] != scope or wid not in g["work_ids"]:
            raise PermissionError

    def allowed(key):
        return policy.can_read(user, wid, key) is True

    def snapshot():
        authorized()
        item = resolve_viewer_run(kernel, wid, allowed, verified_empty)
        if item["status"] not in ("SELECTED", "NO_RUN"):
            return item, None
        g = {k: item[k] for k in ("revision", "run_id", "complete", "evidence_ids", "event_ids", "analysis")}
        g.update(allowed=True, scope=scope, work_id=wid,
                 fields=["title", "stage", "next", "blocker", "finding", "event_text", "analysis"])
        if policy.show_attempts is True:
            sources = attempt_read.source_ids(kernel, wid)
            g["attempt_sources"] = [s for s in sources if s not in item["conflicts"] and allowed(s)]
            g["fields"].append("attempts")
            if getattr(policy, "show_overview", False) is True:
                g["fields"].append("overview")
                links = getattr(policy, "documents", None)
                g["documents"] = links(user, wid, allowed) if callable(links) else []
        return item, g

    for _ in range(2):
        authorized()
        grant = None

        def check_access(requested):
            authorized()
            if requested != wid or grant is None:
                raise PermissionError
            if "attempts" in grant["fields"] and policy.show_attempts is not True:
                raise PermissionError
            if "overview" in grant["fields"] and getattr(policy, "show_overview", False) is not True:
                raise PermissionError
            for key in ("evidence_ids", "event_ids", "attempt_sources"):
                if not all(allowed(i) for i in grant.get(key, ())):
                    raise PermissionError
            return grant

        try:
            found, grant = snapshot()
            if grant is None:
                authorized()
                return _reply(200, "unbound")
            response = mount.read(inventory, check_access, method="GET",
                                  resource="detail", query_string=query)
            if response[0] in (401, 403):
                return response
            check_access(wid)
            after = snapshot()
            check_access(wid)
            if after == (found, grant):
                return response
        except Changed:
            if grant is not None:
                check_access(wid)
            else:
                authorized()
        except Exception:
            if grant is not None:
                check_access(wid)
            else:
                authorized()
            raise
    return _reply(409, "mismatch")


def make_app(kernel, policy, html_file, *, verified_empty=(), prefix="/work-test/"):
    """호스트는 인증된 별도 시험 주소에만 연결한다."""
    html = Path(html_file).resolve(strict=True)
    release = Path(boundary.__file__).resolve().parents[1]
    pairs = {"0.7.5": ["1.6.84", "0.7.52"], "0.7.6": ["1.6.85", "0.7.52"],
             "0.7.7": ["1.6.85", "0.7.52"]}
    _check(html == release / "dist/work/index.html" and release.name in pairs)
    _check(prefix.startswith("/") and prefix.endswith("/") and prefix != "/")
    empty = frozenset(verified_empty)
    page, mount = html.read_bytes(), boundary.IsolatedWork(kernel)

    def handle(env):
        user = policy.user(env)
        if user is None:
            return _reply(401, "denied")
        if env["REQUEST_METHOD"] != "GET":
            code, headers, body = _reply(405, "unavailable")
            return code, headers + (("Allow", "GET"),), body
        path = env.get("PATH_INFO", "")
        if path not in (prefix, prefix + "api/works", prefix + "api/detail"):
            return _reply(404, "unavailable")
        check = preflight.check()
        if not mount.ready or check["status"] != "PASS" or check["checks"]["combination"]["loaded"] != pairs[release.name]:
            return _reply(503, "unsupported")
        if path == prefix:
            return 200, (("Content-Type", "text/html; charset=utf-8"),) + HEADERS[1:], page

        def inventory():
            if policy.user(env) != user:
                raise PermissionError
            return dict(allowed=True, scope=policy.scope(user), complete=True,
                        work_ids=sorted(policy.work_ids(user)), fields=["title", "state", "updated_at"])

        query = env.get("QUERY_STRING", "")
        if path.endswith("/works"):
            return mount.read(inventory, lambda w: {"allowed": False}, method="GET",
                              resource="works", query_string=query)
        if len(query) > 1024:
            return _reply(400, "unavailable")
        try:
            p = parse_qs(query, keep_blank_values=True, max_num_fields=2)
            (wid,), (scope,) = p["work_id"], p["scope"]
        except (ValueError, KeyError):
            return _reply(400, "unavailable")
        if not WORK.fullmatch(wid) or not _id(scope):
            return _reply(400, "unavailable")
        return _detail(mount, kernel, policy, user, wid, scope, query, inventory, empty)

    def app(environ, start_response):
        try:
            code, headers, body = handle(environ)
        except PermissionError:
            code, headers, body = _reply(403, "denied")
        except Exception:
            code, headers, body = _reply(503, "unavailable")
        start_response(f"{code} -", [*headers, ("Content-Length", str(len(body)))])
        return [body]
    return app
```

</details>

<details>
<summary>work_live.py 전체 코드 · 운영용 덧씌움</summary>

```python
"""운영용 덧씌움. 시험을 통과한 연결부(viewer_run_link.py)를 고치지 않고 감싼다.

Viewer 버전과 무관하다. 연결부의 make_app 호출 형식이 같으면 그대로 쓴다.
읽기 전용이며 메뉴, 기존 Work, 메모, 원장을 바꾸지 않는다.
"""
import json
import re
from pathlib import Path
from urllib.parse import parse_qs

NAMES = ("Knowledge", "Recovery", "Source Map", "Viewer", "Files", "Today")
PATH = re.compile(r"/[a-zA-Z0-9_-]+(?:/[a-zA-Z0-9_-]+)*/?")


def make_live_app(make_app, kernel, policy, html_file, *, ledger_root, prefix, old_work, enabled, menu_links):
    """ledger_root: 운영 원장의 실제 경로. kernel이 연 경로와 같아야 한다.
    prefix: 새 Work 주소(/로 끝남). old_work: 그대로 남겨 두는 기존 Work 주소.
    enabled(): 정확히 True일 때만 새 화면을 연다. 끄면 기존 Work로 보낸다.
    menu_links(user): 이 사용자에게 허용한 기존 메뉴 {"Today": "/경로"}.
    """
    root = Path(ledger_root).resolve(strict=True)
    runs = root / "analysis_runs"
    # 원장 경로가 틀리면 빈 목록이 정상처럼 보인다. 기동할 때 막는다.
    if Path(kernel.storage.root) != root or runs.is_symlink() or not any(runs.glob("*.json")):
        raise ValueError("live ledger not confirmed")
    if not PATH.fullmatch(old_work) or old_work.rstrip("/") == prefix.rstrip("/"):
        raise ValueError("old Work must keep its own path")

    def build(empty=()):
        return make_app(kernel, policy, html_file, verified_empty=empty, prefix=prefix)

    base = build()

    def app(env, start_response):
        path = env.get("PATH_INFO", "")
        if enabled() is not True:
            page = path == prefix and env.get("REQUEST_METHOD") == "GET"
            start_response("302 Found" if page else "503 -", [
                ("Cache-Control", "private, no-store, max-age=0"), ("Content-Length", "0"),
                *([("Location", old_work)] if page else [])])
            return [b""]
        if path == prefix + "api/detail":
            # 사본이 아니라 원본을 읽으므로, 파일이 없으면 실제로 실행 기록이 없는 업무다.
            # 읽기 실패, 손상, 이력만 남은 경우는 연결부가 계속 닫는다.
            wid = parse_qs(env.get("QUERY_STRING", "")[:1024]).get("work_id", [""])[0]
            return build({wid})(env, start_response)
        if path != prefix + "api/works":
            return base(env, start_response)
        head = []
        body = b"".join(base(env, lambda status, headers: head.append((status, headers))))
        status, headers = head[0]
        if status.startswith("200"):
            data = json.loads(body)
            links = menu_links(policy.user(env))
            data["viewer_links"] = {k: v for k, v in links.items()
                                    if k in NAMES and isinstance(v, str) and PATH.fullmatch(v)}
            body = json.dumps(data, ensure_ascii=False).encode()
            headers = [h for h in headers if h[0] != "Content-Length"] + [("Content-Length", str(len(body)))]
        start_response(status, headers)
        return [body]
    return app
```

</details>

<details>
<summary>work_readonly.py 전체 코드 · 읽기 전용 제한과 검사</summary>

```python
"""새 Work 프로세스만 읽기 전용인지 확인하고, 필요하면 Landlock으로 제한한다.

파일, 권한, 계정, 다른 프로세스를 바꾸지 않는다. Linux 전용, 표준 라이브러리만 쓴다.
  python3 work_readonly.py check <시험 폴더> <원장>
  python3 work_readonly.py landlock <임시 폴더> -- <실행 명령>
"""
import ctypes
import errno
import os
import stat
import struct
import sys
from pathlib import Path

DENIED = (errno.EROFS, errno.EACCES, errno.EPERM)
# 쓰기, 잘라내기, 만들기, 지우기, 옮기기. 읽기와 실행은 제한하지 않는다.
WRITES = (1 << 1) | sum(1 << n for n in range(4, 15))


def _denied(path, flags):
    try:
        fd = os.open(path, flags | os.O_WRONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC, 0o600)
    except OSError as exc:
        if exc.errno in DENIED:
            return True
        raise
    os.close(fd)
    return False


def verify(probe, ledger):
    """시험 폴더에서 쓰기가 막힌 것을 먼저 확인한 뒤에만 원장을 검사한다.

    원장 파일은 쓰기용으로 열리는지만 본다. 쓰거나, 자르거나, 만들지 않는다.
    """
    probe, ledger = Path(probe).resolve(strict=True), Path(ledger).resolve(strict=True)
    if ledger == probe or ledger in probe.parents or probe in ledger.parents:
        raise SystemExit("STOP probe must be outside the ledger")
    sample = probe / "sample"
    if not sample.is_file() or os.stat(sample).st_uid != os.geteuid() or not probe.stat().st_mode & stat.S_IWUSR:
        raise SystemExit("STOP probe not prepared")
    new = probe / f"new-{os.getpid()}"
    if not _denied(new, os.O_CREAT | os.O_EXCL):
        new.unlink()
        raise SystemExit("STOP this process can create files")
    if not _denied(sample, 0):
        raise SystemExit("STOP this process can write files")
    count = 0

    def stop(exc):
        raise SystemExit("STOP ledger not readable")
    for base, _, names in os.walk(ledger, onerror=stop):
        for name in names:
            path = os.path.join(base, name)
            if not stat.S_ISREG(os.lstat(path).st_mode):
                continue
            try:
                if not _denied(path, 0):
                    raise SystemExit("STOP ledger is writable")
            except FileNotFoundError:
                continue  # 검사 중 다른 프로세스가 교체한 임시 파일
            count += 1
    if not count:
        raise SystemExit("STOP ledger is empty")
    return count


def landlock(tmp):
    """이 프로세스와 자식의 파일 쓰기를 막는다. 임시 폴더와 /dev/null만 예외다. 되돌릴 수 없다."""
    libc = ctypes.CDLL(None, use_errno=True)
    libc.syscall.restype = ctypes.c_long
    # 커널 6.2(ABI 3)부터 파일 잘라내기까지 막을 수 있다. 그보다 낮으면 쓰지 않는다.
    if libc.syscall(ctypes.c_long(444), None, ctypes.c_size_t(0), ctypes.c_uint(1)) < 3:
        raise SystemExit("STOP landlock unavailable")
    rule = ctypes.create_string_buffer(struct.pack("Q", WRITES), 8)
    fd = libc.syscall(ctypes.c_long(444), rule, ctypes.c_size_t(8), ctypes.c_uint(0))
    for path, allowed in ((tmp, WRITES), ("/dev/null", (1 << 1) | (1 << 14))):
        target = os.open(path, os.O_PATH | os.O_CLOEXEC | os.O_NOFOLLOW)
        allow = ctypes.create_string_buffer(struct.pack("=Qi", allowed, target), 12)
        if fd < 0 or libc.syscall(ctypes.c_long(445), ctypes.c_int(fd), ctypes.c_int(1), allow, ctypes.c_uint(0)) != 0:
            raise SystemExit("STOP landlock failed")
        os.close(target)
    zero = ctypes.c_ulong(0)
    if (libc.prctl(38, ctypes.c_ulong(1), zero, zero, zero) != 0
            or libc.syscall(ctypes.c_long(446), ctypes.c_int(fd), ctypes.c_uint(0)) != 0):
        raise SystemExit("STOP landlock failed")
    os.close(fd)


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "check":
        verify(sys.argv[2], sys.argv[3])
        print("PASS read-only")
    elif len(sys.argv) > 4 and sys.argv[1] == "landlock" and sys.argv[3] == "--":
        os.environ["TMPDIR"] = sys.argv[2]
        landlock(sys.argv[2])
        os.execvp(sys.argv[4], sys.argv[4:])
    else:
        raise SystemExit(__doc__)
```

</details>

<details>
<summary>run_work.py 전체 코드 · 시작 파일</summary>

```python
"""새 Work 프로세스의 시작 파일. site_policy는 사내에서 만든다."""
import os
from pathlib import Path

import viewer_run_link
import work_live
import work_readonly
from site_policy import enabled, menu_links, policy
from work_ledger_kernel.kernel import WorkLedgerKernel

ledger = Path(os.environ["WORK_LEDGER"])
# Kernel은 없는 폴더를 새로 만들 수 있으므로 먼저 확인한다.
if not (ledger / "analysis_runs").is_dir():
    raise SystemExit("STOP ledger not found")
# 이 프로세스가 원장에 쓸 수 있으면 열지 않고 멈춘다.
work_readonly.verify(os.environ["WORK_PROBE"], ledger)

app = work_live.make_live_app(
    viewer_run_link.make_app, WorkLedgerKernel(ledger), policy, os.environ["WORK_HTML"],
    ledger_root=ledger, prefix=os.environ["WORK_PREFIX"], old_work=os.environ["OLD_WORK"],
    enabled=enabled, menu_links=menu_links)
```

</details>

<details>
<summary>site_policy.py 전체 코드 · 사내 전체 공개 설정</summary>

```python
"""사내 전체 공개 기준 설정. 업무, 근거, 문서를 사용자별로 나누지 않는다.

기존 주소에 들어올 수 있는 사람은 모두 같은 내용을 본다. 로그인은 기존 서버가 맡는다.
비공개로 표시된 기록은 공식 Viewer가 계속 숨긴다.
"""
import json
import os
import time
from pathlib import Path

import viewer_run_link
from viewer_read import _public
from work_ledger_kernel.kernel import WorkLedgerKernel

_cache = (0.0, frozenset())


def _all_works():
    # 상세 한 번에 여러 번 불리므로 10초 동안 같은 목록을 쓴다.
    global _cache
    at, ids = _cache
    if not at or time.monotonic() - at > 10:
        page = WorkLedgerKernel(Path(os.environ["WORK_LEDGER"])).work_list(limit=10000, snapshot=False)
        if page.get("ok") is not True:
            raise RuntimeError("work list unavailable")
        ids = frozenset(x["work_id"] for x in page["items"] if _public(x))
        _cache = (time.monotonic(), ids)
    return ids


class policy:
    show_attempts = True
    show_overview = True

    @staticmethod
    def user(environ):
        return "internal"

    @staticmethod
    def scope(user):
        return "internal-public"

    @staticmethod
    def work_ids(user):
        return _all_works()

    @staticmethod
    def can_read(user, wid, source_id):
        return True

    @staticmethod
    def documents(user, wid, can_read):
        root, url = os.environ.get("WORK_DOCS_ROOT"), os.environ.get("WORK_DOCS_URL")
        if not root or not url:
            return []
        return viewer_run_link.work_documents(root, url, wid, lambda rel: True, can_read)


def menu_links(user):
    return json.loads(os.environ["WORK_MENU"])


def enabled():
    return Path(os.environ["WORK_ON_FILE"]).is_file()
```

</details>

## 11. 확인한 것과 하지 못한 것

- **PASS · 가상 업무**　이 문서의 §4 명령을 새 폴더에서 그대로 실행하고 §10의 코드를 문서에서 꺼내 설치본에 붙였다. 간단한 기존 화면 대역과 별도 프로세스를 HTTP로 연결해, Chrome에서 Work 메뉴 → 새 화면 → 상세 → Today·Knowledge 링크 → 뒤로 가기를 확인했다. 끄기 302와 503, 메뉴 복귀, 새 프로세스를 멈춘 뒤 기존 화면 유지, 공개 기준에서 두 계정의 같은 목록과 상세, 비공개로 표시된 기록의 숨김, 로그인하지 않은 요청의 차단, 405, 원장 해시 불변, 잘못된 원장 경로의 기동 거부도 통과했다. 기동 뒤 만든 업무, 손상된 실행 기록, 다른 프로세스가 원장에 쓰는 동안의 조회도 시험했다.
- **PASS · 읽기 전용 제한**　원장을 소유한 일반 계정으로 시험했다. B와 C에서 원장 파일의 추가, 자르기, 삭제, 이동, 생성이 거부되고 읽기는 됐다. 제한이 없거나 일부만 걸린 경우에는 멈췄다. 새 화면을 B와 C로 각각 띄워 위 전환·복귀 시험을 다시 통과했고, 그동안 같은 계정의 다른 프로세스는 원장에 계속 썼다.
- **NOT_RUN · systemd**　A는 시험 환경에 systemd가 없어 서비스 파일의 문법만 확인했다. 항목은 [systemd.exec 문서](https://manpages.ubuntu.com/manpages/noble/man5/systemd.exec.5.html)를, C의 한계는 [커널 Landlock 문서](https://docs.kernel.org/userspace-api/landlock.html)를 따랐다. 어느 방법이든 현장의 `PASS read-only`로 판정한다.
- **제외**　기존 Today 메모 데이터의 보존 확인. 확인하지 않았으므로 보존을 보장하지 않는다.
- **PASS · Job**　기존 Viewer를 흉내 낸 서버와 가상 원장에서 전환, 이미 바뀐 메뉴 유지, 연결만 된 경우의 메뉴 전환, 실패 뒤 원상 복구, 모르는 구조에서 멈춤을 시험했다. 기존 화면 응답과 원장 파일이 그대로인지도 대조했다. 서비스 관리자는 시험용 대역을 썼다. 탭, 버튼, 스크립트 메뉴는 실제 Chromium에서 눌러 새 화면이 열리는 것과, 새 Work가 꺼졌을 때 기존 화면이 열리는 것을 확인했다.
- **NOT_RUN · Job**　실제 systemd 사용자 서비스에서의 재시작과 사내 서버 코드.
- **NOT_RUN**　사내 설치와 연결, 실제 로그인과 메뉴, 실제 업무 수에서의 속도, 독립 리뷰, 운영 전환.
