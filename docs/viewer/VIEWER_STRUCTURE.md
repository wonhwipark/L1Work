# L1 Workspace Viewer 구조 안내

업데이트 시각: 2027-01-02 11:00 KST · v1.0
기준: l1-workspace-viewer 0.8.4, l1-fix-workflow 1.6.86, work-ledger-kernel 0.7.53, job-list 0.4.84

표시: **[코드]** 게시 패키지 코드에서 확인 · **[회신]** 업무 환경 회신 기록 · **[설계]** 설계 문서나 합성 예시 화면에서만 확인 · **[미확인]**

## 1. 세 줄 요약
- Viewer는 **읽기 전용** 화면이다. 업무 기록은 l1-fix-workflow가 묻고 승인받아 work-ledger-kernel 원장에 쌓는다.
- 화면과 읽기 API는 `l1-workspace-viewer` 스킬 패키지에 있다. 기존 서버·로그인·메인 화면·메뉴는 **업무 GPT**가 관리하며 패키지에 없다.
- 설치와 전환은 다르다. skill-updater 설치만으로는 화면이 켜지거나 바뀌지 않는다.

## 2. 층 구조
| 층 | 내용 | 관리 |
|---|---|---|
| 화면·읽기 API | 패키지 `releases/<버전>/`의 `dist/`, `common/`, `integration/` [코드] | 공개 Release로 배포 |
| 새 화면 연결 | 연결 파일 `viewer_run_link.py`: 로그인·권한 확인, 넘길 값 결정. job-list 패키지에 담겨 옴 [코드] | 업무 환경에서 적용 |
| 기존 서버 | 기존 주소, 메인 화면, 메뉴 | 업무 GPT |
| 원본 | 업무 원장, `l1-workspace`의 지식 문서와 Source Map | Kernel, Knowledge Updater |

## 3. 화면과 기능 [코드]
| 화면 | 기능 |
|---|---|
| `dist/work/` 새 업무 화면 | 목록·검색, 상세(상태·문제·해결·남은 일, 시도, 진행 이력), 60초 갱신, 밝기 전환 |
| `dist/knowledge/` 지식 목록 | 문서 목록, 승인 상태, 적용 범위. 본문은 열지 않음. 서버 설정을 켜야 보임 |
| `dist/index.html` (0.7.1) | Work 목록과 상세, 긴급·다발·주간보고 등 운영 보드. 업무 환경의 메인 화면과 같은지는 [미확인] |

- 상세의 시도 비교와 요약은 서버가 허용할 때만 보인다.
- 게시된 연결 파일은 목록에 **제목·상태·갱신 시각**만 넘긴다. 그래서 새 화면의 담당·모듈 표시는 나오지 않는다 (업무 호스트에서는 [미확인]).

## 4. 메뉴와 연결 스킬
코드가 받는 메뉴 이름은 Knowledge, Recovery, Source Map, Viewer, Files, Today이고 여기에 Work가 더해진다 [코드].

| 메뉴 | 하는 일 | 연결 스킬 | 확인 수준 |
|---|---|---|---|
| **Work** | 업무 목록·결론·시도·이력 | 기록 l1-fix-workflow → 원장 work-ledger-kernel → 화면 l1-workspace-viewer | [코드]. 업무 환경의 메뉴 전환은 0.7.7까지 [회신] |
| **Knowledge** | 지식 문서 본문 | l1-knowledge-updater (업무 GPT 관리) | 메뉴 있음 [회신], 화면이 읽는 방식 [미확인] |
| **Today** | 오늘의 업무, 업무별 대화·진행 | 전용 스킬 확인 안 됨. 기존 화면 사용 | 메뉴 있음 [회신], 내용은 [설계] |
| **Recovery** | 복구 사례·근거·MSC 조회 | l1-channel-recovery (업무 GPT 관리), 조회 자료는 Kernel에서 파생 | [설계], 업무 환경 표시 [미확인] |
| **Source Map** | 심볼·Message ID로 코드 위치 찾기 | l1-knowledge-updater가 code-analyzer 분석으로 생성 | [설계]. 업무 환경 표시 [미확인] |
| **Files** (전체 파일) | 문서 트리 탐색 | 전용 스킬 없음 | [설계] |
| **Viewer** | 서버가 주소를 정하는 링크 | - | 가리키는 화면 [미확인] |

메뉴가 아닌 것
- 머리글 **지식 목록**: 문서는 l1-knowledge-updater, 목록 파일은 job-list가 매일 23:40·00:40 KST에 다시 만든다 [코드]
- 머리글 **운영 구조**(도움말), **메뉴 설정**: 연결 스킬 없음 [코드]
- **skill-updater** (0.5.48): 설치·갱신. **job-list**: 전환·점검 작업
- Workflow가 분석에 쓰는 스킬: l1sw-dev-log-analyzer-plus, issue-analyzer, l1-fla, code-analyzer, code-fix(승인 뒤), l1-github [코드: 도움말 문구]

## 5. 데이터 흐름
- **업무 기록:** 사용자 → l1-fix-workflow(묻고 미리 보기) → 승인 → work-ledger-kernel 원장 → 연결 파일(권한 확인) → 새 업무 화면
- **지식:** l1-knowledge-updater → l1-workspace의 지식 문서·Source Map → 기존 화면 (읽는 방식 [미확인]) / job-list 목록 파일 → 지식 목록
- **배포:** L1Work Release → skill-updater 설치(비활성) → job-list 작업 또는 업무 GPT가 전환
- 새 화면의 메뉴 줄: 메인 화면이 브라우저에 남긴 메뉴 목록(`l1-menu`)이나 서버가 넘긴 링크로 그린다 [코드]. 게시된 연결 파일은 링크를 넘기지 않고, 메인 화면이 목록을 남기는지는 [미확인]

## 6. 아직 확인하지 못한 것
1. 업무 호스트에 Viewer 0.8.x가 적용됐는지
2. 새 업무 화면에 메뉴 줄이 나오는지
3. 기존 화면이 Knowledge를 읽는 방식
4. Recovery, Source Map, Files, Viewer가 업무 환경 메뉴에 있는지
5. Today의 실제 내용과 연결 스킬
6. 담당·모듈·긴급 값을 서버가 넘기는지

## 7. Claude Code가 작업 전에 지킬 것
- 버전은 이 문서가 아니라 L1Work의 최신 Release로 다시 확인한다.
- 문서와 코드가 다르면 코드를 따르고 이 문서를 고친다.
- 기존 서버·메뉴·원장·지식 문서는 읽기만 전제로 하고, 바꾸는 일은 사용자 승인 뒤에만 한다.
- 이 저장소는 공개다. 이슈 번호, 호스트 이름, 개인 정보는 적지 않는다.

## 8. 근거 위치
- 화면 코드: Release `public-skills-20270101-viewer-084-job-list-0475`의 `l1-workspace-viewer_v0_8_4_1231.zip`
- 연결 파일: `job-list_v0_4_84_0102.zip`의 `payload/viewer_083/`
- handoffs: `L1_KNOWLEDGE_VIEWER_LINK_STRUCTURE_HANDOFF_r0002`, `L1_VIEWER_077_MENU_SWITCH_HANDOFF_r0006`, `L1_RECOVERY_SOURCE_MAP_VIEWER_INTEGRATED_IMPLEMENTATION_HANDOFF_r0001`, `L1_VIEWER_COMMON_LINUX_MODULE_DESIGN_r0003`

## 변경 이력
- v1.0 (2027-01-02 11:00 KST): L1Work에 게시. 기준 job-list를 0.4.84로 갱신 (Viewer 0.8.4와 연결 파일은 0.4.82와 같음)
- v0.1 (2027-01-02 09:21 KST): 첫 작성
