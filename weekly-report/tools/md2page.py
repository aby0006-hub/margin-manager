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
<div class="dl"><a id="dl" href="report.pdf" download="{html.escape(dlname)}">PDF 다운로드</a><p id="dlmsg" style="color:var(--muted);font-size:13px;margin:8px 0 0"></p></div>
</main>
<script>
(function(){{
  var name = {dlname!r};
  var a = document.getElementById('dl'), msg = document.getElementById('dlmsg');
  var dl = null;
  try {{ if (window.claude && claude.use) claude.use('downloads').then(function(d){{ dl = d; }}).catch(function(){{}}); }} catch(e) {{}}
  a.addEventListener('click', function(ev){{
    if (!dl) return; // 일반 링크로 다운로드
    ev.preventDefault();
    fetch('report.pdf').then(function(r){{ if(!r.ok) throw new Error(r.status); return r.blob(); }})
      .then(function(b){{ return dl.save({{filename: name, data: b}}); }})
      .then(function(){{ msg.textContent = ''; }})
      .catch(function(e){{
        if (e && e.code === 'declined') {{ msg.textContent = '다운로드를 취소했습니다.'; return; }}
        window.open('report.pdf', '_blank');
      }});
  }});
}})();
</script>
</body></html>"""
open(out, "w", encoding="utf-8").write(page)
print("PAGE:", out)
