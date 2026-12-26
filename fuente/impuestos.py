"""Convierte la guía de impuestos (Markdown sencillo) en HTML para la web.   Uso: python3 web/fuente/impuestos.py INFORME.md
Solo se copia el trozo entre INICIO y FIN; el informe con las pruebas se queda en docs/investigacion/ y no se publica."""
import html, pathlib, re, sys
s = pathlib.Path(sys.argv[1]).read_text(); refs = dict(re.findall(r"^\[([^\]]+)\]: (\S+)$", s, re.M))
t = s[s.index("<!-- INICIO"):s.index("<!-- FIN")].split("-->", 1)[1].split("\n# ", 1)[1].split("\n", 1)[1]
def linea(x):
    x = html.escape(x, quote=False)
    def enlace(m):
        assert m[2] in refs, m[2]
        return f'<a href="{html.escape(refs[m[2]])}">{m[1]}</a>'
    x = re.sub(r"\[([^\]]+)\]\[([^\]]+)\]", enlace, x)
    return re.sub(r"(?<![\w*])\*([^*]+)\*(?![\w*])", r"<i>\1</i>", re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", x))
t = t.replace("Vendes bitcoin por menos", "En español también le dicen cosecha de pérdidas fiscales. Vendes bitcoin por menos", 1)
out = []; ident = lambda h: re.sub(r"[^a-z0-9]+", "-", h.lower().translate(str.maketrans("áéíóúñ¿?", "aeioun  "))).strip("-")
for b in re.split(r"\n\s*\n", t.strip()):
    L = b.strip().split("\n")
    if L[0].startswith("Revisado el"): continue          # la fecha la pone la plantilla
    if L[0].startswith("### "): out.append(f'<h3 class="sub3">{linea(L[0][4:])}</h3>')
    elif L[0].startswith("## "): out.append(f'<h2 class="sub" id="{ident(L[0][3:])}">{linea(L[0][3:])}</h2>')
    elif L[0].startswith("|"):
        f = [[linea(c.strip()) for c in r.strip("|").split("|")] for r in L if not re.match(r"^\|[-| ]+\|$", r)]
        out.append('<div class="tabla justa" tabindex="0" role="region" aria-label="Tabla del ejemplo"><table><thead><tr>' + "".join(f'<th scope="col">{c}</th>' for c in f[0]) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in f[1:]) + "</tbody></table></div>")
    elif re.match(r"^(-|\d+\.) ", L[0]):
        k = "ol" if L[0][0].isdigit() else "ul"; out.append(f'<{k} class="lectura">' + "".join("<li>" + linea(re.sub(r"^(-|\d+\.) ", "", r)) + "</li>" for r in L) + f"</{k}>")
    else: out.append(f'<p class="lectura">{linea(" ".join(L))}</p>')
r = "\n".join(out) + "\n"; assert "][" not in r and "**" not in r
(pathlib.Path(__file__).parent / "impuestos.html").write_text(r); print(len(re.sub(r"<[^>]+>", " ", r).split()), "palabras,", r.count("<a "), "enlaces")
