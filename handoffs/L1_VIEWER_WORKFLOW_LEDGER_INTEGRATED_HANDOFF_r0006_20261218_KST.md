# Viewer 0.7.0 및 단독 HTML 0.7.0 적용 인계서

2026-12-18 KST · r0006 · L1-WORKSPACE-RAG-20261111-001  
wonhwipark/L1Work · main · handoffs/L1_VIEWER_WORKFLOW_LEDGER_INTEGRATED_HANDOFF_r0006_20261218_KST.md

**정식 Release 게시 및 공개 파일 검증 완료. 사내 설치·인증 연동·운영 전환은 아직 실행하지 않았다.** Windows에서는 아래 HTML을 직접 내려받는다. Linux에서는 Skill Updater로 Viewer만 격리 설치한 뒤 별도 승인된 시험 서비스에서 확인한다.

[정식 Release](https://github.com/wonhwipark/L1Work/releases/tag/public-skills-20261218-viewer-070) · [Windows용 단독 HTML](https://github.com/wonhwipark/L1Work/releases/download/public-skills-20261218-viewer-070/L1_Workspace_HTML_070_1218.html) · [Linux 설치 ZIP](https://github.com/wonhwipark/L1Work/releases/download/public-skills-20261218-viewer-070/l1-workspace-viewer_v0_7_0_1218.zip) · [체크섬](https://github.com/wonhwipark/L1Work/releases/download/public-skills-20261218-viewer-070/SHA256SUMS) · [게시 결과](https://github.com/wonhwipark/L1Work/actions/runs/50091984471)

## 1. 사내 전달용 실행 요청

```text
wonhwipark/L1Work main의 handoffs/L1_VIEWER_WORKFLOW_LEDGER_INTEGRATED_HANDOFF_r0006_20261218_KST.md 기준으로 진행한다.
먼저 기존 대상 등록, 설치 경로, 활성 버전, 인증 API와 사용 가능한 운영 필드를 읽기 전용으로 확인한다.
승인된 환경만 아래 순서로 시험한다. Windows 단독 HTML과 Linux 인증 화면은 별개다.
기존 Viewer, 서비스 주소, 설정, 원장, 인증, 기록을 보존한다. 업무 데이터는 외부로 보내지 않는다.
설치·설정 변경·서비스 전환은 각각 해당 승인이 있는 경우에만 수행한다. 자동 Job, 재큐잉, 운영 DB 쓰기는 제외한다.
단계별 PASS/FAIL/SKIP/NOT_RUN, 실제 버전, 막힌 이유 한 줄과 다음 행동 하나를 40줄 이내로 회신한다.
```

## 2. 화면에서 확인할 변화

- 제목을 열면 진행 요약 위에 현재 결론, 다음 조치, 담당·기한, 확인된 원인, 가설, 수정 내용, 검증 결과, 직전 대비가 나온다. 최근 기록 최대 3건은 펼쳐 볼 수 있다. 부분 조회면 결론을 보류한다.
- 최신 근거와 Ledger의 근거 링크를 같은 창에서 선택하면 해당 항목으로 이동하고 강조한다. 검증 결과 필터로 실패만 모아 볼 수 있다.
- 680px 이하에서 진행 요약·Ledger 이력·검증 근거를 먼저 보여준다. MSC·LLM 분석·원장 대조는 더보기에 있다.
- 파트 운영은 긴급·장기 미해결·다발·검증 실패·미갱신·주간보고·Postmortem의 7종 필터를 사용한다. 중복 분류를 허용한다. 인증 화면은 검색 범위 전체를 집계하고 주간보고 초안은 현재 페이지 기준이다. 다음 페이지도 확인한다.
- 단독 HTML의 오늘·Work·운영 관리 예시는 합성 자료다. 조회 파일을 열면 허용된 파일의 Work만 보인다. 인증 화면에는 예시를 채우지 않는다. 기존 기술 메뉴는 서비스에서 제공하는 연결을 사용한다.

## 3. Windows 단독 HTML

1. 위 링크에서 L1_Workspace_HTML_070_1218.html을 저장한다. 이전 r0004 MD의 내장 HTML과 구분한다. 다운로드가 제한된 호스트는 승인된 경로로 파일과 해시만 전달받는다.
2. PowerShell에서 아래 명령을 다운로드 폴더에서 실행한다. 해시 불일치나 다른 파일과의 충돌 시 중단한다.

```powershell
$f = Get-Item -LiteralPath '.\L1_Workspace_HTML_070_1218.html'
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $f.FullName).Hash -ne '3fa57bd95e7c010ddffce29f488b61c097919bd4254b825a452a6c6ef47ca7ca') { throw 'HASH_MISMATCH' }
Start-Process -FilePath $f.FullName
```

3. 예시 데이터에서 화면 자체 점검 8건을 확인한다. 대량 201건에서 SOC-2201을 찾아 상세·목록으로 복귀한다. SOC-1234에서 이력 21건·근거 51건 및 최신 실패를 확인한다.
4. 조회 파일은 [기존 형식 §3](L1_VIEWER_WORKFLOW_LEDGER_INTEGRATED_HANDOFF_r0004_20261216_KST.md)을 유지한다. detail에 jira, conclusion, confirmed_cause, hypothesis, delta 문자열을 선택적으로 허용한다. 공유 승인된 비민감 조회본만 사용한다. 파일은 저장 시점 기록이며 권한·영수증을 보증하지 않는다. 주소 이력에 Work ID가 남을 수 있다. 복귀 시 새 창을 닫고 기존 파일을 연다.

## 4. Linux 설치와 서비스 연결

[설치 전 확인과 복구 절차](L1_VIEWER_SKILL_UPDATER_LINUX_INSTALLATION_HANDOFF_r0006_20261217_KST.md)의 버전과 해시는 본 문서 기준으로 대체한다. 기존 경로와 서비스는 보존한다.

1. 대상 계정에서 Skill Updater 0.5.45, Release 모드, 안정판 선택, 루트 ZIP 탐색 정책, 대상 등록과 경로 충돌을 읽기 전용 확인한다. 미등록이면 대상 추가 승인을 확인한다. 기존 성공한 Updater 방식으로 l1-workspace-viewer만 선택한다. 새 버전이 이미 설치됐으면 동일 해시 확인 후 재설치를 생략한다. 더 높은 버전이 있으면 임의로 내리지 않는다.
2. l1-workspace-viewer_v0_7_0_1218.zip은 37,224 B, SHA-256 `68054c18155d4d609313738ba50b00131347d33eeb132e1f783d38ddc437fcc1`이다. 인덱스의 version 0.7.0, revision 1, stable을 대조한다. private_install_root 및 install_root의 동명 경로, 양쪽 SKILL.md, 설치 영수증, PACKAGE_CONTENTS.sha256와 releases/0.7.0을 확인한다. 설치 트리 안에 current 링크나 서비스 파일을 두지 않는다.
3. 실제 서비스 Python으로 releases/0.7.0/integration/preflight.py를 실행한다. Workflow 1.6.78, Ledger 0.7.49와 읽기 API가 맞지 않으면 연동을 멈춘다. 두 스킬의 기존 읽기 계약을 재사용한다. 설치 ZIP에는 분석기나 원장 쓰기 변경이 없다.
4. 별도 승인된 서비스 사본에서 dist/index.html만 웹에 노출한다. integration의 3개 모듈은 웹 루트 밖에 둔다. [r0004 §3](L1_VIEWER_WORKFLOW_LEDGER_INTEGRATED_HANDOFF_r0004_20261216_KST.md)의 인증·권한·조회 계약에 따라 같은 출처 GET api/works 및 api/detail을 연결한다. 로그인 만료는 401/403, 응답은 private, no-store, 권한 변경과 로그아웃은 window.L1Workspace.clear()로 처리한다. 서버와 화면을 같은 버전으로 시험한다.

### 선택 필드와 판단 기준

- 기존 inventory 콜백의 fields에 operations를 허용할 때만 서버가 승인한 operations[work_id]를 제공한다. 긴급 urgent, 장기 pending, 다발 repeat, 검증 실패 failed, 미갱신 stale, 주간보고 weekly, 사후 분석 postmortem은 각각 true/false다. 담당자 owner, 모듈 module, 다음 행동 next, 기한 due, 처리 상태 pm_status, 보고 문구 weekly_note는 선택 문자열이다. Postmortem 완료는 DONE을 센다. 미제공·불완전 분류는 미확인으로 둔다. 검색 기준과 분류 기준은 사내 정본에서 가져온다. 임의 기한이나 다발 기준을 만들지 않는다.
- 목록은 q, offset, revision, focus를 사용한다. focus는 all 또는 위 7개 키다. 선택적으로 inventory의 viewer_links에 Viewer, Knowledge, Recovery, Source Map, Files, Today 키와 승인된 같은 출처의 절대 경로를 제공한다. 외부 URL, 쿼리, 경로 이탈은 허용하지 않는다. 연결 메뉴의 인증은 목적지에서 다시 검사한다.
- 상세 콜백은 동일 Work·개정·실행에 대해 fields에 명시한 conclusion, confirmed_cause, hypothesis, delta 문자열만 추가 제공한다. 확인된 원인은 사람이 검증한 기록에서만 공급한다. 분석 가설은 별도로 둔다. 선택 정보가 없으면 기존 단계·검증·막힌 점과 최근 이력을 조합하고 누락값을 표시한다. 분석 원문은 LLM 분석 탭에서 확인한다. 신규 LLM 호출이나 기록 변경은 없다.
- 사내 담당자가 기존 Jira·업무 원장·승인된 분석 결과와의 매핑을 확인해야 한다. 설치만으로 이 분류나 원인 정보가 생성되지는 않는다.

## 5. 수락·복구·결과

| 확인 | 통과 기준 |
|---|---|
| 상세 | 제목에서 종합 요약 진입. 확정 원인과 가설 분리. 근거 선택 후 정확한 ID 강조 |
| 운영 | 승인한 분류별 원본 건수 대조, 미연동과 0건 구분, 50건 초과 시 페이지 이동과 검색 복귀 |
| 안전 | 다른 Work·실행·사용자 데이터 차단, 권한 회수 후 화면 초기화, 부분 조회 시 최신 판정 보류 |
| 호환 | 기존 Viewer·기술 메뉴·원장·주소 보존, 1366·390·320px에서 주요 화면 가로 넘침 없음 |
| 복귀 | 시험 사본의 경로를 분리하고 이전 서비스로 복귀 가능. 자동 활성화 없음 |

해시 불일치, 권한 누출, 활성 경로 충돌, 필수 시험 실패 시 운영 전환을 멈춘다. 서비스 변경 승인이 있었던 경우에만 이전 인증 서비스와 라우팅 사본을 복원하고 상태를 재확인한다. 구버전 삭제와 강제 덮어쓰기를 하지 않는다. 설치 실패 시 Updater 복원 결과와 기존 버전을 확인한다. 결과는 같은 Work의 승인된 내부 Evidence 위치에 버전·해시·수락표·영수증 식별자로 남긴다. 외부에는 비민감 판정만 전달한다.

**게시자 자체시험** · 기존 UI 회귀 10건 및 Assistant 15건, 201건 모의 목록, 권한·부분 조회, Updater 격리 업그레이드 및 재설치, Chromium 세 폭의 단독 HTML·모의 인증 화면과 내장 8개 점검 통과. 통합 사전검사는 소스 결합 기준이다. 독립 리뷰·사내 Windows 및 Linux 실환경·실제 사용자 10초 이해도·운영 활성화는 NOT_RUN이다.
