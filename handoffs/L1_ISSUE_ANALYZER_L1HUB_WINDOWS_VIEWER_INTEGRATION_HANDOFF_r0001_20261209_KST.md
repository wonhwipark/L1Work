# Issue Analyzer 결과의 L1Hub·Windows·Viewer 연동 인계서

- 개정 `r0001` · 2026-12-09 KST · 업무 GPT용
- 운영 기준 [통합 아키텍처 r0006](CoWork_L1_Integrated_Architecture_20261125_KST.html) · [L1Hub 셋업 r0009 §3, §5, §7, §8](L1_COWORK_WINDOWS_LINUX_SETUP_HANDOFF_r0009_20261207_KST.md)
- Workflow 개발본 [v1.6.76 ZIP](../l1-fix-workflow_v1_6_76_1209_development.zip) · SHA-256 `acde3660b41419cf52c26e5f086220df328d044fc7e2ffc22ffd86042065bb37` · 840,157 bytes · 로컬 CLI·회귀 36건 PASS
- 호스트 G0·실제 설치·L1Hub 및 Windows 왕복·Viewer E2E·야간 실행은 `NOT_RUN`이에요. 업무 GPT 수신 및 업무 환경 적용은 호스트 회신으로 확인해요.

## 1. 업무 GPT 시작 요청

```text
이 인계서와 L1Hub 셋업 r0009를 읽고, 지정 Jira 이슈 1건이 Linux에서 분석 완료된 다음 같은 Work의 Evidence·Viewer·L1Hub·Windows 결과로 이어지게 검토해줘. 첫 회신은 Windows·Linux에 붙일 읽기 전용 G0 요청문, 돌아올 회신 양식, 다음 행동 1개로 줘. 기존 G0 회신이 있으면 재사용해줘.

Linux에서 활성 Workflow·Issue Analyzer·Kernel·Viewer 버전, Jira에 연결된 실제 Work ID와 로컬 Evidence 조회, 단독 실행과 Workflow Worker 경로, 완료 상태 및 확정 보고서의 위치와 식별값을 확인해줘. 양쪽 호스트에서 실제 L1Hub 대상/ref, 업로드·다운로드 도구와 권한, Windows 결과 감지 수단을 확인해줘. Viewer 야간 점검의 실행기와 등록 상태는 별도로 확인해줘.

G0 회신 뒤 표의 A~C로 이슈 1건의 수동 흐름을 검증하고, 자동 감지·파일 이동을 연결할 범위를 판정해줘. 오류가 발견되면 D로 이어가고, 야간 Viewer 점검 E는 별도 Work로 진행해줘.
```

업무 GPT가 요청문·수락 기준·판정을 준비하고 사용자가 텍스트를 전달해요. Linux Agent/Qwen과 Windows Claude Code가 각각 접근 가능한 호스트에서 확인·구현·시험해요. 먼저 지정 이슈 한 건에서 A→B→C를 확인하고 자동화 범위를 확정해요.

## 2. 동작별 구현·검증

| 항목 | 담당과 연결 | 완료 증거 |
|---|---|---|
| **A. 분석 완료 → 로컬 Work 등록** | Linux가 동일 실행의 완료 상태, 실제 Work ID·Jira ID, 실효 코드/빌드 리비전, Provider 버전, 보고서 파일을 확정해요. 단독 Issue Analyzer 경로에서는 `attach-followup --pipeline-state`를 Preview하고 승인된 로컬 쓰기 경로에서 `--apply --expected-report-sha256`로 연결해요. Workflow Worker 경로는 이미 기록된 Evidence에서 이어가요. | `ok`와 `FOLLOWUP_RECORDED` 또는 `ALREADY_REGISTERED`, Work ID·실행 ID·Evidence ID·저장본 해시 대조. 기존 RCA와 식별값을 보존하고 같은 실행 재접수 시 Evidence 증가 0건. 등록을 분석 타당성 수락과 구분. |
| **B. 같은 Work를 Viewer에서 조회** | Linux Viewer의 기존 Work/Evidence 읽기와 실제 접근 권한을 사용해요. 조회 근거는 지정 Work ID와 Evidence ID로 확인해요. 조회가 막히면 상태·직전 성공 단계·다음 담당을 기록해요. | 실제 Viewer에서 같은 Work와 보고서 근거를 확인. 기존 Work·Knowledge·접근 권한 회귀와 갱신 전후 확인. |
| **C. L1Hub 게시 → Windows 조회** | Linux가 게시 허용 항목을 골라 기존 승인 파일 업로더를 호출해요. r0009의 같은 Work/REV에 `RESULT.md`를 먼저 올리고 원격 해시를 확인해 `RECEIPT.json`을 마지막에 게시해요. Linux가 상태를 갱신하고, Windows는 승인된 경로에서 같은 Work/REV의 상태·영수증을 감지해 결과를 내려받아요. 초기 시험은 r0009의 `검토 시작`으로 왕복을 검증하고 자동 감지는 확인된 읽기 경로에 붙여요. | 원격 결과·영수증 해시와 Windows 다운로드 해시 일치. 영수증에 Work/REV·실행/Evidence ID·공유본 해시를 결속. 재시작·중복 감지 시 추가 다운로드/모델 판정 0회. |
| **D. 분석 오류 검토 → 재분석** | Windows Claude Code 또는 업무 GPT가 오류 근거·확인할 동작·기대 기준·Linux에 붙일 가이드를 작성해요. Linux가 같은 로그·빌드로 재분석하고 새 실행 ID를 기존 Work에 연결해요. 입력을 바꾸는 경우 동일 비교와 구별해 기록해요. | 기존·신규 실행과 Evidence의 대응, 동일 로그·빌드 근거, 재분석 전후의 근거와 판정. |
| **E. Viewer 야간 점검·개선** | 기존 Viewer Work와 실행 기록을 사용해요. 첫 점검 후보는 Source Map→Knowledge 링크의 정상·미일치·오래된 근거·접근 차단 표시예요. 기존 회귀시험을 재사용하고, 승인된 개발 환경에서 점검 결과에 따라 개선 후보 최대 1건을 선택해 전후 결과를 남겨요. 예약 활성화 및 운영 반영은 현장 확인 결과로 판정해요. | 점검 시각·실행 경로, 후보 또는 수정 없음 사유, 회귀시험, 후보 결과·Evidence. [Viewer 개발·유지보수 인계](L1_VIEWER_DEVELOPMENT_OWNERSHIP_TRANSITION_HANDOFF_r0002_20261130_KST.md) |

### 결과 게시와 복구

- Issue Analyzer 원본 보고서와 로그는 허용된 업무 Work에 두고, L1Hub에는 해당 경로의 권한으로 공유 가능한 내용만 담아요. 로컬 보고서 해시와 게시된 결과 해시를 따로 표기해요. 공개 인계 회신에는 구조·시험·근거 식별값만 제공해요.
- `PUBLISH_PENDING`이면 기존 실행 결과·등록 Evidence에서 재게시해요. 실행/게시 여부가 모호하면 `CHECK_REQUIRED`에서 동일 Work/REV·실행 ID·영수증을 먼저 대조해요. 401은 실패 호스트에서 기존 인증 경로로 읽기를 재확인해요.
- Windows 감지·다운로드에 기존 도구를 우선 사용해요. 모델 호출은 사용자 요청 또는 검토가 필요한 결과 분석 시점에 연결해요. Claude 한도 도달 시 같은 Work/REV의 요약·수용 기준·근거를 업무 GPT에 텍스트로 전달해 이어가요.

## 3. 호스트 회신과 판정

```text
[호스트 회신] 호스트/확인 시각(KST) | A~E/단계 | PASS·FAIL·BLOCKED·NOT_RUN
활성 버전/진입점 | 확인한 L1Hub 대상 별칭/ref | Work ID/REV·Jira ID·실행 ID·Evidence ID
로컬 검증 해시 | Viewer 조회 결과 | 원격 결과·영수증 해시/Windows 재조회
마지막 성공 단계·근거 | 막힘 | 다음 담당과 다음 행동 1개
```

이슈 실행 1회로 로컬 Evidence, 같은 Work의 Viewer 조회, 검증된 L1Hub 게시와 Windows 결과 확인이 각각 관측되면 A~C 수락을 판단해요. 사용 가능한 호스트 근거로만 상태를 판정하고, D·E는 각자의 결과 기록에서 완료 여부를 판단해요.
