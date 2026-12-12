"""주간 동향보고 공통: Markdown -> HTML 본문 (pandoc 사용)."""
import subprocess, html, re, sys

CSS = """
:root{--bg:#fff;--fg:#1f2328;--muted:#5b636e;--line:#d8dde3;--accent:#1d4e89;--head:#eef3f9}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#15181c;--fg:#e6e8eb;--muted:#9aa3ad;--line:#333a42;--accent:#7fb0ee;--head:#1f2731}}
:root[data-theme="dark"]{--bg:#15181c;--fg:#e6e8eb;--muted:#9aa3ad;--line:#333a42;--accent:#7fb0ee;--head:#1f2731}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font-family:"Noto Sans CJK KR","Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif;font-size:14.5px;line-height:1.65}
main{max-width:860px;margin:0 auto;padding:28px 16px 48px}
h1{font-size:24px;color:var(--accent);border-bottom:3px solid var(--accent);padding-bottom:8px;margin:0 0 18px}
h2{font-size:18px;color:var(--accent);border-left:5px solid var(--accent);padding-left:10px;margin:28px 0 10px}
h3{font-size:15.5px;margin:18px 0 6px}
p,li{word-break:keep-all;overflow-wrap:anywhere}
a{color:var(--accent)}
.tw{overflow-x:auto}
table{border-collapse:collapse;width:100%;margin:8px 0 14px;font-size:13px}
th,td{border:1px solid var(--line);padding:5px 8px;vertical-align:top}
th{background:var(--head);text-align:center}
blockquote{margin:10px 0;padding:8px 14px;border-left:4px solid var(--line);color:var(--muted)}
hr{border:0;border-top:1px solid var(--line);margin:24px 0}
.dl{margin:36px 0 0;text-align:center;padding-top:20px;border-top:1px solid var(--line)}
.dl a{display:inline-block;background:var(--accent);color:var(--bg);text-decoration:none;font-weight:700;padding:12px 28px;border-radius:8px;font-size:16px}
@media print{.dl{display:none} main{max-width:none;padding:0} body{font-size:11pt;background:#fff;color:#000}}
"""

def md_to_body(md_path):
    out = subprocess.run(["pandoc", "-f", "gfm", "-t", "html5", md_path],
                         capture_output=True, text=True, check=True).stdout
    out = out.replace("<table>", '<div class="tw"><table>').replace("</table>", "</table></div>")
    return out

def title_of(md_path):
    for line in open(md_path, encoding="utf-8"):
        if line.startswith("# "):
            return line[2:].strip()
    return "주간 동향보고"
