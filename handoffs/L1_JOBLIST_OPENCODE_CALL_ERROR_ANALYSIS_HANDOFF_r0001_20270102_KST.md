# job-list 모델 호출 오류 원인 분석 인계서 r0001

> 이 문서는 [r0002](L1_JOBLIST_OPENCODE_CALL_ERROR_DEBUG_HANDOFF_r0002_20270102_KST.md)로 대체됐다. 진단뿐 아니라 수정과 재시험까지 담은 r0002를 쓴다.

작성 2027-01-02 (한국 시간) · 대상 업무 GPT · job-list 0.4.80, 0.4.81

## 1. 요청

job-list 0.4.80과 0.4.81은 분석 자료까지는 이어받았지만, 모델을 부르는 단계가 모두 오류로 끝나 리포트를 만들지 못했다. **왜 오류로 끝나는지 원인을 찾아 §6의 네 줄로 회신**하는 것이 이번 일이다.

이번에는 읽기와 짧은 호출 시험만 한다. 설정, 로그인, 설치본, job-list 코드는 고치지 않는다. 고칠 것이 보이면 회신의 K 줄에 번호로 남긴다.

### 업무 GPT에 붙여 넣을 요청문

```text
이 인계서를 읽고 job-list 모델 호출 오류의 원인을 분석해줘.
1. §4의 기록 파일을 먼저 읽고, 오류 글이 실제로 무엇이라고 하는지 확인해줘.
2. §5의 스크립트를 임시 폴더에 저장해 job-list가 도는 Linux 계정에서 실행해줘.
3. 기록과 시험 결과를 §3의 표와 맞춰 원인을 하나로 좁혀줘. 확인하지 못한 것은 추측하지 말고 0으로 남겨줘.
4. 설정, 로그인, 설치본, 코드는 고치지 말아줘.
5. 마지막에는 §6 형식의 네 줄만 회신용으로 따로 적어줘. 이슈 번호, 코드 이름, 로그 내용, 오류 원문은 넣지 말아줘.
```

## 2. 지금까지 확인한 것

| 버전 | 부른 명령 | 결과 |
|---|---|---|
| 0.4.79 | `opencode` | 마지막 호출이 정상 종료(종료 코드 0). 답의 형식이 맞지 않아 리포트는 없음 |
| 0.4.80 | `opencode-onprem` | 0.4.79의 자료를 이어받음. 모든 호출이 오류로 끝남. 1분이 걸리지 않음 |
| 0.4.81 | `opencode` | 0.4.80과 같은 결과로 전달받음 |

- 0.4.80 뒤에 원인을 `opencode-onprem` 쪽으로 보았으나 그 판단은 **틀렸을 가능성이 크다**. `opencode`로 바꿔도 결과가 같다.
- 남은 설명은 둘이다. **(가)** 0.4.79 실행 뒤에 로그인, 설정, 모델 서비스, 설치본 가운데 무엇이 바뀌었다. **(나)** 0.4.80부터 바꾼 호출 방법이 사내 환경에서 오류를 낸다. 바꾼 것은 §3에 있다.
- 사외에서는 재현하지 못했다. 공개 OpenCode 1.2.27, 1.4.17, 1.14.51, 1.17.20, 1.19.6에서 가짜 모델 서버로 §5의 시험 10가지를 돌렸고 모두 정상 종료했다. 그래서 (가)가 조금 더 유력하지만, 사내 버전과 설정을 모르므로 확정은 아니다. 1.0.224는 가장 단순한 호출까지 도움말만 내고 종료 코드 1로 끝났으며 이유는 확인하지 못했다.

## 3. 0.4.79와 0.4.80/0.4.81의 호출 차이

0.4.81은 호출이 오류로 끝나면 `verdict`, `build`, `plan` agent 순서로 바꿔 부른다. 마지막 `plan`은 0.4.79와 같은 agent지만 아래 차이는 그대로 남는다.

| 번호 | 항목 | 0.4.79 | 0.4.80, 0.4.81 |
|---|---|---|---|
| 1 | 환경변수 `OPENCODE_DISABLE_CLAUDE_CODE` | 없음 | `1` |
| 2 | 실행 폴더의 `opencode.json` | 없음 | 도구를 모두 막는 설정을 파일로도 둠 |
| 3 | 출력 | 표준 출력과 오류를 한 pipe로 받음 | 표준 출력은 파일, 오류는 별도 임시 파일 |
| 4 | `PATH` | 그대로 | 실행 파일이 있는 폴더를 끝에 더함 |
| 5 | 요청 글 | 10만 바이트 미만, 인자 하나 | 같은 한도, 끝에 형식 안내를 더함 |
| 6 | agent와 출력 형식 | `plan` | 첫 방법만 자체 agent `verdict`와 `--format json` |

공통점: `OPENCODE_CONFIG_CONTENT`로 도구를 모두 막고, `run --dir <임시 폴더> --agent <이름> <요청 글>`로 부르며, 표준 입력은 비어 있다.

## 4. 먼저 읽을 기록

`~/l1sw-private-skills/job-list/output/issue_continue/` 아래에 있다. 사내에서만 읽고, 내용을 밖으로 옮기지 않는다.

| 파일 | 볼 것 |
|---|---|
| `v0480/EVIDENCE_local_only.txt`, `v0481/EVIDENCE_local_only.txt` | `model`로 시작하는 줄. 탭으로 나뉘며 순서는 호출 번호, agent, **종료 코드**, 출력 크기, 잘림 여부, 신호, **오류 글의 끝 300자** |
| 같은 폴더의 `model_try_1.txt`부터 | 호출마다의 표준 출력 원문. 오류 글이 여기에만 있을 수도 있다 |
| `v0479/EVIDENCE_local_only.txt` | `model`로 시작하는 줄이 있으면 0.4.79에서도 오류가 난 호출이 있었다는 뜻 |
| `~/.local/share/opencode/log/` | 오류 글이 "Unexpected server error"뿐이면 진짜 이유는 이 로그에 있다 |

종료 코드 `-1`은 프로그램을 시작하지도 못했다는 뜻이고, `TIMEOUT`은 시간 초과다.

## 5. 진단 스크립트

표준 라이브러리만 쓴다. 보내는 내용은 짧은 덧셈 질문과 의미 없는 채움 글뿐이며 사내 로그나 코드를 읽어 보내지 않는다. 설정을 고치지 않고, 호출 출력만 위 기록 폴더 아래 `probe-…` 폴더에 남긴다. 호출 하나의 한도가 90초여서, 대부분 몇 분이면 끝나고 모두 시간 초과가 나면 15분쯤 걸린다.

아래를 `probe.py`로 저장한다.

```python
#!/usr/bin/env python3
"""job-list 0.4.80/0.4.81의 모델 호출 오류 진단. 표준 라이브러리만 쓴다.

python3 -B probe.py                     기록(E), 바뀐 것(C), 호출 시험(P)
python3 -B probe.py --read              E와 C만. 모델을 부르지 않는다
python3 -B probe.py opencode-onprem     같은 시험을 다른 명령으로
"""
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

HOME = Path.home()
OLD = HOME / 'l1sw-private-skills/job-list/output/issue_continue'
WAIT = int(os.environ.get("PROBE_WAIT", 90))
ASK = '1+1은? 숫자만 답한다.'
TOOLS = ('*', 'read', 'edit', 'bash', 'task', 'skill', 'webfetch', 'websearch', 'external_directory')
DENY = {k: 'deny' for k in TOOLS}
CLASSES = (                                        # 위에서부터 먼저 맞는 것
    (1, r'unknown (?:option|argument|command)|unrecognized|did you mean|^\s*(?:usage|options|commands):'),
    (2, r'unauthori[sz]ed|unauthenticated|invalid.api.key|authentication|not logged in|login|forbidden|\b40[13]\b|token.*expired'),
    (3, r'model.{0,40}(?:not found|unavailable|not supported)|unknown model|provider.{0,40}not found|ProviderModelNotFound|no providers?'),
    (11, r'unexpected server error|UnknownError'),
    (6, r'command not found|env: .*no such file|cannot find module|GLIBC|exec format'),
    (5, r'ECONN|ETIMEDOUT|ENOTFOUND|EAI_AGAIN|certificate|self.signed|fetch failed|unable to connect|network|socket|\b50[0234]\b'),
    (4, r'config(?:uration)?\b.{0,80}(?:invalid|error|not valid)|invalid.{0,40}config|ConfigInvalid|ConfigJson|agent.{0,40}not found'),
    (7, r'EACCES|EPERM|permission denied|read-only file|ENOSPC|no space|database|sqlite|locked|ENOENT|no such file'),
)


def kind(text):
    """오류 글을 종류 번호로 나눈다. 8은 글이 없음, 9는 그 밖."""
    text = re.sub(r'\x1b\[[0-9;]*[A-Za-z]', '', text)
    for number, rule in CLASSES:
        if re.search(rule, text, re.I | re.M):
            return number
    return 9 if re.sub(r'^> .*$', '', text, flags=re.M).strip() else 8


def records():
    """E 줄: 0.4.80과 0.4.81의 호출마다 오류 종류:종료 코드."""
    out = []
    for version in ('v0480', 'v0481'):
        row, place = [], OLD / version
        try:
            lines = (place / 'EVIDENCE_local_only.txt').read_text(encoding='utf-8', errors='replace').split('\n')
        except OSError:
            lines = []
        for line in lines:
            part = line.split('\t')
            if part[0] != 'model' or len(part) < 8:
                continue
            number, code = re.sub(r'\D', '', part[1]), part[3]
            try:
                said = (place / ('model_try_%s.txt' % number)).read_text(encoding='utf-8', errors='replace')[-4000:]
            except OSError:
                said = ''
            got = 10 if code == 'TIMEOUT' else 0 if code == '0' else 12 if code == '-1' else kind(' '.join(part[6:]) + '\n' + said)
            row.append('%d:%s' % (got, code))
        out.append(','.join(row) or '-')
    return 'E: ' + ' / '.join(out)


def command(name):
    for spot in (HOME / '.opencode/bin' / name, shutil.which(name), HOME / '.local/bin' / name):
        if spot and Path(spot).is_file() and os.access(spot, os.X_OK):
            return str(Path(spot).resolve())
    return None


def changes(exe):
    """C 줄: 버전, 그리고 실행 파일·설정·로그인이 0.4.79 실행 뒤에 바뀌었나(1 바뀜, 2 그대로, 0 없음)."""
    try:
        before = (OLD / 'v0479/EVIDENCE_local_only.txt').stat().st_mtime
        told = subprocess.run([exe, '--version'], capture_output=True, text=True, timeout=20, stdin=subprocess.DEVNULL).stdout
    except (OSError, TypeError, subprocess.TimeoutExpired):
        return 'C: -'
    config = Path(os.environ.get('XDG_CONFIG_HOME') or HOME / '.config') / 'opencode'
    login = Path(os.environ.get('XDG_DATA_HOME') or HOME / '.local/share') / 'opencode/auth.json'
    row = []
    for files in ([Path(exe)], list(config.glob('*.json*')), [login]):
        times = [max(f.stat().st_mtime, f.stat().st_ctime) for f in files if f.is_file()]
        row.append(0 if not times else 1 if max(times) > before else 2)
    return 'C: %s %d %d %d' % ((re.findall(r'\d+\.\d+\.\d+', told) or ['-'])[-1], *row)


def call(exe, folder, number, args, env, prompt, to_file=False, rules_file=None):
    """한 번 부른다. 0은 답함, 10은 시간 초과, 12는 시작하지 못함, 나머지는 오류 종류."""
    stage = Path(tempfile.mkdtemp(prefix='stage-', dir=folder))
    if rules_file:
        (stage / 'opencode.json').write_text(rules_file)
    args = [str(stage) if x == 'STAGE' else x for x in args]
    kept = folder / ('case_%02d.txt' % number)
    with open(kept, 'wb') as out:
        try:
            proc = subprocess.Popen([exe, 'run', *args, prompt], cwd=stage, env=env, stdin=subprocess.DEVNULL, start_new_session=True,
                                    stdout=out if to_file else subprocess.PIPE, stderr=subprocess.STDOUT)
        except OSError as error:
            out.write(str(error).encode())
            return 12
        try:
            said, _ = proc.communicate(timeout=WAIT)
            code = proc.returncode
        except subprocess.TimeoutExpired:
            said, code = b'', None
        finally:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except OSError:
                pass
            proc.wait()
        if said:
            out.write(said)
    text = kept.read_text(encoding='utf-8', errors='replace')
    with open(kept, 'a', encoding='utf-8') as out:
        out.write('\n[exit %s]\n' % code)
    return 10 if code is None else kind(text[-4000:]) if code else 0


def trials(exe):
    """P 줄: 호출 방법 10가지."""
    if not exe:
        return 'P: -'
    # job과 같은 자리에서 불러야 상위 폴더의 설정까지 같아진다
    folder = Path(tempfile.mkdtemp(prefix='probe-', dir=OLD if OLD.is_dir() else None))
    plan = json.dumps({'permission': DENY, 'agent': {'plan': {'permission': DENY}}, 'plugin': []})
    mine = json.dumps({'permission': DENY, 'plugin': [], 'agent': {'verdict': {
        'mode': 'primary', 'description': 'Answers in text', 'prompt': 'Answer in text.', 'permission': DENY}}})
    base = dict(os.environ)
    quiet = dict(OPENCODE_AUTO_SHARE='false', OPENCODE_DISABLE_AUTOUPDATE='true', OPENCODE_DISABLE_TERMINAL_TITLE='true')
    first = dict(base, **quiet, OPENCODE_CONFIG_CONTENT=plan)                       # 0.4.79의 환경
    last = dict(first, OPENCODE_DISABLE_CLAUDE_CODE='1')
    bare = dict({k: base[k] for k in ('HOME', 'USER', 'LOGNAME', 'LANG') if k in base}, PATH='/usr/local/bin:/usr/bin:/bin',
                **quiet, OPENCODE_CONFIG_CONTENT=plan)
    form = ['--dir', 'STAGE', '--agent', 'plan']
    big = ASK + '\n' + '가나다 로그 줄\n' * 4700                                     # 약 98 KB
    rows = (([], base, ASK), (form, base, ASK), (form, first, ASK), (form, first, ASK, True), (form, last, ASK),
            (form, first, ASK, False, plan), (form, last, ASK, True, plan),
            (['--dir', 'STAGE', '--agent', 'verdict', '--format', 'json'], dict(last, OPENCODE_CONFIG_CONTENT=mine), ASK, True, mine),
            (form, first, big), (form, bare, ASK))
    got = [call(exe, folder, i, *row) for i, row in enumerate(rows, 1)]
    print('호출마다의 출력은 %s 에 있다. 확인한 뒤 지운다.' % folder)
    return 'P: ' + ' '.join(map(str, got))


if __name__ == '__main__':
    names = [x for x in sys.argv[1:] if not x.startswith('-')]
    found = command(names[0] if names else 'opencode')
    print(records(), changes(found), sep='\n', flush=True)
    if '--read' not in sys.argv:
        print(trials(found))
```

실행은 이 순서로 한다.

```bash
python3 -B probe.py --read             # 기록만 읽는다. 모델을 부르지 않는다
python3 -B probe.py                    # 호출 시험 10가지까지
python3 -B probe.py opencode-onprem    # 같은 시험을 사내 명령으로
```

### E와 P의 숫자

| 숫자 | 뜻 | 숫자 | 뜻 |
|---|---|---|---|
| 0 | 정상 종료 | 7 | 파일 권한, 공간, 잠긴 DB, 없는 파일 |
| 1 | 모르는 옵션, 또는 도움말만 나옴 | 8 | 오류 글이 없음 |
| 2 | 로그인이나 인증 | 9 | 그 밖의 오류 |
| 3 | 모델이나 provider를 찾지 못함 | 10 | 시간 초과 |
| 4 | 설정이 잘못됨 | 11 | 서버 오류라고만 나옴. OpenCode 로그 확인 필요 |
| 5 | 네트워크나 인증서 | 12 | 프로그램을 시작하지 못함 |
| 6 | 실행 환경. 명령이나 모듈이 없음 | | |

분류는 오류 글의 낱말로 한다. 원문과 다르면 **원문을 따르고** K 줄에 반영한다.

### P의 열 자리

| 자리 | 호출 | 앞과 달라진 것 |
|---|---|---|
| 1 | `run <질문>` | 기본 |
| 2 | `run --dir --agent plan` | 옵션 |
| 3 | 0.4.79와 같은 호출 | 도구를 막는 설정 |
| 4 | 3 + 출력을 파일로 | §3의 3번 |
| 5 | 3 + 환경변수 | §3의 1번 |
| 6 | 3 + `opencode.json` | §3의 2번 |
| 7 | 3 + 위 셋 모두 | 0.4.81의 마지막 방법 |
| 8 | 자체 agent와 `--format json` | 0.4.81의 첫 방법 |
| 9 | 3 + 약 9만 8천 바이트 글 | 요청 글의 크기 |
| 10 | 3 + 최소 환경변수만 | 로그인 셸 밖에서 도는 상황 |

### 읽는 법

| 결과 | 원인 쪽 |
|---|---|
| 1부터 모두 오류 | (가). 오류 번호에 따라 로그인, 모델, 설정, 네트워크를 본다 |
| 1은 정상, 2나 3부터 오류 | 옵션 또는 도구를 막는 설정을 사내 버전이 받지 않음 |
| 3은 정상, 4부터 8 가운데 오류 | (나). 그 자리가 원인이다 |
| 9만 오류 | 요청 글의 크기나 모델의 입력 한도 |
| 10만 오류 | 자동 실행 환경에 필요한 환경변수가 없음. 어떤 변수인지 이름을 사내에서 확인 |
| 모두 정상 | 지금은 풀렸거나, 자동 실행 때의 환경이 지금과 다름. E 줄과 OpenCode 로그로 판단 |

## 6. 회신 형식

스크립트가 찍은 줄을 그대로 쓰고 K 줄만 직접 적는다. 두 명령을 모두 돌렸으면 `opencode-onprem`의 C와 P는 뒤에 `o`를 붙인다.

```text
E: 2:1,2:1,2:1 / 2:1,2:1,2:1
C: 1.2.3 2 1 1
P: 2 2 2 2 2 2 2 2 2 2
Co: 1.2.3 2 1 1
Po: 2 2 2 2 2 2 2 2 2 2
K: 2 1 1
```

위 숫자는 모양을 보이는 예시다.

- **E**: 0.4.80의 호출들 / 0.4.81의 호출들. 한 칸은 `오류 번호:종료 코드`.
- **C**: OpenCode 버전, 이어서 실행 파일, 설정, 로그인 파일이 0.4.79 실행 뒤에 바뀌었는지. 1 바뀜, 2 그대로, 0 파일 없음.
- **K 첫째**: 원인. 위 오류 번호 1~7 가운데 하나, 20 도구를 막는 설정, 21 출력을 파일로 받음, 22 환경변수, 23 `opencode.json`, 24 요청 글의 크기, 25 자동 실행 환경, 0 확인 못함.
- **K 둘째**: 근거. 1 오류 원문과 시험이 일치, 2 원문만, 3 시험만, 0 없음.
- **K 셋째**: 고칠 곳. 1 사내 로그인이나 설정, 2 job-list의 호출 방법, 3 둘 다, 0 모름.

버전 번호를 밖에 적을 수 없으면 그 자리에 `-`를 쓴다.

## 7. 회신 뒤의 일

- 한 번 실행된 job은 다시 돌지 않는다. 사내 설정만 고쳐 풀리는 경우에도 새 버전과 새 Job ID가 필요하다.
- K 셋째가 1이면 먼저 사내에서 고치고, 같은 판단 단계를 0.4.82로 다시 낸다. 2나 3이면 호출 방법을 고친 0.4.82를 낸다.
- 0.4.79가 준비한 분석 자료는 그대로 다시 쓸 수 있으므로 기록 폴더를 지우지 않는다.
- 해결될 때까지 `opencode`로 부르고, 풀리면 `opencode-onprem`으로 되돌린다.

## 8. 확인한 범위

- 스크립트는 사외 Linux에서 시험했다. 정상 서버에서는 위 다섯 버전이 모두 0, 인증 오류는 2, 없는 모델은 3 또는 11, 잘못된 설정은 4, 응답 없는 서버는 10으로 나왔다. 오류 쪽은 1.17.20에서만 시험했다.
- 사내 OpenCode, `opencode-onprem`, 사내 모델 서비스에서는 실행하지 않았다.
- 0.4.81의 결과는 "이전과 동일"로 전달받았고 세부 숫자는 받지 않았다. E 줄의 뒤쪽이 이를 확인해 준다.
