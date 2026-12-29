# Work 메뉴를 새 화면으로 전환하기 · 준비, 연습, 전환, 복귀

**r0002 · 2026-12-29 KST · L1-WORKSPACE-RAG-20261111-001 · 업무 GPT 및 Linux 실행 담당자용**

**이번 목표**　기존 Viewer 주소의 Work 메뉴를 누르면 새 Work 화면이 열리게 한다. Today, 메모, Knowledge와 기존 Work 주소는 그대로 둔다. 문제가 생기면 메뉴 연결만 되돌린다.

**지금 할 일**　단계 A의 읽기 전용 확인만 한다. 이 문서는 전환 승인이 아니다.

**r0001에서 바뀐 것**　[r0001](L1_VIEWER_LIVE_SWITCH_HANDOFF_r0001_20261229_KST.md)을 대체한다. 사용자 결정에 따라 **기존 Today 메모 데이터의 보존 확인을 전환 조건에서 뺐다.** 16a와 18b는 확인하지 않고 1로 적는다. 통과 숫자는 그대로다. 메모를 지우거나 옮기거나 고쳐도 된다는 뜻은 아니다.

| 단계 | 하는 일 | 시작 조건 | 회신 |
|---|---|---|---|
| A. 확인 (§3) | 메뉴와 실행 환경을 읽기 전용으로 확인 | 없음 | 16행, 15행 |
| B. 연습 (§4) | 시험 환경에서 기존 → 새 화면 → 기존 순서로 연습 | 16행 통과, 사용자의 "전환 연습 진행" | 17행 |
| C. 전환 (§5) | 운영 Work 메뉴의 연결 한 곳을 바꿈 | 15·17행 통과, 사용자의 "운영 전환 승인" | 18행 |

[실행 연결 r0003](L1_VIEWER_WORK_RUN_EVIDENCE_HANDOFF_r0003_20261229_KST.md) §6과 [분리 설계 r0003](L1_VIEWER_COMMON_LINUX_MODULE_DESIGN_r0003_20261228_KST.md) §5.2·5.3의 전환 조건을 실행 순서로 옮긴 문서다. 두 문서의 메모 저장·재조회 경로 확인은 사용자 결정으로 제외하고, 나머지 조건은 그대로 따른다.

**순서**　0.7.7로 전환을 마친 뒤 스킬을 업데이트한다(사용자 결정, 2026-12-29 KST). 18행을 회신하기 전에는 Viewer·Workflow·Kernel의 공용 설치본을 갱신하지 않는다. 그 뒤 새 Viewer로 바꾸는 방법은 §6에 있다.

## 1. 업무 GPT에 한 번 전달할 요청

```text
저장소 wonhwipark/L1Work · 브랜치 main
handoffs/L1_VIEWER_LIVE_SWITCH_HANDOFF_r0002_20261229_KST.md
Work L1-WORKSPACE-RAG-20261111-001. 이번 범위는 §3의 읽기 전용 확인까지다.
기존 09·10·13·14·15행과 분리 설계 §7의 04행 근거가 있으면 재사용하고 부족한 것만 확인한다.
기존 Today 메모 데이터의 보존 확인은 제외한다. 16a는 1로 적는다. 메모는 열거나 바꾸지 않는다.
업무 본문을 열지 않는다. 설치, 기동·재시작, 설정·메뉴 변경, 저장, 새 Job은 하지 않는다.
경로·주소·계정은 업무 환경에만 남기고 16행 한 줄과 15행 전체를 회신한다.
사용자가 "전환 연습 진행"이라고 하면 §4를, "운영 전환 승인"이라고 하면 §5를 수행한다.
막히면 우회하지 말고 멈춘 뒤 해당 자리에 2 또는 0을 적는다.
```

## 2. 전환 대상

버전은 **이 표에만** 적는다. 아래 절차는 "대상 버전"이라고만 쓴다.

| 구성 | 대상 버전 | SHA-256 |
|---|---|---|
| Viewer | 0.7.7 | `32062e5d00de058c9892310167062b75e87b79fb68916b65dea778c5f68bf17e` |
| Workflow | 1.6.85 | `e9c5b27a54e858c2f38ecadba06c1ffbd77cc07420bfaf9cc14c8e2ca73719b8` |
| Kernel | 0.7.52 | `c04183764296b94b76ab45f2ea5bac9b767ae29a6d2c01cab836f51c4139c40a` |
| 연결부 `viewer_run_link.py` | [0.7.7 인계 §3](L1_VIEWER_077_WORK_OVERVIEW_HANDOFF_r0001_20261229_KST.md) | `a513d2e0a5ad5b039c57d36e3fc628958c873adb2dffccc19ca7f607307dbdae` |
| 운영용 덧씌움 `work_live.py` | 이 문서 §7 | `28c29dde40332de397938d051bc2f1afeb7113b56fa32e93cb9bb06d577db36f` |

### 시험 연결부만으로 전환하면 안 되는 이유

격리 시험은 원장 사본으로 했다. 운영 원장에 그대로 붙이면 두 가지가 문제다. 둘 다 0.7.7 코드에서 확인했고, 첫 번째는 가상 업무로 재현했다.

1. **서비스를 켠 뒤 만든 업무의 상세가 안 열린다.** 분석 실행 기록이 없는 업무는 기동할 때 넘긴 목록에 있어야만 열린다. 새 업무는 그 목록에 없어 503이 난다.
2. **새 화면에서 Today와 Knowledge로 갈 링크가 없다.** 시험 연결부가 메뉴 링크를 넘기지 않는다.

`work_live.py`가 이 둘을 해결하고, 새 화면을 끄고 켜는 값(`enabled`)을 더한다. 시험을 통과한 연결부는 한 글자도 바꾸지 않으므로 10·14행 결과는 그대로 쓴다.

## 3. 단계 A · 읽기 전용 확인

| 회신 위치 | 확인할 것 | 1 | 2 |
|---|---|---|---|
| 16a | 제외(기존 메모 데이터 보존 확인) | 항상 1 | 쓰지 않음 |
| 16b | Work 메뉴가 여는 주소만 바꿀 수 있고, 기존 Work 주소는 그대로 열리는가 | 가능 | 불가 |
| 16c | 새 Work를 기존 서비스와 **다른 프로세스**로 띄우고, 기존과 같은 주소(프로토콜, 호스트, 포트) 아래의 새 경로로 연결할 수 있는가 | 가능 | 불가 |
| 16d | 새 프로세스의 계정이 운영 원장과 `analysis_runs`를 읽을 수 있고 쓸 수는 없는가 | 읽기만 가능 | 읽지 못하거나 쓸 수 있음 |
| 16e | 기존 Work에만 있는 기능(편집, 담당자·필터 등)을 새 화면의 기존 화면 링크로 계속 쓸 수 있는가 | 없거나 링크로 충분 | 전환하면 못 쓰는 기능이 있음 |

확인하지 못하면 0이다. 하나라도 1이 아니면 단계 B로 가지 않는다.

- **16c**　한 프로세스에는 Workflow와 Kernel을 한 버전씩만 불러올 수 있다. 기존 서비스가 다른 조합을 쓰므로 반드시 나눈다. 기존 서비스의 패키지는 갱신하지 않는다. 기존 주소, 프로토콜, 포트도 바꾸지 않는다.
- **16b·16c**　기존 메인 화면에서 Work가 내부 탭이면 그 항목 하나만 링크로 바꾸는 작업이 필요하다. 바꿀 줄과 되돌릴 줄을 미리 기록한다.

**15행도 숫자 전체를 보낸다.** 사용자는 0.7.7 화면을 수락할 수 있다고 했고 15e는 통과했다. 15a(설치), 15c(문서 링크), 15d(권한)는 숫자를 받지 못했다. **15a·15d가 1이 아니면 전환하지 않는다.** 15b의 3은 기록이 부족하다는 뜻이라 전환을 막지 않는다. 15c가 3이면 문서 링크 없이 전환한다.

## 4. 단계 B · 연습

운영 메뉴는 건드리지 않는다. 운영 메모 저장소도 연결하지 않는다.

1. **기준 B0 기록**　기존 메인 화면, 메뉴 설정, 연결 코드, 기동 방법의 사본과 해시를 남긴다. 되돌릴 때 쓸 원본이다.
2. **대상 버전 준비**　[별도 폴더 설치 절차](L1_VIEWER_073_SEPARATE_INSTALL_PROCEDURE_r0001_20261229_KST.md)를 §2의 파일명, 버전, 해시로 바꿔 따른다. 격리 시험에서 설치한 폴더가 해시까지 같으면 다시 설치하지 않는다. 자동 갱신 대상 폴더에서 직접 실행하지 않는다.
3. **연결**　새 프로세스에서 §7의 `make_live_app`을 새 경로에 붙인다. 원장은 운영 원장을 읽기 전용으로 연다.
4. **B0 → 새 화면 → B0**　메뉴 설정의 시험용 사본에서 Work 연결을 새 경로로 바꾸고, 확인하고, 되돌린다. 걸린 시간과 수동 단계를 적는다.

| 회신 위치 | 확인 | 통과 기준 |
|---|---|---|
| 17a | 운영 원장 읽기 | 기존 업무와 **프로세스를 켠 뒤 만들어진 업무**의 상세가 열린다. 이 계정의 원장 쓰기는 거부된다. 시험용 업무를 운영 원장에 새로 만들지 않는다 |
| 17b | 전환과 복귀 | B0 → 새 화면 → B0에 성공하고 되돌린 메뉴 설정의 해시가 B0와 같다 |
| 17c | 다른 메뉴 | 세 시점 모두 로그인, Today, Knowledge가 같게 열린다 |
| 17d | 권한 | 계정 두 개의 목록이 분리된다. 권한 없는 업무 403, 로그아웃 401, POST 405 |
| 17e | 속도 | 실제 업무 수에서 목록과 상세가 각각 3초 안에 열린다 |

17e가 느리면 `policy.work_ids`부터 본다. 상세 한 번에 11번 불린다. 한 요청 안에서도 권한 회수를 잡아야 하므로 요청 전체에 걸쳐 결과를 저장하지 말고, 함수 자체를 빠르게 한다. 화면은 15초가 지나면 조회를 포기한다.

## 5. 단계 C · 전환

업무 사용이 적은 시간에 한다. 되돌릴 담당자가 자리에 있어야 한다.

1. B0의 해시가 연습 때와 같은지 본다. 다르면 멈추고 B0를 다시 기록한다.
2. 새 프로세스를 켜고, 메뉴를 바꾸기 전에 새 경로를 직접 열어 목록과 상세를 확인한다.
3. **Work 메뉴 연결 한 곳만** 새 경로로 바꾼다. **새 탭으로 연다.** Today에 입력 중이던 내용이 화면 이동으로 사라지지 않게 하기 위해서다.
4. Today 안의 업무 링크는 기존 Work로 둔다. 기존 Work 주소와 서비스도 끄지 않는다.
5. 아래를 확인하고 18행을 회신한다.

| 회신 위치 | 확인 | 통과 기준 |
|---|---|---|
| 18a | Work 메뉴 | 새 화면이 열리고 머리글이 §2의 Viewer 버전이다. 검색 → 상세 → 뒤로 가기가 된다 |
| 18b | 제외(기존 메모 데이터 보존 확인) | 항상 1 |
| 18c | Today·Knowledge | 전과 같이 열리고 Today의 업무 링크는 기존 Work로 간다 |
| 18d | 권한 | 다른 계정의 업무가 보이지 않는다 |
| 18e | 유지 여부 | 1 새 화면 유지, 2 기존 화면으로 복귀함 |

### 복귀

**다른 사람의 자료가 보이면 1번부터 바로 한다.** 재설치하지 않는다.

1. `enabled`를 끈다. 새 주소를 열면 기존 Work로 넘어가고 새 조회는 503으로 닫힌다.
2. Work 메뉴 연결을 B0로 되돌리고 해시를 대조한다.
3. 새 프로세스만 멈춘다. 원장, 메모, 기존 서비스는 건드리지 않는다.

권한 오류나 Today·Knowledge 이상이면 바로 복귀한다. 상세 하나가 안 열리는 정도면 기존 Work로 그 업무를 열고 원인을 기록한다. 원인을 고치기 전에는 다시 전환하지 않는다.

## 6. 다음 버전으로 바꿀 때

후속 Viewer가 나와도 이 절차를 다시 쓰지 않는다. §2의 표만 바꾼다.

1. 새 버전을 **새 폴더, 새 프로세스**에 준비한다. 쓰던 버전은 켜 둔다.
2. 그 버전의 연결부 인계서에 있는 격리 시험을 통과한다. `make_app(kernel, policy, html_file, *, verified_empty, prefix)` 형식이 같으면 `work_live.py`는 그대로 쓴다. 다르면 멈추고 알린다.
3. 17a·17b·17d·17e만 다시 확인한다. 메뉴 구조가 그대로면 16행은 다시 하지 않는다.
4. 사용자 승인 뒤 새 Work 경로가 가리키는 프로세스만 바꾼다. 메뉴는 고치지 않는다. 문제가 있으면 직전 버전 프로세스로 되돌린다.

아직 전환 전이라면 §2를 바꾼 뒤 단계 B부터 이어서 한다.

## 7. 운영용 덧씌움 `work_live.py`

연결부와 같은 폴더에 저장한다. UTF-8, BOM 없음, LF, 마지막 줄바꿈 한 개 기준 **3196 bytes**, SHA-256은 §2와 같다.

```python
"""운영용 덧씌움. 시험을 통과한 연결부(viewer_run_link.py)를 고치지 않고 감싼다.

Viewer 버전과 무관하다. 연결부의 make_app 호출 형식이 같으면 그대로 쓴다.
읽기 전용이며 메뉴, 기존 Work, 메모, 원장을 바꾸지 않는다.
"""
import json
import re
from pathlib import Path
from urllib.parse import parse_qs

NAMES = ("Knowledge", "Recovery", "Source Map", "Viewer", "Files", "Today")
PATH = re.compile(r"/[a-zA-Z0-9_-]+(?:/[a-zA-Z0-9_-]+)*/?")


def make_live_app(make_app, kernel, policy, html_file, *, ledger_root, prefix, old_work, enabled, menu_links):
    """ledger_root: 운영 원장의 실제 경로. kernel이 연 경로와 같아야 한다.
    prefix: 새 Work 주소(/로 끝남). old_work: 그대로 남겨 두는 기존 Work 주소.
    enabled(): 정확히 True일 때만 새 화면을 연다. 끄면 기존 Work로 보낸다.
    menu_links(user): 이 사용자에게 허용한 기존 메뉴 {"Today": "/경로"}.
    """
    root = Path(ledger_root).resolve(strict=True)
    runs = root / "analysis_runs"
    # 원장 경로가 틀리면 빈 목록이 정상처럼 보인다. 기동할 때 막는다.
    if Path(kernel.storage.root) != root or runs.is_symlink() or not any(runs.glob("*.json")):
        raise ValueError("live ledger not confirmed")
    if not PATH.fullmatch(old_work) or old_work.rstrip("/") == prefix.rstrip("/"):
        raise ValueError("old Work must keep its own path")

    def build(empty=()):
        return make_app(kernel, policy, html_file, verified_empty=empty, prefix=prefix)

    base = build()

    def app(env, start_response):
        path = env.get("PATH_INFO", "")
        if enabled() is not True:
            page = path == prefix and env.get("REQUEST_METHOD") == "GET"
            start_response("302 Found" if page else "503 -", [
                ("Cache-Control", "private, no-store, max-age=0"), ("Content-Length", "0"),
                *([("Location", old_work)] if page else [])])
            return [b""]
        if path == prefix + "api/detail":
            # 사본이 아니라 원본을 읽으므로, 파일이 없으면 실제로 실행 기록이 없는 업무다.
            # 읽기 실패, 손상, 이력만 남은 경우는 연결부가 계속 닫는다.
            wid = parse_qs(env.get("QUERY_STRING", "")[:1024]).get("work_id", [""])[0]
            return build({wid})(env, start_response)
        if path != prefix + "api/works":
            return base(env, start_response)
        head = []
        body = b"".join(base(env, lambda status, headers: head.append((status, headers))))
        status, headers = head[0]
        if status.startswith("200"):
            data = json.loads(body)
            links = menu_links(policy.user(env))
            data["viewer_links"] = {k: v for k, v in links.items()
                                    if k in NAMES and isinstance(v, str) and PATH.fullmatch(v)}
            body = json.dumps(data, ensure_ascii=False).encode()
            headers = [h for h in headers if h[0] != "Content-Length"] + [("Content-Length", str(len(body)))]
        start_response(status, headers)
        return [body]
    return app
```

| 넣을 값 | 내용 |
|---|---|
| `make_app`, `kernel`, `policy`, `html_file` | 격리 시험에서 쓴 것과 같다. `kernel`만 운영 원장으로 연다 |
| `ledger_root` | 운영 원장의 실제 경로. 틀리거나 실행 기록이 하나도 없으면 기동하지 않는다. 기동하지 않는다고 파일을 만들어 넣지 않는다 |
| `prefix` | 새 Work 경로. `/`로 끝난다. 기존 Work 주소를 쓰지 않는다 |
| `old_work` | 기존 Work 경로 |
| `enabled` | 요청마다 불린다. 재시작 없이 바꿀 수 있는 서버 설정을 읽는다. 읽지 못하면 `False`를 돌려준다 |
| `menu_links(user)` | 그 사용자에게 허용한 메뉴만. 기존 화면으로 가는 링크는 이름을 `Viewer`로 넣는다 |

HTML과 API의 접속 기록에서 쿼리 문자열을 빼고, 로그아웃할 때 `window.L1Workspace.clear()`를 부르는 기존 규칙은 그대로 지킨다.

## 8. 숫자 한 줄 회신

`행번호 abcde 검산` 형식이다. 검산은 `(6 × 행번호 + a + 2b + 3c + 4d + 5e) % 11`을 두 자리로 적는다. 1은 통과, 2는 실패, 0은 미확인 또는 미실행이다. 제외한 16a와 18b는 항상 1이다.

| 행 | 단계 | 모두 미확인 | 모두 통과 |
|---|---|---|---|
| 16 | A 확인 | `16 10000 09` | `16 11111 01` |
| 17 | B 연습 | `17 00000 03` | `17 11111 07` |
| 18 | C 전환 | `18 01000 00` | `18 11111 02` |

회신에 경로, 주소, 계정, 업무 ID, 메모 내용, 오류 원문을 넣지 않는다.

## 9. 확인한 것과 하지 못한 것

- **PASS · 가상 업무**　`work_live.py`를 Viewer 0.7.7(1.6.85/0.7.52)과 0.7.5(1.6.84/0.7.52)에 같은 파일 그대로 붙여 시험했다. 기동 뒤 만든 업무의 상세, 메뉴 링크, 손상된 실행 기록과 이력만 남은 업무의 차단, 권한 없음 403, 로그아웃 401, POST 405, 재시작 없는 끄기와 켜기, 잘못된 원장 경로의 기동 거부, 조회 전후 원장 해시 동일을 확인했다. 다른 프로세스가 0.5초마다 원장에 쓰는 동안에도 조회와 쓰기가 모두 정상이었다.
- **제외**　기존 Today 메모 데이터의 보존 확인. 확인하지 않았으므로 보존을 보장하지 않는다.
- **NOT_RUN**　사내 환경 전체, 실제 메뉴, 실제 업무 수에서의 속도, 새 화면에서 메뉴 링크를 누르는 브라우저 시험, 독립 리뷰, 전환 연습, 운영 전환.
