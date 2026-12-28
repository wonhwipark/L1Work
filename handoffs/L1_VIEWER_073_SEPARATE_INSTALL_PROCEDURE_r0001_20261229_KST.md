# Viewer 0.7.3 별도 폴더 설치 절차 r0001

- 작성: 2026-12-29 KST
- 대상: 사내 Linux 담당자
- 목적: Viewer 0.7.3 패키지를 **지금 쓰는 화면과 겹치지 않는 새 폴더**에 쌓는다. 서비스는 건드리지 않는다.
- 성격: 설치만 한다. 화면 전환, 메뉴 연결, 메모 관련 작업은 이 문서에 없다.

## 0. 이 문서가 다루지 않는 것

- 실제 서비스 주소를 새 화면으로 바꾸는 일 — [설계 r0003](L1_VIEWER_COMMON_LINUX_MODULE_DESIGN_r0003_20261228_KST.md) §5의 승인 대상이다.
- 기존 `wikiui-live` 폴더, 메모, 기존 메뉴 — 읽지도 옮기지도 않는다.
- Skill Updater 자동 설치 — 갱신 대상은 **비활성 그대로 둔다**. 이 문서는 수동 1회 설치다.

## 1. 시작 전 확인 셋

| 확인 | 왜 |
|---|---|
| job-list `JOB-20261229-VIEWER-TARGET-01` 결과를 한 번 조회했다 | `CONFLICT_1`이면 기존 폴더와 겹친다는 뜻이고, 그래서 별도 폴더로 가는 것이다 |
| Skill Updater의 `l1-workspace-viewer` 대상이 **비활성**이거나 없다 | 활성이면 정기 갱신이 표준 위치에 설치를 시도한다 |
| 새로 만들 두 폴더가 **비어 있다** | 설치기는 내용이 있는 폴더를 거부한다 |

설치기는 **지금 쓰는 폴더에 설치하려 하면 스스로 멈춘다.** 그 거부를 우회하지 않는다.

## 2. 받기와 대조

```sh
# 받은 ZIP을 빈 작업 폴더에 둔다
sha256sum l1-workspace-viewer_v0_7_3_1229.zip
```

`18a8989c781f13fba086d6569b2b46abaea02a9e90446f8a4efd1cd829da853e` 와 같아야 한다. 다르면 멈춘다.

```sh
mkdir -p ~/viewer-test/pkg
unzip -q l1-workspace-viewer_v0_7_3_1229.zip -d ~/viewer-test/pkg
cat ~/viewer-test/pkg/l1-workspace-viewer_v0_7_3_1229/VERSION    # 0.7.3
```

## 3. 설치

폴더 두 개를 새로 만든다. **두 폴더 이름의 끝은 반드시 `l1-workspace-viewer`** 이고, 서로 포함 관계가 아니어야 한다.

```sh
mkdir -p ~/viewer-test/stage/l1-workspace-viewer ~/viewer-test/entry/l1-workspace-viewer
cd ~/viewer-test/pkg/l1-workspace-viewer_v0_7_3_1229
python3 install.py \
  --dest  ~/viewer-test/stage/l1-workspace-viewer \
  --entry ~/viewer-test/entry/l1-workspace-viewer
```

`~/viewer-test` 는 예시다. 운영 폴더 밖이면 다른 이름이어도 된다. 압축을 푼 폴더가 설치 대상 안에 있으면 안 된다.

`--entry`를 표준 위치(`~/.claude/skills/...`)가 아닌 새 폴더로 두는 이유는, 시험본이 에이전트의 스킬 목록에 끼어들지 않게 하기 위해서다. 그래서 이 설치본은 스킬로 보이지 않는다. 의도한 것이다.

## 4. 성공 판정

성공하면 한 줄 JSON이 나온다.

```json
{"installed_version": "0.7.3", "package": "STAGED", "active": "UNCHANGED", "reused": false}
```

- `"active": "UNCHANGED"` — **서비스는 바뀌지 않았다.** 이게 핵심이다.
- 설치 폴더에 `releases/0.7.3/`과 `.viewer-managed.json`이 생긴다.
- 새 Work 화면 파일은 `releases/0.7.3/dist/work/index.html`, 기존 메인 화면은 `releases/0.7.3/dist/index.html`(0.7.1과 바이트 동일)이다.

**이 시점에 화면은 아무것도 바뀌지 않는다.** 파일만 쌓였다.

## 5. 멈췄을 때

실패하면 `STOP <종류> <코드>` 한 줄이 나오고 아무것도 바꾸지 않은 채 되돌아간다. 코드를 그대로 회신한다.

| 코드 | 뜻 | 할 일 |
|---|---|---|
| `UNMANAGED_DEST` | 설치 대상에 관리 표식 없이 다른 파일·폴더가 있다 | **비어 있는 새 폴더를 쓴다.** 기존 폴더를 비우지 않는다 |
| `LIVE_ROOT_BLOCKED` | 대상에 `current` 가 있다 | 운영 폴더다. 설치하지 않는다 |
| `UNMANAGED_ENTRY` | entry 폴더가 비어 있지 않다 | 새 entry 폴더를 쓴다 |
| `LINK_BLOCKED` | 경로에 심볼릭 링크가 있다 | 실제 경로로 지정한다 |
| `BAD_TARGET` | 폴더 이름이 `l1-workspace-viewer`가 아니거나 두 경로가 겹친다 | 이름과 경로를 고친다 |
| `SOURCE_TARGET_OVERLAP` | 압축 푼 폴더가 설치 대상 안에 있다 | 패키지를 대상 밖으로 옮긴다 |
| `HASH_MISMATCH`, `BAD_MANIFEST` | 패키지가 손상됐다 | 다시 받는다 |
| `DOWNGRADE_BLOCKED` | 그 대상에 더 높은 버전이 있다 | 그대로 둔다 |

어떤 코드든 **폴더를 비우거나 표식을 만들어 우회하지 않는다.**

## 6. 되돌리기

설치는 새 폴더 안에서만 일어난다. 되돌리려면 그 두 폴더를 지우면 끝이다. 운영 폴더·서비스·메모는 처음부터 건드리지 않았다.

## 7. 회신 (세 줄)

```text
HASH  1 맞음 / 2 다름
RESULT  1 STAGED·UNCHANGED / 2 STOP (코드도 함께)
SERVICE  1 기존 화면 그대로 / 2 달라짐
```

`SERVICE 2`이면 즉시 멈추고 알린다. 설치만으로는 화면이 달라질 수 없다.

## 8. 다음 단계 (이 문서 밖)

설치가 끝나도 새 화면은 열리지 않는다. 보려면 서버가 `releases/0.7.3/dist/work/index.html`을 **별도 주소로** 서빙해야 하고, 그것은 r0003 §5의 별도 승인 대상이다. 기존 메인 화면 파일은 그때도 고치지 않는다.

## 9. 확인한 것과 하지 못한 것

- 확인: 게시 ZIP의 SHA-256, 설치기 코드(파일만 쌓고 `active: UNCHANGED`를 돌려줌, 관리 표식 없는 대상과 `current` 존재 시 거부, 실패 시 원복), 패키지 구성 16개 파일.
- NOT_RUN: 사내 호스트에서의 실제 설치, 서버 연결, 화면 동작. Linux 실행은 이번이 처음이다.
- 이 문서에는 사내 절대 경로가 없다. `~/viewer-test`는 예시다.
