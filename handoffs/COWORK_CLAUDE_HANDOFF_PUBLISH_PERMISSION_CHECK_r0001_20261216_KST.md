# CoWork 대화형 Claude Code — L1Work 인계서 게시 권한 검증

- r0001 · 2026-12-16 KST · **검증 근거 문서(시험 게시)**. 업무용 최신 인계서가 아니며 `handoffs/current-index.json`에 등록하지 않는다. 업무 GPT·Agent가 이 문서로 작업을 시작하지 않는다.
- 작성: CoWork 대화형 Claude Code(사외 Windows). 사용자가 이번 요청에서 실제 MD 작성·게시 시험을 승인했다.
- 근거 규칙: CoWork-Skill-Collab `AGENTS.md`의 "승인된 업무 인계서 직접 게시 위임 — 현행 공통 규칙 (2026-12-16 KST)", `CLAUDE.md`의 "업무 인계서 직접 게시", 통합 아키텍처 r0007.
- 이 문서의 한계: 게시 commit·원격 SHA-256은 문서 자신의 본문에 넣을 수 없다. 게시 후 값은 CoWork `COWORK-SKILL-DISCOVERY-20261112-001/CURRENT.md`의 2026-12-16 항목에 기록한다.

## 1. 확인한 규칙

| 항목 | 확인 내용 |
|---|---|
| 위임 대상 | 설계 GPT와 CoWork 대화형 Claude Code. 자동 독립 리뷰어에는 부여하지 않는다 |
| 허용 경로 | PUBLIC `wonhwipark/L1Work` `main`의 `handoffs/` 신규·개정 MD, `handoffs/current-index.json`, `handoffs/README.md` 관리 영역 |
| 제외 | ZIP·Release, 루트 바이너리, scripts, Actions, 정책·인증 변경, Job·설치·LIVE, 사내 Git 쓰기, 신규 독립 리뷰·READY |
| 게시 방식 | main 직접 게시, 강제 push 금지, 최신 HEAD와 파일 blob 대조, 기존 `scripts/build_handoff_current_index.py` 재사용(수정 금지) |
| 공개 보호 | 사내 모델·저장소·경로 식별자, 토큰, 제한 자료 금지. 비민감 요약만 허용 |
| 실패 시 | NOT_POSTED/BLOCKED로 기록. 신규 토큰·권한 확대·보호 우회 금지 |
| 아키텍처 | r0007. CoWork 정본·CoWork knowledge 사본·L1Work 사본이 같은 Git blob(`e69306b4811026bbfcd0a92577253e7d78ab68bf`), SHA-256 `f18864ebf77659e1169f9f876bfa02b5217aba7d10cfdc1eb510d3eb7d086366`로 일치했다 |

## 2. 실제 인증·권한 확인 (비밀값 미노출)

| 확인 | 결과 |
|---|---|
| 인증 주체 | GitHub 소유 계정으로 로그인한 기존 CLI 인증(OS 키링). 사용한 범위: `repo`, `workflow`, `gist`, `read:org`. 신규 토큰·권한 변경 없음 |
| L1Work 가시성·기본 브랜치 | public · `main` · 보관 아님 |
| 저장소 권한 | `admin`, `push`: true |
| `main` 보호 | 브랜치 보호·규칙 세트 없음. 직접 commit 가능 |
| 경로 제한 | 기술적 경로 제한 없음. 허용 경로는 운영 규칙(정책상 허용목록)이다 |
| 대상 경로 충돌 | 게시 전 `handoffs/` 대상 파일 없음(404), 기존 파일 덮어쓰기 없음 |
| 게시 전 L1Work HEAD | `8ee4938e3b84c2c091eb7d5aebeacb7f9fa8921a` |

## 3. 인덱스 관련 관찰 (읽기만 수행)

- `handoffs/*.md`가 main에 push되면 Actions가 `handoffs/README.md`와 `docs/cowork-dashboard/handoffs.json`을 갱신하고 `github-actions[bot]` 이름으로 별도 commit을 올린다. 스크립트·워크플로는 변경하지 않았다.
- 이 문서는 `current-index.json`에 등록하지 않으므로 README의 "정본 미분류" 목록에만 나타난다. 이것은 최신 인계서 지정이 아니다.
- `current-index.json`의 실제 갱신 시험은 다음 정식 인계서 게시 때 수행한다.

## 4. 검증하지 않은 것

- 다른 PC·세션의 Claude Code 인증은 확인하지 않았다. 이 결과는 이번 세션의 인증에 한한다.
- 승인되지 않은 경로에 대한 쓰기 거부는 기술적으로 막히지 않는다(정책상 금지).
- 인덱스 등록, 스킬 ZIP·Release 게시, Job 실행, 사내 호스트 동작은 범위 밖이며 수행하지 않았다.
- 자동 독립 리뷰 세션이 이 규칙을 로딩하는지는 확인하지 않았다.
