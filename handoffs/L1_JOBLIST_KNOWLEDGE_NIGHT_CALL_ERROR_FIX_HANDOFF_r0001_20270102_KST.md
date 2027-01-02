# 심야 지식 초안 모델 호출 오류 인계서 r0001 · 확인, 분석, 개선

작성 2027-01-02 (한국 시간) · 대상 업무 GPT · job-list 0.4.83 (JOB-20270102-KNOWLEDGE-NIGHT-02)

## 1. 요청

0.4.83은 밤마다 l1-knowledge-updater로 L1 지식 초안을 하나씩 만드는 job이다. 첫 실행이 **분석을 시작하기 전의 사전 질문에서 모델 호출 오류로 멈췄다.** 원인을 확인하고, 호출 방법을 고쳐, **첫 초안이 만들어지는 것까지** 하는 것이 이번 일이다.

완료 기준은 §5의 `draft`가 만든 **B 줄의 첫 숫자가 1**인 것이다(초안 만듦).

### 업무 GPT에 붙여 넣을 요청문

```text
이 인계서를 읽고 심야 지식 초안의 모델 호출 오류를 해결해줘. 진단에서 멈추지 말고 첫 초안을 만드는 것까지 해줘.
1. §4의 night_debug.py를 임시 폴더에 저장하고, job-list가 도는 Linux 계정에서 read를 실행해줘. 기록의 오류 원문도 직접 읽어줘.
2. ping을 실행하고 §4의 표로 원인을 하나로 좁혀줘.
3. §5의 표에서 맞는 조치 하나만 하고 draft로 초안을 만들어줘. 안 되면 되돌리고 다음 조치를 해줘.
4. §5의 "해도 되는 것"은 나에게 다시 묻지 말고 진행해줘. "먼저 물을 것"에서만 멈춰줘.
5. 초안이 만들어지면 내용을 보여줘. 지식 폴더 저장은 내가 읽고 승인한 뒤에 l1-knowledge-updater로 하자.
6. 끝나면 원인과 바꾼 것을 설명하고, §7 형식의 줄을 회신용으로 따로 적어줘. 회신용 줄에는 오류 원문, 코드 이름, 경로, 사내 주소를 넣지 말아줘.
```

### 먼저 올린 인계서와의 관계

| 문서 | 대상 | 겹치는 부분 |
|---|---|---|
| [모델 호출 오류 디버깅 r0002](L1_JOBLIST_OPENCODE_CALL_ERROR_DEBUG_HANDOFF_r0002_20270102_KST.md) | 이슈 분석 job 0.4.80, 0.4.81 | 원인 번호 1~12가 같다. 그 스크립트는 이슈 분석 기록만 읽으므로 이 건에는 쓸 수 없다 |
| [자체 디버깅 개선 r0001](L1_JOBLIST_SELF_DEBUG_IMPROVEMENT_HANDOFF_r0001_20270102_KST.md) | 모든 job의 공통 설계 | §6의 개선은 이 설계를 심야 지식 job에 먼저 적용하는 것이다 |

r0002를 이미 진행해 원인을 찾았다면 그 원인부터 §5의 표에서 찾는다.

## 2. 확인된 것

0.4.83의 회신은 아래와 같다.

```text
A: 112112  Q: 41112000000  B: 4400000  N: 35 35 0 0 0 0 150 0
```

| 구분 | 내용 |
|---|---|
| 정상 | 지식 폴더, updater, `opencode`, 코드 폴더, 현황표, cron |
| 멈춘 곳 | 사전 질문. 모델이 답하지 않아 첫 항목을 시작하지 않았다 |
| 지식 문서 | 35개 그대로. 초안 0개, 미분석 150개 |
| 밤마다 도는 줄 | 첫 항목이 실패해 남기지 않았다 |
| updater 안내문 | 승인과 저장이 한 줄에 있고, 미리 보기 기능이 스크립트에 있다 |
| 0.4.82 | 같은 `opencode`와 같은 agent로 사전 질문의 **답을 받았다** |

**걸린 시간 0분은 바로 실패했다는 뜻이 아니다.** 0.4.83은 사전 질문의 시간을 재지 않고 분석 시간만 적는다. 420초를 기다리다 끝났어도 0으로 나온다. 실제 시간은 사내 기록에 있다.

## 3. 분석

### 구조의 문제 (코드에서 확인)

사전 질문은 updater의 어느 단계에 사람이 필요한지 **설명을 얻으려는 것**이고, 답이 무엇이든 진행하도록 만들었다. 그런데 답이 아예 없을 때만 전체를 멈추게 되어 있다. 다시 부르지도 않는다. 그래서 한 번의 일시적 오류로도 그날 일이 끝난다. 이 부분은 원인이 무엇이든 고쳐야 한다.

### 오류의 원인 후보 (아직 미확인)

0.4.82와 0.4.83은 명령, agent, 환경변수, 출력 방식, 권한 설정이 같다. 달라진 것은 **질문의 길이와 내용**이다. 두 버전 모두 updater의 `SKILL.md`를 최대 60,000자까지 질문에 붙인다.

| 후보 | 이유 | 맞다면 보이는 숫자 |
|---|---|---|
| 가. 인자 길이 한도 | 질문 전체를 명령의 인자 하나로 넘긴다. Linux는 인자 하나가 131,072바이트를 넘으면 시작하지 않는다. 한글은 한 글자가 3바이트라 약 4만 4천 자부터 넘는다 | `E` 첫째 12, 다섯째 1 |
| 나. 시간 초과 | 0.4.82는 짧은 판단 하나, 0.4.83은 여섯 단계와 근거 문장을 물어 더 오래 걸린다. 한도는 420초로 같다 | `E` 첫째 10 |
| 다. 입력 한도 | 모델이 받는 길이를 넘었다 | `E` 첫째 16 |
| 라. 일시적 오류 | 서버, 네트워크, 사용량 제한, 로그인 | `E` 첫째 2, 5, 11, 13 |

가는 사외에서 재현했다. 한글 `SKILL.md`를 약 150 KB로 만들자 0.4.83과 같은 호출은 시작하지 못했고(12), 같은 글을 표준 입력으로 주자 답했다. 다만 사내 `SKILL.md`의 길이를 모르므로 실제 원인인지는 `read`로 확인해야 한다.

## 4. 확인 스크립트

표준 라이브러리만 쓴다. 0.4.83이 남긴 `data/knowledge_night` 폴더의 프로그램을 불러 쓰며 **설치본은 고치지 않는다.** job-list를 그 뒤 버전으로 올렸어도 이 폴더는 남아 있다.

```bash
python3 -B night_debug.py read     # 기록만 읽는다. 모델을 부르지 않는다
python3 -B night_debug.py ping     # 호출 시험 여덟 가지. 정상이면 몇 분, 모두 시간 초과면 한 시간쯤
```

`ping`은 `nohup`으로 백그라운드에서 돌려도 된다. 보내는 것은 덧셈 질문, 의미 없는 채움 글, 그리고 0.4.83이 이미 보냈던 사전 질문이다.

```python
#!/usr/bin/env python3
"""job-list 0.4.83 심야 지식 초안의 모델 호출 오류를 확인하고 이어서 돌린다. 표준 라이브러리만 쓴다. 설치본은 고치지 않는다.

python3 -B night_debug.py read                   0.4.83의 기록만 읽는다(E 줄). 모델을 부르지 않는다
python3 -B night_debug.py ping                   호출 시험 여덟 가지(P, T 줄)
python3 -B night_debug.py draft [--way 방법]     사전 질문 없이 지식 항목 하나의 초안을 만든다(B, D 줄)
"""
import argparse
import contextlib
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path.home() / 'l1sw-private-skills/job-list'
PLACE = ROOT / 'data/knowledge_night'
RECORD = ROOT / 'output/knowledge_night/v0483/EVIDENCE_local_only.txt'
sys.dont_write_bytecode = True
sys.path.insert(0, str(PLACE))
ONE_ARGUMENT = 131072                              # Linux에서 인자 하나가 가질 수 있는 바이트
PAUSES = (60, 300)
SHORT = '1+1은? 숫자만 답해줘.'
WAYS = ('arg', 'stdin', 'build')                   # 0.4.83과 같은 방법, 표준 입력, 표준 입력과 기본 agent
CAUSES = (                                         # 위에서부터 먼저 맞는 것
    (16, r'context.{0,30}(?:length|window|limit|overflow|exceed)|(?:maximum|max).{0,20}tokens|prompt is too long|too many tokens|input.{0,20}too long'),
    (1, r'unknown (?:option|argument|command)|unrecognized (?:option|argument|command)|did you mean|^\s*(?:usage|options|commands):'),
    (13, r'rate.?limit|too many requests|\b429\b|quota|overloaded'),
    (2, r'unauthori[sz]ed|unauthenticated|invalid.api.key|authentication|not logged in|login|forbidden|\b40[13]\b|token.{0,40}(?:expired|invalid)'),
    (3, r'model.{0,40}(?:not found|unavailable|not supported)|unknown model|provider.{0,40}not found|ProviderModelNotFound|no providers?'),
    (11, r'unexpected server error|UnknownError'),
    (6, r'command not found|env: .*no such file|cannot find module|GLIBC|exec format'),
    (5, r'ECONN|ETIMEDOUT|ENOTFOUND|EAI_AGAIN|certificate|self.signed|fetch failed|unable to connect|network|socket|\b50[0234]\b'),
    (4, r'config(?:uration)?\b.{0,80}(?:invalid|error|not valid)|invalid.{0,40}config|ConfigInvalid|ConfigJson|agent.{0,40}not found'),
    (7, r'EACCES|EPERM|permission denied|read-only file|ENOSPC|no space|database|sqlite|locked|ENOENT|no such file'),
)


def kind(text):
    text = re.sub(r'\x1b\[[0-9;]*[A-Za-z]', '', text)
    for number, rule in CAUSES:
        if re.search(rule, text, re.I | re.M):
            return number
    return 9 if re.sub(r'^> .*$', '', text, flags=re.M).strip() else 8


def errors(raw):
    return '\n'.join(x for x in raw.split('\n') if '"error"' in x[:20])[-4000:]


def judge(night, code, raw, said):
    """20 답함, 10 시간 초과, 12 시작하지 못함, 14 답이 비었음, 나머지는 오류 종류."""
    words, _, wrong = night.told(raw)
    if code is None:
        return 10
    if code == -1:
        return 12
    if code or (wrong and not words.strip()):
        return kind(said[-4000:] + '\n' + errors(raw))
    return 20 if words.strip() else 14


def old_question(night, use):
    """0.4.83이 보낸 사전 질문을 그대로 다시 만든다. 보내지는 않는다."""
    held, real, load = [], night.ask, night.load
    made = night.coverage.collect(use['knowledge'], {}, None)          # 읽기만 한다
    row = night.choose(made, {}, []) or made['items'][0]
    night.ask = lambda _use, prompt, *_: held.append(prompt) or ('', [], night.ERROR)
    night.load = lambda path, other: {} if Path(path).name == 'probe.json' else load(path, other)
    try:
        night.question(use, row, PLACE, [])
    finally:
        night.ask, night.load = real, load
    return held[0]


def read(night, use):
    """E 줄: 원인, 종료 코드, 걸린 초, 사전 질문의 킬로바이트, 인자 한도를 넘나(1 넘음, 2 안 넘음)."""
    try:
        text = RECORD.read_text(encoding='utf-8', errors='replace')
    except OSError:
        text = ''
    rows = re.findall(r'(?m)^opencode\tl1-night-question\tcode (\S+)\t(\d+) s\t\d+ tool calls\t(.*)$', text)
    size = len(old_question(night, use).encode())
    tail = '%d %d' % (size // 1024, 1 if size >= ONE_ARGUMENT else 2)
    if not rows:
        return 'E: 0 - 0 ' + tail
    code, seconds, said = rows[-1]
    # 사전 질문에서 끝난 실행: question은 있고 work는 없다
    old = [p for p in sorted((PLACE / 'runs').glob('*/question.jsonl')) if not (p.parent / 'work.jsonl').exists()]
    raw = old[-1].read_text(encoding='utf-8', errors='replace') if old else ''
    cause = judge(night, None if code == 'None' else int(code), raw, said)
    print('사내에서만 볼 것: %s\n                  %s' % (RECORD, old[-1] if old else '-'))
    return 'E: %d %s %s %s' % (cause, code, seconds, tail)


def call(night, use, prompt, seconds, tools, keep, way, plain=False):
    """(글, 도구 호출, 원인, 걸린 초, 오류 글). 권한 규칙은 설치본의 것을 그대로 쓴다."""
    allow = night.rules(use, tools)
    agent = 'build' if way == 'build' else 'l1-night' if tools else 'l1-night-question'
    own = dict(permission=allow) if way == 'build' else dict(mode='primary', description='Night knowledge work', permission=allow)
    config = json.dumps({'permission': allow, 'plugin': [], 'share': 'disabled', 'agent': {agent: own}}, ensure_ascii=False)
    env = dict(night.surroundings(Path(use['home']), use['opencode'], use.get('gateway')), OPENCODE_CONFIG_CONTENT=config)
    code, proc, began = None, None, time.time()
    with tempfile.TemporaryDirectory(prefix='ask-', dir=str(keep.parent)) as stage, tempfile.TemporaryFile() as err, tempfile.TemporaryFile() as sent:
        Path(stage, 'opencode.json').write_text(config, encoding='utf-8')
        given = way != 'arg'
        if given:
            sent.write(prompt.encode())
            sent.seek(0)
        line = [use['opencode'], 'run', '--dir', stage, *([] if plain else ['--agent', agent]), '--format', 'json', *([] if given else [prompt])]
        with keep.open('wb') as out:
            try:
                proc = subprocess.Popen(line, cwd=stage, env=env, stdin=sent if given else subprocess.DEVNULL, stdout=out, stderr=err, start_new_session=True)
                code = proc.wait(timeout=seconds)
            except subprocess.TimeoutExpired:
                pass
            except OSError as error:
                code = -1
                err.write(str(error).encode())
            finally:
                if proc is not None:
                    with contextlib.suppress(OSError, subprocess.TimeoutExpired):
                        os.killpg(proc.pid, signal.SIGKILL)        # 이 호출이 만든 프로세스만 끝낸다
                        proc.wait(timeout=5)
        err.seek(0)
        said = night.ANSI.sub('', err.read(65536).decode('utf-8', 'replace'))
    raw = keep.read_text(encoding='utf-8', errors='replace')
    words, calls, _ = night.told(raw)
    return words, calls, judge(night, code, raw, said), int(time.time() - began), ' '.join(said.split())[-300:]


def ping(night, use):
    real = old_question(night, use)
    filler = SHORT + '\n아래는 길이를 맞춘 의미 없는 글이다.\n' + '가나다 시험 줄\n' * (len(real.encode()) // 20)
    folder = Path(tempfile.mkdtemp(prefix='debug-', dir=str(PLACE)))
    tests = ((SHORT, False, 'arg', True, 150), (SHORT, False, 'arg', False, 150), (SHORT, False, 'stdin', False, 150), (SHORT, False, 'build', False, 150),
             (SHORT, True, 'stdin', False, 150), (filler, False, 'stdin', False, 420), (real, False, 'arg', False, 1200), (real, False, 'stdin', False, 1200))
    got, took = [], []
    for i, (prompt, tools, way, plain, limit) in enumerate(tests, 1):
        _, _, cause, seconds, said = call(night, use, prompt, limit, tools, folder / ('case_%d.jsonl' % i), way, plain)
        (folder / ('case_%d.err' % i)).write_text(said, encoding='utf-8')
        got.append(cause)
        took.append(seconds)
        print('시험 %d: %s (%d초)' % (i, '답함' if cause == 20 else '원인 %d' % cause, seconds), flush=True)
    print('사내에서만 볼 것: %s' % folder)
    return 'P: %s\nT: %s' % (' '.join(map(str, got)), ' '.join(map(str, took)))


def draft(night, use, way, minutes):
    """설치본의 실행 절차(전후 사본, 권한 규칙, 검사, 되돌리기)를 그대로 쓰고 호출 방법과 사전 질문만 바꾼다."""
    told = dict(tries=0, cause=0)

    def ask(use, prompt, seconds, tools, keep, notes):
        until = time.time() + (minutes * 60 if minutes else seconds)
        while True:
            told['tries'] += 1
            words, calls, cause, took, said = call(night, use, prompt, max(1, until - time.time()), tools, keep, way)
            told['cause'] = cause
            notes.append('opencode\t%s\tcause %d\t%d s\t%d tool calls\t%s' % (way, cause, took, len(calls), said))
            # 도구를 한 번도 쓰지 않은 오류만 다시 부른다. 이미 시작한 작업은 되풀이하지 않는다
            if cause in (10, 20) or calls or told['tries'] > len(PAUSES) or time.time() + PAUSES[told['tries'] - 1] + 60 > until:
                return words, calls, night.SLOW if cause == 10 else 0 if cause == 20 else night.ERROR
            print('원인 %d, %d초 뒤 다시 부른다' % (cause, PAUSES[told['tries'] - 1]), flush=True)
            time.sleep(PAUSES[told['tries'] - 1])

    night.ask = ask
    night.question = lambda *_: (0, [0] * len(night.STEPS))            # 묻지 않는다. 초안을 만드는 일을 막지 않는다
    r = night.run('debug')
    if r is None:
        print('다른 심야 실행이 돌고 있다. 끝난 뒤 다시 한다.')
        return None
    print('사내에서만 볼 것: %s' % (PLACE / 'EVIDENCE_local_only.txt'))
    if r['outcome'] == night.SAVED:
        print('초안: %s' % (night.DRAFTS / (r['item'] + '.md')))
    return r, '%s\nD: %d %d %d %d %d %d %d' % (night.line(r), WAYS.index(way) + 1, told['tries'], told['cause'], r['calls'], r['denied'], (r['seconds'] + 59) // 60,
                                         1 if r['docs'] == r['docs_after'] else 2)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('what', choices=('read', 'ping', 'draft'))
    p.add_argument('--way', choices=WAYS, default='stdin')
    p.add_argument('--minutes', type=int, default=0, help='초안 하나의 한도(분). 없으면 설치본의 값')
    o = p.parse_args()
    os.umask(0o077)
    try:
        import knowledge_night as night
        use = night.load(PLACE / 'config.json', {})
        for name in ('ask', 'question', 'night', 'run', 'rules', 'surroundings', 'told', 'choose', 'coverage', 'STEPS', 'DRAFTS'):
            getattr(night, name)
        if not use.get('opencode') or not Path(use['updater'], 'SKILL.md').is_file():
            raise AttributeError('config.json')
    except (ImportError, AttributeError, KeyError) as error:
        print('0.4.83이 남긴 심야 실행 폴더를 쓸 수 없다: %s' % error)
        return 2
    if o.what == 'read':
        print(read(night, use))
        return 0
    if o.what == 'ping':
        print(ping(night, use))
        return 0
    got = draft(night, use, o.way, o.minutes)
    if got:
        print(got[1])
    return 0 if got and got[0]['outcome'] in night.WELL else 1


if __name__ == '__main__':
    sys.exit(main())
```

### E 줄 (read)

`E: 원인 종료코드 걸린초 질문크기(KB) 한도`

- 종료 코드 `None`은 시간 초과, `-1`은 시작하지 못함, `-`는 기록 없음이다.
- 마지막은 인자 한도를 1 넘음, 2 넘지 않음이다. 지금의 `SKILL.md`로 계산하므로 그 뒤에 updater가 바뀌었으면 다를 수 있다.

### 원인 번호

| 숫자 | 뜻 | 숫자 | 뜻 |
|---|---|---|---|
| 20 | 답함 | 8 | 오류 글이 없음 |
| 1 | 모르는 옵션 | 9 | 그 밖의 오류 |
| 2 | 로그인이나 인증 | 10 | 시간 초과 |
| 3 | 모델이나 provider를 찾지 못함 | 11 | 서버 오류라고만 나옴 |
| 4 | 설정이 잘못됨 | 12 | 시작하지 못함 |
| 5 | 네트워크나 인증서 | 13 | 사용량 제한 |
| 6 | 명령이나 모듈이 없음 | 14 | 정상 종료했으나 답이 비었음 |
| 7 | 권한, 공간, 잠긴 DB, 없는 파일 | 16 | 입력 길이 한도 |

분류는 오류 글의 낱말로 한다. 원문과 다르면 **원문을 따른다.** 8, 9, 11이면 `~/.local/share/opencode/log/`의 가장 새 파일에서 진짜 이유를 찾는다.

### P 줄 (ping)의 여덟 자리

`T` 줄은 같은 순서의 걸린 초다.

| 자리 | 호출 | 보는 것 |
|---|---|---|
| 1 | 짧은 질문, agent 지정 없음 | 기본 |
| 2 | 짧은 질문, 0.4.83과 같은 방법 | agent와 권한 설정 |
| 3 | 2와 같고 표준 입력으로 | 표준 입력을 받는가 |
| 4 | 3과 같고 기본 agent `build` | 자체 agent의 문제인가 |
| 5 | 짧은 질문, 초안 작업용 agent와 권한 | 초안 작업을 부를 수 있는가 |
| 6 | 사전 질문과 길이가 비슷한 채움 글 | 길이 |
| 7 | **0.4.83의 사전 질문 그대로** | 오류가 다시 나는가 |
| 8 | 7과 같은 글을 표준 입력으로 | 인자 한도인가 |

7과 8의 한도는 420초가 아니라 1,200초다.

| 결과 | 원인 |
|---|---|
| 7만 12 | 가. 인자 한도 |
| 7과 8이 20이고 `T`가 420을 넘음 | 나. 시간이 모자랐다 |
| 6, 7, 8이 16 또는 오류 | 다. 길이 |
| 1부터 모두 오류 | 라. 번호에 따라 로그인, 네트워크, 설정을 본다 |
| 3만 오류이고 2는 정상 | 사내 버전이 표준 입력을 받지 않는다. 초안은 `--way arg`로 한다 |
| 2, 3, 5만 오류이고 4는 정상 | 자체 agent를 받지 않는다. 초안은 `--way build`로 한다 |
| 모두 20이고 시간도 짧음 | 라. 그때만의 일시적 오류였다. `E`의 번호가 그 종류다 |

## 5. 고치고 초안 만들기

```bash
nohup python3 -B night_debug.py draft > draft.out 2>&1 &
```

`draft`는 0.4.83의 절차를 그대로 쓰고 두 가지만 바꾼다.

1. **사전 질문을 하지 않는다.** 바로 updater로 분석해 초안을 쓰게 한다.
2. **요청을 표준 입력으로 준다.** 모델이 도구를 한 번도 쓰지 않고 오류로 끝나면 1분 뒤와 5분 뒤에 다시 부른다.

나머지 보호 장치는 같다. 지식 폴더와 updater의 사본을 먼저 남기고, 승인이나 강제 실행 옵션을 막고, 지식 폴더나 스킬 코드가 바뀌면 되돌린다. 한도는 90분이며 `--minutes 150`처럼 늘릴 수 있다. 한 항목만 하고 끝나며 crontab은 바꾸지 않는다.

### 원인별 조치

| 원인 | 조치 |
|---|---|
| 12이고 인자 한도 1 | 선택 없이 `draft`. 표준 입력이라 한도에 걸리지 않는다 |
| 10 | 선택 없이 `draft`. 오래 걸리던 사전 질문이 없다. 초안도 시간 초과면 `--minutes 150` |
| 16 | 선택 없이 `draft`. 긴 안내문을 한꺼번에 보내지 않고 모델이 읽어 쓴다 |
| 5, 11, 13 | 시간을 두고 `draft`. 되풀이되면 평소 셸과 프록시, `NO_PROXY`, 인증서 변수를 비교한다 |
| 2 | `opencode auth list`로 확인하고 로그인이 필요하면 사용자에게 요청 |
| 3, 4 | `opencode models`와 사용자 설정을 비교해 가리키는 키를 고친다. 먼저 백업한다 |
| 1, 14 | `--way build` |
| 6, 12이고 인자 한도 2 | `data/knowledge_night/config.json`의 `opencode`가 평소 쓰는 실행 파일인지 본다. 다르면 백업 뒤 그 값만 고친다 |
| 7 | 오류 글이 가리키는 경로의 권한, 공간, 다른 실행이 잡은 DB를 본다 |

같은 조치를 되풀이하지 않는다. 여섯 번 고쳐도 같으면 멈추고 시도한 것을 사용자에게 정리한다.

### 호출은 되는데 초안이 없을 때

B 줄은 `결과, 사전 질문, updater 사용, 이유 두 자리, 되돌림, 다른 곳 그대로`다. 사전 질문은 하지 않으므로 둘째는 항상 0이다.

| B의 첫째 | 뜻 | 할 일 |
|---|---|---|
| 1 | 초안 만듦 | 끝. 초안을 사용자에게 보인다 |
| 2 | 코드에 없는 기능 | 모델의 근거를 확인하고 한 번 더 돌리면 다음 항목을 한다 |
| 3 | 사람이 필요하다며 멈춤 | 이유가 21 시작, 22 범위, 23 분석, 24 초안, 25 저장, 26 게시 가운데 어디인지 본다. updater의 승인 규칙을 우회하지 말고 그 단계와 근거 문장을 사용자에게 알린다 |
| 4, 5 | 호출 오류, 시간 초과 | 위 표로 돌아간다 |
| 6 | 확인에 걸림 | 01 지식 폴더가 바뀜, 02 초안 파일 없음, 04 승인 표시, 05 항목 번호 없음, 06 스킬 코드 변경, 11 updater를 쓰지 않음, 12 끝맺음 없음. 나온 글은 `runs/<시각>/refused`에 있다 |
| 7 | 쉬는 경우 | 07은 30분 안에 바뀐 지식 문서가 있음. 기다렸다가 다시 한다. 09는 남은 항목 없음 |
| 8 | 초안이 나오지 않음 | `EVIDENCE_local_only.txt`의 `said` 줄에서 모델의 마지막 말을 본다 |
| 9 | 프로그램 오류 | 같은 파일의 오류 이름을 회신에 한 단어로 적는다 |

모델이 쓰지 않은 내용을 손으로 채워 통과시키지 않는다.

### 해도 되는 것과 먼저 물을 것

| 구분 | 내용 |
|---|---|
| 해도 되는 것 | 기록 읽기, `night_debug.py` 실행과 임시 사본의 수정, 초안 폴더에 초안 만들기, OpenCode 사용자 설정과 위 `config.json`의 백업 뒤 수정 |
| 먼저 물을 것 | 로그인이나 키 발급, OpenCode 설치나 버전 변경, 여러 사람이 쓰는 설정, **초안을 지식 폴더에 저장하기** |
| 하지 않을 것 | 설치된 job-list와 updater 코드 수정, 지식 문서의 승인 표시, 그룹 게시, 소스와 Source Map 변경, 인증서 검증 끄기, 막힌 명령 옵션 풀기 |

## 6. 개선 · 다음 job-list에 넣을 것

사외 구현 담당이 맡는다. 코드 초안은 있으나 시험과 배포는 아직이다. 업무 GPT는 §7의 K와 O로 이 가운데 무엇이 맞는지 알려 주면 된다.

| 번호 | 지금 | 바꿀 것 |
|---|---|---|
| 1 | 사전 질문의 답이 없으면 전체가 멈춤 | 초안 작업을 먼저 한다. 설명용 질문은 초안이 안 나왔을 때만 마지막에 묻는다 |
| 2 | 한 번 실패하면 끝 | 덧셈 질문으로 통하는 호출 방법을 찾고, 1분과 5분 간격으로 세 번까지 다시 한다 |
| 3 | 요청 글을 인자로만 넘김 | 길면 표준 입력으로 넘긴다 |
| 4 | `SKILL.md`를 6만 자까지 붙임 | 승인, 질문, 선택에 관한 줄과 제목만 추려 1만 6천 자 안으로 줄인다 |
| 5 | 오류, 시간 초과, 빈 답을 모두 4로 알림 | 원인 번호, 걸린 시간, 통한 방법을 따로 회신한다 |
| 6 | 첫 항목이 호출 오류면 밤마다 도는 줄을 지움 | 호출 오류나 시간 초과면 남겨 다음 밤에 다시 한다. 사흘 연속 실패하면 지금처럼 지운다 |

**밤마다 이어지는 실행은 다음 버전이 켠다.** 그 전에는 `draft`를 돌릴 때마다 한 항목씩 만들 수 있다. 여기서 만든 초안은 다음 버전도 그대로 알아보고 같은 항목을 다시 하지 않는다.

## 7. 회신 형식

스크립트가 찍은 E, P, T, B, D 줄은 그대로 쓰고 K와 O만 직접 적는다.

```text
E: 12 -1 0 152 1
P: 20 20 20 20 20 20 12 20
T: 6 2 2 2 2 2 0 2
B: 1010001 CK=3
D: 2 1 20 34 2 41 1
K: 12 1 2
O: -
```

위 값은 모양을 보이는 예시다.

- **D**: 차례로 호출 방법(1 인자, 2 표준 입력, 3 표준 입력과 `build`), 부른 횟수, 마지막 원인 번호, 도구 호출 수, 거절된 호출 수, 걸린 분, 지식 문서 수(1 그대로, 2 달라짐).
- **K 첫째**: 확인한 원인 번호. 확인 못했으면 0.
- **K 둘째**: 근거. 1 고쳐서 풀린 것으로 확인, 2 오류 원문과 시험이 일치, 3 둘 중 하나만, 0 없음.
- **K 셋째**: 고칠 곳. 1 사내 로그인이나 설정, 2 job-list의 호출 방법, 3 둘 다, 4 일시적이라 재시도면 충분, 0 모름.
- **O**: 마지막 `draft`에 쓴 선택. 없으면 `-`. 스크립트를 고쳤으면 무엇을 고쳤는지 한 문장을 더한다.

## 8. 확인한 범위

- 사외 Linux에서 실제 OpenCode 1.19.6, 가짜 모델 서버, 만든 updater로 시험했다. 사전 질문만 거절하는 서버에서 `ping`은 7과 8만 16으로 가렸고 `draft`는 초안을 만들었다. 한 번 거절된 뒤의 재시도, `--way arg`와 `--way build`, 계속 거절될 때 세 번 만에 멈추는 것도 확인했다. 재시도 시험은 기다리는 시간만 몇 초로 줄여서 했다. 모든 경우에 지식 폴더는 그대로였다.
- 모델이 답하지 않을 때 `--minutes 1`로 시간 초과(10)로 끝나고 지식 폴더가 그대로인 것도 확인했다.
- 사내 OpenCode와 모델, 실제 updater와 소스에서는 실행하지 않았다.
