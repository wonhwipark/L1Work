# Viewer · Skill Updater Linux 설치·갱신 인계 r0005 (검증 후보)
- 2026-12-17 KST / Work L1-WORKSPACE-RAG-20261111-001
- 목표: 기존 Updater를 통한 Viewer 설치·갱신. 운영 인증 및 활성화는 별도 검증.
- 상태: DEVELOPMENT_NOT_FOR_DEPLOYMENT / PUBLIC_STABLE_RELEASE=BLOCKED_NOT_POSTED / HOST=NOT_RUN / INDEPENDENT_REVIEW=NOT_RUN.
- Windows 단독 HTML 정본은 [r0004](L1_VIEWER_WORKFLOW_LEDGER_INTEGRATED_HANDOFF_r0004_20261216_KST.md) 유지. r0002는 프리뷰 기준 이력이다. 본 문서는 Linux 연동·운영 배포 수락 계약이며 실행 승인·자동 요청이 아니다.
- 대상 저장소 L1Work main; 인계 파일 handoffs/L1_VIEWER_SKILL_UPDATER_LINUX_INSTALLATION_HANDOFF_r0005_20261217_KST.md.
- [통합 아키텍처](CoWork_L1_Integrated_Architecture_20261125_KST.html), [기존 G0 조사](L1_VIEWER_AUTO_UPDATE_G0_DISCOVERY_HANDOFF_r0001_20261128_KST.md), [12-17 인수 메모](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/32db5c3556e7d012c162e5fec9f5af7aa228eb70/collab/projects/L1-WORKSPACE-RAG-20261111-001/GPT_HANDOFF_VIEWER_LINUX_ORCHESTRATION_REVISION_BRIEF_FOR_GPT_20261217_KST.md).

## 0. 오케스트레이터 전용 진입
사내 Windows Claude Code는 사용자 승인된 범위에서 Linux 실행 담당자에게 P1 읽기 전용 G0를 1회 전달한다. P1 결과로 P2 격리 시험 여부를 판정하며 운영 설정/인증/서비스 전환은 별도 승인과 실제 보호 정책 확인 후 P3으로 진행한다. 단계별 판정 최대 1회(합계 3회), 실패 분기 포함 6회 이내. 다운로드·해시·ZIP 검사·고정 시험·결과 조회는 모델 호출 0회. 앞 단계 차단 시 뒤 단계 발송 금지. OpenCode 위임 보호 시험이 확인되지 않은 경우 위임하지 않는다. Windows 로컬 HTML 적용은 r0004에서 별도 처리한다. 기존 만료된 G0 Job 재큐잉 금지.

## 1. 고정 원본과 개발 후보
| 원본/산출물 | 크기·SHA-256 |
|---|---|
| [Viewer HTML 0.6.2 원본](https://github.com/wonhwipark/L1Work/blob/main/handoffs/l1-workspace-html_v0_6_2_1216.zip) (Git blob 184165f4392f2f4926c47743bd0f0c1a15439337) | 1625653 B / 3edf6b76f9350c8bce700207d74062e99a0cb68cd0c2e08950c5e32b89749edb |
| [v0.6.3 개발 소스 ZIP](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/5efe4bcb0572bc558f144f24efd90f18ac73b8c6/collab/packages/l1-workspace-viewer_v0_6_3_1217_DEVELOPMENT_SOURCE.zip) | 8306 B / c5ce7ad8dd0d63fd3a65fc245ef5a483ab809f72950939b777a1f8c33fc8c390 |
| [v0.6.3 실제 Viewer 개발 후보 ZIP](https://github.com/wonhwipark/CoWork-Skill-Collab/blob/1efa6ffc6c351757b2955fecc489f0267566ed37/collab/packages/l1-workspace-viewer_v0_6_3_1217_DEVELOPMENT_NOT_FOR_DEPLOYMENT.zip) | 35666 B / 9eda9fadb75b1474547aeaf3197bf8d305fa67b7a1821f9c4ddcf03748d16ea6 |
| [Updater 0.5.45 정식 Release 자산](https://github.com/wonhwipark/L1Work/releases/download/public-skills-20261215-workflow-ledger/skill-updater_v0_5_45_1212.zip) | 212808 B / bb60d74231ee1d6beccd302c59fbf85591f91126a0a2de50716ca5ee2fa7d6cd (Release 메타데이터, 실제 바이너리 재수집 필요) |
| [Workflow 1.6.78 및 Ledger 0.7.49 정식 Release](https://github.com/wonhwipark/L1Work/releases/tag/public-skills-20261215-workflow-ledger) | Workflow b68f912f17f0f87735de341f4400720c598c0954803bc8ecd7379f58f492eae6 / Ledger 54209c227a169785153cc92122741dc7321f40d4b490ec384794f37b9011f37c |

개발 후보의 12개 항목 중 실제 서비스용 4개 payload는 0.6.2 원본과 내용 동일: dist/index.html, integration/preflight.py, integration/viewer_read.py, integration/workspace_api.py. 원본 50개, 소스 9개, 후보 12개 CRC 및 후보 원격 실제 SHA 검증 PASS. Python source bundle의 build.py는 고정 원본·CRC·경로·내용 해시를 검사한다. ZIP 압축 방식/메타데이터가 달라지면 재빌드 ZIP 전체 SHA는 달라질 수 있으므로 새 결과는 별도 고정한다. 후보 ZIP은 stable release 또는 L1Work root에 등록하지 않았다. 서비스용 화면은 Work 목록/상세 6개 탭 범위이고 다른 Knowledge, Recovery, Source Map 등은 기존 Viewer의 승인된 경로를 유지한다. 오프라인 예시·백업·원장·다른 스킬 ZIP을 서비스 패키지에 넣지 않았다.

## 2. 구현 책임과 한계
- 0.5.44 실제 원본(공개 L1Work 고정 7f9aa961bde101468596f944ff9e120d768c8aca, ZIP skill-updater_v0_5_44_1027.zip)의 scripts/skill_updater.py:4519~4583,4689~4717,5985~6001에서 등록 대상, native install.py --dest --entry, canonical/discovery SKILL.md 대조 및 rollback 흐름 확인. 0.5.45 구현 재확인 전 동일 계약 확정 금지. 임의 신규 post-install hook을 가정하지 않는다.
- install.py: 이름·버전·전체 manifest 해시, 대상 이름과 경로/링크, 동시 잠금, 미관리 루트·entry drift·downgrade 차단, immutable releases/<version> stage, canonical 및 discovery metadata 대조, 예외 시 metadata·새 stage 복귀. data/output, 이전 release, current 및 기존 Viewer는 변경하지 않는다. 설치 STAGED와 실제 ACTIVE 분리. Python 예외 복구 시험만 수행; 강제 종료/전원 장애 복구와 Updater 자체 rollback은 별도.
- activation.py: 승인된 호스트 어댑터가 동일 lock과 현재 설치 version을 확인하고 preflight/health 콜백을 공급할 때만 current 심볼릭 링크를 전환하고 실패 시 이전 링크를 복원하는 함수. 자동 hook/CLI/서비스 reload는 구현하지 않았다. 포인터 복원은 실제 서비스 복구와 다르므로 호스트에서 Python 프로세스 재로드·이전 서비스 health readback을 검증한다.
- 자체 시험 16 PASS (합성 payload 및 임시 디렉터리): 최초/동일/상위 설치, 보존, 해시/경로/entry/stage drift/downgrade/잠금 차단, 설치 예외 복귀, activation 성공/실패/최초 실패, build 및 zip slip. 실제 Updater 0.5.45와 사내 Linux/실데이터/독립 리뷰는 NOT_RUN.

## 3. P1 읽기 전용 G0 (실행 권한 확인 후)
A1: 실제 Updater 0.5.45 ZIP 해시, native installer parser/command, 등록 대상 발견 정책, lifecycle/preserve, receipt/rollback, 기존 cron 호출 계정 및 유효 source.mode, allow_root_zip_discovery, version_policy, 실제 등록 대상/설치 경로를 파일:라인 또는 비민감 요약으로 확인. 기존 auto/루트 정책 변경 금지. 신규 설치는 release source 기본이라는 Release 노트와 실제 환경 구분.
A2: 기존 Viewer의 서비스/웹루트/포트/인증 방식, 기존 설정과 시작 파일 해시, 별도 경로 제공 가능성, current pointer 해석/캐시/reload 및 rollback 방식. 기존 서비스·원장·설정·예약은 변경 금지.
A3: Workflow 1.6.78 / Ledger 0.7.49 실제 서비스 Python의 로드 버전과 integration/preflight.py 실행 가능성. 기존 r0002 A1은 preflight로 대체한다. 원장을 열기 전 판정.
A4: 기존 인증의 inventory/work 콜백 구현 가능성, 허용 Work ID·event/evidence 권한 출처, 실제 run_id 보유 파일럿 Work 존재(원본 내용 반출 금지), 서비스 read-only 허용 범위.
A5: 승인된 격리 root/entry 및 임시 서비스 시험 경로, Updater 실제 후보 검증 경로(테스트용 로컬 Release/승인 스코프), 기존 운영 경로와 분리. 실제 등록되지 않은 대상은 별도 승인 없이는 추가 금지.
G0 결과의 기존 Viewer 및 17종 운영 설치본이 미확인이라면 미확인 상태를 유지하고 P2 운영 적용을 진행하지 않는다.

## 4. P2 격리 실증 (P1 PASS 및 격리 시험 승인 범위)
- 고정 SHA/CRC/개발 표기를 확인하고 임시 디렉터리에서 소스 ZIP의 test_candidate.py 및 원본 verify.py --test를 실행한다. 필요 시 build.py로 고정 0.6.2에서 새 후보를 생성하되 기존 원본과 후보를 덮어쓰지 않는다.
- 실제 Updater 0.5.45의 **정식 설치 처리**를 운영 경로/설정/자동 cron과 무관한 격리 시험에서 호출한다. 후보를 공개 Latest에 올려 시험하지 않는다. 설치 계약이 불일치하면 정확한 gap을 판정하고 Updater 기존 기능 재사용 우선, 최소 변경만 제안한다. 자체 installer 실행만으로 Updater PASS 판정 금지.
- 설치/동일 버전 skip/후속 합성 버전 갱신/손상·잘못된 해시·설치 실패/실행 중 강제 중단/원장·설정·기존 Viewer 보존/entry·receipt 일치/실제 rollback 및 새 설치 실패 복구를 검증한다.
- 기존 정식 Release 17종 선택, 인덱스 및 자산 검증, 개발 후보 제외, 다른 스킬 변경 0건 및 Job 실행 여부를 확인한다. 기존 Updater 고정 Job-list 후처리는 별도 실행 경계이며 이번 Viewer 시험에서 Job 실행을 유발하지 않는다.

## 5. P3 인증/서비스 연결 및 활성화 (별도 승인 범위)
- 0.6.2 r0004 §3의 인증 콜백은 호스트별 신규 구현이다. 실제 요청 사용자·scope·work_ids·allowed fields와 원래 run_id, revision, event/evidence를 확인하고 합성 권한이나 가짜 run_id 금지.
- 서비스 Python에서 preflight PASS 후 동일 출처 index.html 기준 상대 GET api/works, api/detail 연결. 401/403 및 JSON Content-Type, redirect:error, private/no-store, 사용자 변경/로그아웃 clear. 웹루트에는 승인된 dist/index.html만. 기존 Viewer의 다른 기능·주소를 계속 사용 가능하도록 별도 경로에서 시험한다.
- 정상 0건(total=0)과 partial(total=null), unreadable, 201번째 Work와 50건 pagination, 409 revision, 503 원인, 401/403, 사용자 간 권한 변경·stale 화면 차단, 목록 최대 10000건의 latency/부하, 기존 원장 전후 해시 확인. 부분/권한 미확인에는 fail closed. CL·PR 참조 검색 누락·전역 잠금 결함은 기존 CL·PR Work에서 별도 처리, Viewer는 쓰기 금지.
- 새 version을 실제 웹 서비스에서 제공하는 방법 및 Python reload, health, rollback/readback을 입증한 뒤에만 activation API를 기존 검증된 Updater 설치 흐름에 연결한다. 실제 0.5.45 hook이 없으면 최소 연결 구현을 별도 고정·시험하고 기존 Job-list나 cron 변경을 임의로 하지 않는다. 사용자 승인된 활성 전환 전에는 기존 Viewer 그대로 유지.

## 6. 수락 및 실패 분기
| 수락 | 현재 |
|---|---|
| A1 실제 0.5.45 native contract, release source/target 등록 | NOT_RUN |
| A2 기존 서비스/설정/원장 보존 및 rollback 방식 | NOT_RUN |
| A3 실제 preflight 및 실행 버전 | NOT_RUN |
| A4 권한 콜백 및 파일럿 run_id | NOT_RUN |
| A5 격리 경로 | NOT_RUN |
| A6 Updater 실제 최초/후속/중복/실패 및 기존 17종 회귀 | NOT_RUN |
| A7 실제 인증·pagination·부분·음성·성능·원장 무변경 | NOT_RUN |
| A8 자동 활성화/서비스 reload/이전 정상 버전 복원 | NOT_RUN |
| A9 독립 리뷰 결과·영수증 또는 명시 승인된 예외 | NOT_RUN |

상세 503 → 실제 서비스 버전과 preflight 재검사; unbound → 실제 run_id 보유 Work로 변경; 409 반복 → 일관성/성능 기록 후 전환 보류; 해시/경로/권한/활성본 변동 → 즉시 중단; 활성화/롤백 실패 → 기존 정상 주소로 복귀 여부를 실제 확인하고 증거 보존; 임의 재큐잉/재설치/강제 복구 금지.

회신 40줄 이하: A1~A9=PASS/FAIL/SKIP/NOT_RUN + 근거(버전/해시/파일:라인/비민감 결과), STAGED/ACTIVE/ROLLBACK 별도, 최초 실패 분류 한 줄 및 다음 행동 한 가지. 회사 제한 데이터·실제 로그·키·주소 반출 금지.

## 7. 정식 배포 게이트
실제 후보 검증 및 독립 리뷰/판정이 통과해야 stable metadata로 새 version의 최종 ZIP을 고정한다. 최신 L1Work 일반 Release 17개 스킬, 설치 안내, SHA256SUMS와 전체 skill-index.json을 보존하고 Viewer를 18번째로 추가한다. 기존 자산의 다운로드 실제 해시와 인덱스 완전성을 대조하고 일반 Release(prerelease=false)로 게시, Latest 지정 전 자동 설치 승인과 호환성 게이트 확인. 기존 Release/구버전/Viewer 삭제 금지. 연결 권한이 부족하면 NOT_POSTED 보고. 공개 Release와 실제 운영 설치/활성은 별도이며 문서 접수로 실행하지 않는다.

NEXT_ONE_ACTION: 사내 Windows Claude Code가 P1 읽기 전용 G0를 한 번 전달하고 회신을 기존 Work에 연결. G0 PASS 이후 승인된 격리 P2 진행. 사외 GPT는 실제 0.5.45 원본 회수·독립 검증이 가능한 경로에서 후보 판정 재개.
