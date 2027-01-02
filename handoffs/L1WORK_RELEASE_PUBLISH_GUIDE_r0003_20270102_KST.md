# L1Work 스킬 Release 게시 가이드 r0003 · 2027-01-02

대상 저장소는 `wonhwipark/L1Work`이고, 어느 프로젝트의 Claude든 이 문서만 보고 게시할 수 있다. **r0001과 r0002를 대체한다.** r0002의 "Claude는 Release를 만들지 않는다"와 "Actions를 쓰지 않는다"는 폐기한다.

## 0. 원칙

- **사용자가 게시를 승인하면 Claude가 Release까지 직접 만든다.** 사용자에게 파일을 내려받아 올려 달라고 하지 않는다.
- 작업 브랜치에 `release-request/`를 push하면 GitHub Actions가 검사하고 Release를 만든다. 이것이 정식 게시 방법이다. 작업 환경에서 Release 생성 API가 거부되어도 이 방법에는 필요 없다.
- **승인은 게시할 때마다 받는다.** "게시해줘"라는 요청이나 게시 카드의 선택이 승인이다. 승인은 그때 말한 스킬과 버전에만 해당한다. 게시된 버전은 skill-updater 사용자에게 자동으로 배포되므로, 승인 전에는 `release-request/`를 push하지 않는다.
- `RELEASE_VERIFIED`를 확인한 뒤에만 "게시했다"고 말한다.

## 1. 패키지 조건

| 항목 | 조건 |
|---|---|
| 파일명 | `<skill>_v<M>_<m>_<p>_<MMDD>.zip` (예: `l1-cleanup_v0_13_14_0102.zip`) |
| 버전 | `VERSION`, `.skill-release.json`, `skillsilent/manifest.json`, `skillsilent/contract.json` 중 있는 파일의 `version`과 `skill_version`이 모두 같다 |
| 채널 | `.skill-release.json`이 있으면 `channel`은 `stable` |
| 해시 목록 | `PACKAGE_CONTENTS.sha256` 또는 `MANIFEST_SHA256.json`이 있으면 자신을 뺀 모든 파일과 일치한다 |
| 버전 순서 | 게시본보다 높다. 같은 버전으로 내용을 바꿔 올리지 않는다 |
| 내용 | 공개 저장소이므로 사내 경로, 계정, 토큰, 코드, 로그를 넣지 않는다 |

새 스킬 추가와 스킬 삭제는 이 방법으로 할 수 없다.

## 2. 게시 순서 (Claude)

1. 최신 `main`을 작업 브랜치에 반영한다. 브랜치 이름은 `claude/...` 또는 `release/...`여야 한다. `main`에는 게시 워크플로(`.github/workflows/publish-request.yml`)와 스크립트(`scripts/publish_release.py`)가 이미 있으므로 새로 만들지 않는다.
2. `release-request/`에 새 ZIP과 `request.json`만 둔다. 이전 게시의 ZIP이 남아 있으면 지운다.

```json
{
  "tag": "public-skills-20270102-l1-cleanup-01314",
  "title": "L1 Skills · l1-cleanup 0.13.14",
  "notes": "변경 내용 한두 문장. 확인하지 않은 항목은 NOT_RUN으로 적는다.",
  "updates": [
    {"skill": "l1-cleanup", "version": "0.13.14", "from": "0.13.13",
     "zip": "l1-cleanup_v0_13_14_0102.zip", "sha256": "<sha256sum 값 64자리>"}
  ]
}
```

   `from`은 지금 게시된 버전이다. 여러 스킬은 `updates`에 나란히 적으면 한 Release로 나간다.

3. push 전에 검사한다. `VERIFIED`가 나와야 한다.

```sh
pip install pytest==8.4.2 PyYAML==6.0.2
python3 scripts/publish_release.py verify release-request
```

4. 사용자의 승인을 확인한 뒤 `release-request/`를 commit하고 작업 브랜치에 push한다. 이 push로 게시가 시작된다.
5. Actions 결과를 확인한다. 시험이 많은 스킬은 8분쯤 걸린다.

```sh
gh api 'repos/wonhwipark/L1Work/actions/runs?branch=<브랜치>&per_page=3' --jq '.workflow_runs[]|[.id,.name,.status,.conclusion]|@tsv'
gh api repos/wonhwipark/L1Work/actions/runs/<run id>/jobs --jq '.jobs[]|[.id,.name,.conclusion]|@tsv'
gh api repos/wonhwipark/L1Work/actions/jobs/<job id>/logs | grep -E 'TESTS|VERIFIED|STOP'
python3 scripts/publish_release.py confirm release-request
```

6. `RELEASE_VERIFIED <주소>`가 나오면 그 주소를 사용자에게 알린다. 게시에 쓴 `release-request/`는 `main`에 병합하지 않는다.

## 3. 막혔을 때

| 상황 | 대처 |
|---|---|
| push했는데 Actions가 시작되지 않음 | 브랜치에 `publish-request.yml`이 있는지, 이름이 `claude/` 또는 `release/`로 시작하는지 확인한다. 없으면 최신 `main`을 반영하고 `request.json`을 고쳐 다시 push한다 |
| Release 생성 API가 거부됨 | 정상이다. §2의 push 방법을 쓴다 |
| Claude의 권한 검사가 push를 막음 | 검사를 우회하지 않는다. 막힌 단계와 대상(스킬, 버전, 브랜치)을 사용자에게 알리고 승인을 받아 다시 한다 |
| push 자체를 할 수 없음 | 사용자에게 알린다. 사용자가 원할 때만 §4로 간다 |
| `... moved to ... since this was built` | 그사이 다른 창이 게시했다. 새 게시본 위에 패키지를 다시 만든다 |
| `... is not newer than published ...` | 이미 게시됐거나 버전이 낮다. 버전을 올린다 |
| `version mismatch ...` | 표시된 파일의 버전을 맞추고 해시 목록을 다시 만든다 |
| `does not list exactly the files`, `digest mismatch` | 해시 목록을 다시 만든다. `__pycache__`는 넣지 않는다 |
| `sha256 mismatch` | `request.json`의 해시를 갱신한다 |
| `new test failures` | 이번 버전이 만든 실패다. 고친 뒤 다시 한다. 검사를 끄거나 시험을 지우지 않는다 |
| `tag exists`, `release or draft exists` | 새 tag를 쓴다. 남은 draft를 지우려면 먼저 사용자에게 묻는다 |
| `Latest changed while preparing` | 다른 게시가 끼어들었다. 새 Latest를 확인하고 새 tag로 다시 한다 |
| 실행이 `cancelled` | 여러 게시가 겹쳐 대기 중이던 것이 취소됐다. Latest를 확인하고 다시 push한다 |

## 4. 예비 방법: 사용자가 올리기

사용자가 직접 올리겠다고 할 때만 쓴다.

```sh
python3 scripts/publish_release.py bundle release-request bundle-out
```

`BUNDLE_READY files=N`과 함께 나온 tag, title, notes와 `bundle-out`의 파일을 전달한다. 사용자는 Releases의 **Draft a new release**에서 파일 N개를 모두 첨부하고 *Set as the latest release*로 게시한다. 게시 후 Claude가 `confirm`을 실행한다.
