"""Pruebas que no necesitan descargar modelos."""
from slopscope.detector import Resultado, probabilidad
from slopscope.extraer import clasificar, oraciones_evaluables
from slopscope.hardware import Equipo, perfil_recomendado
from slopscope.segmentar import ventanas

PROSA = ("El sistema registra las ventas del día y genera un reporte al cierre. "
         "Cada producto tiene un código único y un stock mínimo configurable por el administrador. ")

DOC = f"""# Introducción

{PROSA * 3}

- primer punto de la lista
- segundo punto

{PROSA * 4}

Referencias

Pérez, J. (2020). Un libro de ejemplo. Editorial. https://doi.org/10.1/abc

García, M. (2019). Otro artículo de prueba con texto largo suficiente para no ser corto. Revista, 3(2), 1-10.
"""


def test_clasifica_bloques():
    tipos = [b.tipo for b in clasificar(DOC)]
    assert tipos[0] == "titulo"
    assert "lista" in tipos
    assert tipos.count("prosa") == 2
    # todo lo que sigue a "Referencias" queda fuera
    assert tipos[-3:] == ["referencias"] * 3


def test_ventanas_cubren_todas_las_oraciones():
    largo = PROSA * 12          # párrafo de ~280 palabras
    corto = PROSA * 2           # ~45 palabras: se junta con el siguiente
    ors = oraciones_evaluables(clasificar("\n\n".join([largo, corto, largo, PROSA * 25, largo])))
    vs = ventanas(ors)
    cubiertas = set()
    for v in vs:
        cubiertas.update(range(v.inicio, v.fin))
    assert cubiertas == set(range(len(ors)))
    assert all(vs[i].inicio < vs[i + 1].inicio for i in range(len(vs) - 1))
    # el primer párrafo es su propio segmento (no se mezcla con el siguiente)
    assert {ors[k].bloque for k in range(vs[0].inicio, vs[0].fin)} == {0}
    # el párrafo muy largo se parte en ventanas solapadas
    assert max(v.palabras for v in vs) < 330


def test_probabilidad_logistica():
    params = {"rasgos": ["a"], "media": [0.0], "desv": [1.0], "pesos": [2.0], "sesgo": 0.0, "umbral": 0.5}
    assert probabilidad({"a": 0.0}, params) == 0.5
    assert probabilidad({"a": 3.0}, params) > 0.99
    assert probabilidad({}, params) == 0.5   # rasgo faltante → se usa la media


def _res(pct, palabras=500):
    return Resultado("x", "es", "completo", pct, 0.0, palabras, palabras, [], [])


def test_porcentaje_como_turnitin():
    assert _res(0).porcentaje_mostrado == "0%"
    assert _res(12).porcentaje_mostrado == "*%"
    assert _res(19.4).porcentaje_mostrado == "*%"
    assert _res(45).porcentaje_mostrado == "45%"
    assert _res(80, palabras=150).porcentaje_mostrado == "--"


def test_perfil_segun_hardware():
    pc_baja = Equipo("Windows", 4, 4.0, 1.5, "cpu")
    pc_media = Equipo("Windows", 8, 8.0, 3.5, "cpu")
    pc_alta = Equipo("Windows", 16, 32.0, 20.0, "cpu")
    gpu = Equipo("Windows", 16, 16.0, 2.0, "cuda", "RTX", 8.0)
    assert perfil_recomendado(pc_baja) == "estilo"
    assert perfil_recomendado(pc_media) == "rapido"
    assert perfil_recomendado(pc_alta) == "completo"
    assert perfil_recomendado(gpu) == "completo"
    assert perfil_recomendado(Equipo("Windows", 4, 16.0, 10.0, "cpu")) == "rapido"   # CPU lenta
    assert pc_media.ahorro_memoria and not pc_alta.ahorro_memoria
