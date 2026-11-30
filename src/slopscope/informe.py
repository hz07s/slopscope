"""Informe HTML autocontenido, con el texto resaltado al estilo del reporte de IA de Turnitin."""
from __future__ import annotations

import html
from datetime import datetime

from .detector import Resultado

CSS = """
:root{--fondo:#f6f7f9;--papel:#fff;--tinta:#1d2330;--suave:#667085;--borde:#e4e7ec;
--ia:#00a3c4;--ia-fondo:rgba(0,163,196,.18);--duda:rgba(0,163,196,.07);--excluido:#98a2b3}
@media (prefers-color-scheme:dark){:root{--fondo:#12151c;--papel:#1a1f29;--tinta:#e6e9ef;--suave:#98a2b3;
--borde:#2b3240;--ia-fondo:rgba(0,190,225,.26);--duda:rgba(0,190,225,.09);--excluido:#667085}}
*{box-sizing:border-box}body{margin:0;background:var(--fondo);color:var(--tinta);
font:15px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.envoltura{display:grid;grid-template-columns:320px 1fr;gap:24px;max-width:1280px;margin:0 auto;padding:24px}
@media (max-width:900px){.envoltura{grid-template-columns:1fr}}
aside{position:sticky;top:24px;align-self:start;display:flex;flex-direction:column;gap:16px}
.tarjeta{background:var(--papel);border:1px solid var(--borde);border-radius:12px;padding:20px}
.cifra{font-size:56px;font-weight:700;line-height:1;color:var(--ia);font-variant-numeric:tabular-nums}
.cifra.gris{color:var(--suave)}
.rotulo{color:var(--suave);font-size:13px;text-transform:uppercase;letter-spacing:.04em}
.barra{height:10px;background:var(--borde);border-radius:6px;overflow:hidden;margin:12px 0 4px}
.barra>i{display:block;height:100%;background:var(--ia)}
dl{display:grid;grid-template-columns:1fr auto;gap:4px 12px;margin:0;font-size:14px}
dt{color:var(--suave)}dd{margin:0;font-variant-numeric:tabular-nums;text-align:right}
.aviso{background:rgba(247,144,9,.12);border-left:3px solid #f79009;padding:8px 12px;border-radius:6px;font-size:14px;margin:6px 0}
.leyenda span{display:inline-block;padding:0 6px;border-radius:3px;margin-right:6px}
main.tarjeta{padding:40px 56px;max-width:860px}
main p{margin:0 0 1em}main h3{margin:1.4em 0 .5em;font-size:17px}
.o{border-radius:3px;padding:1px 0;cursor:help}
.o.ia{background:var(--ia-fondo);box-shadow:inset 0 -2px 0 var(--ia)}
.o.duda{background:var(--duda)}
.excl{color:var(--excluido)}
.etq{font-size:11px;border:1px solid var(--borde);border-radius:4px;padding:0 4px;margin-left:6px;color:var(--suave)}
details{font-size:14px;color:var(--suave)}summary{cursor:pointer}
table{border-collapse:collapse;width:100%;font-size:13px;font-variant-numeric:tabular-nums}
td,th{padding:4px 6px;border-bottom:1px solid var(--borde);text-align:right}th{color:var(--suave);font-weight:500}
td:first-child,th:first-child{text-align:left}
"""

NOMBRES = {"titulo": "título", "lista": "lista", "tabla": "tabla", "codigo": "código",
           "referencias": "bibliografía", "corto": "texto corto"}


def _e(t: str) -> str:
    return html.escape(t, quote=True)


def _tooltip(o) -> str:
    partes = [f"Probabilidad de IA: {o.puntaje:.0%}"]
    d = o.detalle
    if "clf_prob" in d:
        partes.append(f"Clasificador: {d['clf_prob']:.0%}")
    if "bino" in d:
        partes.append(f"Binoculars: {d['bino']:.3f} (más bajo = más IA)")
    if "fdg" in d:
        partes.append(f"Fast-DetectGPT: {d['fdg']:.2f} (más alto = más IA)")
    if "estilo" in d:
        partes.append(f"Patrones de estilo: {d['estilo'] * 100:.0f}/100")
    return "&#10;".join(_e(p) for p in partes)


def generar(r: Resultado, umbral: float) -> str:
    mostrado = r.porcentaje_mostrado
    gris = mostrado in ("--", "*%")
    cuerpo = []
    for b in r.bloques:
        if b.tipo == "prosa":
            spans = []
            for o in b.oraciones:
                clase = "o ia" if o.ia else ("o duda" if (o.puntaje or 0) >= umbral * 0.75 else "o")
                spans.append(f'<span class="{clase}" title="{_tooltip(o)}">{_e(o.texto)}</span>')
            cuerpo.append("<p>" + " ".join(spans) + "</p>")
        elif b.tipo == "titulo":
            cuerpo.append(f'<h3 class="excl">{_e(b.texto)}</h3>')
        else:
            cuerpo.append(f'<p class="excl">{_e(b.texto[:600])}{"…" if len(b.texto) > 600 else ""}'
                          f'<span class="etq">{NOMBRES.get(b.tipo, b.tipo)} · no evaluado</span></p>')

    avisos = "".join(f'<div class="aviso">{_e(a)}</div>' for a in r.avisos)
    filas_v = "".join(
        f"<tr><td>{i + 1}</td><td>{v['palabras']}</td><td>{v['prob_ia']:.0%}</td>"
        f"<td>{v.get('clf_prob', float('nan')):.0%}</td><td>{v.get('bino', float('nan')):.3f}</td>"
        f"<td>{v.get('fdg', float('nan')):.2f}</td><td>{v.get('estilo', 0) * 100:.0f}</td></tr>"
        for i, v in enumerate(r.ventanas))
    explicacion = {
        "--": "Hay menos de 300 palabras de prosa: Turnitin no daría un resultado.",
        "*%": "Entre 1% y 19% Turnitin muestra un asterisco en vez de la cifra porque en ese rango "
              "los falsos positivos son frecuentes.",
    }.get(mostrado, "Porcentaje del texto evaluable que el modelo considera generado por IA.")

    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>slopscope · {_e(r.archivo.replace(chr(92), "/").split("/")[-1])}</title><style>{CSS}</style></head><body>
<div class="envoltura"><aside>
<div class="tarjeta"><div class="rotulo">Texto probablemente generado por IA</div>
<div class="cifra{' gris' if gris else ''}">{mostrado}</div>
<div class="barra"><i style="width:{min(100, r.porcentaje):.1f}%"></i></div>
<div style="font-size:13px;color:var(--suave)">{_e(explicacion)}
{f' Valor interno: {r.porcentaje:.0f}%.' if gris and mostrado != '--' else ''}</div></div>
<div class="tarjeta"><dl>
<dt>Archivo</dt><dd>{_e(r.archivo.replace(chr(92), '/').split('/')[-1])}</dd>
<dt>Idioma</dt><dd>{r.idioma}</dd><dt>Perfil</dt><dd>{r.perfil}</dd>
<dt>Palabras evaluadas</dt><dd>{r.palabras_evaluables} de {r.palabras_totales}</dd>
<dt>Probabilidad media</dt><dd>{r.prob_documento:.0%}</dd>
<dt>Segmentos</dt><dd>{len(r.ventanas)}</dd><dt>Tiempo</dt><dd>{r.segundos:.0f} s</dd>
</dl>{avisos}</div>
<div class="tarjeta leyenda" style="font-size:13px">
<p style="margin:0 0 8px"><span class="o ia">texto</span>marcado como IA</p>
<p style="margin:0 0 8px"><span class="o duda">texto</span>cerca del umbral</p>
<p style="margin:0"><span class="excl">texto gris</span>no evaluado (títulos, listas, tablas, bibliografía)</p>
<p style="margin:8px 0 0;color:var(--suave)">Pasa el cursor sobre una oración para ver el detalle de cada motor.</p></div>
<div class="tarjeta"><details><summary>Segmentos analizados</summary>
<table><tr><th>#</th><th>pal.</th><th>IA</th><th>clasif.</th><th>bino</th><th>fdg</th><th>estilo</th></tr>{filas_v}</table>
</details></div>
<div class="tarjeta" style="font-size:12px;color:var(--suave)">slopscope es una estimación local, no el resultado de
Turnitin. Ningún detector es prueba de que un texto fue escrito con IA. Generado el {datetime.now():%Y-%m-%d %H:%M}.</div>
</aside><main class="tarjeta">{''.join(cuerpo)}</main></div></body></html>"""
