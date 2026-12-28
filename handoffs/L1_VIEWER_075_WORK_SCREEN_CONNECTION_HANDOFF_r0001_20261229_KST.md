# 새 Work 화면(Viewer 0.7.5) 연결 인계 · 연결 절차, 권한 설정, 복귀 방법

**r0001 · 2026-12-29 KST · L1-WORKSPACE-RAG-20261111-001 · 업무 GPT용**

**목표**　업무 상세 맨 위에서 최종안과 1·2·3차 시도를 바로 읽을 수 있는 새 Work 화면을, 지금 쓰는 화면을 건드리지 않고 **시험 담당자만 여는 별도 주소**에 연결한다.

**지금 할 일**　§2 읽기 전용 확인만 한다. §3~5의 격리 시험은 사용자가 “격리 시험 진행”이라고 승인한 뒤에 한다. 이 문서 게시는 설치·연결·운영 전환 승인이 아니다.

| 단계 | 하는 일 | 필요한 승인 |
|---|---|---|
| A. 확인 (§2) | 연결 조건 다섯 가지를 읽기 전용으로 확인하고 숫자 한 줄 회신 | 없음 |
| B. 격리 시험 (§3~5) | 별도 폴더 설치, 별도 주소 연결, 권한 시험, 복귀 연습 | 사용자의 “격리 시험 진행” |
| C. 기존 메뉴 전환 | 이 문서 범위 밖. [설계 r0003](L1_VIEWER_COMMON_LINUX_MODULE_DESIGN_r0003_20261228_KST.md) §5.2·5.3 조건을 모두 갖춘 뒤 진행 | 별도 승인 |

메모 저장 경로와 운영 폴더 겹침이 아직 확인되지 않았으므로 C는 계속 보류한다. 이 문서는 설계 r0003을 대체하지 않는다.

## 1. 업무 GPT에 한 번 전달할 요청

```text
wonhwipark/L1Work, branch main
handoffs/L1_VIEWER_075_WORK_SCREEN_CONNECTION_HANDOFF_r0001_20261229_KST.md
기존 실행 결과와 영수증을 먼저 대조하고 §2만 읽기 전용으로 수행한다.
설치, 기동·재시작, 설정 변경, 메모·업무 데이터 열람, 새 Job은 하지 않는다.
경로·계정·코드는 업무 환경에만 남기고 §6의 09행 숫자 한 줄만 회신한다.
사용자가 "격리 시험 진행"이라고 승인하면 §3~5를 순서대로 수행하고 10행을 회신한다.
막히면 우회하지 말고 멈춘 뒤 해당 자리에 2 또는 0을 적는다.
```

## 2. 단계 A · 읽기 전용 확인

| 자리 | 확인할 것 | 1 | 2 |
|---|---|---|---|
| a | 운영 폴더 밖에 별도 폴더와 별도 Python 실행 환경을 둘 수 있는가 | 가능 | 불가 |
| b | 서버가 요청마다 로그인 사용자와 볼 수 있는 업무 목록을 다시 확인할 수 있는가 | 가능 | 불가 |
| c | 기존 메인 화면 파일을 고치지 않고 별도 주소 하나를 추가할 수 있는가 | 가능 | 불가 |
| d | 업무 단위가 아니라 근거·이벤트 ID 하나하나의 열람 권한을 판단할 수 있는가 | 가능 | 업무 단위만 가능 |
| e | 업무마다 서버가 확인한 실행 ID(run_id)를 얻을 곳이 있는가 | 있음 | 없음 |

- 확인하지 못하면 0을 적는다. a~c 중 하나라도 1이 아니면 단계 B로 가지 않는다.
- d가 2이면 비교표를 끈 채로 시험할 수 있다(§4의 `show_attempts = False`). 업무 단위 권한을 근거 권한으로 간주하지 않는다.
- e가 2이면 목록은 열리지만 상세는 “실행 ID 또는 개정 연결을 확인해 주세요”로 막힌다. 임의의 값을 넣지 않는다. 전에 보고된 “상세 전체 근거 누락”의 원인 후보이므로 함께 본다.
- **기존 서비스가 Workflow·Kernel을 어디서 읽는지도 확인한다.** 공용 설치 폴더에서 직접 읽는다면 그 두 스킬을 갱신할 때 기존 Work 화면도 영향을 받는다. 단계 B는 별도 폴더의 사본만 쓰므로 공용 설치본을 갱신할 필요가 없다.

## 3. 단계 B · 설치와 사전 검사

세 패키지는 이 조합만 쓴다. 섞인 조합은 새 화면이 스스로 닫힌다.

| 패키지 | SHA-256 |
|---|---|
| [Viewer 0.7.5](https://github.com/wonhwipark/L1Work/releases/download/public-skills-20261229-viewer-075/l1-workspace-viewer_v0_7_5_1229.zip) | `b590515d3d4aaab544aa3872f8360616518b3bb785b1611dd8be79a741bcd7d8` |
| [Workflow 1.6.84](https://github.com/wonhwipark/L1Work/releases/download/public-skills-20261229-workflow-1684/l1-fix-workflow_v1_6_84_1229.zip) | `2884002f640e2528d2dd7e3c85e52bcfaa94b011760e70ae04c74178dfbb3bce` |
| [Kernel 0.7.52](https://github.com/wonhwipark/L1Work/releases/download/public-skills-20261229-workflow-1684/work-ledger-kernel_v0_7_52_1229.zip) | `c04183764296b94b76ab45f2ea5bac9b767ae29a6d2c01cab836f51c4139c40a` |

1. Viewer는 [별도 폴더 설치 절차](L1_VIEWER_073_SEPARATE_INSTALL_PROCEDURE_r0001_20261229_KST.md) §1~5를 그대로 따른다. 파일명, 버전, SHA-256만 위 0.7.5 값으로 바꾼다. 결과가 `STAGED`, `active: UNCHANGED`여야 한다.
2. Workflow와 Kernel은 시험 폴더에 압축만 푼다. **서로 다른 빈 폴더**에 푼다. Kernel ZIP은 최상위 폴더 없이 풀린다.
3. 시험 서버를 실행할 **서비스 계정으로** 사전 검사를 한다. 그 계정이 파일을 읽지 못하면 버전이 맞아도 실패한다.

```sh
# ~/viewer-test 는 예시 경로
T=~/viewer-test
export PYTHONPATH=$T/stage/l1-workspace-viewer/releases/0.7.5/integration:$T/workflow/l1-fix-workflow:$T/kernel
python3 -B $T/stage/l1-workspace-viewer/releases/0.7.5/integration/preflight.py
```

`status`가 `PASS`이고 `combination.loaded`가 `["1.6.84", "0.7.52"]`이면 다음으로 간다. 이 검사는 원장을 열지 않는다.

4. 시험용 원장은 승인된 시험 자료의 **읽기 전용 사본**을 쓴다. 서비스 계정에 쓰기 권한을 주지 않는다. 운영 원장과 메모 저장소는 연결하지 않는다.

## 4. 단계 B · 주소 연결과 권한 설정

### 4.1 지킬 것

- 별도 주소는 `/work-test/`처럼 **끝에 `/`** 를 붙인다. 그 아래 `api/works`, `api/detail`의 GET만 연결하고 나머지는 거부한다.
- 웹에 내보내는 파일은 `releases/0.7.5/dist/work/index.html` 하나다. `integration` 폴더, 설정, 원장은 웹 공개 대상에서 뺀다.
- 권한 값은 서버가 요청마다 만든다. 브라우저가 보낸 값을 권한으로 쓰지 않는다.
- HTML과 API 모두 `private, no-store`로 보내고, 검색어가 남지 않도록 쿼리 문자열을 접속 기록에서 뺀다.
- 서버 보안 정책이 HTML 안의 스크립트를 막으면 이 주소에 한해 해시 허용을 따로 승인받는다. 정책 전체를 풀지 않는다.
- 기존 메인 화면, Today, 메뉴에는 링크를 넣지 않는다.

### 4.2 서버가 채울 권한 값

| 값 | 넣을 것 | 틀리면 보이는 모습 |
|---|---|---|
| `scope` | 로그인 세션과 권한 범위를 나타내는 불투명 문자열. 계정·권한이 바뀌면 새 값 | 바뀌지 않으면 권한 변경 전 화면이 이어질 수 있다 |
| `work_ids` | 이 사용자가 볼 수 있는 업무 ID 전체 | 빠진 업무는 상세가 403 |
| `revision` | `kernel.work_read_revision(work_id)["revision"]` | 상세가 409 또는 연결 확인 안내 |
| `run_id` | §2 e에서 확인한 실행 ID | 상세가 막힘 |
| `event_ids`, `evidence_ids` | 기존 정책으로 확인한 ID | 빠진 근거는 표시되지 않음 |
| `fields`의 `"attempts"` | 최종안과 시도 비교표를 켤 때만 추가 | 없으면 비교표 없이 기존 상세만 표시 |
| `attempt_sources` | `attempt_read.source_ids()`가 준 후보 중 **하나씩 권한을 확인한 ID만** | 빠진 근거의 시도는 숨고 “일부” 표시. 채택 근거가 빠지면 최종안을 확인할 수 없다고 표시 |

후보 목록 전체를 확인 없이 `attempt_sources`에 넣지 않는다. 다른 실행에서 나온 시도도 후보에 들어 있기 때문이다.

### 4.3 연결 예시

기존 서버에 맞춰 옮겨 쓴다. `policy`는 기존 로그인·권한 기능을 감싼 객체이며 업무 환경에서 만든다. 필요한 기능은 `user`, `scope`, `work_ids`, `can_read`, `run_id`, `event_ids`, `evidence_ids`, `show_attempts` 여덟 개다. `can_read`는 판단할 수 없으면 `False`를 돌려준다.

```python
"""격리 시험 전용 연결 예시. 서비스 기동·로그인·권한 판단은 기존 서버가 맡는다."""
from pathlib import Path
import attempt_read, boundary   # releases/0.7.5/integration

def make_app(kernel, policy, html_file, prefix="/work-test/"):
    mount, page = boundary.IsolatedWork(kernel), Path(html_file).read_bytes()

    def app(environ, start_response):
        def send(code, headers, body):
            start_response(f"{code} -", [*headers, ("Content-Length", str(len(body)))])
            return [body]
        plain = [("Content-Type", "text/plain; charset=utf-8"), ("Cache-Control", "private, no-store")]
        user, path = policy.user(environ), environ.get("PATH_INFO", "")
        if user is None:
            return send(401, plain, b"login required")
        if environ["REQUEST_METHOD"] != "GET":
            return send(405, [*plain, ("Allow", "GET")], b"read only")
        if path == prefix:
            return send(200, [("Content-Type", "text/html; charset=utf-8"),
                              ("Cache-Control", "private, no-store"), ("Vary", "Cookie, Authorization")], page)
        if path not in (prefix + "api/works", prefix + "api/detail"):
            return send(404, plain, b"not found")
        candidates = {}                       # 이 요청 안에서만 재사용

        def inventory_access():
            return {"allowed": True, "scope": policy.scope(user), "complete": True,
                    "work_ids": sorted(policy.work_ids(user)),
                    "fields": ["title", "state", "updated_at"]}

        def work_access(work_id):             # 호출될 때마다 권한을 다시 확인한다
            if work_id not in policy.work_ids(user):
                return {"allowed": False}
            ok = lambda source: policy.can_read(user, work_id, source)
            grant = {"allowed": True, "complete": True, "scope": policy.scope(user), "work_id": work_id,
                     "revision": kernel.work_read_revision(work_id)["revision"],
                     "run_id": policy.run_id(user, work_id),
                     "fields": ["title", "stage", "next", "blocker", "finding", "event_text"],
                     "event_ids": [i for i in policy.event_ids(work_id) if ok(i)],
                     "evidence_ids": [i for i in policy.evidence_ids(work_id) if ok(i)]}
            if policy.show_attempts:          # False이면 비교표만 꺼진다
                if work_id not in candidates:
                    candidates[work_id] = attempt_read.source_ids(kernel, work_id)
                grant["fields"].append("attempts")
                grant["attempt_sources"] = [i for i in candidates[work_id] if ok(i)]
            return grant

        code, headers, body = mount.read(inventory_access, work_access, method="GET",
            resource=path.rsplit("/", 1)[1], query_string=environ.get("QUERY_STRING", ""))
        return send(code, list(headers), body)
    return app
```

기동할 때 `kernel = WorkLedgerKernel(원장_경로)`를 한 번 만들고 `make_app(kernel, policy, html_file)`을 별도 주소에 붙인다. **원장 경로가 틀려도 오류 없이 빈 목록과 “일부 조회”가 나온다.** 목록이 비어 있으면 권한보다 경로를 먼저 확인한다. 같은 탭에서 로그아웃하면 `window.L1Workspace.clear()`를 부른다. 다른 탭은 다음 조회에서 401을 받으면 내용이 지워진다.

### 4.4 확인할 것

| 시험 | 통과 기준 |
|---|---|
| 화면 | 머리글에 Viewer 0.7.5. 목록 → 상세 → 뒤로 가기 성공 |
| 최종안 | 시도가 3회 이상인 업무 한 건을 열어 30초 안에 최종안, 앞선 실패 이유, 남은 일을 답할 수 있음. 같은 업무의 README 첫 화면과 내용이 같음 |
| 다른 계정 | 권한 없는 업무의 목록 노출 0건, 상세 직접 요청 403 |
| 권한 회수·로그아웃 | 다음 조회에서 403 또는 401, 화면 내용이 지워짐 |
| 일부 근거 제외 | 근거 ID 하나를 빼면 그 시도만 사라지고 “일부”로 표시 |
| 쓰기 차단 | POST 405. 시험 전후 원장 파일 해시 동일 |
| 기존 화면 | 메인 화면 파일 해시와 메뉴 변화 0건 |

## 5. 복귀 방법

되돌릴 때 이전 버전을 다시 설치하지 않는다. 범위가 작은 것부터 쓰되 **다른 사람의 자료가 보이면 바로 2번을 한다.**

1. **비교표만 문제**　`show_attempts`를 `False`로 바꾼다. 새 화면은 남고 비교표만 사라진다.
2. **새 화면이 문제**　`/work-test/` 연결을 끊는다. 기존 주소와 메뉴는 원래 연결된 적이 없으므로 그대로다.
3. **시험 종료**　시험 서버 프로세스를 멈춘다. 다른 프로세스는 멈추지 않는다.
4. **정리**　결과를 기록한 뒤 이번에 만든 시험 폴더만 지운다. 기존 폴더, 메모, 원장, 이전 Viewer는 지우지 않는다.

합격으로 적기 전에 2번을 실제로 한 번 해 본다. 끊은 뒤 새 주소는 404, 기존 화면은 전과 같아야 한다. 다시 연결해 상세가 열리는지까지 본다. 복귀에 실패하면 시험을 멈추고 10행 e에 2를 적는다.

## 6. 회신 · 숫자 한 줄

행 번호, 답 다섯 자리, 검산 두 자리를 적는다. 0은 미확인이다. 검산은 `(6*행번호 + a + 2b + 3c + 4d + 5e) % 11`이다.

| 행 | a | b | c | d | e | 모두 미확인 | 모두 정상 |
|---|---|---|---|---|---|---|---|
| 09 · 단계 A | 별도 폴더·환경 | 요청별 사용자 확인 | 별도 주소 추가 | 근거별 권한 | 실행 ID | `09 00000 10` | `09 11111 03` |
| 10 · 단계 B | 설치·사전 검사 | 목록·상세 | 최종안·시도 표 | 권한·쓰기 차단 | 복귀 연습 | `10 00000 05` | `10 11111 09` |

09행은 §2 표의 1·2를 쓴다. 10행은 1 정상, 2 실패다. 10행 c만 3을 쓸 수 있으며 비교표를 끄고 시험했다는 뜻이다. 회신에 경로, 계정, 업무 ID, 오류 원문을 넣지 않는다.

## 7. 확인한 것과 하지 못한 것

- **PASS · 공개 환경의 가상 자료**　§4.3 코드를 게시된 세 패키지에 그대로 붙여 실제 HTTP로 시험했다. 권한 없는 일반 계정과 읽기 전용 원장에서 목록·상세·비교표 표시, 다른 계정 403, 권한 회수 403, 로그아웃 401 뒤 화면 지움, POST 405, 근거 하나 제외, 비교표 끄기, 연결 해제와 재연결을 확인했다. 시험 전후 원장 해시가 같았다.
- **PASS · 다른 조합**　1.6.83/0.7.51은 비교표 없이 상세만 열리고, 1.6.84/0.7.51처럼 섞이면 새 주소만 503으로 닫히며 기존 주소는 열렸다.
- **NOT_RUN**　사내 설치, 실제 로그인·권한 기능 연결, 실제 업무 자료, 실제 사용자 30초 확인, 사내 복귀 연습, 독립 리뷰, 운영 전환.
