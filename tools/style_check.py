#!/usr/bin/env python3
"""블로그 원고 문체 지문 검사기 (작성자 페르소나 가이드 부록)

사용 (저장소 루트에서):
    python3 tools/style_check.py "기획/*.md" "게임기획/*.md" "외주/*.md"
    python3 tools/style_check.py <원고.md> --strict   # 기준 미달이면 exit 1
    python3 tools/style_check.py <원고.md> --strict --min-images 4   # 이미지 최소선까지 검사
    python3 tools/style_check.py <원고.md> --publish  # 발행 전 체크리스트를 함께 출력

집필·검수·발행 규칙의 정본은 tools/집필-검수-규칙.md 이고, 기준값은 그 문서
1장의 표에서 가져왔다.
원본 코퍼스(기획/01~06)는 마침표 11.9개/1,000자, 마침표 없이 끝나는 줄 74%,
줄당 40.2자. 현재 AI 재작성본은 24.1개/1,000자, 44%, 66.9자.

2026-11-30 추가된 5가지 기준(원본 01~06 대비 사용자 지적):
  1) block_run    3~5줄짜리 비슷한 크기 문단이 연속으로 반복된 최대 횟수 (원본 1, 여유 3)
  2) aphorism     문단 마지막 줄의 압축 격언·아포리즘 ("A는 ~이고, B는 ~입니다", "~의 절반입니다")
  3) prescriptive 규범 선언투 ("~해야 합니다", "원칙입니다", "유일한", "넣지 않습니다")
  4) generic_case 범용 예시 돌려막기 ("문서 작성 서비스", "콘텐츠 서비스", "쇼핑몰" 등)
  5) bullets      불릿 줄 수 (줄글만으로 위계가 평평해지는 것을 막는다)

2026-12-02 추가된 기준(김승민 님 비서 도리 요청 — 온점 개행·문단 호흡):
  6) para_glue    마크다운이 문단 안 줄바꿈을 공백으로 합쳐 버려, 여러 문장이 한 덩어리
                  긴 문단으로 붙어 보이는 곳의 수. 문단 안 줄 끝에 <br>를 두거나
                  문단을 나누지 않으면 티스토리·GitHub 렌더에서 그대로 붙는다.
                  (원문 01~06 최대 2, 보정 전 재작성본 146곳)
  7) long_line    100자를 넘는 줄글·불릿 한 줄의 수(URL 줄 제외).
                  한 줄이 길면 모바일에서 2~3줄로 접혀 문단처럼 보인다. (원문 최대 3)

2026-12-02 추가된 발행 기준(집필-검수-규칙.md 2·4장):
  8) images       편당 본문 이미지 수. 트랙 최소선(기획 3~4, 게임기획 4, 외주 5~6)은
                  --min-images 로 검사한다. 기본은 세기만 한다(이미 발행된 01·02 예외).
  9) img_missing  저장소에 없는 이미지 링크 수. 하드 기준 0.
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
    'para_glue': (0, 4),           # 여러 문장이 한 문단으로 붙은 곳 (신규 원고 목표 0)
    'long_line': (0, 4),           # 100자 넘는 줄글·불릿 줄 (신규 원고 목표 0, URL 제외)
    'img_missing': (0, 0),         # 저장소에 없는 이미지 링크
}
# 경고만 하는 지표 (원고 성격에 따라 정당할 수 있다)
WARN = {
    'fence': (0, 6),               # 코드블록 개수 (원본 0~3, 현재 게임기획 6~10)
    'table': (0, 200),             # 마크다운 표 행 수 (2026-12-22부터 표 성격 데이터는 실제 표로 작성)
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


SENT_END = re.compile(r'(습니다|입니다|합니다|됩니다|세요|ㅂ니다|니다|다|요|까|죠|\.|\?|!)$')


def rendered_lines(text):
    """렌더 기준 문단 목록과 줄 목록.

    마크다운은 문단 안의 줄바꿈을 공백으로 합치므로, 줄 끝 <br> 또는 빈 줄에서만
    문단이 끊긴다. 불릿은 한 줄이 곧 한 문단이다. 코드블록·표·제목·이미지는 뺀다.
    """
    paras, lines, cur, code = [], [], [], False
    bullet = False          # cur 이 불릿 항목인가 (뒤 줄이 들여쓰기 없이 이어지면 같은 항목)
    for line in text.split('\n'):
        s = line.strip()
        if s.startswith('```'):
            if cur:
                paras.append(cur); cur = []
            code = not code
            continue
        if code:
            continue
        if not s or s.startswith('![') or s.startswith('>') or s.startswith('|') or s.startswith('<br'):
            if cur:
                paras.append(cur); cur = []
            continue
        body = re.sub(r'^[-*+]\s+', '', re.sub(r'<br>$', '', s))
        is_bullet = bool(re.match(r'^[-*+]\s+', s))
        if is_bullet:
            if cur:
                paras.append(cur); cur = []
            cur, bullet = [body], True
        elif bullet:
            cur.append(body)          # 불릿 항목의 이어지는 줄(레이지 컨티뉴에이션)
        else:
            cur.append(body)
        lines.append(body)
        if line.rstrip().endswith('<br>'):
            paras.append(cur); cur = []; bullet = False
    if cur:
        paras.append(cur)
    return paras, lines


def image_srcs(raw):
    """본문 이미지 링크만 모은다. 코드블록·인라인 코드 안의 예시는 그림이 아니므로 뺀다."""
    t = re.sub(r'```.*?```', '', raw, flags=re.S)
    t = re.sub(r'`[^`\n]*`', '', t)
    return re.findall(r'!\[[^\]]*\]\(([^)]+)\)', t)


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
    rparas, rlines = rendered_lines(raw)
    m['para_glue'] = sum(
        1 for p in rparas
        if len(' '.join(p)) > 110 and sum(1 for l in p if SENT_END.search(l)) >= 2)
    m['long_line'] = sum(1 for l in rlines
                         if len(l) > 100 and '](' not in l and 'https://' not in l)
    srcs = image_srcs(raw)
    m['images'] = len(srcs)
    base = os.path.dirname(path)
    m['img_missing'] = sum(
        1 for s in srcs
        if not re.match(r'^(?:https?:)?//', s.strip())
        and not os.path.exists(os.path.normpath(os.path.join(base, s.strip()))))
    for key, pat in PATTERNS.items():
        if key == 'aphorism':
            continue
        # 표 행(파이프 표)은 데이터 셀이므로 문체 패턴 수에 넣지 않는다 (코드블록과 같은 취급)
        ptxt = ' '.join(l for l in lines if not l.startswith('|'))
        m[key] = len(re.findall(pat, ptxt))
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


PUBLISH_CHECKLIST = '''
발행 전 체크리스트 (tools/집필-검수-규칙.md 4장)
  [기계] --strict 기준 미달 0편 · 이미지 최소선 이상 · img_missing 0
  [사람] 제목·첫 세 문장에 주 검색어 · 검색어 배치 상한 준수
         티스토리 태그 8~10개 입력 · 슬러그·메타 설명 80~120자 기록
         본문=발행본 텍스트 · 이미지 상대 경로 · 하단 3종(🤖·이어지는 글·면책)
         인덱스 README 목차·상태·발행 URL 갱신 · 발행 후 sitemap/색인 확인
'''


def main(argv):
    strict = '--strict' in argv
    publish = '--publish' in argv
    min_images = 0
    for a in argv[1:]:
        if a.startswith('--min-images'):
            val = a.split('=', 1)[1] if '=' in a else ''
            if val.isdigit():
                min_images = int(val)
            else:                      # --min-images 3 처럼 띄어 쓴 경우
                i = argv.index(a)
                if i + 1 < len(argv) and argv[i + 1].isdigit():
                    min_images = int(argv[i + 1])
    args = [a for a in argv[1:] if not a.startswith('--') and not a.isdigit()]
    paths = []
    for a in args:
        paths += glob.glob(a) or [a]
    paths = [p for p in paths if os.path.isfile(p) and not p.endswith('README.md')]
    if not paths:
        print(__doc__)
        return 2

    cols = ['doc', 'chars', 'period_per_1k', 'no_end_line', 'chars_per_line',
            'contrast', 'pilot', 'author_case', 'old_vocab',
            'block_run', 'flat_ratio', 'para_glue', 'long_line', 'aphorism',
            'prescriptive', 'generic_case',
            'bullets', 'bullet_deficit', 'mixed_sec', 'fence', 'table',
            'images', 'img_missing']
    print(' | '.join(cols))
    fails = 0
    for p in paths:
        m = measure(p)
        print(' | '.join(str(m.get(c, '')) for c in cols))
        table = dict(LIMITS)
        if min_images:
            table['images'] = (min_images, 10 ** 6)
        bad = check(m, table)
        warn = check(m, WARN)
        if bad:
            fails += 1
            print(f'   ✗ {m["doc"]}: ' + ', '.join(bad))
        if warn:
            print(f'   · {m["doc"]}: (참고) ' + ', '.join(warn))
    print(f'\n검사 {len(paths)}편, 기준 미달 {fails}편')
    if min_images:
        print(f'이미지 최소선 {min_images}장 적용')
    if publish:
        print(PUBLISH_CHECKLIST)
    return 1 if (strict and fails) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
