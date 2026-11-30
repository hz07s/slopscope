"""Segmentos de análisis, al estilo de Turnitin.

Turnitin divide el documento en segmentos de unos cientos de palabras, puntúa cada
uno y asigna a cada oración un puntaje a partir de los segmentos que la contienen.
Una oración suelta no se puntúa sola (sería muy ruidoso), pero un tramo de IA dentro
de un texto humano sí aparece resaltado.

Aquí la unidad base es el **párrafo**, porque es como normalmente se mezcla texto
propio con texto de IA en un informe (párrafos o secciones enteras). Si un segmento
mezclara un párrafo humano con uno de IA, el puntaje de uno "contagiaría" al otro.
- Párrafos de `minimo` (50) a `maximo` (330) palabras: un segmento cada uno.
- Párrafos cortos: se juntan con los siguientes hasta llegar a `minimo`.
- Párrafos largos: ventanas de ~`objetivo` palabras con 50% de solape.
"""
from __future__ import annotations

from dataclasses import dataclass

from .extraer import Oracion


@dataclass
class Ventana:
    inicio: int          # índice de la primera oración (en la lista de evaluables)
    fin: int             # índice exclusivo
    texto: str
    palabras: int


def _deslizar(ors: list[Oracion], a: int, b: int, objetivo: int) -> list[tuple[int, int]]:
    """Ventanas solapadas (50%) sobre las oraciones a..b."""
    total = sum(o.palabras for o in ors[a:b])
    if total <= objetivo * 1.3:
        return [(a, b)]
    salida = []
    i = a
    while i < b:
        j, cuenta = i, 0
        while j < b and cuenta < objetivo:
            cuenta += ors[j].palabras
            j += 1
        if 0 < sum(o.palabras for o in ors[j:b]) < objetivo * 0.35:
            j = b
        salida.append((i, j))
        if j >= b:
            break
        k, avance = i, 0
        while k < j - 1 and avance < objetivo // 2:
            avance += ors[k].palabras
            k += 1
        i = max(k, i + 1)
    return salida


def ventanas(ors: list[Oracion], objetivo: int = 220, minimo: int = 50, maximo: int = 330) -> list[Ventana]:
    if not ors:
        return []
    if sum(o.palabras for o in ors) <= objetivo * 1.3:
        return [_armar(ors, 0, len(ors))]

    # rangos (inicio, fin, palabras) de cada párrafo
    parrafos: list[list[int]] = []
    for i, o in enumerate(ors):
        if parrafos and ors[parrafos[-1][0]].bloque == o.bloque:
            parrafos[-1][1] = i + 1
            parrafos[-1][2] += o.palabras
        else:
            parrafos.append([i, i + 1, o.palabras])

    rangos: list[tuple[int, int]] = []
    buf_ini, buf_pal = None, 0
    for ini, fin, pal in parrafos:
        if buf_ini is None:
            buf_ini, buf_pal = ini, 0
        buf_pal += pal
        if buf_pal >= minimo:
            if buf_pal > maximo:
                rangos += _deslizar(ors, buf_ini, fin, objetivo)
            else:
                rangos.append((buf_ini, fin))
            buf_ini, buf_pal = None, 0
    if buf_ini is not None:           # resto corto al final: se une al último segmento
        if rangos:
            a, _ = rangos.pop()
            rangos += _deslizar(ors, a, len(ors), objetivo)
        else:
            rangos.append((buf_ini, len(ors)))
    return [_armar(ors, a, b) for a, b in rangos]


def _armar(ors: list[Oracion], i: int, j: int) -> Ventana:
    partes: list[str] = []
    bloque_previo = None
    for o in ors[i:j]:
        if bloque_previo is not None and o.bloque != bloque_previo:
            partes.append("\n\n")
        elif partes:
            partes.append(" ")
        partes.append(o.texto)
        bloque_previo = o.bloque
    texto = "".join(partes)
    return Ventana(i, j, texto, sum(o.palabras for o in ors[i:j]))
