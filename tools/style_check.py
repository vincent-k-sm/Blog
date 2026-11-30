#!/usr/bin/env python3
"""블로그 원고 문체 지문 검사기 (작성자 페르소나 가이드 부록)

사용 (저장소 루트에서):
    python3 tools/style_check.py "기획/*.md" "게임기획/*.md"
    python3 tools/style_check.py <원고.md> --strict   # 기준 미달이면 exit 1

기준값은 작성자-페르소나-가이드.md 의 '합격 기준' 표에서 가져왔다.
원본 코퍼스(기획/01~06)는 마침표 11.9개/1,000자, 마침표 없이 끝나는 줄 74%,
줄당 40.2자. 현재 AI 재작성본은 24.1개/1,000자, 44%, 66.9자.

2026-11-30 추가된 5가지 기준(원본 01~06 대비 사용자 지적):
  1) block_run    3~5줄짜리 비슷한 크기 문단이 연속으로 반복된 최대 횟수 (원본 1, 여유 3)
  2) aphorism     문단 마지막 줄의 압축 격언·아포리즘 ("A는 ~이고, B는 ~입니다", "~의 절반입니다")
  3) prescriptive 규범 선언투 ("~해야 합니다", "원칙입니다", "유일한", "넣지 않습니다")
  4) generic_case 범용 예시 돌려막기 ("문서 작성 서비스", "콘텐츠 서비스", "쇼핑몰" 등)
  5) bullets      불릿 줄 수 (줄글만으로 위계가 평평해지는 것을 막는다)
"""
import re
import sys
import os
import glob
import statistics

AIMARK = '🤖'

# 하드 기준 (--strict 에서 exit 1). 원본 01~06의 값에 여유를 둔 범위다.
LIMITS = {
    'period_per_1k': (6, 19),      # 마침표 개수 / 1,000자  (원본 11.9 / 현재본 24.1)
    'no_end_line': (45, 100),      # 마침표 없이 끝나는 줄 비율(%)  (원본 74 / 현재본 44)
    'chars_per_line': (28, 66),    # 줄당 글자 수  (원본 40.2 / 현재본 66.9)
    'contrast': (0, 2),            # '가 아니라' + '은/는 아닙니다' 횟수
    'pilot': (0, 1),               # 미확인 1인칭 경험 표지(파일럿/제가 겪어 보니)
    'block_run': (0, 3),           # 3~5줄 문단이 연속으로 반복된 최대 횟수 (원본 최대 1, 여유 3)
    'aphorism': (0, 0),            # 문단 끝 압축 격언·아포리즘 (원본 0)
    'prescriptive': (0, 2),        # 규범 선언투 (원본 0)
    'generic_case': (0, 1),        # 범용 예시 돌려막기 (원본 0)
    'bullet_deficit': (0, 0),      # 불릿 최소선: 본문 900자당 1줄 (짧은 글은 완화)
}
# 경고만 하는 지표 (원고 성격에 따라 정당할 수 있다)
WARN = {
    'fence': (0, 6),               # 코드블록 개수 (원본 0~3, 현재 게임기획 6~10)
    'table': (0, 12),              # 마크다운 표 행 수
    'author_case': (0, 7),         # '작성자의 경우' + '개인적으로' — 서명 지표이므로 적으면 오히려 의심
    'flat_ratio': (0, 55),         # 3~5줄 문단 비율(%) — 정사각형 블록이 많으면 평평해 보인다
    'mixed_sec': (2, 99),          # 불릿과 줄글이 함께 있는 섹션 수
}

PATTERNS = {
    'contrast': r'(가|이) 아니라|(은|는) 아닙니다|(은|는) 아니고',
    'pilot': r'파일럿|제가 겪어|직접 해 보니|제 경험',
    'author_case': r'작성자의 경우|개인적으로',
    'old_vocab': r'상기|이 하 |추 후|무방합니다|용이',
    'maxim': r'결국|본질|핵심은|~의 절반|여기가 전부',
    # 규범 선언투: "전부 채워져야 합니다", "바꾸지 않는 것이 원칙입니다", "넣지 않습니다", "유일한 목록이어야 합니다"
    # (서술형 부정 "확인하지 않습니다" 는 세지 않는다)
    'prescriptive': (r'(?:해야|되어야|여야|져야)\s*(?:합니다|한다|됩니다)'
                     r'|원칙(?:입니다|으로)'
                     r'|유일(?:한|하게)'
                     r'|반드시\s*[가-힣]{0,8}\s*(?:합니다|하십시오)'
                     r'|(?:넣지|두지|빼지)\s*않(?:습니다|는다)'),
    # 범용 예시 돌려막기 (스터디 매칭은 작성자의 실제 토이프로젝트라 제외)
    'generic_case': r'문서 작성 서비스|콘텐츠 서비스|쇼핑몰|커머스|예약 서비스|배달 앱|배달 서비스',
}

# 압축 격언·아포리즘 클로징 — 문단 마지막 줄에서만 본다.
APHORISM = [
    r'(?:은|는)\s+[^,.]{1,22}(?:이고|이며)[^.]{0,12}(?:입니다|이다)',   # "A는 ~이고, B는 ~입니다"
    r'(?:의|가|이)\s*(?:절반|전부|전제)(?:입니다|이다)',                # "~의 절반입니다"
    r'(?:은|는)\s+(?:다릅니다|같습니다)\.?$',                          # "A와 B는 다릅니다"
]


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


def blocks(text):
    """문단 블록 목록. 각 항목은 (kind, [줄, ...]) 이고 kind 는 p(줄글)/b(불릿)."""
    out, cur, code = [], [], False
    for line in text.split('\n'):
        s = line.strip()
        if s.startswith('```'):
            if cur:
                out.append(cur); cur = []
            code = not code
            out.append([('c', ['```'])])
            continue
        if code:
            continue
        if not s or s.startswith('![') or s.startswith('<br'):
            if cur:
                out.append(cur); cur = []
            out.append([('i', [''])])
            continue
        if s.startswith('>'):          # 제목·인용 — 문단 반복 계산을 끊는 경계로 둔다
            if cur:
                out.append(cur); cur = []
            out.append([('h', [s])])
            continue
        kind = 'b' if re.match(r'^[-*+]\s+', s) else 'p'
        body = re.sub(r'^[-*+]\s+', '', s)
        if cur and cur[0][0] != kind:
            out.append(cur); cur = []
        cur.append((kind, [body]))
    if cur:
        out.append(cur)
    return out


STOP = set('''문서 기획 우리 이것 저것 그런 이런 경우 때 수 것 등 및 그리고 하지만 그래서
있습니다 없습니다 합니다 됩니다 보면 하면 이고 이며 에서 으로 하고 있는 없는 같은 다른
때문입니다 때문입니다 저는 제가 작성자 단계 내용 화면 정리 기준 예시 일부 정도 전체'''.split())


def case_depth(paras):
    """한 사례를 파고든 깊이의 대리 지표: 여러 문단에 반복되는 낱말이 연속 문단 몇 개에 걸쳐 나오는가."""
    texts = [' '.join(l for _, ls in b for l in ls) for b in paras]
    if len(texts) < 3:
        return 1
    freq = {}
    for t in texts:
        for w in set(re.findall(r'[가-힣]{2,5}', t)):
            if w in STOP:
                continue
            freq.setdefault(w, [0, 0])
            freq[w][0] += 1
            freq[w][1] += t.count(w)
    cands = [w for w, (pc, _) in freq.items() if pc >= 3 and pc <= max(len(texts) * 0.6, 3)]
    best = 1
    for w in sorted(cands, key=lambda x: -freq[x][1])[:25]:
        run = 0
        for t in texts:
            if w in t:
                run += 1
                best = max(best, run)
            else:
                run = 0
    return best


def measure(path):
    raw = load(path)
    lines = prose_lines(raw)
    txt = ' '.join(lines)
    n = max(len(txt), 1)
    bs = blocks(raw)
    paras = [b for b in bs if b[0][0] == 'p']
    plens = [len(b) for b in paras]
    run = best = 0
    for b in bs:                     # 제목·코드블록·이미지에서 다시 센다
        if b[0][0] != 'p':
            run = 0
            continue
        L = len(b)
        if 3 <= L <= 5:
            run += 1
            best = max(best, run)
        else:
            run = 0
    flat = round(100 * sum(1 for L in plens if 3 <= L <= 5) / max(len(plens), 1))
    aph = 0
    for b in paras:
        last = b[-1][1][-1].strip()
        if any(re.search(p, last) for p in APHORISM):
            aph += 1
    # 섹션(제목 단위) 안에서 불릿과 줄글이 함께 있는지
    # 제목은 blocks() 대상에서 빠지므로, '>' 제목 줄을 기준으로 원문을 다시 나눈다
    mixed = 0
    chunks = re.split(r'^\s*>\s*#+.*$', raw, flags=re.M)
    for ch in chunks:
        cb = [b for b in blocks(ch)]
        nb = sum(len(b) for b in cb if b[0][0] == 'b')
        np_ = len([b for b in cb if b[0][0] == 'p'])
        if nb >= 1 and np_ >= 1:
            mixed += 1
    m = {
        'doc': os.path.basename(path),
        'chars': len(txt),
        'period_per_1k': round(1000 * txt.count('.') / n, 1),
        'no_end_line': round(100 * sum(1 for l in lines if not re.search(r'[.?!]$', l)) / max(len(lines), 1)),
        'chars_per_line': round(n / max(len(lines), 1), 1),
        'fence': len(re.findall(r'^\s*```', raw, re.M)) // 2,
        'table': sum(1 for l in raw.split('\n') if l.strip().startswith('|')),
        'block_run': best,
        'flat_ratio': flat,
        'aphorism': aph,
        'bullets': sum(1 for b in bs if b[0][0] == 'b' for _ in b),
        'mixed_sec': mixed,
    }
    m['bullet_deficit'] = max(0, len(txt) // 900 - m['bullets'])
    for key, pat in PATTERNS.items():
        if key == 'aphorism':
            continue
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
            'contrast', 'pilot', 'author_case', 'old_vocab',
            'block_run', 'flat_ratio', 'aphorism', 'prescriptive', 'generic_case',
            'bullets', 'bullet_deficit', 'mixed_sec', 'fence', 'table']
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
