"""Motor 3: rasgos de estilo (sin modelos), tomados del analizador de unslop.

Léxico típico de los LLM ("cabe destacar", "juega un papel fundamental", "delve"...),
ritmo parejo de las oraciones (poca burstiness), conectores al inicio, tríadas, cierres
interpretativos y formato. Es la señal más débil de las tres, pero no depende de
ningún modelo y explica *por qué* un párrafo suena a IA.
"""
from __future__ import annotations

from . import unslop_analizar as ua

# Para que la calibración sea reproducible, no se usan los patrones personales
# que unslop guarda en ~/.claude/unslop/patrones-propios.json.
ua.cargar_patrones_propios = lambda lang: []


class Estilo:
    nombre = "estilo"

    def __init__(self, idioma: str | None = None):
        self.idioma = idioma

    def puntuar(self, textos: list[str]) -> list[dict]:
        salida = []
        for t in textos:
            r = ua.analizar(t, self.idioma)
            comp = r["componentes"]
            salida.append({
                "estilo": r["indice"] / 100,
                "estilo_lexico": comp.get("lexico", 0) / 35,
                "hallazgos": [h["texto"] for h in r["hallazgos"] if h["peso"] >= 2][:8],
            })
        return salida
