"""Build README.md (GitHub dashboard) from books.json.
usage: python build.py [OUT_DIR]   (default: this folder)"""
import collections, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, 'books.json'), encoding='utf-8'))
S, R = D['status_legend'], D['review_legend']
STAGES = [('content', '내용'), ('cover', '표지'), ('listing', '상품 페이지'), ('file', '파일')]
books = [b for s in D['series'] for b in s['books']]

def stores(b):
    return '<br>'.join(f'{k} {S[v].split()[0]}' for k, v in b['stores'].items())

out = [f"# 📚 니그스 출판 대시보드", "",
       f"마지막 갱신: **{D['updated']}** · 원본 데이터 `books.json` · 생성 `python build.py`", ""]
if D.get('hold'):
    out += [f"> ⏸ **게재 보류 중** — {D['hold']}", ""]

# summary
live = collections.Counter(k for b in books for k, v in b['stores'].items() if v == 'live')
out += ["## 한눈에 보기", "",
        f"- 관리 항목 {len(books)}줄 (책·언어 단위, 그림동화 나머지 17권과 묶음은 한 줄로 묶음)",
        "- 판매 중 상품 수(판매처별): " + ' · '.join(f'{k} {n}' for k, n in live.most_common()), ""]
out += ["| 검수 단계 | " + ' | '.join(R[k] for k in R) + " |", "|---|" + "---|" * len(R)]
for key, label in STAGES:
    c = collections.Counter(b['review'][key] for b in books)
    out.append(f"| {label} | " + ' | '.join(str(c.get(k, 0)) for k in R) + " |")
out += ["", "기호: " + ' · '.join(S.values()), ""]

for s in D['series']:
    out += [f"## {s['name']}", "",
            "| ID | 제목 | 가격 | 판매처 | 내용 | 표지 | 상품 | 파일 | 판매 가능성 | 메모 |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    for b in s['books']:
        rv = ' | '.join(R[b['review'][k]].split()[0] for k, _ in STAGES)
        out.append(f"| **{b['id']}** | {b['title']} | {b['price']} | {stores(b)} | {rv} | {b['score']} | {b['note']} |")
    out.append("")

if D.get('plan'):
    out += ["## 다음 할 일", ""] + [f"{i}. {p}" for i, p in enumerate(D['plan'], 1)] + [""]

out += ["---", "판매 가능성 점수: 수요·노출·썸네일·가격·차별점·실적 각 0~2점(합 12, 4주 미만은 10점 만점). 9점 이상 계속 / 5~8 고쳐서 계속 / 4 이하 접기 검토.",
        "표지 검수 기준: book-cover-design 스킬 R1~R13 (80px 썸네일 실측)."]

dst = sys.argv[1] if len(sys.argv) > 1 else HERE
os.makedirs(dst, exist_ok=True)
open(os.path.join(dst, 'README.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
print('wrote', os.path.join(dst, 'README.md'), len(books), 'rows')
