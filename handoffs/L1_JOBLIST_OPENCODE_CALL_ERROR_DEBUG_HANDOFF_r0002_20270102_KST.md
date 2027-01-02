# job-list 모델 호출 오류 분석·디버깅 인계서 r0002

작성 2027-01-02 (한국 시간) · 대상 업무 GPT · job-list 0.4.80, 0.4.81 · r0001을 대체

## 1. 요청

job-list 0.4.80과 0.4.81은 분석 자료까지는 이어받았지만, 모델을 부르는 단계가 모두 오류로 끝나 리포트를 만들지 못했다. **원인을 찾고, 고치고, 다시 돌려 리포트가 만들어지는 것까지 확인**하는 것이 이번 일이다. 숫자만 회신하고 끝내지 않는다.

완료 기준은 하나다. §6의 `retry.py`가 만든 A 줄의 **여섯째 숫자가 1**이다(리포트가 만들어짐). 사람이 해야 하는 일이 남아 거기까지 못 가면, 그 일을 정확히 적고 멈춘다.

### 업무 GPT에 붙여 넣을 요청문

```text
이 인계서를 읽고 job-list 모델 호출 오류를 디버깅해줘. 진단에서 멈추지 말고 수정과 재시험까지 해줘.
1. §4의 기록 파일을 먼저 읽고, 오류 글이 실제로 무엇이라고 하는지 확인해줘.
2. §5의 probe.py를 job-list가 도는 Linux 계정에서 실행하고, 기록과 맞춰 원인을 좁혀줘.
3. §6의 순서대로 고치고 retry.py로 다시 돌려줘. 한 번에 하나만 바꾸고, 바꿀 때마다 다시 시험해줘.
4. 호출이 풀린 뒤 답을 읽지 못하거나 거절되는 문제가 나오면 그것도 이어서 디버깅해줘.
5. §6의 "해도 되는 것"은 나에게 다시 묻지 말고 진행해줘. "먼저 물을 것"에서만 멈춰줘.
6. 끝나면 무엇이 원인이었고 무엇을 바꿨는지 나에게 설명하고, §7 형식의 줄을 회신용으로 따로 적어줘. 회신용 줄에는 이슈 번호, 코드 이름, 로그 내용, 오류 원문, 사내 주소를 넣지 말아줘.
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

분류는 오류 글의 낱말로 한다. 원문과 다르면 **원문을 따른다**.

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

## 6. 고치고 다시 돌리기

### 해도 되는 것과 먼저 물을 것

| 구분 | 내용 |
|---|---|
| 해도 되는 것 | OpenCode 사용자 설정의 수정(먼저 같은 폴더에 백업), 환경변수 지정, 임시 폴더의 `probe.py`와 `retry.py` 수정과 실행, issue-analyzer가 자기 기록 폴더에 리포트를 만드는 것 |
| 먼저 물을 것 | 로그인이나 키 발급, OpenCode 설치나 버전 변경, 관리자 권한이 필요한 일, 여러 사람이 쓰는 설정의 변경 |
| 하지 않을 것 | 설치된 job-list와 issue-analyzer 코드 수정, Work ledger·소스·로그·Source Map 변경, 리포트를 Work에 연결, 인증서 검증 끄기, 모델에 도구 허용 |

설치된 코드를 직접 고치면 다음 업데이트에서 변경 감지에 걸리거나 덮어써진다. 그래서 호출 방법은 `retry.py`에서만 바꾼다.

### retry.py

설치된 0.4.81의 판단 단계를 그대로 불러 쓰면서 **모델을 부르는 부분만** 바꿔 돌린다. 도구는 어떤 선택에서도 모두 막혀 있다. 기록은 `issue_continue/debug-…` 폴더에 따로 남아 앞의 기록을 덮지 않는다. 리포트가 이미 있으면 다시 만들지 않고 멈춘다.

```python
#!/usr/bin/env python3
"""설치된 job-list 0.4.81의 판단 단계를 호출 방법만 바꿔 다시 돌린다. 설치본은 고치지 않는다.

python3 -B retry.py --ping [바꿀 것]     짧은 질문 한 번. 리포트는 만들지 않는다
python3 -B retry.py [바꿀 것]            0.4.79의 자료로 판단을 받아 리포트까지 만든다
"""
import argparse
import json
import os
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path.home() / 'l1sw-private-skills/job-list'
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'scripts'))
import issue_verdict as job                                        # noqa: E402
import issue_verdict_again_linux_job as frame                      # noqa: E402

before = job.before
TOOLS = ('*', 'read', 'edit', 'bash', 'task', 'skill', 'webfetch', 'websearch', 'external_directory')

p = argparse.ArgumentParser()
p.add_argument('--ping', action='store_true', help='짧은 질문만')
p.add_argument('--command', default='opencode', help='명령 이름이나 경로')
p.add_argument('--agent', choices=('verdict', 'build', 'plan'), help='이 agent만 쓴다')
p.add_argument('--pipe', action='store_true', help='출력을 파일 대신 pipe로 받는다')
p.add_argument('--no-claude-env', action='store_true', help='OPENCODE_DISABLE_CLAUDE_CODE를 넣지 않는다')
p.add_argument('--no-rules-file', action='store_true', help='opencode.json을 두지 않는다')
p.add_argument('--short-rules', action='store_true', help='도구를 막는 설정을 한 줄로 줄인다')
p.add_argument('--stdin', action='store_true', help='요청 글을 인자 대신 표준 입력으로 준다')
p.add_argument('--share', type=float, default=1, help='요청 글의 크기. 0.5면 절반')
o = p.parse_args()


def rules(name):
    """도구는 어떤 경우에도 모두 막는다."""
    deny = {'*': 'deny'} if o.short_rules else {k: 'deny' for k in TOOLS}
    agent = dict(permission=deny) if name != job.AGENT else dict(
        mode='primary', description='Answers in text', prompt=job.AGENT_PROMPT, permission=deny)
    return json.dumps({'permission': deny, 'agent': {name: agent}, 'plugin': []})


class Run(job.Run):
    exe = None

    def say(self):
        """지금까지의 기록을 폴더에 남긴다."""
        (self.folder / 'EVIDENCE_local_only.txt').write_text('Local only. Do not send.\n' + '\n'.join(self.notes) + '\n', encoding='utf-8')

    def prompt(self, state, shape, error, base=None, share=1.0):
        return super().prompt(state, shape, error, base, share * o.share)

    def ask(self, exe, prompt):
        exe, (name, events) = self.exe, job.FORMS[self.form]
        env = dict(self.caller.env, OPENCODE_AUTO_SHARE='false', OPENCODE_DISABLE_AUTOUPDATE='true',
                   OPENCODE_DISABLE_TERMINAL_TITLE='true', OPENCODE_CONFIG_CONTENT=rules(name))
        if not o.no_claude_env:
            env['OPENCODE_DISABLE_CLAUDE_CODE'] = '1'
        env['PATH'] = os.pathsep.join([env.get('PATH', '/usr/bin:/bin'), str(exe.parent)])
        kept, code = self.folder / ('model_try_%d.txt' % self.calls), None
        with tempfile.TemporaryDirectory(prefix='ask-', dir=self.folder) as stage, tempfile.TemporaryFile() as given:
            if not o.no_rules_file:
                Path(stage, 'opencode.json').write_text(rules(name))
            line = [str(exe), 'run', '--dir', stage, '--agent', name, *(['--format', 'json'] if events else [])]
            if o.stdin:
                given.write(prompt.encode())
                given.seek(0)
            else:
                line.append(prompt)
            with kept.open('wb') as out, (self.folder / ('model_err_%d.txt' % self.calls)).open('w+b') as err:
                proc = None
                try:
                    proc = subprocess.Popen(line, cwd=stage, env=env, stdin=given if o.stdin else subprocess.DEVNULL, start_new_session=True,
                                            stdout=subprocess.PIPE if o.pipe else out, stderr=subprocess.STDOUT if o.pipe else err)
                    said, _ = proc.communicate(timeout=self.left(120 if o.ping else before.MODEL))
                    out.write(said or b'')
                    code = proc.returncode
                except subprocess.TimeoutExpired:
                    pass
                except OSError as error:
                    code = -1
                    err.write(str(error).encode())
                finally:
                    if proc is not None:
                        try:
                            os.killpg(proc.pid, signal.SIGKILL)
                        except OSError:
                            pass
                        proc.wait()
                err.seek(0)
                told = err.read(65536).decode('utf-8', 'replace')
        text, cut, wrong = job.heard(job.opencode.ANSI.sub('', kept.read_bytes()[-job.MAX_SAID:].decode('utf-8', 'replace')))
        bad = job.SLOW if code is None else job.FAILED if code or (wrong and not text.strip()) else 0
        self.notes.append('model\tcall %d\tagent %s\t%s\t%d bytes\tcut %d\t-\t%s' % (
            self.calls, name, 'TIMEOUT' if code is None else code, kept.stat().st_size, cut, before.one_line(told[-300:])))
        return text, bad, cut


def finished():
    """0.4.79가 준비한 상태로 이미 리포트를 만들었나."""
    for line in before.words(ROOT / job.EARLIER).split('\n'):
        part = line.split('\t')
        if part[0] == 'state' and len(part) > 2 and (before.load(Path(part[1]), 64 * 1024 * 1024) or {}).get('finalized_at'):
            return True
    return False


def main():
    os.umask(0o077)
    home = Path.home()
    if not o.ping and finished():
        print('이미 리포트가 만들어져 있다. 다시 돌리지 않는다.')
        return 0
    places = [Path(o.command)] if '/' in o.command else [home / '.opencode/bin' / o.command, job.rewrite.shutil.which(o.command),
                                                         home / '.local/bin' / o.command]
    exe = next((Path(x).resolve() for x in places if x and Path(x).is_file() and os.access(x, os.X_OK)), None)
    if exe is None:
        print('명령을 찾지 못했다: %s' % o.command)
        return 2
    folder = Path(tempfile.mkdtemp(prefix=time.strftime('debug-%m%d-%H%M%S-'), dir=(ROOT / job.EARLIER).parent.parent))
    if o.agent:
        job.FORMS = ((o.agent, o.agent == job.AGENT),)
    job.rewrite.binary = lambda _: exe
    run = Run(home, folder, 9000)
    run.exe, run.same, run.before_it = exe, 3, False
    print('기록: %s' % folder, flush=True)
    if o.ping:
        good = 0
        for run.form in range(len(job.FORMS)):
            run.calls += 1
            text, bad, _ = run.ask(exe, '1+1은? 숫자만 답한다.')
            good += not bad and '2' in text
            print('%s: %s' % (job.FORMS[run.form][0], '오류' if bad == job.FAILED else '시간 초과' if bad else '답함' if '2' in text else '다른 답'))
    else:
        try:
            run.go()
        finally:
            run.say()
        good = run.a[5] == 1
        run.n[5] = int((time.monotonic() - run.began) // 60)
        print('\n'.join(frame.lines(dict(answers=run.a, results=run.r, counts=run.n))))
    run.say()
    return 0 if good else 1


if __name__ == '__main__':
    sys.exit(main())
```

### 순서

1. 원인을 하나 정하고 아래 표의 조치 **하나만** 한다.
2. `python3 -B retry.py --ping [선택]`으로 짧은 호출이 되는지 본다. `답함`이 나오면 다음으로 간다.
3. `python3 -B retry.py [선택]`으로 실제 판단을 돌린다. 모델 답 하나에 20분까지 기다리므로 백그라운드로 돌리고 기록을 본다.
   ```bash
   nohup python3 -B retry.py > retry.out 2>&1 &
   ```
4. A 줄의 여섯째가 1이면 끝이다. 아니면 일곱째 숫자를 보고 아래 둘째 표로 간다.
5. 효과가 없던 조치는 되돌린 뒤 다음 조치를 한다. 같은 조치를 되풀이하지 않는다.

여섯 번 고쳐도 오류가 같으면 멈추고, 시도한 것과 결과를 정리해 사용자에게 알린다.

### 호출이 오류일 때

| 원인 | 조치 | 확인 |
|---|---|---|
| 지금은 `probe.py`가 모두 0 | 고치지 말고 선택 없이 `retry.py`를 돌린다 | A 줄 |
| 1 옵션 | `opencode run --help`로 받는 옵션을 확인. `--agent build`로 `--format json`을 뺀다. `--dir`도 받지 않으면 `retry.py`의 `line`에서 뺀다(실행 폴더는 이미 같은 곳이다) | `--ping` |
| 2 인증 | `opencode auth list`로 상태를 확인하고, 다시 로그인이 필요하면 사용자에게 요청 | 로그인 뒤 `--ping` |
| 3 모델, provider | `opencode models`의 목록과 사용자 설정의 기본 모델을 비교. 목록에 있는 이름으로 고친다 | `--ping` |
| 4 설정 | 오류 글이 가리키는 파일과 키를 고친다 | `--ping` |
| 5 네트워크 | 평소 셸과 프록시, `NO_PROXY`, 인증서 경로 환경변수를 비교해 빠진 것을 지정 | `--ping` |
| 6, 12 실행 환경 | `--command <전체 경로>`로 평소 쓰는 실행 파일을 지정. 모듈이 없으면 `PATH`를 비교 | `--ping` |
| 7 파일 | 가리키는 경로의 권한, 디스크 공간, 다른 실행이 잡은 DB를 확인 | `--ping` |
| 8, 9, 11 이유가 없음 | `~/.local/share/opencode/log/`의 가장 새 파일에서 진짜 이유를 찾고 이 표로 돌아온다 | |
| P의 3만 오류 | `--short-rules` | `--ping` |
| P의 4, 5, 6 가운데 오류 | 차례로 `--pipe`, `--no-claude-env`, `--no-rules-file` | `--ping` |
| P의 8만 오류 | `--agent build` | `--ping` |
| P의 9만 오류, 입력 한도 | `--share 0.5`, 모자라면 `0.3`. 인자 길이가 문제면 `--stdin` | 실제 판단 |
| P의 10만 오류 | 평소 셸에는 있고 최소 환경에는 없는 변수를 하나씩 더해 이름을 찾는다. 평소 셸에서는 `retry.py`가 바로 될 수 있다 | `--ping`, 실제 판단 |
| 10 시간 초과 | 프록시와 모델 서비스 상태를 먼저 본다. 짧은 질문은 되고 긴 글만 늦으면 `--share 0.5` | 실제 판단 |

사내 명령으로 시험하려면 어느 줄에든 `--command opencode-onprem`을 더한다.

### 호출은 되는데 리포트가 없을 때

A 줄의 일곱째 숫자로 나눈다. 이유는 `debug-…/EVIDENCE_local_only.txt`의 `try`로 시작하는 줄에, 모델 답은 `model_try_N.txt`에 있다.

| 일곱째 | 뜻 | 조치 |
|---|---|---|
| 5 | 모두 시간 초과 | `--share 0.5`. 기본 모델이 아주 느린 것이면 사용자에게 알린다 |
| 6 | 다시 모두 오류 | 위 표로 돌아간다 |
| 7 | 답을 읽지 못함 | 답이 비었으면 다른 `--agent`. 계획이나 설명만 있으면 `plan`을 피한다. 중간에 끊겼으면 `--share 0.5`. JSON 모양이 특이하면 모양만 기록해 회신에 적는다 |
| 8 | issue-analyzer가 거절 | `try` 줄의 이유를 본다. 모자란 키면 한 번 더 돌린다. 준비한 자료가 바뀌었다는 이유면 자료를 새로 준비하며, 로그 변환이 있어 오래 걸릴 수 있다 |
| 9 | 섞임 | `try` 줄을 하나씩 위 기준으로 본다 |

리포트를 만들려고 모델의 답을 손으로 지어내거나 고쳐 넣지 않는다. 판단은 모델이 낸 것이어야 한다.

### 리포트가 만들어진 뒤

1. 기록 폴더의 `report` 줄이 가리키는 파일을 열어 근거가 실제 로그 줄과 코드 위치인지 확인한다.
2. 바꾼 설정과 선택을 정리하고, 필요 없어진 백업과 `probe-…` 폴더는 사용자에게 알린 뒤 지운다.
3. 리포트를 Work에 연결할지는 사용자에게 따로 묻는다.

## 7. 회신 형식

`probe.py`와 마지막 `retry.py`가 찍은 줄은 그대로 쓰고, K, S, O 줄만 직접 적는다. `opencode-onprem`도 시험했으면 그 C와 P는 `Co`, `Po`로 적는다.

```text
E: 2:1,2:1,2:1 / 2:1,2:1,2:1
C: 1.2.3 2 1 1
P: 2 2 2 2 2 2 2 2 2 2
K: 2 1 1
S: 1 2 3
O: --agent build --share 0.5
A: 1141 1122 CK=3
R: 1321121 CK=1
N: 0 0 0 1 1 0 0 CK=2
```

위 값은 모양을 보이는 예시다.

- **E**: 0.4.80의 호출들 / 0.4.81의 호출들. 한 칸은 `오류 번호:종료 코드`.
- **C**: OpenCode 버전, 이어서 실행 파일, 설정, 로그인 파일이 0.4.79 실행 뒤에 바뀌었는지. 1 바뀜, 2 그대로, 0 파일 없음. 버전을 밖에 적을 수 없으면 `-`.
- **K 첫째**: 원인. §5의 오류 번호 1~7 가운데 하나, 20 도구를 막는 설정, 21 출력을 파일로 받음, 22 환경변수 `OPENCODE_DISABLE_CLAUDE_CODE`, 23 `opencode.json`, 24 요청 글의 크기, 25 자동 실행 환경, 0 확인 못함.
- **K 둘째**: 근거. 1 고쳐서 풀린 것으로 확인, 2 오류 원문과 시험이 일치, 3 둘 중 하나만, 0 없음.
- **K 셋째**: 고칠 곳. 1 사내 로그인이나 설정, 2 job-list의 호출 방법, 3 둘 다, 0 모름.
- **S 첫째**: 결과. 1 리포트가 만들어짐, 2 호출은 되지만 리포트가 없음, 3 호출이 아직 오류, 4 사람이 할 일을 기다림.
- **S 둘째**: 한 조치. 1 설정, 2 로그인, 3 환경변수, 4 `retry.py`의 선택, 5 `retry.py` 코드 수정, 6 조치 없이 풀림, 0 없음. 여럿이면 `14`처럼 붙인다.
- **S 셋째**: 고친 횟수.
- **O**: 마지막 `retry.py`에 쓴 선택. 없으면 `-`. 코드를 고쳤으면 무엇을 고쳤는지 한 문장을 더한다.

## 8. 회신 뒤의 일

- 리포트가 만들어졌으면 이 이슈를 위해 job을 다시 낼 필요는 없다. K 셋째가 2나 3이면 O 줄의 방법을 job-list의 다음 버전에 넣어 이후 job이 같은 오류를 내지 않게 한다.
- 사람이 할 일이 남았으면 그 일을 마친 뒤 §6의 순서 2부터 이어서 한다.
- `issue_continue` 아래의 `v0479`, `v0480`, `v0481` 폴더는 지우지 않는다. 0.4.79가 준비한 자료를 다시 쓴다.
- 해결될 때까지 `opencode`로 부르고, 풀리면 `opencode-onprem`으로 되돌린다.

## 9. 확인한 범위

- `probe.py`는 사외 Linux에서 시험했다. 정상 서버에서는 위 다섯 버전이 모두 0, 인증 오류는 2, 없는 모델은 3 또는 11, 잘못된 설정은 4, 응답 없는 서버는 10으로 나왔다. 오류 쪽은 1.17.20에서만 시험했다.
- `retry.py`는 실제 issue-analyzer 0.11.66, OpenCode 1.19.6, 합성 로그, 미리 정한 답을 내는 가짜 모델 서버로 시험했다. 선택 없이, `--agent build --pipe --no-claude-env --no-rules-file`, `--stdin --share 0.5 --short-rules --command opencode-onprem`의 세 가지 모두 리포트까지 만들었다.
- 사내 OpenCode, 실제 `opencode-onprem`, 사내 모델 서비스, 실제 이슈 자료에서는 실행하지 않았다.
- 0.4.81의 결과는 "이전과 동일"로 전달받았고 세부 숫자는 받지 않았다. E 줄의 뒤쪽이 이를 확인해 준다.
