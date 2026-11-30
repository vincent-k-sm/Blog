#!/usr/bin/env python3
"""블로그 원고 문체 지문 검사기 (작성자 페르소나 가이드 부록)

사용:
    python3 tools/style_check.py gh_blog/기획/*.md gh_blog/게임기획/*.md
    python3 tools/style_check.py <원고.md> --strict   # 기준 미달이면 exit 1

기준값은 /workspace/research/작성자-페르소나-가이드.md 의 '합격 기준' 표에서 가져왔다.
원본 코퍼스(기획/01~06)는 마침표 11.9개/1,000자, 마침표 없이 끝나는 줄 74%,
줄당 40.2자. 현재 AI 재작성본은 24.1개/1,000자, 44%, 66.9자.
"""
import re
import sys
import os
import glob

AIMARK = '🤖'

# 하드 기준 (--strict 에서 exit 1). 원본 01~06의 값에 여유를 둔 범위다.
LIMITS = {
    'period_per_1k': (6, 19),      # 마침표 개수 / 1,000자  (원본 11.9 / 현재본 24.1)
    'no_end_line': (45, 100),      # 마침표 없이 끝나는 줄 비율(%)  (원본 74 / 현재본 44)
    'chars_per_line': (28, 66),    # 줄당 글자 수  (원본 40.2 / 현재본 66.9)
    'contrast': (0, 2),            # '가 아니라' + '은/는 아닙니다' 횟수
    'pilot': (0, 1),               # 미확인 1인칭 경험 표지(파일럿/제가 겪어 보니)
}
# 경고만 하는 지표 (원고 성격에 따라 정당할 수 있다)
WARN = {
    'fence': (0, 6),               # 코드블록 개수 (원본 0~3, 현재 게임기획 6~10)
    'table': (0, 12),              # 마크다운 표 행 수
    'author_case': (0, 7),         # '작성자의 경우' + '개인적으로' — 서명 지표이므로 적으면 오히려 의심
}

PATTERNS = {
    'contrast': r'(가|이) 아니라|(은|는) 아닙니다|(은|는) 아니고',
    'pilot': r'파일럿|제가 겪어|직접 해 보니|제 경험',
    'author_case': r'작성자의 경우|개인적으로',
    'old_vocab': r'상기|이 하 |추 후|무방합니다|용이',
    'maxim': r'결국|본질|핵심은|~의 절반|여기가 전부',
}


def load(path):
    t = open(path, encoding='utf-8').read()
    i = t.find(AIMARK)
    if i > 0:                       # 하단 AI 프롬프트 섹션은 원고 본문이 아니므로 뺀다
        t = t[:i]
    return t


def prose_lines(text):
    out, code = [], False
    for line in text.split('\n'):
        s = line.strip()
        if s.startswith('```'):
            code = not code
            continue
        if code or not s or s.startswith('![') or s.startswith('<br'):
            continue
        s = re.sub(r'^>\s?', '', s)
        s = re.sub(r'^[-*+]\s+', '', s)
        if s:
            out.append(s)
    return out


def measure(path):
    raw = load(path)
    lines = prose_lines(raw)
    txt = ' '.join(lines)
    n = max(len(txt), 1)
    m = {
        'doc': os.path.basename(path),
        'chars': len(txt),
        'period_per_1k': round(1000 * txt.count('.') / n, 1),
        'no_end_line': round(100 * sum(1 for l in lines if not re.search(r'[.?!]$', l)) / max(len(lines), 1)),
        'chars_per_line': round(n / max(len(lines), 1), 1),
        'fence': len(re.findall(r'^\s*```', raw, re.M)) // 2,
        'table': sum(1 for l in raw.split('\n') if l.strip().startswith('|')),
    }
    for key, pat in PATTERNS.items():
        m[key] = len(re.findall(pat, txt))
    return m


def check(m, table):
    bad = []
    for k, (lo, hi) in table.items():
        v = m.get(k)
        if v is None:
            continue
        if not (lo <= v <= hi):
            bad.append(f"{k}={v} (기준 {lo}~{hi})")
    return bad


def main(argv):
    strict = '--strict' in argv
    args = [a for a in argv[1:] if not a.startswith('--')]
    paths = []
    for a in args:
        paths += glob.glob(a) or [a]
    paths = [p for p in paths if os.path.isfile(p) and not p.endswith('README.md')]
    if not paths:
        print(__doc__)
        return 2

    cols = ['doc', 'chars', 'period_per_1k', 'no_end_line', 'chars_per_line',
            'contrast', 'pilot', 'author_case', 'old_vocab', 'fence', 'table']
    print(' | '.join(cols))
    fails = 0
    for p in paths:
        m = measure(p)
        print(' | '.join(str(m.get(c, '')) for c in cols))
        bad = check(m, LIMITS)
        warn = check(m, WARN)
        if bad:
            fails += 1
            print(f'   ✗ {m["doc"]}: ' + ', '.join(bad))
        if warn:
            print(f'   · {m["doc"]}: (참고) ' + ', '.join(warn))
    print(f'\n검사 {len(paths)}편, 기준 미달 {fails}편')
    return 1 if (strict and fails) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
