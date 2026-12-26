"""Trae el pulso de Bitcoin y las noticias, y escribe datos.js. Sin claves y sin costo.   Uso: python3 web/actualizar.py
Solo guarda título, medio, hora y enlace. Filtra publicidad, preventas y titulares que prometen un precio."""
import concurrent.futures as cf, copy, datetime as d, email.utils as eu, html, json, pathlib, re, subprocess, sys, urllib.parse, xml.etree.ElementTree as ET

AQUI = pathlib.Path(__file__).resolve().parent
# Solo medios cuyas condiciones dejan enlazar con su titular (leídas el 26-dic-2026: docs/investigacion/2026-12-26-publicar/01-condiciones-de-fuentes.md).
# No añadir otro sin leer antes las suyas. CriptoNoticias lo permite, sin fines comerciales, desde el 1 de enero de 2027.
MEDIOS = {"DiarioBitcoin": ("diariobitcoin.com", ["https://www.diariobitcoin.com/feed/"] + [f"https://www.diariobitcoin.com/feed/?paged={n}" for n in (2,)], "2026-12-26"),
          "CriptoNoticias": ("criptonoticias.com", ["https://www.criptonoticias.com/feed/"], "2027-01-01")}
FUERA = re.compile(r"patrocinad|publirreportaje|comunicado de prensa|preventa|presale|casino|apuestas|airdrop|sorteo|memecoin|predicci[oó]n|pron[oó]stic|precio objetivo|podr[ií]a (llegar|alcanzar|subir|caer|dispararse)|"
                   r"llegar[aá] a|\b\d+x\b|an[aá]lisis de precio|mejores? cripto|c[oó]mo comprar|d[oó]nde comprar|señal(es)? de (compra|venta)|frente a (btc|bitcoin)|tocado fondo|inter[eé]s abierto|cae frente|lo que ocurri[oó] hoy|anticipa|repunte|soporte|resistencia clave|(m[aá]s|menos) que el mercado|puntos (frente|en)|aventaja|mercado (d[eé]bil|cae)|mientras cae el|su volumen|m[aá]ximo anual|rebote|(cae|sube|avanza|pierde|gana|cede) \\d", re.I)
CRI = re.compile(r"cripto|blockchain|ethereum|\beth\b|solana|\bxrp\b|ripple|stablecoin|tether|\busd[ct]\b|token|coinbase|binance|kraken|exchange|\bdefi\b|wallet|monedero|activos digitales|tezos|cardano|dogecoin|\bnft", re.I)
BTC = re.compile(r"\bbitcoin|\bbtc\b|satoshi|halving|lightning", re.I)
ECO = re.compile(r"inflaci[oó]n|\bipc\b|tipos de inter[eé]s|tasas? de inter[eé]s|\bfed\b|reserva federal|banco central|\bbce\b|\bd[oó]lar|precio del oro|arancel|recesi[oó]n|desempleo|\bpib\b|deuda p[uú]blica|bonos del|wall street|petr[oó]leo|efectivo|bancos", re.I)
TEC = re.compile(r"cu[aá]ntic|cifrado|criptograf[ií]a|ciberataque|hackeo|semiconductor|\bchips?\b|centros? de datos|energ[ií]a nuclear", re.I)
HALVING = ["2012-11-28", "2016-07-09", "2020-05-11", "2024-04-20"]      # medidas: hora del bloque 210.000, 420.000, 630.000 y 840.000

def mercado():
    """Precio diario (Coin Metrics, community API), medias móviles y ciclos. Todo calculado aquí."""
    c = json.loads(bajar("https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc&metrics=PriceUSD,CapMVRVCur,HashRate,IssTotNtv,SplyCur&frequency=1d&page_size=10000"))["data"]
    dias = [d.date.fromisoformat(x["time"][:10]) for x in c if x.get("PriceUSD")]; p = [float(x["PriceUSD"]) for x in c if x.get("PriceUSD")]
    assert len(p) > 5900 and all((b - a).days == 1 for a, b in zip(dias, dias[1:])), "faltan días en la serie"
    ac = [0.0]
    for v in p: ac.append(ac[-1] + v)
    sma = lambda i, n: (ac[i + 1] - ac[i + 1 - n]) / n if i + 1 >= n else None
    r = lambda v: None if v is None else float(f"{v:.5g}")
    n, e0 = len(p), d.date(1970, 1, 1)
    filas = [[(dias[i] - e0).days, r(p[i]), r(sma(i, 200)), r(sma(i, 1400))] for i in range(n) if dias[i] >= d.date(2017, 12, 1) or (n - 1 - i) % 7 == 0]
    idx = {x: i for i, x in enumerate(dias)}; ciclos = []
    for k, h in enumerate(HALVING):
        i0 = idx[d.date.fromisoformat(h)]; i1 = idx[d.date.fromisoformat(HALVING[k + 1])] if k < 3 else n
        im = max(range(i0, min(i1, i0 + 601)), key=p.__getitem__); ib = min(range(im, i1), key=p.__getitem__)
        ciclos.append({"ano": h[:4], "halving": h, "p0": round(p[i0]), "max": round(p[im]), "diasMax": im - i0, "caida": round((p[ib] / p[im] - 1) * 100), "diasMin": ib - im,
                       "x": [[i - i0, r(p[i] / p[i0])] for i in sorted({*range(i0, i1, 7), im, ib, i1 - 1})], "hoy": i1 - 1 - i0})
    # inviernos: cada caída desde un máximo de ciclo, por días, hasta recuperarlo o hasta 900 días
    inv = []
    for a, desde, hasta in (("2011", "2011-01-01", "2012-01-01"), ("2013", "2013-06-01", "2014-06-01"), ("2017", "2017-06-01", "2018-06-01"), ("2021", "2021-06-01", "2022-06-01"), ("2025", "2025-06-01", "2026-06-01")):
        i = max(range(idx[d.date.fromisoformat(desde)], idx[d.date.fromisoformat(hasta)]), key=p.__getitem__)
        fin = next((j for j in range(i + 1, n) if p[j] > p[i]), n - 1); sub = range(i, min(fin, i + 900) + 1); ib = min(range(i, fin + 1), key=p.__getitem__)
        inv.append({"ano": a, "fecha": str(dias[i]), "max": round(p[i], 0 if p[i] > 100 else 2), "min": round(p[ib], 0 if p[ib] > 100 else 2), "caida": round((p[ib] / p[i] - 1) * 100), "diasMin": ib - i, "recupero": fin - i if p[fin] > p[i] else None, "hoy": n - 1 - i, "actual": round((p[n - 1] / p[i] - 1) * 100), "fechaMin": str(dias[ib]), "x": [[j - i, round((p[j] / p[i] - 1) * 100, 1)] for j in sub if (j - i) % 5 == 0 or j in (ib, sub[-1])]})
    ult = lambda m: next((float(x[m]) for x in reversed(c) if x.get(m)), None)
    mv = next(x for x in reversed(c) if x.get("CapMVRVCur")); h = [float(x["HashRate"]) for x in c if x.get("HashRate")]; med7 = lambda i: sum(h[i - 6:i + 1]) / 7
    em = {}
    for k in HALVING:
        i = idx[d.date.fromisoformat(k)]; q = [float(x["IssTotNtv"] or 0) for x in c if x.get("PriceUSD")]; sp = float([x for x in c if x.get("PriceUSD")][i]["SplyCur"])
        em[k[:4]] = [round(sum(q[i - 90:i]) / 90 * 365 / sp * 100, 1), round(sum(q[i + 1:i + 91]) / 90 * 365 / sp * 100, 1)]
    ind = {"realizado": round(float(mv["PriceUSD"]) / float(mv["CapMVRVCur"])), "mvrv": round(float(mv["CapMVRVCur"]), 2), "dia": mv["time"][:10], "hash": round(med7(len(h) - 1) / 1e6), "hashMax": round(max(med7(i) for i in range(6, len(h))) / 1e6), "emision": em}
    sem = sma(n - 1, 1400); k = 0
    while p[n - 1 - k] < sma(n - 1 - k, 1400): k += 1
    ind["bajo200s"] = k
    im = max(range(n), key=p.__getitem__)
    return {"inviernos": inv, "indicadores": ind, "filas": filas, "ciclos": ciclos, "medias": {"50 días": round(sma(n - 1, 50)), "200 días": round(sma(n - 1, 200)), "200 semanas": round(sma(n - 1, 1400))},
            "maximo": round(p[im]), "maximoDia": str(dias[im]), "ultimoDia": str(dias[-1])}

def miedo():
    x = json.loads(bajar("https://api.alternative.me/fng/?limit=0"))["data"]
    v = [int(k["value"]) for k in x]
    return {"hoy": v[0], "clase": x[0]["value_classification"], "semana": v[7], "mes": v[30], "ano": v[365], "serie": v[:180][::-1], "extremos": {str(a): sum(1 for q in x if int(q["value"]) <= 20 and d.datetime.fromtimestamp(int(q["timestamp"]), d.timezone.utc).year == a) for a in (2022, d.date.today().year)}}

def bajar(u):
    r = subprocess.run(["curl", "-sL", "-m", "20", "--proto", "=https", "--proto-redir", "=https", "-A", "Mozilla/5.0 (compatible; lector-rss)", "-w", "\n%{http_code}", u], capture_output=True)
    b, _, c = r.stdout.rpartition(b"\n")
    return b.strip() if c == b"200" else b""

def leer(medio, u):
    out, dominio = [], MEDIOS[medio][0]
    try: raiz = ET.fromstring(bajar(u))
    except ET.ParseError: return medio, None
    for e in raiz.iter():
        if e.tag.split("}")[-1] not in ("item", "entry"): continue
        v = {}
        for k in e: v.setdefault(k.tag.split("}")[-1], (k.text or k.get("href") or "").strip())
        t = " ".join(html.unescape(re.sub(r"<[^>]+>", "", v.get("title", ""))).split())
        f = v.get("pubDate") or v.get("published") or v.get("updated") or ""
        try: f = eu.parsedate_to_datetime(f)
        except Exception:
            try: f = d.datetime.fromisoformat(f.replace("Z", "+00:00"))
            except ValueError: continue
        f = f if f.tzinfo else f.replace(tzinfo=d.timezone.utc)
        link = v.get("link", "")
        host = urllib.parse.urlsplit(link).hostname or ""
        if 12 < len(t) < 220 and link.startswith("https://") and (host == dominio or host.endswith("." + dominio)): out.append({"t": t, "m": medio, "u": link, "f": int(f.timestamp())})
    return medio, out

def elegir(xs, n, por_medio, horas):
    ya, cuenta, out, ahora = set(), {}, [], d.datetime.now(d.timezone.utc).timestamp()
    for x in sorted(xs, key=lambda x: -x["f"]):
        clave = frozenset(re.findall(r"\w{5,}", x["t"].lower()))
        if ahora - x["f"] > horas * 3600 or x["f"] > ahora + 600 or cuenta.get(x["m"], 0) >= por_medio or any(len(clave & c) >= 4 for c in ya): continue
        ya.add(clave); cuenta[x["m"]] = cuenta.get(x["m"], 0) + 1; out.append(x)
        if len(out) == n: break
    return out

def pulso():
    alto = int(bajar("https://mempool.space/api/blocks/tip/height")); usd = json.loads(bajar("https://mempool.space/api/v1/prices"))["USD"]
    assert 981000 < alto < 1050000 and 100 < usd < 1e7, "valores fuera de rango (o llegó el halving: revisar las recompensas)"
    emitido, sub, h = 0.0, 50.0, alto + 1
    while h > 0: emitido += min(h, 210000) * sub; h -= 210000; sub /= 2
    return {"bloque": alto, "usd": usd, "emitido": round(emitido / 21e6 * 100, 1), "faltan": 210000 - alto % 210000, "era": round(alto % 210000 / 2100, 1)}

def noticias(antes):
    """Titulares de los medios permitidos. Se juntan con los que ya estaban, porque el lector solo trae las últimas horas."""
    hoy = str(d.datetime.now(d.timezone.utc).date()); vale = {m: v for m, v in MEDIOS.items() if hoy >= v[2]}
    with cf.ThreadPoolExecutor() as ex: leidos = list(ex.map(lambda k: leer(*k), [(m, u) for m, v in vale.items() for u in v[1]]))
    for m, x in leidos: print(f"{m}: {'no respondió' if x is None else len(x)}")
    assert any(x for _, x in leidos), "ningún medio respondió"
    todo = {x["u"]: x for x in [y for v in antes.values() for y in v] + [y for _, xs in leidos for y in xs or []] if x["m"] in vale and not FUERA.search(x["t"])}.values()
    n = 4; k = n if len(vale) == 1 else 2; es = lambda r: lambda x: bool(r.search(x["t"])); btc, cri, eco, tec = map(es, (BTC, CRI, ECO, TEC))
    out = {"bitcoin": elegir([x for x in todo if btc(x)], n, k, 96), "cripto": elegir([x for x in todo if cri(x) and not btc(x)], n, k, 72),
           "economia": elegir([x for x in todo if (eco(x) or tec(x)) and not btc(x) and not cri(x)], n, k, 120)}
    return {c: v for c, v in out.items() if len(v) >= 2}        # una columna con menos de dos no sale

DIA = lambda t: (t - d.date(1970, 1, 1)).days
def solo_cierres(m):
    """El mercado tal como lo da la fuente: sin el punto de «ahora» que se le añade abajo."""
    m = copy.deepcopy(m); v = m.pop("vivo", None)
    if v: m["filas"] = m["filas"][:v["filas"]]; m["inviernos"][-1], m["ciclos"][-1], m["maximo"], m["maximoDia"] = v["inv"], v["cic"], v["maximo"], v["maximoDia"]
    return m

def con_ahora(m, usd):
    """Las gráficas terminan en el precio de este momento y no en el cierre de ayer."""
    m = solo_cierres(m); hoy = d.datetime.now(d.timezone.utc).date(); n = DIA(hoy); inv, cic = m["inviernos"][-1], m["ciclos"][-1]
    if n <= m["filas"][-1][0]: return m
    m["vivo"] = {"filas": len(m["filas"]), "inv": copy.deepcopy(inv), "cic": copy.deepcopy(cic), "maximo": m["maximo"], "maximoDia": m["maximoDia"]}
    m["filas"].append([n, usd, None, None])
    k = n - DIA(d.date.fromisoformat(inv["fecha"])); inv["hoy"] = k; inv["actual"] = round((usd / inv["max"] - 1) * 100)
    if usd < inv["min"]: inv.update({"min": usd, "caida": inv["actual"], "diasMin": k, "fechaMin": str(hoy)})
    if inv["recupero"] is None and k <= 900: inv["x"].append([k, round((usd / inv["max"] - 1) * 100, 1)])
    k = n - DIA(d.date.fromisoformat(cic["halving"])); cic["hoy"] = k; cic["x"].append([k, float(f"{usd / cic['p0']:.5g}")])
    if usd > m["maximo"]: m["maximo"], m["maximoDia"] = usd, str(hoy)
    return m

def toca(nombre, antes, ahora):
    """Las fuentes son gratis: solo se les pregunta cuando pueden traer algo nuevo. El precio y las noticias, siempre."""
    if nombre not in antes or "--todo" in sys.argv: return True
    horas = (ahora - antes.get("leido", {}).get(nombre, 0)) / 3600; ayer = str(d.datetime.now(d.timezone.utc).date() - d.timedelta(days=1))
    if nombre == "mercado": return horas >= (12 if antes["mercado"]["ultimoDia"] >= ayer else 1)      # el cierre sale una vez al día
    return horas >= 1 if nombre == "miedo" else True

def main():
    f = AQUI / "datos.js"; ahora = int(d.datetime.now(d.timezone.utc).timestamp())
    try: antes = json.loads(f.read_text()[len("window.DATOS="):].rstrip().rstrip(";"))
    except (OSError, ValueError): antes = {}
    dat = {"hecho": ahora, "leido": dict(antes.get("leido", {}))}; fallos = []
    for nombre, fn in (("pulso", pulso), ("mercado", mercado), ("miedo", miedo), ("noticias", lambda: noticias(antes.get("noticias", {})))):
        if not toca(nombre, antes, ahora): dat[nombre] = antes[nombre]; continue
        try: dat[nombre] = fn(); dat["leido"][nombre] = ahora
        except Exception as ex:
            fallos.append(nombre); print(f"FALLÓ {nombre}: {type(ex).__name__}: {str(ex)[:140]}", file=sys.stderr)
            if nombre not in antes: raise SystemExit(f"no hay lectura anterior de «{nombre}»: no se escribe nada")
            dat[nombre] = antes[nombre]
    dat["mercado"] = con_ahora(dat["mercado"], dat["pulso"]["usd"]) if "pulso" not in fallos else dat["mercado"]
    # «desde ayer» solo si el precio es de ahora y el último cierre es de ayer u hoy; si no, no se dice
    hoy = d.datetime.now(d.timezone.utc).date(); cierre = {x[0]: x[1] for x in dat["mercado"]["filas"][-3:]}.get((hoy - d.date(1970, 1, 1)).days - 1)
    dat["pulso"]["cambio"] = round((dat["pulso"]["usd"] / cierre - 1) * 100, 1) if cierre and "pulso" not in fallos else None
    t = f.with_suffix(".tmp"); t.write_text("window.DATOS=" + json.dumps(dat, ensure_ascii=False).replace("</", "<\\/") + ";\n"); t.replace(f)
    print("escrito.", "Se conservó la lectura anterior de: " + ", ".join(fallos) if fallos else "Todas las fuentes al día."); print(dat["pulso"])
    for k, v in dat["noticias"].items(): print("==", k); [print("  ", x["m"], "|", x["t"]) for x in v]

if __name__ == "__main__": main()
