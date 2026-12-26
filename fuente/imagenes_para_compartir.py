import sys,json,re,pathlib
from playwright.sync_api import sync_playwright
W=pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0,str(W/'fuente'))
src=(W/'construir.py').read_text(); R=eval(src[src.index('R = {')+4:src.index('\n}\n',src.index('R = {'))+2])
logo=(W.parent/'marca/logo-hc-redibujado.svg').read_text(); g=re.search(r'<g stroke="url\(#oro\)".*?</g>',logo,re.S).group(0).replace('<g ','<g fill="none" ',1); de=re.search(r'<defs>.*?</defs>',logo,re.S).group(0)
(W/'publico/icono.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1190 1190">{de}<rect width="1190" height="1190" rx="250" fill="#131314"/><g transform="translate(4 -37)">{g.replace(chr(34)+"27"+chr(34),chr(34)+"62"+chr(34))}</g></svg>')
(W/'publico/og').mkdir(exist_ok=True)
css='*{margin:0;box-sizing:border-box}body{width:1200px;height:630px;background:#0E0D0C;color:#fff;font-family:"League Spartan";position:relative;overflow:hidden}.f{position:absolute;inset:0;background:url(file://'+str(W/'publico/img/club.jpg')+') right -150px top -50px/1050px auto no-repeat}.v{position:absolute;inset:0;background:linear-gradient(90deg,#0E0D0C 34%,#0E0D0Ce0 52%,#0E0D0C40)}.m{position:absolute;left:64px;top:56px;display:flex;gap:18px;align-items:center;font-size:34px;font-weight:700}.m svg{width:78px;height:59px}h1{position:absolute;left:64px;bottom:64px;width:760px;font-weight:800;line-height:.98;letter-spacing:-.02em;text-wrap:balance}'
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome",headless=True)
    def haz(html,w,h,f,q=86):
        tmp=pathlib.Path(sys.argv[1])/'og.html'; tmp.write_text(html); x=b.new_page(viewport={"width":w,"height":h}); x.goto("file://"+str(tmp),wait_until="networkidle"); x.evaluate("document.fonts.ready"); x.wait_for_timeout(150); x.screenshot(path=str(f),**({"type":"jpeg","quality":q} if str(f).endswith('jpg') else {})); x.close()
    fu='<meta charset=utf-8><link rel=stylesheet href="https://fonts.googleapis.com/css2?family=League+Spartan:wght@400..900&display=block">'
    L=f'<svg viewBox="80 246 1022 772">{de}{g.replace(chr(34)+"27"+chr(34),chr(34)+"44"+chr(34))}</svg>'
    for k,t in [('',"Si holdeas Bitcoin, estás en tu casa")]+[(k,v[2]) for k,v in R.items()]:
        s=88 if len(t)<34 else 76 if len(t)<52 else 64; haz(f'{fu}<style>{css}h1{{font-size:{s}px}}</style><div class=f></div><div class=v></div><div class=m>{L}<span style="padding-top:6px">The Hodlers Club</span></div><h1>{t}</h1>',1200,630,W/'publico'/(f'og/{k}.jpg' if k else 'og.jpg'))
    ic=(W/'publico/icono.svg').read_text(); haz(f'<style>*{{margin:0}}svg{{width:512px;height:512px;display:block}}</style>{ic}',512,512,W/'publico/img/logo.png'); haz(f'<style>*{{margin:0}}svg{{width:48px;height:48px;display:block}}</style>{ic}',48,48,W/'publico/favicon.png'); b.close()
print('ok',len(R)+1)
