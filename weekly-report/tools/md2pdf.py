"""사용법: python3 md2pdf.py 원고.md out.pdf  (A4, Noto Sans CJK, headless chromium)"""
import sys, os, subprocess, tempfile, html, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CSS, md_to_body, title_of

def chromium():
    for p in ["/opt/pw-browsers/chromium-*/chrome-linux64/chrome", "/opt/pw-browsers/chromium/chrome-linux64/chrome"]:
        g = sorted(glob.glob(p))
        if g: return g[-1]
    for n in ["chromium", "chromium-browser", "google-chrome"]:
        if subprocess.run(["which", n], capture_output=True).returncode == 0: return n
    sys.exit("chromium not found")

md, pdf = sys.argv[1], sys.argv[2]
os.makedirs(os.path.dirname(os.path.abspath(pdf)), exist_ok=True)
doc = f"""<!doctype html><html lang="ko" data-theme="light"><head><meta charset="utf-8"><title>{html.escape(title_of(md))}</title>
<style>{CSS} @page{{size:A4;margin:16mm 14mm}} .tw{{overflow:visible}} tr{{page-break-inside:avoid}} h2{{page-break-after:avoid}}</style></head>
<body><main>{md_to_body(md)}</main></body></html>"""
with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
    f.write(doc); tmp = f.name
subprocess.run([chromium(), "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                f"--print-to-pdf={os.path.abspath(pdf)}", "file://" + tmp], check=True,
               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
os.unlink(tmp)
print("PDF:", pdf)
