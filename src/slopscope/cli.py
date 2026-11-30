"""slopscope: estima qué % de un documento parece generado por IA (estilo Turnitin).

Ejemplos:
    slopscope informe.docx                 # resumen en terminal + informe HTML junto al archivo
    slopscope tesis.pdf --abrir            # abre el informe en el navegador
    slopscope *.docx --rapido              # sin los modelos Qwen (más rápido, algo menos preciso)
    slopscope ensayo.txt --json            # salida JSON
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import webbrowser
from pathlib import Path

os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

CIAN, GRIS, AMAR, NEG, FIN = "\033[36m", "\033[90m", "\033[33m", "\033[1m", "\033[0m"


def resumen(r, umbral: float) -> None:
    print(f"\n{NEG}{Path(r.archivo).name}{FIN}  ·  {r.idioma}  ·  perfil {r.perfil}  ·  {r.segundos:.0f} s")
    print(f"  IA estimada (estilo Turnitin): {CIAN}{NEG}{r.porcentaje_mostrado}{FIN}"
          f"   {GRIS}(interno {r.porcentaje:.0f}% · prob. media {r.prob_documento:.0%}){FIN}")
    print(f"  Palabras evaluadas: {r.palabras_evaluables} de {r.palabras_totales}   Segmentos: {len(r.ventanas)}")
    for a in r.avisos:
        print(f"  {AMAR}! {a}{FIN}")
    marcadas = [o for b in r.bloques if b.tipo == "prosa" for o in b.oraciones if o.ia]
    if marcadas:
        print(f"  Oraciones marcadas ({len(marcadas)}), las más altas:")
        for o in sorted(marcadas, key=lambda o: -(o.puntaje or 0))[:5]:
            t = o.texto if len(o.texto) < 110 else o.texto[:107] + "..."
            print(f"   {CIAN}{o.puntaje:.0%}{FIN} {t}")


def main(argv: list[str] | None = None) -> int:
    if sys.platform == "win32":
        os.system("")  # activa colores ANSI en consolas antiguas
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(prog="slopscope", description=__doc__.split("\n")[0])
    ap.add_argument("archivos", nargs="*", help=".docx, .pdf, .txt o .md (o '-' para leer de stdin)")
    ap.add_argument("--perfil", choices=["auto", "completo", "rapido", "estilo"], default="auto",
                    help="auto (por defecto) elige según tu RAM/GPU")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--rapido", action="store_true", help="atajo de --perfil rapido (sin Qwen, ~2 GB)")
    g.add_argument("--solo-estilo", action="store_true", help="atajo de --perfil estilo (sin modelos, poco fiable)")
    ap.add_argument("--cpu", action="store_true", help="no usar la GPU aunque haya una")
    ap.add_argument("--diagnostico", action="store_true", help="muestra tu hardware y el perfil recomendado")
    ap.add_argument("--idioma", choices=["es", "en"], help="forzar idioma (por defecto se detecta)")
    ap.add_argument("--json", action="store_true", help="imprimir JSON en vez del resumen")
    ap.add_argument("--html", metavar="RUTA",
                    help="archivo (si analizas uno) o carpeta donde guardar los informes; por defecto, junto al archivo")
    ap.add_argument("--sin-html", action="store_true", help="no generar informe HTML")
    ap.add_argument("--abrir", action="store_true", help="abrir el informe en el navegador")
    ap.add_argument("--hilos", type=int, help="hilos de CPU para PyTorch")
    a = ap.parse_args(argv)

    from .detector import Slopscope
    from .extraer import leer
    from .informe import generar

    if a.diagnostico:
        from .hardware import describir, detectar
        print(describir(detectar(a.cpu)))
        return 0
    if not a.archivos:
        ap.error("indica al menos un archivo")
    perfil = "estilo" if a.solo_estilo else "rapido" if a.rapido else a.perfil
    if perfil != "estilo":
        import warnings

        from huggingface_hub.utils import logging as hlog
        from transformers.utils import logging as tlog
        tlog.disable_progress_bar()
        hlog.set_verbosity_error()
        warnings.filterwarnings("ignore")
    h = Slopscope(perfil, a.hilos, forzar_cpu=a.cpu)
    if h.equipo and not a.json:
        eq = h.equipo
        print(f"{GRIS}Perfil {h.perfil} · {eq.gpu or 'CPU'} · RAM libre {eq.ram_libre} GB"
              f"{' · ahorro de memoria' if h.ahorro and h.perfil == 'completo' else ''}{FIN}")
    salida_json = []
    for ruta in a.archivos:
        if ruta == "-":
            r = h.analizar_texto(sys.stdin.read(), a.idioma, "stdin")
        else:
            if not Path(ruta).exists():
                print(f"No existe: {ruta}", file=sys.stderr)
                continue
            r = h.analizar_texto(leer(ruta), a.idioma, ruta)
        umbral = h.params(r.idioma)["umbral"]
        if a.json:
            salida_json.append(r.a_dict())
        else:
            resumen(r, umbral)
        if not a.sin_html:
            nombre = Path(ruta).with_suffix(".slopscope.html").name if ruta != "-" else "slopscope.html"
            if a.html and (Path(a.html).is_dir() or len(a.archivos) > 1):
                Path(a.html).mkdir(parents=True, exist_ok=True)
                destino = Path(a.html) / nombre
            elif a.html:
                destino = Path(a.html)
            else:
                destino = Path(ruta).with_name(nombre) if ruta != "-" else Path(nombre)
            destino.write_text(generar(r, umbral), encoding="utf-8")
            if not a.json:
                print(f"  Informe: {destino.resolve()}")
            if a.abrir:
                webbrowser.open(destino.resolve().as_uri())
    if a.json:
        print(json.dumps(salida_json if len(salida_json) > 1 else salida_json[0], ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
