# L1 Workspace Viewer 0.7.3 적용 인계 · 지원 조합 1.6.83/0.7.51과 http 접속

**r0001 · 2026-12-29 KST · L1-WORKSPACE-RAG-20261111-001 · 정식 게시**

[정식 배포](https://github.com/wonhwipark/L1Work/releases/tag/public-skills-20261229-viewer-073) · [배포 점검](https://github.com/wonhwipark/L1Work/actions/runs/52334564403) · ZIP `l1-workspace-viewer_v0_7_3_1229.zip` 60,966 B · SHA-256 `18a8989c781f13fba086d6569b2b46abaea02a9e90446f8a4efd1cd829da853e`

**목표**　업무 호스트(Workflow 1.6.83 / Kernel 0.7.51)에서 새 Work 읽기 전용 화면이 "미지원"으로 막히지 않게 한다. 기존 Viewer 서비스·메뉴·메모는 그대로 둔다.

**지금 할 일**　Linux 담당자가 아래 §3의 읽기 전용 확인만 한다. 서비스 연결·운영 전환은 [설계 r0003](L1_VIEWER_COMMON_LINUX_MODULE_DESIGN_r0003_20261228_KST.md) §5 조건과 별도 승인 뒤다. 이 문서는 r0003을 대체하지 않고 §5.1의 1~3단계 결과를 기록한다.

## 1. 0.7.2에서 생긴 문제와 0.7.3의 처리

| 문제 | 영향 | 0.7.3 |
|---|---|---|
| 사전 검사가 1.6.78 / 0.7.49만 통과 | 업무 호스트(1.6.83 / 0.7.51)에서 새 Work 경로 503 unsupported | 지원 조합표에 1.6.83 / 0.7.51 추가. 섞인 조합과 표에 없는 버전은 계속 차단 |
| 새 화면이 `crypto.randomUUID` 사용 | 일반 http 사내 주소에서는 빈 화면 | `crypto.getRandomValues`로 교체. http·https 모두 동작 |
| 패키지의 `dist/index.html` 버전 표기 변경 | r0003 §6 "기존 메인 파일 해시 동일" 기준과 혼동 | 0.7.1과 바이트 동일로 복원 (SHA-256 `1c8324e2…830a`) |

## 2. 지원 조합표 근거

| Workflow | Kernel | 판정 | 근거 |
|---|---|---|---|
| 1.6.78 | 0.7.49 | 지원 (0.7.1부터) | 기존 기준 |
| 1.6.83 | 0.7.51 | 지원 (0.7.3 추가) | 공개 패키지 두 개를 그대로 올린 합성 원장 대조에서 목록·다음 페이지·검색·상세·권한 거부 응답이 1.6.78 / 0.7.49와 같음. `viewer_bridge.py`, `work_inspection.py`, `kernel.py`는 두 조합에서 동일 |
| 1.6.83 | 0.7.49 / 1.6.78 | 0.7.51 | 차단 | 대조하지 않은 섞인 조합 |

버전 하한으로 새 조합을 자동 허용하지 않는다. 새 쌍은 같은 대조를 통과한 뒤 다음 Viewer 버전에서만 추가한다.

## 3. Linux 담당자 읽기 전용 확인

1. Skill Updater로 0.7.3을 받고 설치 결과가 `STAGED`, `active: UNCHANGED`인지 본다. 관리 표식 없는 wikiui-live가 설치 대상 안에 있으면 `UNMANAGED_DEST`로 멈춘다. 이것은 정상이며 운영 폴더를 옮기지 않는다.
   job-list 0.4.56 결과가 `REGISTERED_DISABLED_CONFLICT`이면 정기 갱신은 Viewer를 설치하지 않는다. 이때는 0.7.3이 설치되지 않으므로 a와 b를 0으로 회신한다. 수동 설치나 활성화로 우회하지 않는다.
2. 서비스와 같은 Python 환경에서 `releases/0.7.3/integration/preflight.py`를 실행해 `combination.loaded`가 `["1.6.83","0.7.51"]`이고 status가 PASS인지 본다. 원장을 열지 않는다.
3. 회신은 숫자 한 줄: `08 abc k` · a=설치(1 STAGED / 2 UNMANAGED_DEST / 3 기타), b=preflight(1 PASS / 2 FAIL), c=로드 조합(1 1.6.83·0.7.51 / 2 1.6.78·0.7.49 / 3 기타). 0은 미확인.
   검산 k = (6×8 + a + 2b + 3c) % 11, 두 자리로 적는다. 예: 모두 미확인이면 `08 000 04`, 정상이면 `08 111 10`.

서비스 기동·재시작, 설정 변경, 메모·업무 데이터 열람, 새 Job은 하지 않는다.

## 4. 시험 기록과 미실행

- 실제 패키지 대조, 설치기 7가지(새 설치, 0.7.1·0.7.2에서 올리기, 재설치, 하향 차단, 충돌 중단, 변조 차단), 화면 회귀(jsdom) 10/10, 게시 스크립트 verify·bundle: PASS
- 실제 Chrome 회귀(http 원점, 메인 HTML 해시 포함), 게시 후 재다운로드 대조(RELEASE_VERIFIED, 자산 24개): PASS
- 업무 호스트 설치·preflight, 서비스 연결, 메모 보존, 실서비스 전환·복귀, 구현 독립 리뷰: NOT_RUN

## 5. 함께 볼 것

- job-list 0.4.56(Dec 29 00:15 KST)은 Skill Updater 설정에 Viewer를 등록하고, 운영 경로 충돌이 있으면 비활성으로 등록한다. 0.4.55의 Viewer 경계 조사가 아직 시작되지 않았다면 0.4.56이 그 조사를 대체한다.
- 새 화면 스크립트는 HTML 안에 있다. 서버 보안 정책이 인라인 스크립트를 막으면 이 경로에 한해 해시 허용을 따로 승인받는다.
