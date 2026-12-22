# Issue Analyzer v0.11.52 → v0.11.58 사내 변경 통합 및 안전 갱신 인계

r0001 · 2026-12-23 KST · ISSUE-ANALYZER-20261114-001
업무 GPT → 승인된 사내 개발·시험 실행자 전달용

## 1. 목표 및 현재 판정

사내에서 실제 사용하는 Issue Analyzer 분석 기능을 유지하면서 공개 v0.11.58의 개선을 통합하고, 안전한 최초 갱신 및 이후 유지 관리를 가능하게 한다. 설치 무결성 보호는 유지한다.

- [기존 진단 r0003](L1_ISSUE_ANALYZER_V01152_TO_V01158_CORE_DRIFT_HANDOFF_PUBLIC_r0003_20261223_KST.md), [Job List v0.4.40](https://github.com/wonhwipark/L1Work/releases/tag/public-skills-20261223-job-list-0440) 재사용.
- 모바일 조회의 사용자 전달 요약은 v0.4.40 설치·기존 Job 등록·완료·중복 건너뜀·SUCCESS 및 REVIEW_LOCAL_CHANGES, 대상 ZIP MATCH, 활성 Issue Analyzer v0.11.52를 시사한다. Q6(영수증 정합성), Q9(차단 단계), Q11(횟수) 값은 정의되지 않은 선택지였으므로 UNKNOWN. 외부 GPT의 직접 사내 확인은 아니다.
- 여섯 행의 잠정 대조는 C1 ADDED/LOCAL_ONLY, C2 CHANGED/LOCAL_ONLY, C3·C4 CHANGED/DIFFERENT, C5·C6 ADDED/LOCAL_ONLY이다. 실제 로컬 manifest·영수증 및 기능 차이를 확인한 뒤 확정한다. 결과 조회 불량으로 통합 전체가 멈추지 않도록 로컬에서 직접 증거를 확인할 수 있다. 기존 Job은 재실행하지 않는다.
- 통합·실제 설치·독립 리뷰는 NOT_RUN. 기존 [RCA 체크리스트 r0002](L1_ISSUE_ANALYZER_REPORT_RCA_CHECKLIST_HANDOFF_r0002_20261219_KST.md)의 19개 항목과 R01~R08을 재사용한다.

관련 [Job List 디버깅·수정 인계 r0001](L1_JOBLIST_V0440_ONCE_MCP_READBACK_DEBUG_FIX_HANDOFF_r0001_20261223_KST.md). 두 작업의 시험과 운영 판정을 구분한다.

## 2. 업무 GPT 전달용 실행 프롬프트

> 이 인계서의 §3~7에 따라 기존 활성본을 보존하면서 사내 격리 경로에서 Issue Analyzer 통합 개발·회귀시험·최종 패키징까지 진행해줘. 먼저 기존 Job의 로컬 원본 결과 및 사내 활성본의 지문·실제 변경 이력·기준본을 확인하고, v0.11.56에서 내부 수정 후 패키지를 만든 이력이 있다면 그 실제 커밋과 패키지까지 비교해. 공개 v0.11.58과 사내 최신 개발본 사이 우선순위를 버전명만으로 결정하지 마. 기존 변경을 기능·테스트 단위로 보존하고 신규 Provider/Knowledge Link 계약과 함께 검증해줘. 가능한 범위는 한 번의 요청으로 완료하고, 실제 활성본 전환·공개 전송·실 Provider/지식 쓰기는 승인된 범위에서만 진행해. 실패 시 해당 단계만 보류하고 기존 활성본을 유지해. 최종 회신은 §7의 판정표로 40줄 이내.

## 3. G0 — 실제 입력 고정 및 변경 증거

1. 활성 VERSION, release metadata, 실제 로드 경로, updater 및 SkillSilent 진입점, 현재 사용 설정, 최근 승인 수정 및 실행 중인 작업을 읽기 전용으로 식별한다. Job List v0.4.40의 고정 ID는 JOB-20261223-IA-CORE-DRIFT-V0440-01. 기존 result-read로 동일 Job/Run/receipt 일치 여부를 확인한다. 조회 오류 시 실제 사내 원본만 대조한다. 진단 Job 자체는 재호출하지 않는다.
2. 공개 기준은 [v0.11.58 정식 Release](https://github.com/wonhwipark/L1Work/releases/tag/public-skills-20261223-issue-analyzer-01158)의 issue-analyzer_v0_11_58_1223.zip, SHA-256 4ee62f38b4a8a0dc65b314c8c8d9421b5b6815fb434fa9a6ad260d64817cd00b. 승인된 캐시 또는 전달 경로에서 바이트·CRC·manifest·version을 검증한다. 실제 원본이 다르면 중단하고 올바른 기준을 확보한다.
3. 3개 기준을 고정한다. A=원래 v0.11.52 패키지/커밋 및 manifest, B=사내 활성 변경본과 승인된 최신 개발본(별도 구분), C=공개 v0.11.58. v0.11.56 기반 변경 패키지가 따로 있다면 D로 고정해 B와 병합 삼각관계를 만든다. 해시·commit·작성/설치 순서·빌드 입력을 확인한다. A 부재 시 기준 미확인으로 표시하고 2-way 기능 비교 및 회귀시험으로 보강한다.
4. installer가 source와 destination의 자체 manifest를 대조하는 단계인지, 단순 다른 버전 비교인지 실제 traceback으로 분리한다. 최초 장애 실행과 최신 로그의 동일성을 대조한다. 전체 Core 변경/추가/누락을 목록으로 보존하고 파일 본문은 사내에서만 열람한다. C1~C6 외 추가 충돌도 확인한다.
5. Core, 보호되는 data/output, configuration, adapter/파서/Provider, discovery, 기존 Work/보고서/이력의 원본 복구 계획과 백업 지문을 검증한다. 코드/로그/키/내부 경로는 외부로 보내지 않는다.

## 4. G1 — 충돌 단위별 통합

| ID | 파일 | 통합·검증 방향 |
|---|---|---|
| C1 | scripts/ia_anchor_quality.py | Anchor 품질 점수/판정, 근거와 미확인, 실제 호출자 확인. 동등 구현이 있으면 재사용, 없으면 의존성과 함께 이식 |
| C2 | scripts/ia_causal_backtrack.py | 역추적 원인·한도·종료·실패 처리·근거 ID·출력 계약 보존, 실제 승인 개발본과 대조 |
| C3 | scripts/ia_log_anchor.py | 변경 hunk별 호출·Anchor 연결 계약 통합. 구/신 전체 파일 덮어쓰기 금지 |
| C4 | scripts/ia_pipeline.py | 기존 분석 단계, 결과/보고서 및 신규 Provider·Knowledge Link 연결 통합, 단계 순서 및 예외 처리 검증 |
| C5 | skillsilent/.gate-debug.log | 내용은 통합하지 않음. 생성 주체 확인 후 보호 대상 state/output 경로로 이동 검토. 기존 로그 보존 |
| C6 | tests/test_anchor_quality_v01153.py | 시험 원본·기대값 보존, 신규 구조에 이식 및 기존 동작 증명. 임의 완화 금지 |

- 승인 변경 단위별 KEEP/MERGE/EQUIVALENT/HOLD 및 근거를 기록한다. 최신 공개 Core를 토대로 사내 승인 기능을 선택적으로 통합하되 실제 최신 사내 개발본의 변경분까지 대조한다. 호출자·출력 schema·예외·종료·시간 예산을 교차 검증한다.
- Provider/Adapter 설정: 승인된 catalog, 최대 2개 selected provider 계약(실제 지원 확인), fallback/결과 통합, probe 기반 선택, 원자적 갱신·rollback 및 기존 SDM parser 설정을 유지한다. 외부 Adapter/설정과 버전관리 Core 분리.
- Knowledge Link: 기본 OFF, 승인 정책, capture digest 고정, one-hop 한도, HYPOTHESIS_ONLY, 승인 범위 내 ownership 판정과 결과 상태 보고. 기존 RCA/최종 보고서·근거 hash 불변 계약 등 최신 공개 구현을 확인하고 기존 보고서 개선과 병합한다. 실제 지식 저장/게시와 provider 활성화는 별도.
- C5 런타임 로그 생성 위치만 최소 보완한다. Core 전체 ignore, 설치본 manifest 재생성으로 drift 은폐, 로그 삭제, 무조건 force overwrite 금지. 보호되는 data/output 및 사용자 설정의 원본을 보존한다.
- 향후 현장 Core 직접 수정은 승인된 개발본·버전·빌드로 흡수하고 런타임 상태를 분리한다. 기존 공식 Core와 호스트별 설정 차이를 명시하며 다음 갱신에서도 기능이 소실되지 않도록 검증한다.

## 5. G2 — 수락시험 및 패키징

수정 전 A/B/C의 시험 가능 범위와 기존 실패를 고정한다. 합성 입력·mock/fixture를 우선하고 운영 서비스 변경 없이 재현한다.

| 시험 | 수락 기준 |
|---|---|
| T01 | 공개 ZIP/manifest/버전 고정, 전체 변경 목록·사내 백업/복원 검증 |
| T02 | 격리 신규 설치·실제 로드 진입점·버전·discovery 일치 |
| T03 | C1/C2/C6 Anchor 품질·역추적 기존/추가 시험, 근거 없는 확정 금지 |
| T04 | C3/C4 단계·호출·보고서·근거 계약 교차시험, RCA r0002 R01~R08 중 해당 시험 |
| T05 | Parser/Provider/Adapter 모의 시험, 설정 보존·fallback·rollback, Knowledge Link 기본 OFF/승인/가설 한정 |
| T06 | 기존 전체 회귀 및 하위호환, 변경 전후 결과 비교, 기존 실패와 신규 실패 분리 |
| T07 | 변조/추가 Core 차단 및 원본 무변경, 정상 로그 생성 후 깨끗한 격리 업그레이드 통과 |
| T08 | 기존 보호 data/output/설정·이력 복사본으로 전환·복원 시험, 실행 경로·파일 지문 검증 |
| T09 | 신규 고유 버전·VERSION/metadata/installer/SkillSilent identity 일치, 최종 ZIP manifest·CRC·SHA-256·크기·경로/심링크·민감정보 검사 및 재풀기 검증 |

다음 버전은 v0.11.59를 예로 제안하되 사내 활성/개발/예약 버전과 충돌 없음을 확인하고 결정한다. 정식 패키지명은 issue-analyzer_v<major>_<minor>_<patch>_<MMDD>.zip 형식이다. 필수 검증과 적용 범위의 독립 리뷰/승인을 충족하면 중간 후보 전달 없이 사내 승인된 전달 경로로 정식 패키징까지 진행한다. 실패 시 격리 작업을 보존하고 미완료를 보고한다. Runtime 원본, 내부 코드/설정/로그의 사외 공개 금지. 이 인계는 공개 GitHub Release 또는 인덱스 변경 승인이 아니다.

## 6. 최초 전환 및 rollback

통합 ZIP이 완성되어도 현재 drift 설치본은 기존 preflight에서 차단되는 것이 정상이다. 정상 updater를 무력화하지 않는다. 활성본 복사본에서 최초 전환을 리허설한다. 검증된 신규 설치 경로에 통합본을 설치하고 보호 설정/데이터/기존 결과를 이관한 복사본으로 실행·discovery를 검증한다. 기존 활성본의 완전한 백업, 실행 중 작업과 예약 갱신의 충돌 방지, 전환 시점·승인 주체·이전 경로 복원 방법을 확정한 뒤 승인된 운영 절차로만 전환한다. 실패 시 기존 경로와 discovery를 복원하고 버전·설정·데이터 지문 일치를 검증한다. 초기 전환 성공 후 모의 후속 신규 버전 갱신에서 Core drift가 재발하지 않는지 확인한다. 실제 운영 승인·설치·실제 서비스 E2E는 이 문서 게시와 구별한다.

## 7. 회신 및 수락

40줄 이내, 코드/로그 원문 금지. 각 시험은 PASS/FAIL/SKIP/NOT_RUN, 근거·미확인·실제 개발자 시험과 독립 리뷰를 구별한다.

- WORK/REV, ACTIVE_VERSION / DEV_VERSION / BASE_A,B,C,D 확인 여부
- G0, 영수증 동일 여부, 실제 차단 단계, ZIP 검증, 추가 drift 수, BACKUP/RESTORE
- C1~C6 각 변경분류 / KEEP·MERGE·EQUIVALENT·HOLD / 기능 증거
- G1 및 T01~T09, 변경 전후 시험 수와 실패 원인
- 최종 사내 패키지명/크기/SHA-256, 사내 증거 위치(외부에는 비민감 요약만)
- 독립 리뷰 / 운영 전환 승인 / 실제 설치·동작 / 후속 갱신 각각의 결과
- BLOCKER 한 줄, NEXT_ACTION 한 가지와 담당

업무 GPT는 G0의 실제 지문과 T01~T09 판정을 확인한다. 미충족 항목은 보완 및 재시험하고 보호 기능 소실, 복구 불가, 미확인 충돌, 새로운 회귀 시 운영 HOLD. 기존 Job 재실행을 요청하지 않는다.
