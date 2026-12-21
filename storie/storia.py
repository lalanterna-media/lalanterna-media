"""Crea la storia 1080x1920 "Nuovo post/Nuovo Reel". Uso: storia.py cover.jpg out.jpg [post|reel]"""
import sys, pathlib, base64, tempfile, subprocess
cover, out, kind = sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else "post")
label = "NUOVO REEL" if kind == "reel" else "NUOVO POST"
sub = "Guardalo ora sul profilo" 
b64 = base64.b64encode(open(cover, "rb").read()).decode()
LOGO = ('<svg width="64" height="64" viewBox="0 0 400 400"><circle cx="200" cy="70" r="18" fill="none" stroke="#B79CFF" stroke-width="10"/>'
 '<path d="M200,88 L200,105" stroke="#B79CFF" stroke-width="10"/><path d="M148,135 L200,105 L252,135 Z" fill="none" stroke="#B79CFF" stroke-width="10" stroke-linejoin="round"/>'
 '<rect x="138" y="135" width="124" height="14" rx="3" fill="#B79CFF"/><rect x="155" y="149" width="90" height="150" rx="6" fill="none" stroke="#B79CFF" stroke-width="10"/>'
 '<circle cx="200" cy="205" r="22" fill="#B79CFF"/><path d="M189,220 L211,220 L219,268 L181,268 Z" fill="#B79CFF"/><rect x="138" y="299" width="124" height="14" rx="3" fill="#B79CFF"/>'
 '<path d="M150,313 L150,328 M250,313 L250,328" stroke="#B79CFF" stroke-width="10" stroke-linecap="round"/></svg>')
html = f"""<html><body style="margin:0;width:1080px;height:1920px;background:#0E0D12;position:relative;overflow:hidden;font-family:Inter,sans-serif">
<div style="position:absolute;top:250px;width:1080px;text-align:center;font-family:'Bebas Neue';font-size:120px;letter-spacing:6px;color:#B79CFF;line-height:1">{label}</div>
<div style="position:absolute;left:110px;top:410px;width:860px;height:1075px;border:6px solid #B79CFF;border-radius:14px;overflow:hidden">
<img src="data:image/jpeg;base64,{b64}" style="width:100%;height:100%;object-fit:cover;object-position:center"></div>
<div style="position:absolute;top:1520px;width:1080px;text-align:center;font-size:34px;font-weight:500;color:#fff">{sub}</div>
<div style="position:absolute;left:110px;bottom:260px;display:flex;align-items:center;gap:18px;font-size:30px;font-weight:600;color:#fff">{LOGO}<span>@lalanterna.storie</span></div>
</body></html>"""
d = pathlib.Path(tempfile.mkdtemp()); (d/"s.html").write_text(html)
js = f"""const {{chromium}}=require('/opt/node22/lib/node_modules/playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1080,height:1920}}}});await p.goto('file://{d}/s.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(200);await p.screenshot({{path:'{out}',type:'jpeg',quality:92}});await b.close()}})()"""
(d/"s.js").write_text(js); subprocess.run(["node", str(d/"s.js")], check=True)
