"""Orquesta: documento → bloques → ventanas → motores → probabilidad calibrada → % de IA."""
from __future__ import annotations

import json
import math
import time
from dataclasses import dataclass, field
from pathlib import Path

from .extraer import Bloque, clasificar, contar_palabras, leer, oraciones_evaluables
from .motores.unslop_analizar import detectar_idioma
from .segmentar import Ventana, ventanas

AQUI = Path(__file__).resolve().parent
CALIBRACION = AQUI / "calibracion.json"

# Qué rasgos usa cada perfil. "completo" es el más fiel; "rapido" evita cargar los
# dos modelos Qwen; "estilo" no usa ninguna red neuronal (instantáneo, poco fiable).
PERFILES = {
    "completo": ["clf_logit", "bino", "fdg", "logppl", "estilo"],
    "rapido": ["clf_logit", "estilo"],
    "estilo": ["estilo", "estilo_lexico"],
}
MIN_PALABRAS = 300          # Turnitin no da resultado con menos texto en prosa
ASTERISCO = (1, 19)         # Turnitin muestra "*%" en este rango por los falsos positivos


@dataclass
class Resultado:
    archivo: str
    idioma: str
    perfil: str
    porcentaje: float                 # % de palabras evaluables marcadas como IA
    prob_documento: float             # probabilidad media ponderada por palabras
    palabras_evaluables: int
    palabras_totales: int
    bloques: list[Bloque]
    ventanas: list[dict]
    avisos: list[str] = field(default_factory=list)
    segundos: float = 0.0

    @property
    def porcentaje_mostrado(self) -> str:
        p = round(self.porcentaje)
        if self.palabras_evaluables < MIN_PALABRAS:
            return "--"
        if ASTERISCO[0] <= p <= ASTERISCO[1]:
            return "*%"
        return f"{p}%"

    def a_dict(self) -> dict:
        return {
            "archivo": self.archivo,
            "idioma": self.idioma,
            "perfil": self.perfil,
            "porcentaje_ia": round(self.porcentaje, 1),
            "porcentaje_mostrado": self.porcentaje_mostrado,
            "prob_documento": round(self.prob_documento, 3),
            "palabras_evaluables": self.palabras_evaluables,
            "palabras_totales": self.palabras_totales,
            "avisos": self.avisos,
            "segundos": round(self.segundos, 1),
            "ventanas": self.ventanas,
            "oraciones": [
                {"texto": o.texto, "prob_ia": round(o.puntaje or 0, 3), "ia": o.ia}
                for b in self.bloques if b.tipo == "prosa" for o in b.oraciones
            ],
        }


def cargar_calibracion() -> dict:
    if CALIBRACION.exists():
        return json.loads(CALIBRACION.read_text(encoding="utf-8"))
    raise FileNotFoundError(f"Falta {CALIBRACION}. Ejecuta: uv run python scripts/calibrar.py")


def _sigmoide(x: float) -> float:
    return 1 / (1 + math.exp(-max(-30, min(30, x))))


def probabilidad(rasgos: dict, params: dict) -> float:
    """Regresión logística sobre rasgos estandarizados (parámetros de calibracion.json)."""
    z = params["sesgo"]
    for nombre, media, desv, peso in zip(params["rasgos"], params["media"], params["desv"], params["pesos"]):
        x = rasgos.get(nombre)
        if x is None or (isinstance(x, float) and math.isnan(x)):
            x = media
        z += peso * (x - media) / (desv or 1)
    return _sigmoide(z)


class Slopscope:
    def __init__(self, perfil: str = "auto", hilos: int | None = None, forzar_cpu: bool = False,
                 ahorro_memoria: bool | None = None):
        from .hardware import detectar, dtype_para, hilos_cpu, perfil_recomendado

        self.equipo = detectar(forzar_cpu) if perfil != "estilo" else None
        if perfil == "auto":
            perfil = perfil_recomendado(self.equipo)
        if perfil not in PERFILES:
            raise ValueError(f"Perfil desconocido: {perfil}")
        self.perfil = perfil
        # El calibrador crea Slopscope antes de que exista calibracion.json
        self.cal = cargar_calibracion() if CALIBRACION.exists() else None
        self._clf = self._zs = None
        self.dispositivo = self.equipo.dispositivo if self.equipo else "cpu"
        self.ahorro = (self.equipo.ahorro_memoria if ahorro_memoria is None and self.equipo
                       else bool(ahorro_memoria))
        if perfil != "estilo":
            import torch
            torch.set_num_threads(hilos or hilos_cpu(self.equipo))
            self.dtype = dtype_para(self.dispositivo)

    # Carga perezosa: los modelos tardan unos segundos y ocupan memoria
    @property
    def clf(self):
        if self._clf is None:
            from .motores.clasificador import Clasificador
            self._clf = Clasificador(dispositivo=self.dispositivo, dtype=self.dtype)
        return self._clf

    @property
    def zs(self):
        if self._zs is None:
            from .motores.zeroshot import ZeroShot
            self._zs = ZeroShot(dispositivo=self.dispositivo, dtype=self.dtype)
        return self._zs

    def _liberar(self, nombre: str) -> None:
        """En equipos con poca memoria, descarga un modelo antes de cargar el siguiente."""
        setattr(self, nombre, None)
        import gc
        gc.collect()
        if self.dispositivo == "cuda":
            import torch
            torch.cuda.empty_cache()

    def rasgos(self, textos: list[str], idioma: str) -> list[dict]:
        """Corre los motores del perfil sobre cada texto y junta sus salidas.

        Se procesa motor por motor (no texto por texto) para que, con poca memoria,
        nunca haya más de un modelo cargado a la vez.
        """
        from .motores.estilo import Estilo

        filas = [dict(r) for r in Estilo(idioma).puntuar(textos)]
        if self.perfil in ("completo", "rapido"):
            for f, r in zip(filas, self.clf.puntuar(textos)):
                f.update(r)
            if self.ahorro and self.perfil == "completo":
                self._liberar("_clf")
        if self.perfil == "completo":
            for f, r in zip(filas, self.zs.puntuar(textos)):
                f.update(r)
            if self.ahorro:
                self._liberar("_zs")
        return filas

    def params(self, idioma: str) -> dict:
        if self.cal is None:
            self.cal = cargar_calibracion()   # lanza un error claro si falta
        por_idioma = self.cal["perfiles"][self.perfil]
        return por_idioma.get(idioma) or por_idioma["es"]

    def analizar_archivo(self, ruta: str | Path, idioma: str | None = None) -> Resultado:
        return self.analizar_texto(leer(ruta), idioma, archivo=str(ruta))

    def analizar_texto(self, texto: str, idioma: str | None = None, archivo: str = "-") -> Resultado:
        t0 = time.perf_counter()
        bloques = clasificar(texto)
        ors = oraciones_evaluables(bloques)
        evaluable = " ".join(o.texto for o in ors)
        idioma = idioma or detectar_idioma(evaluable or texto)
        avisos = []
        params = self.params(idioma)
        if idioma not in self.cal["perfiles"][self.perfil]:
            avisos.append(f"Idioma '{idioma}' sin calibración propia: se usan los parámetros del español.")

        vs: list[Ventana] = ventanas(ors)
        filas = self.rasgos([v.texto for v in vs], idioma) if vs else []
        info_v = []
        for v, f in zip(vs, filas):
            p = probabilidad(f, params)
            f["prob"] = p
            info_v.append({"desde": v.inicio, "hasta": v.fin, "palabras": v.palabras, "prob_ia": round(p, 3),
                           **{k: (round(x, 4) if isinstance(x, float) else x) for k, x in f.items()}})

        # Cada oración recibe el promedio de las ventanas que la cubren, ponderado por
        # cuánto de cada ventana pertenece a su mismo párrafo. Así, en el borde entre un
        # párrafo humano y uno de IA, la ventana que mezcla ambos pesa poco para las
        # oraciones del párrafo que solo aparece de refilón en ella.
        umbral = params["umbral"]
        for idx, o in enumerate(ors):
            pares = []
            for v, f in zip(vs, filas):
                if v.inicio <= idx < v.fin:
                    propio = sum(x.palabras for x in ors[v.inicio:v.fin] if x.bloque == o.bloque)
                    pares.append((0.05 + propio / max(v.palabras, 1), f))
            peso_total = sum(w for w, _ in pares)
            o.puntaje = sum(w * f["prob"] for w, f in pares) / peso_total if pares else 0.0
            o.ia = o.puntaje >= umbral
            if pares:
                o.detalle = {k: sum(w * f[k] for w, f in pares if isinstance(f.get(k), float)) / peso_total
                             for k in ("clf_prob", "bino", "fdg", "estilo") if k in pares[0][1]}

        n_eval = sum(o.palabras for o in ors)
        n_ia = sum(o.palabras for o in ors if o.ia)
        pct = 100 * n_ia / n_eval if n_eval else 0.0
        prob_doc = sum((o.puntaje or 0) * o.palabras for o in ors) / n_eval if n_eval else 0.0
        n_total = sum(contar_palabras(b.texto) for b in bloques)

        if n_eval < MIN_PALABRAS:
            avisos.append(f"Solo {n_eval} palabras de prosa evaluable (Turnitin pide al menos {MIN_PALABRAS}). "
                          "El resultado es orientativo.")
        if n_total and n_eval / n_total < 0.5:
            avisos.append("Menos de la mitad del documento es prosa evaluable (tablas, listas, títulos o bibliografía).")

        return Resultado(archivo, idioma, self.perfil, pct, prob_doc, n_eval, n_total, bloques, info_v,
                         avisos, time.perf_counter() - t0)
