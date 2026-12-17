# L1 Workspace 0.7.1 적용 인계 · HTML 자동 갱신과 Linux Sync Agent

r0007 · 2026-12-18 KST · L1-WORKSPACE-RAG-20261111-001

**사용자 목표** — 사내 L1Hub README에서 ‘업무 대시보드’를 누르면 인증된 최신 Work가 열린다. Linux 장애 시에는 독립 경로의 ‘마지막 저장 목록’에서 생성 시각을 확인한다. 기존 Viewer도 계속 이용할 수 있다.

[정식 배포](https://github.com/wonhwipark/L1Work/releases/tag/public-skills-20261218-viewer-071) · [배포 시험](https://github.com/wonhwipark/L1Work/actions/runs/50184048099) · [이전 r0006](L1_VIEWER_WORKFLOW_LEDGER_INTEGRATED_HANDOFF_r0006_20261218_KST.md) · [아키텍처 r0007](CoWork_L1_Integrated_Architecture_20261125_KST.html)

공개 패키지는 사내 적용 준비용이다. 사내 설치·계정·서비스·L1Hub 게시·예약·실데이터 시험 및 독립 리뷰는 NOT_RUN이다. 운영 변경 승인을 포함하지 않는다.

## 1. Windows Claude Code 또는 업무 GPT에 한 번 전달할 요청

```text
wonhwipark/L1Work, branch main
handoffs/L1_VIEWER_WORKFLOW_LEDGER_INTEGRATED_HANDOFF_r0007_20261218_KST.md
동일 Work와 기존 실행·영수증을 확인하고 §2 G0부터 시작한다.
Windows Claude Code는 계획·위임·결과 판정, Linux 실행 주체는 승인된 구현·시험을 맡는다.
보호 시험 전 Windows 로컬 구현은 보류한다. 업무 GPT 경로에서는 사용자가 프롬프트와 결과를 전달한다.
§3~5를 승인된 범위까지만 순서대로 수행한다. 운영 권한 변경, 임의 Job·예약, 재큐잉, 원장 쓰기 금지.
기존 Viewer와 이전 버전, 서비스 주소, 인증, 설정 및 원본 데이터를 보존한다.
외부에는 비민감 판정만 회신한다. §6의 수락표와 막힘 한 줄, 다음 행동 하나를 40줄 이내로 보고한다.
```

## 2. G0 — 읽기 전용 조사

[사내 진입 브리프](L1_COWORK_INHOUSE_CLAUDE_ENTRY_BRIEF_r0001_20261216_KST.md)와 [셋업 r0011 §9.2](L1_COWORK_WINDOWS_LINUX_SETUP_HANDOFF_r0011_20261211_KST.md)를 적용한다. 권한·설치·활성 버전·로그인 경로·기존 실행을 확인하고 누락 항목만 차단한다.

- 실제 Viewer 서비스 계정, Python, 활성 화면, 인증 후 경로, 기존 API와 연결 메뉴, 사용자가 접근할 수 있는 HTTPS 주소를 확인한다. Workflow 1.6.78, Ledger 0.7.49, Skill Updater 0.5.45 기준이다. 상위 버전을 강제로 내리지 않는다.
- 사내 L1Hub의 기존 README, 접근 범위, 별도 인증 웹 호스팅, 게시 API의 원자적 조건부 갱신 및 재조회 기능을 확인한다. 저장소 읽기 주체와 기술적 접근 가능한 전체 이력까지 공개 승인 범위와 대조한다. 기존 스킬 게시 승인을 업무 데이터 게시에 전용하지 않는다.
- 장애 시 Linux와 독립적인 인증 경로가 없거나 계정별 권한 회수가 불가능하면 정적 조회본 게시를 보류한다. 실시간 화면 시험은 독립적으로 진행한다.

## 3. HTML과 API 연결 및 고정 진입점

[설치 ZIP](https://github.com/wonhwipark/L1Work/releases/download/public-skills-20261218-viewer-071/l1-workspace-viewer_v0_7_1_1218.zip) · 42,143 B · SHA-256 `e58edf56ca329a3ae863e38cf3174542f437d2bb1f7d30312004333048429826`

[오프라인 예시](https://github.com/wonhwipark/L1Work/releases/download/public-skills-20261218-viewer-071/L1_Workspace_HTML_071_1218.html) · 194,741 B · SHA-256 `9f665e2050d9bd11899dc204c5cd25ff447cdf64e75f6147adb3eec3e63cad0a`

1. [설치 계약](L1_VIEWER_SKILL_UPDATER_LINUX_INSTALLATION_HANDOFF_r0006_20261217_KST.md)의 버전·해시만 위 기준으로 대체한다. 승인된 격리 경로에서 Release 모드로 l1-workspace-viewer 한 종을 선택한다. skill-index.json stable 0.7.1 revision 1 및 SHA256SUMS, 설치 영수증, 양쪽 SKILL.md, PACKAGE_CONTENTS.sha256을 대조한다. 기존 서비스는 그대로 둔다.
2. 실제 서비스 Python으로 releases/0.7.1/integration/preflight.py를 실행한다. 통과 후 설치 트리 밖의 별도 인증 시험 경로에 dist/index.html만 제공한다. integration은 웹 루트 밖에 둔다. 별첨 HTML은 합성·오프라인 전용이며 서비스 화면으로 쓰지 않는다.
3. r0006 §4의 inventory_access, work_access와 같은 출처 GET api/works 및 api/detail을 유지한다. 요청별 권한을 재확인한다. 세션 만료 시 401/403, private/no-store, 로그아웃·권한 변경 시 window.L1Workspace.clear() 호출이 필요하다. 다른 메뉴는 승인된 viewer_links를 사용한다.
4. 화면이 보일 때 60초마다 재조회한다. 목록 개정이 바뀌면 검색과 분류를 유지해 첫 페이지로 이동한다. 상세 변경은 ‘새 기록 도착’ 확인 후 다시 조회한다. 일시 오류는 이전 화면임을 표시한다. 연속 실패 시 권한 상태가 불명확한 채로 화면을 방치하지 않도록 호스트 세션 만료 통지를 시험한다.
5. 검증 후 승인된 사내 README 상단에 아래 링크를 실제 확인한 고정 URL로 치환한다. 끝에 /를 붙인 인증 경로를 사용한다. 저장소 파일 화면이나 Release 다운로드를 실시간 주소로 쓰지 않는다. 백업을 사용할 수 없으면 해당 링크를 생략한다.

```markdown
[업무 대시보드](VERIFIED_LIVE_URL) · [마지막 저장 목록](VERIFIED_BACKUP_URL) · [기존 Viewer](VERIFIED_LEGACY_URL)
```

## 4. Linux Sync Agent 연계

같은 ZIP의 integration/dashboard_sync.py를 사용한다. 자동 시작하지 않는다. 사내 Linux 담당자가 기존 공통 게시 도구와 권한 공급자를 연결하는 신뢰 모듈 approved_export.py를 작성한다. 공개본에는 내부 주소, 계정, 인증값이 없다.

| open_export() 반환 객체 | 구현 계약 |
|---|---|
| kernel | 기존 Work 목록 읽기 객체. 정본 변경 금지 |
| audience, destination | 고정된 독자 그룹과 승인된 단일 대상의 불변 식별자 |
| authorized() | 현재 원본·대상·전체 독자·보존 승인과 즉시 접근 회수 가능성을 확인한 경우만 True |
| export_grant() | 전용 inventory 권한. allowed, complete, export_approved 모두 True, 일치하는 audience, 안정된 scope, 승인된 work_ids, fields. Work ID는 항상 포함하므로 별도 승인 필수. 선택 필드는 title, state, updated_at만 허용 |
| read() | (원격 개정, 원본 bytes). 부재 확인 시만 (None, None). 권한 오류·네트워크 장애는 예외 |
| create_or_replace(expected_revision, data) | 직전 원본 권한과 대상 독자 재검사, 개정 일치 시 단일 HTML을 원자적으로 게시. 최초 생성은 부재 조건. 시간 제한을 적용하고 불확실 응답을 임의 재시도하지 않는다 |

인증 시험 사본의 integration 디렉터리에서 서비스 Python으로 실행한다. STATE_DIR은 설치 트리 밖의 대상별 전용 절대 경로(0700)로 치환한다.

```bash
python3 -B dashboard_sync.py --adapter approved_export --state "$STATE_DIR"
```

단발 시험 후 별도 승인 시에만 같은 명령에 --watch를 추가한다. 60초마다 승인 목록을 읽고 내용 해시가 바뀐 경우만 직전 게시 300초 이후에 목록 전체를 교체한다. 최초 게시는 즉시 가능하다. 변경이 없어도 300초마다 원격 파일을 대조한다. 원본 10,000건 조회 상한, 불완전한 목록 및 8 MiB 초과는 보류한다. 상세·Evidence·원인·로그·개인평가는 저장본에서 제외한다. Agent는 기존 CoWork 감시기, Skill Updater, Job-list와 독립적이며 LLM을 호출하지 않는다.

## 5. 실패와 복구

- UNCHANGED / WAIT는 정상 생략이다. 정상 재조회 후 last.json에 시각과 해시를 기록한다. 게시 결과가 불확실하면 pending.json을 보존하고 멈춘다. 다음 승인된 검사에서 원격 해시가 같으면 RECOVERED로 정산하며 재게시하지 않는다. 다르면 원격 이력과 영수증부터 조사한다.
- BLOCKED 또는 비정상 종료 시 자동 재기동 루프를 금지한다. 부분 조회·충돌 시 기존 정상본을 보존한다. 권한 회수 시에는 기존 파일과 이력 접근을 대상에서 즉시 차단한다. 스크립트 중지만으로 회수가 보장되지 않는다.
- 서비스 오류 시 신규 경로와 Agent만 중지하고 승인된 이전 라우팅·README를 복원한다. 구버전과 원장을 삭제하거나 분석을 재실행하지 않는다.

## 6. 현장 수락과 회신

| 단계 | 통과 기준 |
|---|---|
| G0 | 계정·실제 활성 버전·API·게시 도구·백업 독자 승인 확인 |
| A | 격리 설치, 이전 버전 보존, preflight 및 실제 Work와 Evidence 대조 |
| B | 고정 링크에서 다운로드 없이 로그인 후 조회, 검색·분류 유지, 상세 변경 안내 |
| C | 201건 합성 시험, 무변경 쓰기 0회, 변경 병합, 부분 조회·개인 정보 차단 |
| D | 게시 응답 유실 뒤 중복 0회, 충돌 차단, 장애 중 독립 저장본 시각 확인 |
| E | 두 사용자 권한 격리, 권한 회수, 기존 Viewer 복귀, 실제 부하 확인 |

각 단계 PASS / FAIL / SKIP / NOT_RUN, 입력 revision, 설치·활성 버전, 결과와 내부 Evidence 식별자, 한계, 다음 행동을 남긴다. 자체시험은 이전 Viewer 10건·도우미 15건, 격리 설치 및 재설치, 모의 게시·네트워크 장애, Chromium 1366/390/320px의 합성 화면과 모의 API를 대상으로 했다. 사내 운영 수락은 별도다.
