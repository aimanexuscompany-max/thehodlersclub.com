"""Arma el sitio completo en dist/ con los datos del momento.   Uso: python3 web/construir.py [--sin-red]
Portada y guías salen escritas en el HTML (para que Google las lea); lo interactivo corre encima. Sin dependencias."""
import datetime as d, hashlib, html, json, pathlib, re, shutil, sys
AQUI = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(AQUI)); sys.path.insert(0, str(AQUI / "fuente"))
import actualizar, contenidos as C, custodia as K
SITIO, DIST, PUB = "https://thehodlersclub.com", AQUI / "dist", AQUI / "publico"
IG = "https://www.instagram.com/thehodlersclub/"
MES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
HECHO, REVISADO = "2026-12-26", "2026-12-26"        # primera publicación y última revisión de los textos
e = html.escape
if "--sin-red" not in sys.argv: actualizar.main()
D = json.loads((AQUI / "datos.js").read_text()[len("window.DATOS="):].rstrip().rstrip(";")); PU, M = D["pulso"], D["mercado"]
mil = lambda n: f"{round(n):,}".replace(",", "."); usd = lambda n: "US$" + (mil(n) if n >= 10 else f"{n:.2f}".replace(".", ",")); cm = lambda x: str(x).replace(".", ",").replace("-", "−")
ahora = d.datetime.fromtimestamp(D["leido"]["pulso"], d.timezone.utc); dias = round(PU["faltan"] * 10 / 1440); hv = ahora + d.timedelta(minutes=PU["faltan"] * 10)
CLASE = {"Extreme Fear": "Miedo extremo", "Fear": "Miedo", "Neutral": "Neutral", "Greed": "Avaricia", "Extreme Greed": "Avaricia extrema"}[D["miedo"]["clase"]]
HV = f"{MES[hv.month - 1]} de {hv.year}"
VER = lambda n: hashlib.sha256((PUB / n).read_bytes()).hexdigest()[:8]

# ── qué páginas hay: id → (dirección, título en el menú, título para Google, descripción)
R = {
 "que-es": ("/aprende/que-es-bitcoin/", "Qué es Bitcoin", "Qué es Bitcoin y cómo funciona, explicado fácil", "Qué es Bitcoin, quién lo controla, cómo funciona y lo que debes saber antes de comprar. Explicado en español, sin tecnicismos y con fuentes."),
 "21-millones": ("/aprende/por-que-solo-21-millones-de-bitcoin/", "Por qué solo 21 millones", "Por qué solo habrá 21 millones de bitcoins", "Por qué Bitcoin tiene un límite de 21 millones, cuántos han salido hasta hoy, cuándo saldrá el último y qué es un satoshi."),
 "halving": ("/halving/", "Qué es el halving", "Cuánto falta para el próximo halving de Bitcoin", "Cuenta regresiva para el próximo halving de Bitcoin: días y bloques que faltan, fecha estimada, qué es y qué pasó en los cuatro anteriores."),
 "guardar": ("/aprende/como-guardar-bitcoin/", "Cómo guardarlo", "Cómo guardar Bitcoin de forma segura, paso a paso", "Casa de cambio, billetera en el teléfono o billetera fría: qué puede fallar en cada una, cuál te conviene y cómo pasar tus bitcoins paso a paso."),
 "frias": ("/aprende/billeteras-frias-ledger-trezor/", "Billeteras frías: Ledger y Trezor", "Billeteras frías para Bitcoin: Ledger, Trezor y otras", "Qué es una billetera fría, en qué se diferencian Ledger y Trezor, qué ha fallado en cada marca y cómo comprarla sin caer en una estafa. Sin enlaces de afiliado."),
 "semilla": ("/aprende/como-guardar-las-12-o-24-palabras/", "Guardar las 12 o 24 palabras", "Cómo guardar tus 12 o 24 palabras: papel, acero y dónde", "Placas y cápsulas de acero que aguantan fuego y agua, cuáles salieron mejor en las pruebas, dónde guardar las palabras de tu billetera y qué no hacer."),
 "estafas": ("/aprende/estafas-de-bitcoin/", "Cómo reconocer una estafa", "Estafas de Bitcoin: cómo reconocerlas", "Tres señales para reconocer una estafa de Bitcoin antes de responder, y lo que ninguna empresa seria te va a pedir."),
 "palabras": ("/aprende/glosario-de-bitcoin/", "Palabras que vas a oír", "Glosario de Bitcoin en español: HODL, sats, DCA y más", "Qué quieren decir HODL, sats, DCA, FOMO, ATH, semilla, cartera fría, LTV y otras palabras que se usan en Bitcoin."),
 "dca": ("/calculadora-dca-bitcoin/", "DCA dinámico", "Calculadora DCA de Bitcoin: DCA dinámico y DCA fijo", "Calcula cuánto tendrías hoy si hubieras comprado Bitcoin cada semana o cada mes. Compara el DCA dinámico, el fijo y comprar todo de una vez, con precios reales."),
 "retiro": ("/calculadora-retiro-bitcoin/", "Retirarse con Bitcoin", "Calculadora de retiro con Bitcoin: cuántos años te alcanza", "Calcula cuántos años podrías vivir de tus bitcoins vendiendo un poco cada mes o pidiendo prestado, también si llega una caída fuerte."),
 "garantia": ("/prestamo-con-garantia-bitcoin/", "Usarlo como garantía de un préstamo", "Préstamo con garantía en Bitcoin: cómo funciona y a qué precio te liquidan", "Calcula a qué precio te avisarían y a qué precio venderían tus bitcoins. Intereses y condiciones de los prestamistas, y los riesgos."),
 "impuestos": ("/tax-loss-harvesting-bitcoin/", "Tax-loss harvesting", "Tax-loss harvesting con Bitcoin: guía en español para 2026", "Cómo usar las pérdidas de Bitcoin para pagar menos impuestos en Estados Unidos: estrategias, ejemplo con números, la regla de los 30 días y la fecha límite."),
 "ciclos-4": ("/ciclos-de-bitcoin/", "Los ciclos de Bitcoin", "Los ciclos de Bitcoin: gráfica de cada caída y de cada halving", "Gráfica de los ciclos de Bitcoin: cuánto cayó cada vez, cuánto tardó en recuperarse y cómo va el de ahora. ¿Existe el ciclo de cuatro años?"),
 "miedo": ("/miedo-y-avaricia/", "Miedo y avaricia hoy", "Índice de miedo y avaricia de Bitcoin hoy", "El índice de miedo y avaricia de Bitcoin hoy, hace una semana, hace un mes y hace un año, y cómo se lee."),
 "rango": ("/tu-rango-bitcoin/", "Camarón, tiburón o ballena", "¿Camarón, tiburón o ballena? Tu rango según tus bitcoins", "Qué animal eres según cuántos bitcoins tienes: camarón, cangrejo, pulpo, pez, delfín, tiburón, ballena o jorobada. El número no se guarda ni se envía."),
 "liquidez": ("/aprende/liquidez-y-bitcoin/", "La liquidez y la Reserva Federal", "Liquidez global, la Fed y Bitcoin: qué dice la evidencia", "¿Bitcoin sube cuando hay más dinero en el mundo? Lo que dicen los estudios, lo que pasó en 2026 y el papel de la Reserva Federal."),
 "oro": ("/aprende/bitcoin-oro-o-dolares/", "Bitcoin, oro o dólares", "Bitcoin, oro o dólares: comparación con datos", "En qué se parecen y en qué no Bitcoin, el oro y el dólar como reserva de valor, y qué habría pasado poniendo US$100 cada mes."),
 "romper": ("/aprende/las-veces-que-bitcoin-casi-se-rompe/", "Las veces que casi se rompe", "Las veces que Bitcoin casi se rompe, y cómo se resolvió", "Los fallos y peleas más serios de la historia de Bitcoin, de 2010 a 2026, y qué hizo la gente para resolverlos."),
 "cuantica": ("/aprende/bitcoin-y-computacion-cuantica/", "Las computadoras cuánticas", "¿La computación cuántica puede romper Bitcoin?", "Qué parte de Bitcoin está en riesgo por las computadoras cuánticas, cuántas monedas tienen la clave a la vista y qué se está haciendo."),
 "expertos": ("/aprende/predicciones-de-bitcoin/", "Lo que han dicho los expertos", "Predicciones de Bitcoin: qué dijeron los expertos y qué pasó", "Las predicciones famosas sobre el precio de Bitcoin y lo que pasó de verdad, más lo que dicen hoy para 2030 y 2036 y qué gana cada uno."),
 "historias": ("/historias-de-bitcoin/", "Historias", "Historias de Bitcoin: las pizzas, el basurero y otras reales", "Historias reales de Bitcoin: las pizzas de 10.000 bitcoins, los 8.000 perdidos en un basurero, la caña de pescar, el minero casero y más."),
}
GRUPOS = [("Para empezar", ["que-es", "21-millones", "halving", "palabras", "historias", "rango"]), ("Guardarlo bien", ["guardar", "frias", "semilla", "estafas"]), ("Estrategias", ["dca", "retiro", "garantia", "impuestos"]),
          ("Para entenderlo mejor", ["ciclos-4", "miedo", "liquidez", "oro", "romper", "cuantica", "expertos"])]
SIGUE = {"que-es": ["21-millones", "guardar", "dca"], "21-millones": ["halving", "rango", "oro"], "halving": ["ciclos-4", "21-millones", "dca"], "guardar": ["frias", "semilla", "estafas"], "frias": ["semilla", "guardar", "estafas"], "semilla": ["frias", "guardar", "historias"], "estafas": ["frias", "guardar", "palabras"], "palabras": ["que-es", "historias", "halving"],
         "dca": ["ciclos-4", "retiro", "miedo"], "retiro": ["garantia", "dca", "impuestos"], "garantia": ["retiro", "impuestos", "ciclos-4"], "impuestos": ["dca", "garantia", "retiro"], "ciclos-4": ["halving", "liquidez", "miedo"], "miedo": ["ciclos-4", "dca", "expertos"], "rango": ["21-millones", "historias", "guardar"],
         "liquidez": ["ciclos-4", "oro", "expertos"], "oro": ["dca", "liquidez", "21-millones"], "romper": ["cuantica", "historias", "que-es"], "cuantica": ["romper", "guardar", "estafas"], "expertos": ["ciclos-4", "liquidez", "miedo"], "historias": ["rango", "guardar", "que-es"]}

svg = json.loads((AQUI / "fuente/partes.json").read_text())["cab"]; svg = svg[:svg.index('<div class="aviso">')]
LOGO = '<svg stroke-width="44" aria-hidden="true"><use href="#hc"/></svg>'
NAV = [("/#precio", "Precio"), ("/#noticias", "Noticias"), ("/aprende/", "Aprende"), ("/calculadora-dca-bitcoin/", "DCA"), ("/ciclos-de-bitcoin/", "Ciclos"), ("/tu-rango-bitcoin/", "Tu rango"), ("/historias-de-bitcoin/", "Historias")]
cam = PU.get("cambio"); CAM = "" if cam is None else ("+" if cam >= 0 else "−") + cm(abs(cam)) + " % desde ayer"
BARRA = f'''<div class="pulso"><div class="ancho"><dl>
 <div><dt id="t-usd">Bitcoin</dt><dd id="p-usd">{usd(PU["usd"])}</dd><dd id="p-max">{CAM}</dd></div>
 <div><dt>Faltan para el halving</dt><dd id="p-dias">{mil(dias)} días</dd><dd id="p-fecha">sería en {HV}</dd></div>
 <div><dt>Miedo y avaricia, de <a href="https://alternative.me/crypto/fear-and-greed-index/">Alternative.me</a></dt><dd id="p-miedo">{D["miedo"]["hoy"]} de 100</dd><dd id="p-clase">{CLASE}</dd></div>
 <div><dt>Bloque</dt><dd id="p-blo">{mil(PU["bloque"])}</dd><dd id="p-emi">{cm(PU["emitido"])} % ya salió</dd></div>
</dl></div></div>
'''
PIE = f'''<footer><div class="ancho">
 <nav aria-label="Más páginas" class="pie-nav">{"".join(f'<a href="{R[k][0]}">{R[k][1]}</a>' for _, L in GRUPOS for k in L)}<a href="/privacidad/">Privacidad</a></nav>
 <p>Esto es para aprender y compartir. No es asesoría financiera, legal ni de impuestos, y puedes perder lo que pongas. Nunca te vamos a pedir dinero, claves ni tus doce palabras.</p>
 <p class="chico">@@CREDITOS@@</p>
 <p class="chico"><a href="{IG}">@thehodlersclub</a> en Instagram</p>
</div></footer>
'''
CREDITOS = 'Los datos: precio diario de <a href="https://coinmetrics.io/">Coin Metrics</a>, con licencia <a href="https://creativecommons.org/licenses/by-nc/4.0/deed.es">CC BY-NC 4.0</a> y modificado por nosotros; bloques y precio actual de <a href="https://mempool.space/">mempool.space</a>; <a href="https://alternative.me/crypto/fear-and-greed-index/">índice de miedo y avaricia</a> de Alternative.me. Las medias, los ciclos y las cuentas los hacemos nosotros. Las fotos con personas están hechas con IA.'
HECHAS = []
def pagina(ruta, titulo, desc, cuerpo, js=(), datos="mini", ld=None, og="og.jpg", indexar=True, articulo=False):
    url = SITIO + ruta; clave = {r[0]: k for k, r in R.items()}.get(ruta)
    L = [{"@context": "https://schema.org", "@type": "Organization", "@id": SITIO + "/#org", "name": "The Hodlers Club", "url": SITIO + "/", "logo": SITIO + "/img/logo.png", "sameAs": [IG]}]
    if ruta != "/": L.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Inicio", "item": SITIO + "/"}] + ([{"@type": "ListItem", "position": 2, "name": "Aprende", "item": SITIO + "/aprende/"}] if clave else []) + [{"@type": "ListItem", "position": 3 if clave else 2, "name": titulo, "item": url}]})
    if articulo: L.append({"@context": "https://schema.org", "@type": "Article", "headline": titulo, "description": desc, "inLanguage": "es", "datePublished": HECHO, "dateModified": REVISADO, "author": {"@id": SITIO + "/#org"}, "publisher": {"@id": SITIO + "/#org"}, "image": f"{SITIO}/{og}", "mainEntityOfPage": url})
    L += ld or []; t = titulo if ruta == "/" or len(titulo) > 44 else f"{titulo} | The Hodlers Club"   # Google corta cerca de 60 letras
    nav = "".join(f'<a href="{u}"{" aria-current=page" if u == ruta else ""}>{n}</a>' for u, n in NAV)
    doc = f'''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(t)}</title>
<meta name="description" content="{e(desc)}">
{"" if indexar else '<meta name="robots" content="noindex">' + chr(10)}<link rel="canonical" href="{url}">
<meta property="og:type" content="{'article' if articulo else 'website'}"><meta property="og:site_name" content="The Hodlers Club"><meta property="og:locale" content="es_LA">
<meta property="og:title" content="{e(titulo)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{SITIO}/{og}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#131314">
<link rel="icon" href="/icono.svg" type="image/svg+xml"><link rel="icon" href="/favicon.png" sizes="48x48" type="image/png"><link rel="apple-touch-icon" href="/img/logo.png">
<link rel="preload" href="/letra/league-spartan.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/estilo.css?v={VER('estilo.css')}">
<script type="application/ld+json">{json.dumps(L, ensure_ascii=False).replace("</", "<" + chr(92) + "/")}</script>
</head>
<body>
{svg}<header class="cab"><div class="ancho"><a class="marca" href="/">{LOGO}<span>The Hodlers Club</span></a>
 <nav aria-label="Secciones">{nav}</nav>
 <a class="boton" href="{IG}">Síguenos</a></div></header>
{cuerpo}{PIE.replace("@@CREDITOS@@", CREDITOS)}'''
    doc += f'<script src="/datos{"-mini" if datos == "mini" else ""}.js?v={D["hecho"]}" defer></script>\n<script src="/comun.js?v={VER("comun.js")}" defer></script>\n' + "".join(f'<script src="/{j}?v={VER(j)}" defer></script>\n' for j in js) + "</body>\n</html>\n"
    f = DIST / ruta.strip("/") / "index.html" if not ruta.endswith(".html") else DIST / ruta.strip("/"); f.parent.mkdir(parents=True, exist_ok=True); f.write_text(doc)
    if indexar: HECHAS.append((ruta, datos == "todo"))

INICIO = (AQUI / "fuente/inicio.html").read_text()
def trozo(a, b): i = INICIO.index(a); return INICIO[i:INICIO.index(b, i) + len(b)]
SEC = {k: trozo(f'id="{k}">', "</section>").split(">", 1)[1][:-10] for k in ("precio", "dca", "ciclos", "rango")}
def temas(): return '<div class="temas4">' + "".join(f'<div><h3>{g}</h3><ul>' + "".join(f'<li><a href="{R[k][0]}">{R[k][1]}</a></li>' for k in L) + "</ul></div>" for g, L in GRUPOS) + "</div>"
def sigue(k): return '<section class="sigue"><div class="ancho"><h2>Sigue leyendo</h2><ul>' + "".join(f'<li><a href="{R[x][0]}"><b>{R[x][1]}</b><span>{e(R[x][3].split(". ")[0].rstrip("."))}.</span></a></li>' for x in SIGUE[k]) + "</ul></div></section>\n"
def migas(k): return f'<p class="migas"><a href="/">Inicio</a> › <a href="/aprende/">Aprende</a> › {R[k][1]}</p>'
def guia(k, h1, cuerpo, js=(), datos="mini", antes=""):
    ld = None
    pagina(R[k][0], R[k][2], R[k][3], f'<main>\n{BARRA}<article class="guia"><div class="ancho">{migas(k)}<h1>{h1}</h1>{cuerpo}<p class="chico revisado">Revisado el {int(REVISADO[8:])} de {MES[int(REVISADO[5:7]) - 1]} de {REVISADO[:4]}.</p></div></article>\n{sigue(k)}</main>\n', js, datos, ld, f"og/{k}.jpg", articulo=True)
sin_h2 = lambda s: re.sub(r"^\s*<div class=\"ancho\">\s*<h2>.*?</h2>", "", s, count=1, flags=re.S).rsplit("</div>", 1)[0]

shutil.rmtree(DIST, ignore_errors=True); shutil.copytree(PUB, DIST); shutil.copy(AQUI / "datos.js", DIST / "datos.js")
mini = {"hecho": D["hecho"], "leido": D["leido"], "pulso": PU, "miedo": {k: v for k, v in D["miedo"].items() if k != "serie"}, "mercado": {"maximo": M["maximo"], "inviernos": [{k: v for k, v in x.items() if k != "x"} for x in M["inviernos"]]}, "noticias": {}}
(DIST / "datos-mini.js").write_text("window.DATOS=" + json.dumps(mini, ensure_ascii=False).replace("</", "<" + chr(92) + "/") + ";\n")

# portada
h = INICIO.replace("@@APRENDE@@", f'<section class="panel" id="aprende"><div class="ancho"><h2>Aprende</h2><p class="entrada">Guías cortas y calculadoras, con las fuentes al final.</p>{temas()}</div></section>\n')
COLS = [(t, D["noticias"][k]) for k, t in (("bitcoin", "Bitcoin"), ("cripto", "Cripto"), ("economia", "Economía y tecnología")) if D["noticias"].get(k)]
h = h.replace("@@NOTICIAS@@", "".join(f'<div><h3>{t}</h3><ul class="notas">' + "".join(f'<li><a href="{e(x["u"])}" rel="noopener nofollow" target="_blank">{e(x["t"])}<small data-f="{x["f"]}" data-m="{e(x["m"])}">{e(x["m"])}</small></a></li>' for x in xs) + "</ul></div>" for t, xs in COLS))
h = h.replace('<main id="inicio">', '<main id="inicio">\n' + BARRA)
pagina("/", "The Hodlers Club: Bitcoin en español, precio, ciclos, DCA y guías", "La casa de los que holdeamos Bitcoin: precio de hoy, cuánto falta para el halving, miedo y avaricia, ciclos, calculadoras, noticias y guías en español.", h, ("interactivo.js",), "todo", [{"@context": "https://schema.org", "@type": "WebSite", "name": "The Hodlers Club", "url": SITIO + "/", "inLanguage": "es", "publisher": {"@id": SITIO + "/#org"}}])
# aprende
pagina("/aprende/", "Aprende de Bitcoin: guías y calculadoras en español", "Guías cortas de Bitcoin en español, con fuentes: qué es, cómo guardarlo, halving, DCA, retiro, préstamos, impuestos, ciclos e historias.", f'<main>\n{BARRA}<section class="titular"><div class="ancho"><h1>Aprende de Bitcoin</h1><p class="entrada">Guías cortas y calculadoras. Cada una lleva sus fuentes al final.</p>{temas()}</div></section></main>\n')
# guías de texto
for k in ("que-es", "21-millones", "estafas", "palabras", "liquidez", "oro", "romper", "cuantica", "expertos"):
    t = C.TEXTO[k][2].replace('<span id="emi"></span>', f'Hasta hoy ha salido el {cm(PU["emitido"])} %.')
    guia(k, {"palabras": "Glosario de Bitcoin", "estafas": "Cómo reconocer una estafa de Bitcoin", "romper": "Las veces que Bitcoin casi se rompe", "cuantica": "¿La computación cuántica puede romper Bitcoin?", "expertos": "Qué han dicho los expertos del precio, y qué pasó", "liquidez": "La liquidez, la Reserva Federal y Bitcoin", "oro": "¿Bitcoin, oro o dólares?", "21-millones": "Por qué solo habrá 21 millones de bitcoins"}.get(k, C.TEXTO[k][1]), t)
for k, t in (("guardar", "Cómo guardar Bitcoin"), ("frias", "Billeteras frías: Ledger, Trezor y otras"), ("semilla", "Cómo guardar tus 12 o 24 palabras")): guia(k, t, K.TEXTO[k])
CALC = ("calculadoras.js",)
guia("retiro", "Retirarse con Bitcoin", C.TEXTO["retiro"][2], CALC); guia("garantia", "Préstamo con garantía en Bitcoin", C.TEXTO["garantia"][2], CALC)
guia("impuestos", "Tax-loss harvesting con Bitcoin", (AQUI / "fuente/impuestos.html").read_text())
# herramientas
halv = "".join(f"<tr><td>{f}</td><td>{b}</td><td>{x} BTC</td><td>{usd(p)}</td></tr>" for f, b, x, p in [("28 de noviembre de 2012", "210.000", "50 → 25", M["ciclos"][0]["p0"]), ("9 de julio de 2016", "420.000", "25 → 12,5", M["ciclos"][1]["p0"]), ("11 de mayo de 2020", "630.000", "12,5 → 6,25", M["ciclos"][2]["p0"]), ("20 de abril de 2024", "840.000", "6,25 → 3,125", M["ciclos"][3]["p0"])])
guia("halving", "Cuánto falta para el próximo halving de Bitcoin", f'''<p class="grande" id="h-dias">{mil(dias)} <small>días</small></p><div class="regla" role="img" id="h-regla"><i style="width:{PU["era"]}%"></i></div><p class="explica" id="h-nota">El próximo halving sería en {HV}. Faltan {mil(PU["faltan"])} bloques.</p><ul class="filas" id="h-filas" style="margin-top:16px;max-width:560px"></ul>
{C.H("Qué es el halving")}{C.TEXTO["halving"][2].replace('<span id="prox"></span>', f"El próximo sería en {HV}.")}{C.H("Los halvings que ya pasaron")}<div class="tabla" tabindex="0" role="region" aria-label="Los halvings que ya pasaron"><table><thead><tr><th scope="col">Fecha</th><th scope="col">Bloque</th><th scope="col">Bitcoins nuevos por bloque</th><th scope="col">Precio ese día</th></tr></thead><tbody>{halv}</tbody></table></div>
{C.H("Por qué la fecha no es exacta")}<p class="lectura">El halving no llega un día fijo, llega cuando la red alcanza el bloque 1.050.000. Los bloques salen cada diez minutos en promedio, pero unos tardan más y otros menos. Por eso la fecha se va moviendo un poco.</p>''', ("interactivo.js",))
mi = D["miedo"]; ex = sorted(mi["extremos"])
guia("miedo", "Índice de miedo y avaricia de Bitcoin hoy", f'''<p class="grande" id="m-hoy">{mi["hoy"]} <small>{CLASE}</small></p><div class="regla" role="img" id="m-regla"><i style="width:{mi["hoy"]}%"></i></div><p class="explica">Dato de <a href="https://alternative.me/crypto/fear-and-greed-index/">Alternative.me</a>. Cerca de 0, la gente está asustada. Cerca de 100, está eufórica.</p><ul class="filas" id="m-antes" style="margin-top:16px;max-width:560px"></ul><p class="chico" id="m-anual" style="margin-top:12px"></p>
{C.H("Qué mide")}<p class="lectura">Junta varias cosas en un solo número: cuánto se mueve el precio, cuánto se compra y se vende, lo que se habla en redes y las búsquedas en Google, entre otras. Se publica una vez al día.</p>
{C.H("Para qué sirve y para qué no")}<p class="lectura">Sirve para saber cómo está el ánimo. No sirve para saber qué va a hacer el precio mañana: puede haber miedo extremo durante meses. En {ex[1]} van {mi["extremos"][ex[1]]} días con 20 o menos. En todo {ex[0]}, que también fue un año muy malo, hubo {mi["extremos"][ex[0]]}.</p>''', ("interactivo.js",))
guia("dca", "Calculadora DCA de Bitcoin: dinámico, fijo o todo de una vez", sin_h2(SEC["dca"]), ("interactivo.js",), "todo")
guia("ciclos-4", "Los ciclos de Bitcoin", sin_h2(SEC["ciclos"]).replace('<p style="margin-top:24px"><a href="/ciclos-de-bitcoin/">¿Existe el ciclo de cuatro años?</a></p>', "") + C.H("¿Existe el ciclo de cuatro años?") + C.TEXTO["ciclos-4"][2], ("interactivo.js",), "todo")
guia("rango", "¿Eres camarón, tiburón o ballena?", '<div class="rango suelto">' + sin_h2(SEC["rango"]) + "</div>" + C.H("Qué animal es cada uno") + '<div class="tabla" tabindex="0" role="region" aria-label="Rangos"><table style="min-width:0"><thead><tr><th scope="col">Nombre</th><th scope="col">Cuántos bitcoins tiene</th></tr></thead><tbody>' + "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in [("Camarón", "menos de 1"), ("Cangrejo", "de 1 a 10"), ("Pulpo", "de 10 a 50"), ("Pez", "de 50 a 100"), ("Delfín", "de 100 a 500"), ("Tiburón", "de 500 a 1.000"), ("Ballena", "de 1.000 a 5.000"), ("Ballena jorobada", "más de 5.000")]) + "</tbody></table></div>" + C.H("Qué es el club de los 21 millones") + '<p class="lectura">Así le dicen a los que tienen al menos un bitcoin entero. Como nunca va a haber más de 21 millones, no puede haber más de 21 millones de personas en él. En la práctica son muchas menos: hoy hay 979.843 direcciones con un bitcoin o más, y varias pueden ser de la misma persona.</p>', ("interactivo.js",))
guia("historias", "Historias de Bitcoin", '<p class="entrada">Todas son reales. Abajo de cada una está de dónde salió.</p>' + "".join(f'<section class="cuento" id="{x["id"]}"><h2 class="sub">{x["t"]}</h2>{C.L(*x["p"])}{C.F(x["f"])}</section>' for x in C.HIST))
pagina("/privacidad/", "Privacidad", "Qué datos guarda y qué no guarda la página de The Hodlers Club.", f'<main><article class="guia"><div class="ancho"><h1>Privacidad</h1>' + C.L("Esta página no usa cookies ni te pide registrarte. No tiene publicidad ni programas que te sigan de un sitio a otro.", "Lo que escribes en las calculadoras se queda en tu pantalla. No se guarda ni nos llega.", "La página está alojada en GitHub, que puede recibir tu dirección de internet, como pasa en cualquier sitio.", "Las noticias enlazan a otros medios. Cuando entras en ellos valen sus propias reglas.", f'Si algún día eso cambia, por ejemplo cuando abra el correo del club, lo vamos a decir aquí antes. Para cualquier duda, escríbenos por <a href="{IG}">Instagram</a>.') + '<p class="chico revisado">Actualizado el 26 de diciembre de 2026.</p></div></article></main>\n')
pagina("/404.html", "Esta página no existe", "No encontramos esa página.", f'<main>\n<section class="titular"><div class="ancho"><h1>Esta página no existe</h1><p class="entrada">Puede que el enlace esté viejo. Aquí está todo lo que hay:</p>{temas()}</div></section></main>\n', indexar=False)
# para los buscadores
hoy = ahora.date().isoformat()
(DIST / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{SITIO}{r}</loc><lastmod>{hoy if v or r in ('/halving/', '/miedo-y-avaricia/') else REVISADO}</lastmod></url>\n" for r, v in HECHAS) + "</urlset>\n")
(DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITIO}/sitemap.xml\n"); (DIST / "CNAME").write_text("thehodlersclub.com\n"); (DIST / ".nojekyll").write_text("")
sobra = [(str(f.relative_to(DIST)), m) for f in DIST.rglob("*.html") for m in re.findall(r"@@[^@\s]+@@|\{\{[^}]+\}\}", f.read_text())]; assert not sobra, sobra
rutas = {("/" + str(f.parent.relative_to(DIST)) + "/").replace("/./", "/") for f in DIST.rglob("index.html")}
rotos = {(f.parent.name, u) for f in DIST.rglob("*.html") for u in re.findall(r'(?:href|src)="(/[^"#?]*)', f.read_text()) if u not in rutas and not (DIST / u.lstrip("/")).is_file()}; assert not rotos, rotos
print(len(HECHAS), "páginas para Google;", sum(f.stat().st_size for f in DIST.rglob("*") if f.is_file()) // 1024, "KB en total")
