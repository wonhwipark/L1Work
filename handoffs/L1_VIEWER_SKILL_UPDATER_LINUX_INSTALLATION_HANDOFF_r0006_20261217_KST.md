# Viewer 0.6.4 Linux 설치·갱신 인계 r0006

2026-12-17 KST · L1-WORKSPACE-RAG-20261111-001 · wonhwipark/L1Work main · handoffs/L1_VIEWER_SKILL_UPDATER_LINUX_INSTALLATION_HANDOFF_r0006_20261217_KST.md

설치 파일 배치(STAGED)와 운영 화면 전환(ACTIVE)을 분리한다. [r0005](L1_VIEWER_SKILL_UPDATER_LINUX_INSTALLATION_HANDOFF_r0005_20261217_KST.md)의 설치 전제와 순서를 아래 내용으로 갱신한다. Windows 단독 HTML은 [r0004](L1_VIEWER_WORKFLOW_LEDGER_INTEGRATED_HANDOFF_r0004_20261216_KST.md)를 유지한다. 정식 게시 여부는 [Latest](https://github.com/wonhwipark/L1Work/releases/latest)의 인덱스와 실제 자산으로 판정한다. 이 문서만으로 설치나 서비스 변경을 실행하지 않는다.

[정식 Release Latest](https://github.com/wonhwipark/L1Work/releases/tag/public-skills-20261217-viewer-064)에 Viewer 0.6.4와 기존 17종을 게시했다. SHA256SUMS와 skill-index.json의 공개 다운로드를 확인했다. 호스트 설치 및 서비스 활성화는 별도다.

## 1. 설치 범위

- l1-workspace-viewer_v0_6_4_1217.zip · 34,232 B · SHA-256 `890402d052ce956999de3f3687dca3a6e165dfb0c073001c0e2f874f21fc9f0f`
- 0.6.2 Work 목록·상세 화면과 integration 3개 파일을 releases/0.6.4 아래에 설치한다. 기존 Knowledge, Recovery, Source Map, 기타 메뉴와 서비스 주소를 유지한다. 설치만으로 기존 화면은 바뀌지 않는다.
- Updater 0.5.45 원본 SHA-256 `bb60d74231ee1d6beccd302c59fbf85591f91126a0a2de50716ca5ee2fa7d6cd`. scripts/skill_updater.py 4690–4717에서 등록 여부 확인 후 5986–6001의 native 계약을 인식하고 4520–4644에서 install.py --dest --entry를 실행한다. Updater 수정 불필요.
- Updater의 snapshot 복구는 링크 자체의 보존을 보장하지 않는다. 설치 트리에는 current 링크나 운영 파일을 두지 않는다. activation.py를 배포 구성에서 제외했다.

## 2. Linux 실행 담당자에게 전달할 확인 순서

1. 기존 성공 설치 이력을 재사용한다. 동일 호출 계정·설정에서 Updater 버전, source.mode, version_policy, allow_root_zip_discovery, 대상 목록과 두 경로만 읽는다. 기존 17종 전체 재설치는 생략한다.
2. 기존 설정의 private_install_root/l1-workspace-viewer와 install_root/l1-workspace-viewer가 비어 있는 신규 경로이거나 관리 중인 동일 설치본인지 확인한다. 기존 동명 서비스, 링크, 미관리 파일, 불명확한 권한이 있으면 등록 전에 중단한다. 기본 경로는 ~/l1sw-private-skills/l1-workspace-viewer 및 ~/.claude/skills/l1-workspace-viewer다. 첫 설치 전 빈 대상 폴더를 미리 만들지 않는다.
3. 정식 일반 Release의 18종 인덱스·실제 ZIP·해시와 선택 버전을 확인한다. 기존 auto 정책에서 다른 버전이 선택되면 중단하고 운영 정책을 임의 변경하지 않는다. Latest 게시만으로 미등록 대상이 추가되지는 않는다.
4. 운영 설치 승인 후에만 기존 Updater CLI에 미등록이면 `target add l1-workspace-viewer --config <기존설정>`을 한 번 적용한다. 비활성 상태라면 승인 범위를 확인한다. 중복 등록 금지. 이후 `check --skill l1-workspace-viewer --config <기존설정>`으로 NEW_INSTALL 또는 UPDATE_AVAILABLE을 확인한다. CURRENT면 정상 해시 확인 후 종료한다. 기존 승인된 갱신 경로를 사용한다. Job-list 후처리가 실행될 수 있는 경우 별도 승인 없이 수동 run을 실행하지 않는다. cron, 소스, 다른 대상은 변경하지 않는다.
5. installed receipt 버전·ZIP 해시, 두 SKILL.md 일치, canonical에서 sha256sum -c PACKAGE_CONTENTS.sha256, 이전 버전·data·output 보존을 확인한다. 실패하면 재큐잉 대신 영수증, 복구본 및 설치 상태를 대조한다. 강제 종료 시 자동 복구를 가정하지 않는다.

## 3. 별도 서비스 적용

r0005 A3·A4·A7·A8은 서비스 전환 전에 확인한다. 승인된 외부 서비스 경로에 검증한 버전을 복사하고 기존 인증·권한, Workflow/Ledger preflight, 원장 읽기 전용, 실제 run_id, 권한 거절·부분 응답·pagination, reload, health와 이전 버전 복원을 확인한다. 패키지 루트 공개 금지. 기존 주소는 보존한다.

## 4. 검증 근거와 회신

Linux 임시 경로에서 실제 Updater 0.5.45 설치 엔진과 로컬 전송 대역으로 최초 설치, CURRENT, 합성 0.6.5 갱신, 미등록·SHA 불일치 차단, 영수증 기록 직전 예외 복구, 이전 payload 및 data/output 보존 PASS. 합성 17→18 인덱스 PASS. 실호스트 설치·서비스 전환·강제 종료·독립 리뷰 NOT_RUN. 실자산 보존 검사는 게시 시 별도 수행한다.

회신은 버전, 대상 등록 여부, 선택 버전, STAGED/ACTIVE/ROLLBACK 각각 PASS·FAIL·SKIP·NOT_RUN, 최초 실패 사유 한 줄로 제한한다. 키·로그·업무 데이터는 제외한다.
