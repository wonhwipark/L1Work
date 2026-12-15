# Viewer r4 · Workflow · Ledger 통합 인계

2026-12-15 KST · 공개 개발 검증용

| 구성 | 버전과 출처 |
|---|---|
| Viewer | [0.6.0-preview.4 ZIP](https://github.com/wonhwipark/L1Work/releases/download/l1-viewer-v0.6.0-preview.4/L1_Viewer_060_r4_Review.zip) |
| Workflow | [1.6.77 ZIP](https://github.com/wonhwipark/L1Work/releases/download/l1-workflow-v1.6.77-ledger-v0.7.48-preview.1/l1-fix-workflow_v1_6_77_1215.zip) |
| Ledger Kernel | [0.7.48 ZIP](https://github.com/wonhwipark/L1Work/releases/download/l1-workflow-v1.6.77-ledger-v0.7.48-preview.1/work-ledger-kernel_v0_7_48_1215.zip) |

기준 저장소는 GitHub PUBLIC `wonhwipark/L1Work`입니다. 기준 브랜치는 `main`, 표준 배포 참조는 위 세 Release 자산입니다. L1Work 통합 아키텍처와 CoWork 보관본의 r0006이 일치했습니다. 패키지 해시는 각각의 Release 노트에 있습니다.

## 운영 사본과 연결

1. Linux에서 활성 Viewer와 기존 글자 크기·테마·메뉴 및 Work 원본 링크를 확인합니다. 기존 화면을 보존하고 별도 인증 경로에 r4의 `dist/index.html`을 배치합니다. 로컬 파일로 화면을 검토할 때는 `dist/demo.html`을 엽니다.
2. 기존 인증 서비스에서 `index.html` 옆의 GET `api/works` 및 `api/detail`을 `integration/workspace_api.py`의 `dispatch`에 연결합니다. 호출 계약과 예시는 이 ZIP의 `INTEGRATION.md`에 있습니다. 두 응답에 인증과 권한 검사를 각각 적용합니다.
3. 인덱스는 허용된 Work ID와 공개 가능한 화면 필드만 사용합니다. 상세 요청의 개정과 실행은 서버가 선택합니다. 기존 Worker나 Job의 결과에서 그 귀속을 확인할 수 없으면 상세를 보류합니다. 사용자 또는 권한이 바뀔 때 서비스의 기존 알림에서 `window.L1Workspace.clear()`를 호출합니다.
4. 같은 사용자로 201번째 Work를 탐색한 뒤 목록으로 돌아와 페이지와 검색어를 확인합니다. Work 한 건에서 원장·Workflow·Viewer의 최신 근거와 이력을 대조합니다. 권한이 다른 사용자, 부분 조회, 오류, 정상 0건, 근거 파일 손상과 버전 불일치도 확인합니다.
5. 별도 사본에서 저장 경로에 변화가 없는지 확인합니다. 서비스가 지연되거나 상태가 다르면 분리한 r4 경로와 API 연결을 제거하고 기존 Viewer 입구로 복귀합니다.

r4는 Work 목록·상세 화면을 연결합니다. Knowledge, Recovery, Source Map, MSC와 운영 관리의 실데이터 메뉴는 업무 환경의 기존 경로에서 계속 확인합니다. 실제 Linux 인증·설치·운영 전환은 이 개발 검증에 포함되지 않습니다. Workflow 전체 시험에는 기존 실패 34건이 남아 있습니다.

## 업무 GPT용 확인 요청

```text
L1Work의 Viewer 0.6.0-preview.4 ZIP과 Workflow 1.6.77, Ledger 0.7.48 공개 후보를 받는다.
이 인계와 ZIP의 INTEGRATION.md를 기준으로 별도 Linux 사본에서 검증한다.
기존 인증·사용자 변경 통지·공유 가능한 Work ID의 출처를 먼저 찾는다.
권한과 실행이 확인된 Work 한 건으로 목록, 진행 요약, Ledger 이력, 검증 근거, 분석 가설을 읽기 전용 대조한다.
기한과 담당자는 확인된 업무 기록이 있을 때만 표시한다.
현장 결과는 업무 환경 안에서 상태, 차이, 다음 조치 한 가지로 정리한다.
기존 설치본 교체와 운영 전환은 별도 결정으로 남긴다.
```
