"""사용법: python3 md2page.py 원고.md page/index.html 다운로드파일명.pdf
같은 폴더의 report.pdf 를 맨 아래 'PDF 다운로드' 버튼으로 연결한 보고서 페이지 생성."""
import sys, os, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CSS, md_to_body, title_of

md, out, dlname = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
t = html.escape(title_of(md))
page = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{t}</title><style>{CSS}</style></head>
<body><main>{md_to_body(md)}
<div class="dl"><a href="report.pdf" download="{html.escape(dlname)}">PDF 다운로드</a></div>
</main></body></html>"""
open(out, "w", encoding="utf-8").write(page)
print("PAGE:", out)
