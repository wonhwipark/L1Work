# L1 Workspace Viewer 스킬 관리 상세 설계 r0002

| 항목 | 내용 |
|---|---|
| 작성일 | 2026-11-28 KST |
| Work ID | `L1-WORKSPACE-RAG-20261111-001` |
| 기준 | 설계 r0001 및 독립 설계 리뷰 `REQ-L1-VIEWER-SKILL-MANAGEMENT-DESIGN-R1-20261128` rev 1 |
| 현재 판정 | R1 `REVISE` · r0002 설계 보완 · Linux G0 `NOT_VERIFIED` · 실데이터 연결 `HOLD` |
| 다음 행동 | 실제 Viewer가 운영 데이터를 받는 기존 읽기 경로 한 개를 Linux에서 추적하고, 허용·거절 응답을 대조 |

## 1. 목적과 범위

Viewer의 **운영 관리 → 스킬 관리**에서 권한이 있는 Linux 호스트의 스킬을 검색하고, 설치·로드·공개 상태와 최신 실행 근거를 함께 확인할 수 있게 함. 사용자가 버전 차이, 실행 실패, 근거 미확인을 구분하고 다음 확인 위치까지 이동할 수 있는 읽기 전용 화면을 제공.

| 구분 | 사용자에게 보이는 내용 |
|---|---|
| 설치 버전 | 해당 호스트에 설치된 복사본과 확인 시각. 동일 호스트에 복수 설치가 확인되면 후보별 표시 |
| 활성 버전 | 실제 Loader·서비스·Runner가 선택하거나 로딩한 revision. 설치 버전과 별도 칸에 표시 |
| 공개 버전 | 승인된 L1Work 패키지 목록의 버전·채널·공개 근거 |
| 최신 실행 | 대상 스킬·호스트의 최신 시도, 그 시도의 결과와 영수증, 실행에 사용된 revision 또는 digest |
| 근거 | 상태별 원천과 관측 시각, 허용된 영수증·근거 링크, 확인이 필요한 이유 |

**1차 구현 범위**는 목록·검색·필터, 위 상태의 상세 표시와 사용자 요청에 따른 읽기 재조회. 호스트 선택은 기존 Viewer의 권한 있는 호스트 선택 기능이 확인되는 경우에 연결하며, 단일 호스트 환경에서는 현재 범위를 표기. 의존 관계, 인계서/CURRENT 묶음, Work/Evidence 역링크는 1차 사용 결과와 기존 읽기 계약을 확인한 후 기존 Work에서 후속 범위로 검토.

## 2. 구성요소와 수정 범위

| 구성요소 | 제공 책임·사용 방법 | 이번 구현 판단 |
|---|---|---|
| L1 Workspace Viewer | 메뉴, 목록·상세·필터, 조회 수명주기, 상태 표시 | 직접 구현 대상. 검증된 활성 빌드 기준 |
| Linux manifest / Loader | 실제 설치본·활성본의 독립 근거 | 기존 제공 경로 재사용. 설치 manifest만으로 활성 판정 불가 |
| Skill Updater | 설치·업데이트 영수증, 기존 운영 설치·롤백 | 조회 근거 제공. 설치 영수증은 해당 시점의 증거 |
| Job-list / Runner / Run Catalog | 실행 시도 순서, 실행 판정, Run·Receipt 결속 | 조회 계약 재사용. 실행 판정의 소유자는 Job-list/Runner |
| 기존 Viewer 서버·조회 어댑터 | 인증, 권한 범위, 허용 필드, 안전한 운영 상태 응답 | G0에서 실제 계약 확인. 입증된 조회 결손만 B안 후보 |
| Linux MCP | 기존 읽기 기능을 Viewer 측 서버가 합법적으로 사용하는 경우의 연결 후보 | Agent용 MCP 경로와 Viewer 브라우저 경로는 각각 근거로 확인 |
| Work Ledger Kernel / Workflow | 관련 Work·Evidence 참조 | 후속 연결에서 기존 권한과 원문 링크 재사용 |
| GitHub L1Work / 스킬 카탈로그 | 공개 릴리스, 스킬 설명과 역할 | 고정·승인된 참조 데이터. 카탈로그 정보는 설치 증거로 사용 불가 |

설치·업데이트·스케줄은 Skill Updater와 기존 운영 진입점, Job 실행·재시도는 Job-list와 Runner, Work 기록은 Kernel/Workflow가 담당. Viewer가 사용할 수 있는 사용자 조작은 영역 진입, 검색·필터, 상세 열기, 읽기 재조회, 권한 있는 근거 링크 열기.

## 3. 운영 데이터의 접근 경계

```mermaid
flowchart TD
    V["Viewer 조회"] --> S["기존 서버의 인증·범위 검증"]
    S -->|허용| P["읽기 원천 조회·허용 필드 합성"]
    S -->|거절| D["허용된 오류 코드 반환"]
    P --> M["검증된 최소 응답"]
    M --> N["Viewer 정규화·표시"]
    D --> C["해당 화면·캐시 제거"]
```

1. 서버에서 사용자·워크스페이스·호스트의 조회 범위를 확인. 민감 필드 제거, 오류 코드 정제, 원천 간 identity 결속, 목록 완전성 판정도 브라우저 전송 전에 처리. A안에서는 이 일을 이미 수행하는 기존 제공자를 사용하고, B안은 그 신뢰 경계 안에서 확인된 필드만 추가.
2. 브라우저 어댑터는 허용된 응답의 스키마 검증·표시 정규화와 요청 취소를 담당. 상세 ID는 G0에서 검증한 불투명 ID를 사용하며 서버가 항목마다 범위를 다시 확인. 스킬 이름, 경로 구조, URL 조작만으로 식별자나 권한을 결정하지 않음.
3. 허용 목록에 스킬 식별자·설명, 범위 안의 호스트 별칭, 상태, 정해진 시각과 근거 식별자 등을 정의. 제한된 코드·로그, 명령어, 계정·토큰, 업무 호스트 절대 경로, 서버 예외 원문은 응답에서 제외. 오류는 정해진 코드로 반환.
4. 운영 데이터는 브라우저 영속 저장과 HTTP·서비스워커 캐시를 피하도록 기존 인프라의 저장 방지 계약을 검증. 인메모리 데이터만 화면 상태로 보유. 비로그인과 권한 밖 사용자도 포함해 **네트워크 응답 원문**에서 노출 항목을 점검.
5. 원천 텍스트는 텍스트 API로 표시. 근거 링크는 허용된 HTTPS 대상과 경로 계약을 적용하고, 외부 링크에는 `rel="noopener noreferrer"` 및 referrer 전송 제한 적용. 원천 HTML·Markdown을 해당 패널에서 실행 가능한 형태로 렌더링하지 않으며 기존 CSP 유지. 공개 버전과 카탈로그는 승인된 고정 사본 또는 기존 서버 경로에서 받아 사용.
6. 신뢰 경계가 입증되기 전 운영 조회 경로를 연결하지 않음. 설계·개발 미리보기에는 합성 입력과 승인된 비민감 참조만 사용하고, 상태는 `HOST_NOT_VERIFIED`로 표시.

### 권한 회수와 비동기 요청

| 상황 | 즉시 처리 | 후속 표시 |
|---|---|---|
| 로그인 만료·로그아웃·사용자 전환 | 요청 세대 증가, 진행 중 조회 취소, 이전 인증 범위의 화면·메모리·스토어 제거 | 새 인증 확인 후 조회 |
| 호스트 또는 워크스페이스 전환 | 이전 범위의 요청과 데이터 제거. 이전 조회가 늦게 끝나도 폐기 | 새 범위의 로딩·결과만 반영 |
| 401 또는 403 상당 응답 | 거절 범위의 화면·캐시 즉시 제거. 범위를 확정할 수 없으면 현재 운영 화면 전체 비움 | 접근 거절 또는 로그인 필요 |
| 동일 사용자·호스트·워크스페이스의 일시 장애 | 현재 권한 범위가 여전히 유효하며 데이터의 원래 범위와 일치할 때만 인메모리 결과 유지 | 이전 확인 시각과 일시 장애를 표시. 범위가 증명되지 않으면 이전 값 제거 |
| 뒤로가기·복원·탭 재활성화 | 보관된 화면의 보호 데이터 노출을 막고, 기존 세션/권한 계약에 따라 재검증 | 현재 범위에서 확인한 값만 표시 |

요청 완료 시 `generation`과 현재 인증 범위가 모두 일치하는지 검사. 화면 진입·이탈·재조회에서 업무 편집 guard를 공유하되, 스킬 관리 요청 취소 토큰과 캐시는 기존 Work/Knowledge/Recovery/Source Map과 독립.

## 4. 화면과 사용자 흐름

1. 기존 **운영 관리** 아래 스킬 관리 메뉴로 진입. 그 그룹이 없으면 현행 PC·모바일 네비게이션에 하위 그룹 하나를 추가하는 방안을 G0에서 매핑.
2. 목록에서 **전체 / 확인 필요 / 실패·차단**과 스킬명·별칭 검색을 제공. 호스트 또는 원천 일부를 읽지 못했다면 집계는 ‘확인된 N건’, 집계 근거가 부족하면 ‘—’. 실행 실패와 권한 거절은 항목에서 각각의 이유를 표시.
3. 목록 열은 **스킬·역할 | 설치 | 활성 | 공개 | 최신 실행 | 마지막 확인**을 기본으로 함. 모바일은 같은 값을 카드에 배치하고 상태를 텍스트로 표시. 좁은 화면에서도 검색과 확인 방법이 보이고 키보드 탐색·포커스가 유지되어야 함.
4. 상세는 **개요 / 설치·활성·공개 / 최근 실행 / 검증 근거** 순서. 같은 버전명이라도 검증된 digest가 다르면 차이를 보여 줌. 권한 거절과 데이터 미확인은 별도 문구 사용.
5. ‘상태 다시 조회’는 검증된 읽기 호출만 사용. 원천 시각과 가져온 시각을 구분하고 화면에는 KST를 사용. 공개 버전만 확인된 항목에는 ‘설치 미확인’을 표시.

예를 들어 합성 스킬 A의 공개 버전이 v3, 설치 버전이 v2, 로딩 버전이 v1이면 세 열에 각각 표시. 오늘 실행 시도의 영수증이 없으면 ‘최신 시도 · 영수증 미확인’으로 표시하며, 어제의 성공 영수증은 상세의 이전 기록에서 확인할 수 있음.

## 5. 읽기 데이터 계약

아래는 Viewer가 소비할 논리 모델. 실제 필드명, API 시그니처, scope 표현, 식별자 매핑은 G0·G1에서 원천을 대조해 확정.

| 필드 | 규칙 |
|---|---|
| 스냅샷 `scope`, `snapshot_id`, `completeness` | 검증된 워크스페이스와 호스트 범위, 응답 식별자, 원천별 완전성. 원천 시각이 다른 묶음은 각 원천 시각을 보존 |
| 스킬 identity | 서버 발급 항목 ID와 실제 스킬 namespace·identity. 호스트별 행은 구분하고, 이름/별칭만으로 병합하지 않음 |
| `presence` | `installations` 근거에서 파생하는 표시값. `PRESENT / ABSENT_VERIFIED / UNKNOWN / DENIED / ERROR / CONFLICT`. 설치 원천이 증명한 경우만 `PRESENT`. 조회 범위 전체의 완전성 근거가 있을 때만 `ABSENT_VERIFIED` |
| `installations[]` | 호스트 별칭·namespace·불투명 설치 ID와 설치 버전 속성. 동일 호스트 내 정상 복수 설치는 구분 표시. identity나 현재 선택이 모호할 때 충돌 표시 |
| `active_version`, `public_release` | 설치 버전과 독립된 속성. 버전명·빌드 역할·버전체계는 값에, digest와 channel은 공통 구조에 포함 |
| `latest_attempt`, `latest_receipt` | 각각 속성과 상태를 가짐. 시도에는 범위·스킬·Job·Run 식별자와 원천 상태·revision, 영수증에는 대응하는 식별자·실행 revision/digest와 권한 있는 근거를 연결 |
| `evidence_ref`, `reasons[]` | 근거는 승인된 링크 또는 불투명 참조. 표준 사유만 전달하고 기존 코드가 있으면 매핑 |

관측 속성은 아래 공통 형태를 사용. 배열의 목록 자체도 `state`와 관측 근거를 보유. 식별자와 스냅샷 메타데이터는 구조 필드로 별도 유지.

```json
{
  "state": "KNOWN",
  "value": {"version": "v2.4.1", "version_scheme": "semver", "artifact_role": "SKILL"},
  "source_kind": "INSTALL_INVENTORY",
  "source_revision": "fixture-inventory-12",
  "digest": "4b6e427059e9b54fc6c09d0aead94ce0c83fcdb021980efdf9f556b12cbce64b",
  "channel": "fixture-stable",
  "source_event_at": "2026-11-28T08:10:00Z",
  "fetched_at": "2026-11-28T08:15:00Z",
  "evidence_ref": "fixture-installation-12",
  "reasons": []
}
```

- 속성 상태는 `KNOWN / UNKNOWN / NOT_RUN / ABSENT_VERIFIED / DENIED / ERROR / CONFLICT`로 제한. 미지원·미지 enum이나 근거 없는 값은 `UNKNOWN`. `NOT_RUN`은 원천이 해당 실행 범위에 시도가 없음을 확인한 경우에만 허용. `DENIED`는 권한 차단, `ERROR`는 조회 오류. 값이 없으면 `null`을 쓰고 상태와 사유를 함께 전달.
- `installations.state=KNOWN`인 정상 복수 설치와 호스트가 다른 두 행은 별도로 보존. `ABSENT_VERIFIED`에는 완전성 근거가 필요하고, 원천이 제공하지 않은 필드·시각·digest는 `null`과 적합한 미확인 사유로 표시.
- `source_event_at`는 관측 원천 시각, `fetched_at`은 조회 완료 시각. 오래된 원천을 방금 조회해도 최신 관측으로 간주하지 않음. 저장·전달 시각은 UTC offset 포함, 화면 표현은 KST.
- 같은 원천·같은 identity·같은 속성에서 더 최신 revision이 확인된 경우만 대체. 독립 원천끼리 같은 속성의 근거가 상충하면 `CONFLICT`와 승인된 근거 유지. 설치·활성·공개는 다른 속성이므로 서로의 값을 대체할 수 없음.
- 버전 숫자 비교는 버전체계·채널·대상 artifact가 비교 가능할 때만 적용. digest 비교가 가능한 동일 대상의 digest 불일치는 버전명이 같아도 표시. 서로 다른 호스트의 상태는 각각 유지.
- 신선도 기준은 원천별 갱신 보장·TTL을 G0에서 확인한 뒤 정함. 합의 전에는 관측 시각·경과 시간만 표시. 인증 범위가 확인된 일시 장애의 기존 인메모리 결과에는 ‘이전 확인값’을 표시.

스냅샷은 `scope`, `completeness`, `skills[]`를 포함. 아래와 같이 같은 스킬도 호스트별 독립 행으로 전달. 목록 응답의 행과 상세 응답은 같은 식별자 계약을 사용하며, 상세에서 조회 범위와 identity를 다시 확인.

```text
snapshot
  scope = workspace_scope + authorized_host_aliases
  completeness = section -> COMPLETE | PARTIAL | UNKNOWN
  skills[]
    skill_id + host_alias + namespace + skill_identity
    description, installations, active_version, public_release
    latest_attempt, latest_receipt

installations.value[] (설치 원천이 확인한 경우)
  host_alias + namespace + installation_id + version (관측 속성)

latest_attempt.value (실행 원천이 확인한 경우)
  host_alias + namespace + skill_identity + job_id + run_id
  source_order + execution_status + skill_revision + skill_digest

latest_receipt.value (영수증 원천이 확인한 경우)
  host_alias + namespace + skill_identity + job_id + run_id
  skill_revision + skill_digest + receipt_id
```

속성과 그 안의 실행본 digest는 역할이 다름. 영수증 속성의 최상위 digest는 해당 원천이 제공한 아티팩트의 지문이며, 영수증에 기록된 `skill_digest`는 실제 실행 스킬의 지문. 실행 비교에는 후자를 사용.

### 요약 상태와 대표 사유

화면 상태는 `LOADING / READY / EMPTY_VERIFIED / PARTIAL / STALE / CONFLICT / DENIED / ERROR`로 관리. 운영 영역 전체가 거절되면 `DENIED`. 일부 원천만 거절되고 나머지 결과를 표시할 수 있으면 화면은 `PARTIAL`, 해당 섹션은 `DENIED`. 같은 항목에서 표시 사유가 겹치면 거절을 먼저 적용하고, 나머지는 충돌 → 조회오류 또는 부분 확인 → 이전 확인값 순으로 우선 표기. Job/Run 상태는 실행 원천의 `RUNNING / SUCCESS / FAILED / NOT_RUN / UNKNOWN`에 별도 매핑.

| 사유 | 표시·판정 |
|---|---|
| `HOST_NOT_VERIFIED`, `UNSUPPORTED_FIELD` | 해당 호스트 또는 필드의 근거 미확인 |
| `ACCESS_DENIED` | 해당 범위 차단 및 이전 값 제거 |
| `SOURCE_UNAVAILABLE`, `INVENTORY_PARTIAL` | 일부 데이터 확인 불가 또는 목록 부분 확인 |
| `IDENTITY_CONFLICT`, `SOURCE_REVISION_CONFLICT` | 동일 호스트의 식별 모호 또는 동일 속성의 독립 원천 상충 |
| `DIGEST_CONFLICT`, `VERSION_DIFFERENT`, `NOT_COMPARABLE` | 각각 비교 가능한 digest 불일치, 비교 가능한 버전 차이, 비교 조건 불충족 |
| `RECEIPT_MISSING`, `RUN_ID_MISMATCH`, `RUN_REVISION_UNBOUND`, `ACTIVE_REVISION_DIFFERS` | 최신 실행 근거 없음, 실행 식별자 불일치, 버전 결속 미확인, 활성본과 실행본 차이 |
| `STALE_OBSERVATION`, `UNKNOWN_TIME` | 검증된 이전 값 또는 원천 시간 확인 불가 |

### 최신 실행 판정 순서

1. 동일 호스트·스킬 identity 범위에서 **실행 원천이 제공하는 시도 순서**로 최신 시도를 선택. 전체 조회가 불완전하고 원천도 최신 시도를 확정할 수 없으면 최신 여부를 미확인으로 표시.
2. 선택된 시도의 Job ID·Run ID·스킬 identity·호스트 범위에 해당하는 영수증만 결속. 덮어쓰기형 요약 파일은 내부 식별자가 일치할 때만 해당 시도의 근거로 사용.
3. Job-list/Runner가 기록한 실행 판정과 영수증을 대조. Viewer는 원천 판정을 매핑하고 증거 부족 시 미확인으로 낮출 수 있음. 큐의 `DONE`, 결과 파일 존재, Job 등록만으로 성공을 표시하지 않음. 버전 또는 digest 결속 정보가 없으면 ‘실행 버전 미확인’. 활성본과 실행본이 다르면 해당 실행 기록에만 과거 버전 근거를 남기고 활성본의 성공 상태는 미확인.
4. 최신 시도의 영수증이 없으면 미확인 또는 원천이 확인한 진행 중 상태를 표시. 이전 성공 기록은 그 시도의 시간·버전과 함께 상세에서만 표시.

## 6. G0 확인과 구현 결정

G0의 첫 조사 단위는 **실제 Viewer가 운영 데이터를 받는 기존 읽기 경로 한 개**. 업무 GPT는 기존 관리 범위에서 로컬 Agent와 증거를 회수. Viewer 활성 빌드, 조회 계약, 권한 집행, 응답 예시를 동일한 관찰 범위로 묶어 기록.

| 회신 항목 | 확인할 근거 |
|---|---|
| 활성 기준선 | 실제 Viewer 버전과 build hash, 활성 로드 근거, menu/router/adapter 경로의 비민감 식별 |
| 기존 read method | 실제 제공 컴포넌트, 시그니처, 반환 필드, 읽기 부작용 확인. 브라우저·서버·Linux MCP 중 누가 호출하는지 기록 |
| 권한 집행 | 사용자·워크스페이스·호스트 검증 위치와 필드 필터, 권한 거절 의미, 화면 복원·재검증 방법 |
| 응답 대조 | 기존 허용·제한·비로그인 범위의 비식별 응답과 응답 상태. 원본 민감 자료는 업무 영역에서 보존 |
| 데이터 결속 | 대표 스킬 하나의 설치·로딩 근거, 해당 범위 Job/Run/Receipt 일치 여부, 비교 가능한 공개 참조 |
| 완전성과 신선도 | 호스트 전체 탐색 범위, 부분 응답 표시, 원천 갱신 시각·순서, 결손 필드, 브라우저 저장 동작 |
| 결론 | A/B/HOLD, 미확인 항목, 구현 대상 파일과 수락시험에 영향을 주는 사실 |

조회 조사에는 기존 기록을 활용. 기존 Viewer 자동화 조사 결과가 있으면 해당 Work의 증거부터 찾고, 보호된 실제 운영 설정·계정·Job을 변경하지 않은 범위에서 부족분을 확인.

1차 필수 계약은 호스트별 스킬 identity와 설치 근거, 활성 revision의 별도 관측, 그리고 최신 시도와 관련 영수증을 읽고 결속할 수 있는 경로. 개별 스킬의 결손은 미확인으로 표시. 원천이 정상이고 최신 시도에 영수증이 아직 없는 경우는 해당 시도의 상태이며, 데이터 제공 기능의 결손은 실제 읽기 인터페이스 대조를 통해 판단. 공개 참조는 승인된 경로를 쓸 수 있을 때 붙임.

| G0 결과 | 구현 결정 | 후속 조치 |
|---|---|---|
| **A · 기존 경로 재사용** | 서버 권한·허용 필드·오류 정제가 입증되고 1차 필수 정보가 조회 가능 | Viewer 화면과 읽기 어댑터의 매핑만 구현. 비핵심 결손은 미확인 표시 |
| **B · 기존 서버 조회 확장 후보** | 집행점이 입증되었으나 1차 필수 필드가 구체적으로 부족 | 누락 필드, 원천, 권한 범위, 시험·롤백 영향, 적용 범위를 기존 Work에 남기고 해당 변경 승인 범위 확인 후 최소 확장 |
| **HOLD · 실데이터 연결 보류** | 신뢰할 권한 집행점, 활성 빌드 호환, 또는 읽기 부작용 없음의 근거가 부족 | 합성 미리보기에서 UI·상태 시험 진행 가능. 실제 경로 책임자에게 부족한 증거 한 항목을 요청 |

기준선은 실제 활성 build hash로 결정. 기존 인계에서 v0.5.8은 개발 후보 상태. 활성 빌드가 설계 참조본과 다르면 현행 router·adapter 계약을 대조해 호환 범위를 확정한 뒤 구현. v0.5.8 활성화나 전체 패키지 전환은 별도 운영 판단.

## 7. 구현 순서와 반영 기준

| 순서 | 담당 | 결과와 종료 기준 |
|---|---|---|
| 1. R1 반영 | GPT | r0002와 지적별 결정표. 세 차단 지적의 설계 규칙과 시험이 연결되어야 함 |
| 2. G0 조회 | 업무 GPT / 로컬 Agent / Linux 운영 담당 | §6의 증거 한 세트. 1단계와 병행 가능 |
| 3. G1 계약 매핑과 G2 자체검증 | GPT / Viewer 담당 | 활성 빌드·실제 읽기 인터페이스·필드·소유자·수락시험 매핑. A/B/HOLD 판정과 근거 |
| 4. 구현·합성 및 통합 시험 | Viewer 담당, B안이면 기존 조회 제공자 담당 | 메뉴와 route 최소 수정, 전용 컴포넌트와 어댑터 범위, 실패·권한·기존 기능 회귀 확인 |
| 5. 실제 Linux 수락시험 | 업무 GPT / Viewer 담당 | 허용된 실제 호스트에서 대표 스킬 2~3개의 조회 값과 원본 대조. 네트워크 응답·조회 부작용 검증 |
| 6. 패키징·인계 | Viewer 담당 / GPT | 적용 요청 범위에 맞춰 후보 상태·시험 결과·롤백 근거를 보고. 운영 반영은 실제 릴리스 게이트에 따름 |

후보 파일은 `index.html`, `assets/app.js`의 메뉴·route 등록부, 별도 스킬 관리 화면과 스타일, 기존 `adapters/adapter.js`의 읽기 연결, 관련 합성 데이터와 시험. 실제 파일 경로는 G0에서 대조. 메뉴 전환은 기존 미저장 편집 guard를 적용하고, 요청 토큰과 CSS 범위는 분리.

실제 연결 허용 시 기존 기능 비활성 수단을 확인하고, 수단이 없으면 기존 검증 패키지를 복원하는 방식으로 계획. 적용 대상 빌드와 패키지 SHA-256, 이전 버전 복원 위치, 데이터·설정 보존 범위를 확인. 롤백 후 기존 메뉴·저장·권한·route가 기준선과 일치하고 이전 스킬 관리 요청이나 캐시가 남지 않는지 시험. 신규 패키지 발행 시 기존 ZIP 보존, 실제 바이트·SHA-256·CRC·경로 안전성·필수 파일·민감정보 검증을 적용.

## 8. 수락시험

단계는 **F 합성 입력**, **I 기준선 통합**, **H 허용된 Linux 실호스트**. 아래 결과는 설계의 합격 기준. 본 작업에서 Viewer 코드, 통합 시험, 실제 Linux 시험은 `NOT_RUN`이며, 수행 시 빌드·호스트 범위·시간·증거와 `PASS / FAIL / SKIP / NOT_RUN`을 기록.

| ID | 단계 | 사례 | 합격 기준 |
|---|---|---|---|
| SM-01 | I | 기존 메뉴·뒤로가기·모바일 route | 기준선에서 제공하는 Work/Knowledge/Recovery/Source Map 등 전부 탐색 성공 |
| SM-02 | I/H | 읽기 권한으로 진입 | 허용된 목록과 조회 기능만 제공. 상태 변경 호출 0건 |
| SM-03 | F/I | 설치 A·활성 B·공개 C | 세 속성이 독립 표시되며 원천·시각이 정확히 연결 |
| SM-04 | F/I | 두 호스트, 동일 호스트 복수 설치, 별칭 모호 | 호스트 간 병합 0건. 정상 복수 설치 보존. 동일 호스트 식별이 모호할 때만 충돌 표시 |
| SM-05 | F/I | 일부 설치 원천 장애, scope 필터로 공백 | 완전성 근거 없는 ‘설치 0건’·`EMPTY_VERIFIED` 0건 |
| SM-06 | F/I | 오늘 시도 영수증 없음, 어제 성공 있음 | 오늘 성공 오표시 0건. 이전 성공은 별도 이력 |
| SM-07 | F/I | 결과 미지원 및 재조회 | 적합한 reason 표시. 새 실행·재시도 호출 0건 |
| SM-08 | I | 권한·사용자·호스트 전환 경합과 늦은 응답 | 반복 100회에 교차 주체 표시 또는 폐기된 응답 덮어쓰기 0건 |
| SM-09 | I/H | 승인 범위, 비승인 범위, 비로그인 요청 | 네트워크 응답 원문에 권한 밖 호스트 데이터·제한 필드 0건 |
| SM-10 | F/I | 허용되지 않은 링크·ID·HTML, 원천 오류 | 승인 밖 이동·스크립트 렌더·외부 요청·제한 필드 노출·referrer 노출 0건 |
| SM-11 | F/I | 부분 장애·다른 원천의 상충·시계 역행 | 안전한 범위의 값만 유지. 상충 덮어쓰기 및 실패 0건 오표시 0건 |
| SM-12 | F | 시각 없음·미래·지연된 원천·방금 조회 | 원천·조회 시각을 구분하며 오래된 근거가 최신으로 바뀌지 않음 |
| SM-13 | F/I | 개발·운영 채널 혼재 | 비교 불가 표시, 공개 후보를 활성 또는 배포 승인으로 오표시 0건 |
| SM-14 | I/H | 근거 접근 거절·삭제 | 권한 재검증, 미확인 또는 접근 거절 표시, 대체 링크 노출 0건 |
| SM-15 | I | 320/390px 모바일, 1440px, 200% 확대 | 검색·상세·뒤로가기 조작 가능, 상태 텍스트·키보드 포커스 확인 |
| SM-16 | I | 100~500개 목록·최근 실행 페이지 이동 | 전체 재조회·무한 갱신 0건. 동일 환경에서 첫 사용 가능 시간 및 필터 응답 P95를 기록하고 G1 확정 임계 충족 시 PASS. 임계 미확정 시 `NOT_RUN` 처리 |
| SM-17 | I | Work/Knowledge/MSC 편집 중 스킬 관리 이동 | 기존 미저장 guard 유지, 저장·초안 보존과 Source Map 요청 격리 확인 |
| SM-18 | I/H | 진입·필터·상세·재조회 시 호출 관측 | 허용된 읽기 호출만 발생. Job/MCP 실행, Updater, Kernel 쓰기, LLM 호출 및 비읽기 HTTP 0건 |
| SM-19 | F/I | 동일 버전 다른 digest, Viewer 기능 비활성 또는 롤백 | digest 차이 표시. 복원 후 기준선 메뉴·저장 동작 일치, 접근 가능한 잔여 route·캐시 0건 |
| SM-20 | H | Linux 대표 스킬 2~3개 readback | 호스트별 설치·활성·공개·최신 실행·영수증·근거를 실제 원본과 대조. 증거 부족 항목은 미확인으로 명시 |
| SM-21 | I/H | 권한 거절·회수 이후 화면 복원 | DOM·메모리·브라우저 저장소·뒤로가기에서 이전 보호 데이터 0건. H는 제공된 승인/거절 범위에서 점검 |
| SM-22 | F/I | 필드 미확인, 조회 거절, 시도 없음, 완전한 설치 부재 | 네 상태가 각기 올바른 문구·상태·reason으로 매핑 |
| SM-23 | F/I | 과거 버전 영수증, 덮어쓰기형 파일의 Run ID 불일치, digest 결속 누락 | 활성본/최신 시도의 성공 오표시 0건 |
| SM-24 | I | 활성 빌드 불일치, 미지 schema·enum | 지원 범위 확인 전 실데이터 연결 보류. 미지 속성은 미확인 표시 |
| SM-25 | 문서 | 고정 근거와 리뷰 입력 대조 | commit 고정 링크와 파일 SHA-256 일치, REQUEST·결과·영수증의 요청 ID·rev·ZIP SHA 일치 |
| SM-26 | I | 호스트 권한 경계를 확인할 수 없는 구성 | 운영 데이터 조회 0건, 합성 미리보기에서 `HOST_NOT_VERIFIED` 표시 |

## 9. R1 지적 처리와 남은 확인

R1은 r0001에 대한 Windows 정적 설계 리뷰. REQUEST·결과·영수증이 동일 ID·rev·ZIP digest에 연결되고 영수증의 `ok=true`를 확인. 정적 판정은 **REVISE**이며 r0002의 설계 반영 여부와 운영 검증을 별도 기록.

| 지적 | r0002 반영 | 확인 |
|---|---|---|
| B1 · 접근통제 위치 | §3 서버 전송 전 집행, §6 경로 1개 검증 및 HOLD | SM-09, SM-18, SM-26 |
| B2 · 이전 값 잔존 | §3 화면·캐시 파기, 늦은 응답 폐기, 일시 장애 조건 | SM-08, SM-21 |
| B3 · 데이터 계약 | §5 원천·시각·digest·호스트·금지/없음/미확인 상태 | SM-03~05, SM-22 |
| M1 · 최신 실행 오판 | §5 최신 시도 우선, 동일 실행·버전 영수증 결속 | SM-06, SM-23 |
| M2 · 병합과 신선도 | §4~5 원천·조회 시각, 완전성, 비교 조건과 상태 우선순위 | SM-05, SM-11~13 |
| M3 · 출력 경계 | §3 서버 응답 최소화, 텍스트와 검증 링크 사용 | SM-09, SM-10, SM-14 |
| M4 · 기존 기능과 호출 | §2~3 및 §7 편집 guard·요청 분리·읽기 호출 | SM-01, SM-17, SM-18 |
| M5 · 기준선과 롤백 | §6~7 활성 build hash, 기능 비활성 또는 검증본 복원 | SM-19, SM-24 |
| M6 · 시험 기준 | §8 단계·선결·통과 기준. SM-16 성능 임계는 G1에서 확정 | SM-01~26 |
| M7 · 근거 고정 | §10 commit과 문서 SHA-256 고정. R1 입력은 설계서와 가이드 두 파일 | SM-25 |
| m1 · 렌더링 | Markdown 표, Mermaid, JSON 블록 정리 | 문서 구조 검증 |
| m2 · 사유 코드 | §5 상태·사유 표와 충돌 정의 | SM-04, SM-11, SM-19, SM-22 |
| m3 · 1차 범위 | §1~2 조회 핵심 우선. 의존·인계·Kernel 연결은 후속 | SM-01, SM-18 |
| m4 · 리뷰 및 게이트 | §6~9 REVISE 처리, 실호스트 미확인, A/B/HOLD 판단 | SM-24~26 |
| m5 · 예시 | §4~5 실제 스킬에 가상의 버전을 결합하지 않는 합성 예시 | 문서 예시 확인 |

**완료 판정**은 각각 유지. 설계 반영과 문서 검증, 실제 Linux G0, 구현 및 회귀시험, Linux 수락시험, 운영 반영을 각각 해당 근거로 판정. 이번 문서의 현재 상태는 r0002 설계 반영까지. A/B 결정은 실제 G0 이후이며 B안이 필요한 경우 확인된 변경 범위로 협의.

## 10. 고정 근거

아래 링크의 commit에서 원문 바이트를 읽어 SHA-256을 계산. 기존 인계의 호스트 상태는 해당 문서의 관측 범위에서만 사용.

| 근거 | 확인 범위 | 문서 SHA-256 |
|---|---|---|
| [설계 r0001](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/82fc282df1637dc22a11d03d888044e23481f2c7/collab/projects/L1-WORKSPACE-RAG-20261111-001/L1_VIEWER_OPERATIONS_SKILL_MANAGEMENT_DETAILED_DESIGN_r0001_20261128_KST.md) | R1에 제출한 논리 설계 원문 | `f9940f72a2f2a4f3304f451eaf728915ffc198905a0b5f32588d4e9c5c5ac8e6` |
| [R1 요청](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/04eca25eb7d48b3793892bea69409f40dc44cc11/collab/requests/REQ-L1-VIEWER-SKILL-MANAGEMENT-DESIGN-R1-20261128/REQUEST.md) | 정적 리뷰 범위와 고정 입력 확인 | `5635965986d0c8e18db541f8d02a1b1c79c6078aba355a74533cb673e6ac7990` |
| [R1 결과](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/04eca25eb7d48b3793892bea69409f40dc44cc11/collab/reviews/REQ-L1-VIEWER-SKILL-MANAGEMENT-DESIGN-R1-20261128/REVIEW_RESULT_1.md) | REVISE 및 지적별 근거 | `6da048a2d3bdad4d27fbb74cd4a46ea1db5735799742c50bf4a58b2df4e8f5fe` |
| [R1 영수증](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/04eca25eb7d48b3793892bea69409f40dc44cc11/collab/receipts/REQ-L1-VIEWER-SKILL-MANAGEMENT-DESIGN-R1-20261128/RECEIPT_1.md) | 같은 요청의 실행 영수증. 실호스트 검증 범위 제외 | `a5dd421bf427cb305a651daa6ffb447efded9ce26f65b63104eff1cc353bdfb5` |
| [Viewer v0.5.8 개발 전달](https://github.com/wonhwipark/L1Work/blob/4a52142c17af286fdc8885572aeeaee768cc8271/handoffs/L1_SOURCE_MAP_VIEWER_ANALYZER_DEVELOPMENT_DELIVERY_r0001_20261127_KST.md) | Source Map과 파일 변경, 개발 후보 상태. 실제 활성본 근거 없음 | `ac1a2beb90bbed498a613c37577f609619d8916200f48661a91c61de4d451529` |
| [Viewer v0.5.7 인계](https://github.com/wonhwipark/L1Work/blob/4a52142c17af286fdc8885572aeeaee768cc8271/handoffs/L1_WORKSPACE_VIEWER_V057_KNOWLEDGE_SECTION_ORDER_COMPLETE_HANDOFF_r0001_20261126_KST.md) | 기존 Viewer 편집과 탐색 보호 기준의 참조 | `892b4c3cc61bc0902531d119f66d04a36e07cb760a546638409e81d4b2f449fa` |
| [Job-list v0.4.39 인계](https://github.com/wonhwipark/L1Work/blob/4a52142c17af286fdc8885572aeeaee768cc8271/handoffs/L1_VIEWER_AUTO_UPDATE_JOBLIST_PUBLIC_RELEASE_AND_RECOVERY_HANDOFF_r0004_20261128_KST.md) | 공개 ZIP 배송과 확인되지 않은 Linux 적용 상태 | `69e51ec9fc6b3305c4070d984f34ef0323c7f1f86fac4475361f7fd14be9f746` |
| [Job-list·Updater·Recovery·MCP 인계](https://github.com/wonhwipark/L1Work/blob/4a52142c17af286fdc8885572aeeaee768cc8271/handoffs/L1_JOBLIST_KNOWLEDGE_UPDATER_RECOVERY_MCP_EXECUTION_RESULT_HANDOFF_r0001_20261128_KST.md) | 기존 책임과 조회 연결에 관한 설계 참조 | `f288f63029dcdcb6cdf8e59ecd46316bfec2fc0ea7456d0bd3dc802371fa948d` |
| [스킬 카탈로그](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/04eca25eb7d48b3793892bea69409f40dc44cc11/collab/knowledge/SKILL_CAPABILITY_CATALOG.md) | 역할과 설명. 해당 호스트 설치 상태 확인은 별도 | `b788e7e10c75d64c2255196d0aa0b4fd0d77a0259f4c585a17f09e570e917779` |

R1 ZIP의 SHA-256은 요청·결과·영수증이 공통으로 기록한 값 `0d755b787468af4567484805256ff6a3cb3625d80924fa4cc6bdabdfdcc0b509`. 본 문서 작성에서 ZIP은 실행하지 않았으며 ZIP 자체의 SHA-256은 새로 계산하지 않음. 위 표는 원격 **문서 바이트**의 SHA-256.
