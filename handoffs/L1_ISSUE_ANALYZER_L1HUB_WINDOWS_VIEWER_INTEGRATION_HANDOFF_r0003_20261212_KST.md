# Issue Analyzer 결과 연동 및 스킬 갱신 인계서

- 개정 `r0003` · 2026-12-12 KST · 업무 GPT용 · [r0002 이력](L1_ISSUE_ANALYZER_L1HUB_WINDOWS_VIEWER_INTEGRATION_HANDOFF_r0002_20261210_KST.md) 대체. r0002의 결과 연동 계약에 r0011 기준 승인 스킬 갱신과 Workflow 재사용 판정을 추가했어요.
- 운영 기준 [통합 아키텍처 r0006](CoWork_L1_Integrated_Architecture_20261125_KST.html) · [L1Hub 셋업 r0011](L1_COWORK_WINDOWS_LINUX_SETUP_HANDOFF_r0011_20261211_KST.md) · [Viewer 개발·유지보수 이관 r0002](L1_VIEWER_DEVELOPMENT_OWNERSHIP_TRANSITION_HANDOFF_r0002_20261130_KST.md).
- [독립 리뷰 R1 결과](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/main/collab/reviews/REQ-L1-ISSUE-ANALYZER-L1HUB-INTEGRATION-DESIGN-R1-20261210/REVIEW_RESULT_1.md) · [R1 실행 영수증](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/main/collab/receipts/REQ-L1-ISSUE-ANALYZER-L1HUB-INTEGRATION-DESIGN-R1-20261210/RECEIPT_1.md). R1은 r0001 대상 정적 리뷰이며 차단 3건과 후속 보완을 이 문서에 반영했어요.
- 현장 상태는 **G0 · 설치 · A~C 수동 파일럿 · D 재분석 · E 야간 점검 · 자동 연결 · 승인 스킬 게시 및 활성본 검증 모두 `NOT_RUN`**이에요. 업무 GPT 수신과 현장 활성본은 미확인이에요.
- r0001의 Workflow 개발 기준은 v1.6.76(SHA-256 `acde3660b41419cf52c26e5f086220df328d044fc7e2ffc22ffd86042065bb37`)이에요. 당시 로컬 CLI·회귀 36건은 자체 시험 보고예요. 현장 활성 Workflow 및 Issue Analyzer Provider 버전은 각각 G0에서 조회하고, 실제 실행 버전은 개별 실행 근거로 확정해요.

## 1. 업무 GPT 시작 요청과 G0

```text
이 연동 인계서 r0003과 L1Hub 셋업 r0011을 기준으로 읽기 전용 G0를 준비해 주세요.
스킬 갱신은 §6.1의 게시 도구·승인 트리거·양쪽 실제 로드 경로부터 확인해 주세요.
결과 연동도 요청한 경우 지정 Jira 이슈 1건으로 §1의 결과 연동 G0를 함께 준비해 주세요.
기존 Windows·Linux G0 회신이 있으면 같은 호스트·대상·ref·권한 근거를 재사용하고 빠진 항목만 다시 요청해 주세요.
첫 회신에 복사할 곳, 해당 호스트용 읽기 전용 요청문, 회신 양식, 다음 행동 하나를 주세요.
확인된 L1Hub 대상·ref가 없거나 결과 연동에 필요한 Jira 키가 비어 있으면 확인값과 담당을 한 번에 알려 주세요.
양쪽 회신을 대조해 스킬 갱신과 결과 연동의 G0를 요청 범위에 따라 판정해 주세요.
```

업무 GPT는 요청문과 판정을 작성하고, 사용자가 텍스트를 전달해요. Linux Agent/Qwen과 Windows Claude Code는 각 호스트의 기존 승인된 조회 수단을 사용해요. **G0는 기존 설정·기록·파일을 읽는 사전 점검**이에요. 기존 결과가 없으면 기존 대표 파일로 경로의 읽기를 확인하고 결과·영수증 자체는 미확인으로 기록해요. 파일 교환의 쓰기 및 왕복 관측은 셋업 r0011 §8과 아래 수동 파일럿에 둬요.

| 호스트 | 기존 근거에서 확인할 항목 |
|---|---|
| Linux | 지정 Jira와 Work 대응(1:1 또는 복수 Work), 선택 Work와 Evidence, 기존 분석 완료 기록·실행 ID·보고서·빌드 근거. 직접 Issue Analyzer 실행과 Workflow Worker의 활성 진입점 및 버전, Kernel·Viewer 활성 버전과 Work/Evidence 조회. 기존 잠금·상태 기록기·게시 도구 및 권한 근거. Viewer 야간 실행기·계정·등록 여부는 E용으로 별도 기록. |
| Windows | 승인된 L1Hub 대상·실효 ref의 기존 상태·결과·영수증 또는 대표 파일 읽기. 수동 검토 진입점, 기존 다운로드 도구, 결과 감지 경로, 수신 기록의 가능한 로컬 위치와 쓰기 권한 근거. Viewer를 Windows에서도 직접 확인하는 범위라면 브라우저·네트워크·권한을 별도 표기. |
| 양쪽 대조 | 같은 비공개 저장소 식별값, 실효 ref, 같은 대표 파일의 경로·원격 리비전·SHA-256을 확인해요. 기존 읽기 권한, 게시 대상·허용 범위, 승인권자, 게시 도구와 잠금 근거를 대조해요. |

G0에서는 기존 기록과 권한 설정을 읽는 범위로 진행해요. 수동 파일럿에는 양쪽 대상·ref 일치, 지정 Jira/Work 귀속, 유효한 A·B·C 진입점, 승인된 파일 교환 범위와 수신 기록 위치가 필요해요. 미확인 전제가 있으면 영향받는 경로와 담당을 `BLOCKED`로 회신해요. E의 미확인은 E에 귀속해요. G0 통과 후 수동 파일럿의 쓰기 범위와 데이터 승인을 확인하고, r0011 §8의 파일 왕복 증거가 필요한 경우 시험 파일로 먼저 확인해요.

```text
[G0 회신] 호스트/KST | 항목별 CONFIRMED·UNKNOWN·BLOCKED | 대상 별칭/저장소 식별값/ref/원격 리비전
대표 경로/해시 | Jira/Work/Evidence 대응 | 활성 버전/진입점 | 기존 권한·게시·상태/수신 기록 근거
Viewer 조회 결과 | E 실행기/계정/예약 여부 | 마지막 성공 단계와 근거 | 남은 제약·담당·다음 행동 1개
```

## 2. A~C 수동 파일럿과 완료 조건

| 단계 | 담당과 진입 조건 | 동작 및 완료 증거 |
|---|---|---|
| A · 로컬 Work 등록 | Linux. G0에서 확인한 지정 Jira/Work 및 동일 실행의 확정 보고서 | 단독 실행은 기존 `attach-followup --pipeline-state` Preview 후 승인된 쓰기 경로에서 `--apply --expected-report-sha256`를 사용해요. Workflow Worker는 이미 기록한 Evidence를 사용해요. `FOLLOWUP_RECORDED` 또는 `ALREADY_REGISTERED`와 실제 Work·실행·Evidence·저장본 해시를 대조해요. |
| B · Viewer 조회 | Linux Viewer 담당. A의 Work·Evidence를 사용 | 기존 권한과 조회 경로로 같은 Work 및 Evidence가 보이는지 확인해요. 표시 실패 시 실패 지점, 권한, 마지막 성공과 담당을 기록해요. |
| C · L1Hub 게시 및 Windows 수신 | Linux 게시 담당과 Windows 수신 담당. A 유효 등록과 공유 승인 필수 | B 실패 시에도 C를 진행할 수 있어요. Linux는 §4에 따라 게시하고, Windows는 사용자 요청 `검토 시작 <Work ID/REV>`에서 영수증을 검증하고 수신을 기록해요. 첫 수동 시험의 실행 계보와 수신 근거를 같은 Work에 연결해요. |

| 상황 | 표시와 재개 |
|---|---|
| A 미완료 또는 Work/Evidence가 불일치 | B·C의 신규 처리 보류. Linux가 실제 실행, 원본 해시와 로컬 등록부터 대조해요. 귀속 불명은 `CHECK_REQUIRED`예요. |
| A 성공, B 실패 | 전체 파일럿 상태 `PARTIAL(B_FAIL)`. C는 승인 범위에서 진행하고, Viewer 담당이 같은 Evidence의 조회만 복구해요. |
| 결과·영수증·상태 게시가 일부 완료됨 | 기존 실행을 보존하고 `PUBLISH_PENDING`에서 필요한 파일 또는 상태만 복구해요. 동일 키의 다른 데이터나 실행은 `CHECK_REQUIRED`로 대조해요. |
| C 게시 검증 성공, Windows 접근 불가 또는 수신 미관측 | C를 `PUBLISHED_UNRECEIVED`로 기록하고 전체 수락을 보류해요. Windows 담당이 승인된 경로에서 같은 영수증의 수신을 확인해요. B 실패가 함께 있으면 전체는 `PARTIAL(B_FAIL)`, C는 `PUBLISHED_UNRECEIVED`로 둘 다 남겨요. |
| A 등록, B 조회, C 원격 게시 및 Windows 수신 모두 확인 | A~C 파일럿 `PASS`. 링크·식별값·해시를 같은 실행에 연결하고 업무 GPT가 근거를 대조해요. |

`PARTIAL(B_FAIL)`과 `PUBLISHED_UNRECEIVED`는 이 파일럿의 관측 표시예요. 기존 r0011 `STATUS`의 공통 상태를 유지해요. 원격 게시만 검증된 결과는 공통 `REVIEW_PENDING`이고, 공통 `DONE`은 해당 영수증에 연결된 정식 수용 판정 근거로 정해요. 파일럿 수락은 분석 내용의 정확성 판정과 별도로 기록해요.

## 3. 실행·Evidence·결과 REV 연결

Linux는 기존 Work 잠금과 지속 실행 기록 아래서 `work_id`, `run_id`, `local_report_sha256`, `code_build_rev`, `provider_version`을 대조해요. Jira의 선택 Work와 Evidence 귀속도 그 기록에서 확인해요. 복수 Work가 같은 Jira를 참조할 때에는 선택 Work와 귀속 근거를 먼저 고정해요.

| 입력 또는 사건 | 처리 |
|---|---|
| 같은 Work·실행 ID 및 동일한 보고서 해시·빌드·분석기 버전 | 기존 Evidence 및 기존 결과 REV를 재사용해요. 재접수는 `ALREADY_REGISTERED`이며 Evidence와 분석 실행 추가는 각각 0회예요. 미게시만 복구해요. |
| 같은 Work·실행 ID에서 해시·빌드·분석기 버전이 다름 | `CHECK_REQUIRED`. 기존 기록과 양쪽 관측값을 보존하고 쓰기와 판정을 멈춰요. |
| 같은 Work의 별도 실행 ID | §5의 재분석 또는 승인된 별도 실행으로 계보를 확인하고 기존 락에서 새 REV를 확정해요. 보고서 바이트가 같아도 실행이 다르면 각각의 실행·Evidence를 연결해요. |
| 수신 영수증의 REV·실행 ID·해시가 최신 STATUS 참조와 다름 | 기존 REV는 이력으로 조회할 수 있어요. 최신 수신·판정에는 사용하지 않고 상태와 기대 REV를 재조회해요. |

Linux의 기존 REV 발급 경로가 Work별로 한 번 배정해요. 선행 인계나 접수에서 같은 실행의 REV가 이미 배정됐으면 그 값을 사용해요. 첫 결과에 선행·예약 REV가 없으면 `r0001`을 쓰고, 새 실행은 기존 발급·예약 이력을 확인한 뒤 다음 사용 가능한 REV를 사용해요. 확정된 실행↔REV 매핑과 게시한 결과·영수증 바이트를 보존해요. 요청 REV와 같은 스코프의 다른 실행에 배정된 REV가 겹치면 기존 잠금에서 충돌로 처리해요. Windows는 더 높은 파일명이나 도착 순서로 최신을 추정하지 않고 `STATUS`에서 확인된 REV·실행 ID·영수증 해시를 사용해요.

## 4. 게시·영수증·Windows 검증

### 4.1 공유 승인 및 게시 순서

원본 로그·온전한 로컬 분석 보고서는 보호된 업무 Work에 둬요. 비공개 L1Hub에는 승인된 대상/ref의 기존 업로더로, 승인자가 아래 범위를 확인한 결과만 올려요. 허용 항목은 승인된 Jira·Work·Evidence 식별값, 실행/버전/해시 메타데이터, 마스킹한 요약·판정 및 권한 있는 참조예요. 원본 로그·소스 조각·개인/고객 식별값·내부 절대 경로·인증 정보는 게시본에서 제거하고 검증하며, 확인이 어려우면 해당 게시를 보류해요. 업무 GPT에 전달하는 텍스트에도 같은 허용 목록을 적용해요. 공개 인계 회신은 설계와 합성 시험 요약으로 한정해요.

1. Linux가 기존 `CoWork/results/<WORK_ID>/<REV>/RESULT.md`를 게시하고 승인한 결과·첨부의 원격 바이트를 다시 읽어 SHA-256을 대조해요.
2. 결과와 필수 근거가 일치할 때 동일 REV의 `RECEIPT.json`을 결과 경로의 마지막 파일로 게시하고, 영수증의 원격 바이트를 다시 읽어 해시를 확인해요.
3. Linux 단일 상태 기록기가 `CoWork/status/<WORK_ID>/STATUS.json`에 최신 결과 REV·실행 ID·영수증 참조와 SHA-256을 연결하고 `status_version`을 증가시켜 원격에서 확인해요. 시작 전후 현재 버전과 REV를 대조하고, 이미 더 최신인 상태를 낮추지 않아요. 이 발행 시점과 분석 중인 새 실행의 현행 상태를 구분해요.
4. 중단 시 기존 원격 파일·접수 기록을 먼저 대조해요. 이미 검증된 바이트는 재사용하고 누락된 파일 또는 상태만 게시해요. 완성된 RESULT와 RECEIPT의 동일 REV 덮어쓰기는 금지해요. 401은 실패한 호스트의 기존 인증 경로로 해당 읽기를 다시 확인하고 성공한 단계 이후만 이어가요.

### 4.2 필수 영수증 필드

r0011 §7의 공통 경로·입력/결과 참조·실행 결과는 기존 계약을 따라요. 아래는 Issue Analyzer 결과의 추가 수락 계약이에요. G0에서 기존 필드명·확장 방식과 매핑을 확인하고, 필수 값을 수용할 수 없는 소비 경로는 파일럿 전제 미충족으로 기록해요.

| 필드 | 기록 및 확인 기준 |
|---|---|
| `jira_id`, `work_id`, `rev`, `run_id`, `evidence_id` | 이번 실행의 Jira 키, 선택 Work, 결과 REV, 실효 실행 ID와 등록 Evidence ID. 경로와 상태·등록 근거에서 대조해요. |
| `code_build_rev` | 로그를 생성한 **모뎀 L1 빌드 또는 연결된 코드 리비전**. 분석 시 조회한 소스 체크아웃이 다르면 로컬 근거에 양쪽 값을 기록해요. 빌드 귀속 미확인 값을 활성 소스 버전으로 대신 채우지 않아요. |
| `provider_version` | 해당 실행에서 로드된 **Issue Analyzer Provider 실효 버전**. 실행 기록이나 로드 근거에서 확인해요. Workflow 패키지 버전은 별도 실행 환경 정보예요. |
| `local_report_sha256`, `published_result_sha256` | 확정 로컬 보고서와 원격 `RESULT.md` 각각의 실제 바이트 기준 SHA-256. Windows는 승인된 게시본 바이트를 직접 대조하고, 로컬 보고서 해시는 Linux의 보호된 Evidence와 연결된 참조로 확인해요. |
| `redaction_rule_id` | 가공본이면 적용한 승인 규칙의 안정적인 식별값을 필수로 기록해요. |

누락·빈 값·`미확인` 또는 잘못된 해시 형식은 유효 영수증으로 수락하지 않아요. 누락·불일치 필드명과 마지막 확인 단계만 남겨요. 결과가 가공본이면 두 해시를 각각 자기 파일에 대조하며, 해시가 서로 같아야 한다는 조건을 두지 않아요.

### 4.3 Windows 수신과 재시작

Windows는 상태가 가리킨 영수증만 읽고 **서로 맞는 한 묶음**이라는 근거를 확인해요. 상태의 영수증 SHA-256과 실제 영수증 바이트, 영수증의 결과 SHA-256과 실제 다운로드 바이트, 선택 Work·REV·실행 ID와 상태·경로·영수증이 모두 일치해야 해요. 읽는 동안 상태가 갱신됐으면 새 상태로 다시 대조하고, 불일치나 증거 부족 상태에서는 판정을 보류해요. 미게시 증거는 Linux가 `PUBLISH_PENDING`으로 복구하고, 충돌·오래된 참조 등 분류가 불명확하면 `CHECK_REQUIRED`로 귀속해요.

Windows 담당은 G0에서 확인한 기존 승인 로컬 검토 기록에 **영수증 SHA-256**을 키로 수신 단계를 지속 기록해요. 해당 키의 다운로드·검증·판정을 직렬화해요. 검토 기록의 같은 키에 다운로드 바이트를 남기고, 재시작 시 기록 갱신 전에 중단됐더라도 완전한 로컬 파일이 있으면 해시를 검증해 재사용해요. `DOWNLOADED`는 완성된 로컬 파일의 참조를, `VERIFIED`는 필수 필드·해시 대조와 수신 완료를, `JUDGED`는 사용자 또는 허용된 검토의 판정 근거를 남겨요. 검증된 결과는 요청된 판정만 이어가며, 이미 판정한 키는 기존 결과를 반환해요. 판정 요청 중 종료돼 호출 여부가 모호하면 기존 호출·결과 기록을 먼저 조회하고, 증거가 없으면 `CHECK_REQUIRED`로 보류해 중복 자동 호출을 방지해요. 재개 시 판정 입력의 영수증은 그대로 고정하고, 최신 상태 변경이 있으면 최신 상태를 별도로 표시해요.

Windows는 Work·REV·실행 ID·영수증 SHA-256·검증 시각을 수신 회신으로 남겨요. 업무 GPT는 그 회신을 Linux 게시 근거와 대조하고 필요하면 사용자가 승인된 텍스트를 Linux에 전달해요. Linux 상태 기록기만 원격 상태를 갱신해요. Claude 한도에 도달하면 같은 Work·REV와 영수증 참조를 담은 허용된 요약을 사용자가 업무 GPT에 전달해요. Windows 수신 근거가 없는 동안에는 `PUBLISHED_UNRECEIVED`가 유지돼요.

## 5. D 재분석 · E Viewer 야간 점검

**D · 재분석.** Windows Claude Code 또는 업무 GPT는 오류 근거·확인할 동작·기대 기준과 Linux에 붙일 요청을 써요. Linux는 같은 Work의 새 실행을 원래 실행에 연결하고 `parent_run_id`, `reanalysis_reason`, `log_sha256`, `code_build_rev`, `input_changed`, `comparable`을 기존 실행/Evidence 기록에 남겨요. 여러 로그는 순서가 고정된 파일 해시 목록의 매니페스트로 입력을 대조해요. 로그와 빌드 근거가 일치할 때 같은 조건 비교로 표시하고, Provider 버전 등이 달라지면 달라진 조건을 함께 제시해요. 로그·빌드가 다르거나 비교 근거가 부족하면 `comparable=false`로 사유를 기록해요. 수락되면 종료하고, 한 번의 요청은 재분석 1회로 닫아요. 추가 실행은 새 확인 근거·남은 질문·사용자 요청이 있을 때 열어요.

**E · Viewer 야간 점검.** 기존 Viewer 점검 Work를 사용하고, 쓰기는 해당 점검 Work와 Evidence 기록으로 한정해요. Source Map→Knowledge 링크에서 정상·불일치·오래된 근거·`ACCESS_DENIED`·`MISSING`을 구분해요. `MISSING`은 권한이 확인된 경로에서 부재가 확인된 경우예요. 실행기 계정과 읽기 범위를 근거에 남기고, 링크 한 건이 실패해도 가능한 나머지를 확인해요. 후보는 실제 사용자 조회에 영향을 주는 확인된 실패를 우선하고, 동일 영향이면 확인된 영향 범위가 큰 항목, 그다음 Work/링크 ID 순으로 최대 한 건을 고르고 근거와 후보 수를 기록해요. 후보 0건이면 사유를 남겨요. 개선은 후보별 승인 이후 별도 개발 경로에서 진행하며 대표·회귀 결과를 같은 점검 근거에 연결해요. 운영 배포와 예약 활성화는 Viewer 이관 문서의 별도 절차이며, 실행기·계정·기존 예약은 E의 사전 확인 항목이에요.

## 6. 수락 시험과 자동 연결 조건

| 시험 | 합격에 필요한 증거 |
|---|---|
| 정상 수동 파일럿 1건 | 승인된 새 실행이라면 분석 1회·Evidence 신규 1건. 기존 유효 실행을 재사용했다면 분석과 Evidence 추가 각각 0회. A의 동일 ID·해시, B의 같은 Work/Evidence, C의 Linux 원격 게시 및 Windows `VERIFIED`가 모두 확인돼요. |
| Viewer 실패 / Windows 수신 불가 | B만 실패해도 승인된 C 게시 1회, 전체 `PARTIAL(B_FAIL)`. Windows 수신 미관측은 `PUBLISHED_UNRECEIVED`. 각 실패 담당이 표시되고 전체 `PASS`는 성립하지 않아요. |
| 필수 필드 누락 / REV·Work·실행 ID 불일치 / 상태와 영수증 해시 불일치 / 결과 해시 불일치 | 각각 합성 케이스로 검증해요. Windows가 검증·판정을 보류하고 오류 필드 또는 불일치 지점을 기록해요. 모델 호출 증가 0회예요. |
| 중복 접수 / 오래된 영수증 / 같은 실행의 다른 해시·버전 | 각각 기존 실행 재사용, 이전 REV 이력, 충돌로 기록돼요. 동일 재접수·재감지의 Evidence·다운로드·모델 호출 증가가 각각 0회예요. |
| 게시 중단 및 복구 | RESULT 직후, RECEIPT 직후, STATUS 직전의 중단을 각각 검증해요. 이미 검증된 파일은 재사용하고 누락 단계만 복구해요. 분석 추가 0회이고 상태가 더 최신 REV를 가리키면 직접 덮어쓰지 않아요. |
| Windows 재시작 / 권한 거부 | 다운로드 및 검증 기록에서 중복 다운로드 없이 이어져요. `JUDGED` 뒤 추가 모델 호출 0회, 호출 여부 불명은 근거 대조 전 추가 호출 0회예요. 401 또는 접근 권한 거부는 `BLOCKED`와 실패 호스트·마지막 성공 단계·다음 담당으로 기록해요. 원격 게시가 검증됐다면 C는 `PUBLISHED_UNRECEIVED`예요. |
| D 재분석 | 동일 로그·빌드는 비교 가능, 입력 변경·불명은 비교 불가. 새 실행에는 새 REV와 부모 실행 근거가 있고 기존 파일·Evidence 해시와 REV가 보존돼요. 1회 요청 한도를 넘기면 추가 요청 근거를 확인해요. |
| E 야간 점검과 기존 기능 회귀 | 대상 링크를 각각 분류하고 한 건이 실패해도 나머지를 확인해요. Work/Evidence·Knowledge 조회와 접근 권한이 정상이며 점검 전후 운영 설치본 해시가 같아요. 후보 선정 근거 또는 후보 없음 사유를 확인해요. |
| 게시 허용 범위 | 허용되지 않는 데이터를 넣은 합성 입력에서 게시를 보류하거나 승인 규칙으로 제거해요. 승인된 게시본에서 금지 항목이 검출되지 않고 가공 규칙을 추적할 수 있어요. |

업무 GPT 기반 수동 협업이 기본이에요. **A~C 수동 파일럿 `PASS`와 셋업 r0011 §8 G2의 합성 검증 통과**가 모두 확인된 뒤 자동 감지를 붙일 범위를 판정해요. 해당 경로에서 유효 READY 전 0회, 이후 합계 1회, 재감지·재시작 추가 0회, 다른 해시 충돌, 게시 복구 시 새 실행 0회 근거가 필요해요. 근거가 없으면 자동 연결은 `BLOCKED`로 보고하고 수동 경로를 사용해요. 기존 Job List와 Cron은 승인된 선택 경로예요.

```text
[파일럿 회신] 호스트/KST | 단계 A~E | PASS·FAIL·BLOCKED·NOT_RUN 및 관측 표시
Jira/Work/REV/run/Evidence | 빌드/Provider | 로컬 보고서·게시본·영수증 SHA-256 근거
Viewer 조회·원격 STATUS 버전·Windows 수신 | 실행·Evidence·다운로드·판정 전후 수
마지막 성공 단계·증거 | 막힘·다음 담당·다음 행동 1개
```

### 6.1 Issue Analyzer 승인본 갱신과 수락 기준

분석 결과는 §4의 `CoWork/results/`를 통해 공유해요. 스킬 파일은 [셋업 r0011 §9.1](L1_COWORK_WINDOWS_LINUX_SETUP_HANDOFF_r0011_20261211_KST.md#L586-L614)의 승인 게시 절차로 `L1Hub/l1-private-skills/`에 올려요. 원인 분석 변경이 포함되면 [RCA 구현 인계 r0003](L1_ISSUE_ANALYZER_LOW_LLM_SOURCE_MAP_RCA_IMPLEMENTATION_HANDOFF_r0003_20261202_KST.md)의 시험·승인 조건을 해당 변경의 근거로 연결해요.

| 단계 | 확인 근거 |
|---|---|
| G0 읽기 전용 확인 | [셋업 r0011 §9.2](L1_COWORK_WINDOWS_LINUX_SETUP_HANDOFF_r0011_20261211_KST.md#L642-L658)의 기존 회신을 재사용해요. `issue-analyzer`의 승인 경로·ref, 기존 승인 기록·공통 게시 도구·권한, 승인 완료 뒤 게시 도구를 호출하는 주체 또는 수동 담당, Windows·Linux의 실제 로드 경로·버전·해시, 현재 Workflow 진입점과 Provider 연동을 확인해요. 수동 경로만 확인되면 `MANUAL_ONLY`, 자동 호출 근거가 부족하면 `AUTO_UNVERIFIED`로 기록해요. |
| 후보 시험과 승인 | Linux Agent/Qwen은 후보 리비전의 대표·회귀 시험을 수행하고 Work/REV, Provider 버전, 배포 파일별 SHA-256과 시험 영수증을 남겨요. 승인 담당이 게시할 리비전과 승인 해시 또는 manifest를 확정해요. |
| 게시와 호스트 반영 | Linux 공통 게시 도구가 승인 파일을 올리고 원격 재다운로드의 해시를 검증한 뒤 최신 승인 참조를 갱신해요. Windows·Linux는 그 참조에서 받은 승인본을 기존 경로로 반영하고, 실제 로드 파일의 경로·버전·SHA-256과 승인 참조를 대조해요. 진행 중인 Work는 접수 당시의 버전을 사용해요. |
| 수락과 운영 승격 | G4-b/c는 격리된 합성 스킬 또는 시험 전용 ref에서 게시 영수증과 양쪽 실제 로드 근거를 확인해요. 운영 Issue Analyzer의 갱신은 별도 Work·승인으로 진행해요. 회신에는 Work/REV, 승인 리비전, 게시 영수증, 양쪽 로드 증거와 실행 방식 `MANUAL` 또는 `AUTO`를 남겨요. [셋업 r0011 G4-b/c](L1_COWORK_WINDOWS_LINUX_SETUP_HANDOFF_r0011_20261211_KST.md#L661-L679) |

#### Workflow 스킬 변경 판정

**스킬 배포에는 r0011 공통 게시·적용 경로를 재사용해요. Workflow는 기존 분석·Evidence 연결을 담당해요.** [Workflow v1.6.76 개발 ZIP](https://github.com/wonhwipark/L1Work/blob/main/l1-fix-workflow_v1_6_76_1209_development.zip)의 SHA-256을 인계 값과 대조하고, 완료 보고서를 기존 Work에 붙이는 `attach-followup --pipeline-state`와 Worker의 `issue_analysis` Evidence 기록 경로를 코드에서 확인했어요. Kernel v0.7.43과 함께 수행한 로컬 CLI 연동 9건, 분석 실행·Worker 모의 시험 8건을 통과했어요. 업무 호스트의 활성 버전·설정은 G0에서 확인해요.

- **재사용 조건**은 단독 분석의 완료 상태·Jira·실행 ID·보고서 해시를 기존 `attach-followup`으로 해당 Work에 연결할 수 있고, Worker 경로에서는 기존 Evidence로 같은 Work와 실효 `provider_version`을 확인할 수 있는 경우예요. 각 실행 경로에 적용되는 항목을 확인해요. `provider_version`은 실제 Issue Analyzer 버전으로 기록하고 Workflow 버전도 별도로 남겨요.
- 기존 설정으로 연결할 수 있으면 승인된 Provider 경로·설정을 사용하고, 승인된 시험에서 Evidence를 읽어 확인해요. 활성 Workflow에 호환 진입점이 없거나 결과 계약이 달라 필수 근거를 넘길 수 없는 경우에만, 부족한 인터페이스와 재현 근거를 기록해 기존 호환 버전 적용 또는 해당 어댑터의 최소 수정을 검토해요. Provider 경로나 버전이 확인되지 않은 상태는 G0 미확인으로 남겨요.

## 7. 아키텍처 대조와 리뷰 반영 근거

문서 개정 시 [CoWork 정본](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/main/collab/projects/COWORK-SKILL-DISCOVERY-20261112-001/CoWork_L1_Integrated_Architecture_20261125_KST.html)과 [L1Work 미러](CoWork_L1_Integrated_Architecture_20261125_KST.html)를 직접 대조했어요. 두 원본의 헤더는 r0006, Git blob은 `b61e19eeac06d524c627657ff63c9a081e037686`으로 같아요. R1 리뷰어의 HTML 열람은 `PROVIDED_NOT_READ`이고, 아래는 r0002 작성자가 수행한 정적 대조예요.

| R1 참조 항목 | r0006 직접 확인 근거 | r0002 반영 |
|---|---|---|
| AR01 운영 구조 · AR05 수동/자동 | §00 및 §01B. 업무 GPT 기본 수동, Windows 파일 교환, Job List 선택 | §1 사용자 텍스트 전달 · §2 초기 수동 왕복 · §6 자동 조건 |
| AR02 책임 · AR03 재사용 · AR06 인터페이스 | §01A·§01B·§02. Linux 실행, 기존 Kernel/Writer와 Viewer 조회, 승인된 파일 업·다운로드 | §2 기존 등록/조회 · §3 기존 잠금/기록 · §4 기존 게시·수신 도구 |
| AR04 데이터 소유 · AR07 권한 | §01B·§03. Workspace에 원본, 사내 L1Hub에서 허용 자료 교환, 공개 인계 경계 | §4.1 공유 범위·승인 · §5 점검 Work와 계정 |
| AR08 회귀 · AR09 완료 · AR10 변경 파급 | §01A·§02·§03. 기존 조회와 권한, 실패 단계만 재개, 설치·실행·운영 관측을 함께 대조 | §2 전체 수락과 부분 실패 · §4 게시 복구 · §6 부정·회귀 시험 |

리뷰 차단 **F1**은 §2 완료 조건, **F2**는 §3 REV, **F3**은 §4.2 영수증에 반영했어요. F4~F8은 §3~4·§6, F9~F10은 §5~6, F11은 §6에서 수락 기준으로 연결해요. M1~M4는 자체 시험 출처 표기, Jira-Work 대응, 한도 전환 시 공유 규칙, 401 복구 지점에 각각 반영했어요. 이 연동에 필요한 확장 규칙과 관측 표시는 본 문서에서 정의하며, 공통 셋업·Viewer 문서의 계약 확장 여부는 현장 매핑과 검증 결과로 판단해요. 결과 연동 R1의 당시 기준은 r0009이며, r0003의 공통 셋업 참조와 §6.1은 현재 r0011을 기준으로 대조했어요.

**다음 행동** · 업무 GPT에 이 문서를 전달해 §1의 읽기 전용 G0 요청문을 받아요. 분석 결과 연동도 진행할 경우 확인 대상 Jira 키를 함께 전달해요.
