"""Calibra slopscope: arma un conjunto etiquetado (humano / IA), corre los motores y ajusta
una regresión logística por idioma y perfil. Escribe src/slopscope/calibracion.json y
docs/calibracion.md con las métricas de validación cruzada.

Uso:
    uv run python scripts/calibrar.py              # todo (descarga datos la primera vez)
    uv run python scripts/calibrar.py --solo-ajuste  # reusa los rasgos ya calculados

Fuentes:
- AuTexTification 2023 (IberLEF), español e inglés: textos humanos y generados por
  BLOOM / GPT-3 en noticias, reseñas, legal, tuits y "how-to". Son cortos (~60 palabras),
  así que se juntan varios del mismo dominio, etiqueta y modelo hasta ~220 palabras.
- Wikipedia (es/en): prosa humana densa, la que más falsos positivos provoca.
- datos/ia-moderna-*.txt: textos de un modelo actual (estilo informe/ensayo/tesis).
- datos/propios/{humano,ia}/*.txt (opcional): tus propios textos etiquetados.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import random
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from slopscope.detector import CALIBRACION, PERFILES, Slopscope  # noqa: E402
from slopscope.extraer import contar_palabras  # noqa: E402

DATOS = RAIZ / "datos"
CACHE = DATOS / "cache"
AUTEXT = "https://huggingface.co/datasets/symanto/autextification2023/resolve/main/data/{split}/subtask_1/{lang}/{split}.tsv"
WIKI = "https://datasets-server.huggingface.co/rows?dataset=wikimedia%2Fwikipedia&config=20231101.{lang}&split=train&offset={off}&length=50"
OBJETIVO = 220
random.seed(7)


def bajar(url: str, destino: Path) -> Path:
    if not destino.exists():
        destino.parent.mkdir(parents=True, exist_ok=True)
        print(f"  descargando {url[:90]}...")
        req = urllib.request.Request(url, headers={"User-Agent": "slopscope-calibracion"})
        with urllib.request.urlopen(req, timeout=120) as r:
            destino.write_bytes(r.read())
    return destino


# ------------------------------------------------------------------ fuentes

def autext(lang: str, n_por_clase: int) -> list[dict]:
    csv.field_size_limit(10**8)
    filas = []
    for split in ("train", "test"):
        ruta = bajar(AUTEXT.format(split=split, lang=lang), CACHE / f"autext-{lang}-{split}.tsv")
        filas += list(csv.DictReader(io.StringIO(ruta.read_text(encoding="utf-8")), delimiter="\t"))
    grupos: dict[tuple, list[str]] = {}
    for f in filas:
        grupos.setdefault((f["label"], f["domain"], f["model"]), []).append(f["text"].strip())
    docs = []
    for etiqueta in ("human", "generated"):
        claves = [k for k in grupos if k[0] == etiqueta]
        por_grupo = max(1, n_por_clase // len(claves))
        for k in claves:
            textos = grupos[k][:]
            random.shuffle(textos)
            for _ in range(por_grupo):
                partes, n = [], 0
                while textos and n < OBJETIVO:
                    t = textos.pop()
                    partes.append(t)
                    n += contar_palabras(t)
                if n >= OBJETIVO * 0.7:
                    docs.append({"texto": "\n\n".join(partes), "ia": int(etiqueta == "generated"), "lang": lang,
                                 "fuente": f"autext-{k[1]}" + ("" if etiqueta == "human" else f"-{k[2]}")})
    return docs


def wikipedia(lang: str, n: int) -> list[dict]:
    docs = []
    ruta = CACHE / f"wiki-{lang}.json"
    if not ruta.exists():
        filas = []
        for off in random.sample(range(0, 1_000_000, 50), 8):
            datos = json.loads(urllib.request.urlopen(WIKI.format(lang=lang, off=off), timeout=120).read())
            filas += [r["row"]["text"] for r in datos["rows"]]
            time.sleep(0.5)
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(json.dumps(filas, ensure_ascii=False), encoding="utf-8")
    for art in json.loads(ruta.read_text(encoding="utf-8")):
        pars = [p.strip() for p in art.split("\n") if contar_palabras(p) >= 40]
        partes, k = [], 0
        for p in pars:
            partes.append(p)
            k += contar_palabras(p)
            if k >= OBJETIVO:
                break
        if k >= OBJETIVO * 0.8:
            docs.append({"texto": "\n\n".join(partes), "ia": 0, "lang": lang, "fuente": "wikipedia"})
        if len(docs) >= n:
            break
    return docs


def ia_moderna(lang: str) -> list[dict]:
    ruta = DATOS / f"ia-moderna-{lang}.txt"
    if not ruta.exists():
        return []
    return [{"texto": t.strip(), "ia": 1, "lang": lang, "fuente": "ia-moderna"}
            for t in ruta.read_text(encoding="utf-8").split("\n===\n") if t.strip()]


def cortos(lang: str, n: int) -> list[dict]:
    """Muestras de 50-150 palabras: la herramienta evalúa cada párrafo por separado,
    así que la calibración debe cubrir también segmentos cortos."""
    csv.field_size_limit(10**8)
    docs = []
    filas = []
    for split in ("train", "test"):
        ruta = CACHE / f"autext-{lang}-{split}.tsv"
        filas += list(csv.DictReader(io.StringIO(ruta.read_text(encoding="utf-8")), delimiter="\t"))
    random.Random(11).shuffle(filas)
    for etiqueta, ia in (("human", 0), ("generated", 1)):
        sel = [f for f in filas if f["label"] == etiqueta and 50 <= contar_palabras(f["text"]) <= 150][:n]
        docs += [{"texto": f["text"].strip(), "ia": ia, "lang": lang, "fuente": f"corto-autext-{f['domain']}" + ("-ia" if ia else "")}
                 for f in sel]
    # párrafos sueltos de Wikipedia
    wiki = json.loads((CACHE / f"wiki-{lang}.json").read_text(encoding="utf-8"))
    pars = [p.strip() for art in wiki[::-1] for p in art.split("\n") if 50 <= contar_palabras(p) <= 150]
    docs += [{"texto": p, "ia": 0, "lang": lang, "fuente": "corto-wikipedia"} for p in pars[: n // 2]]
    # textos de IA moderna partidos por la mitad (por oraciones)
    from slopscope.extraer import RE_ORACION
    for d in ia_moderna(lang):
        ors = RE_ORACION.split(d["texto"])
        mitad = len(ors) // 2
        for parte in (ors[:mitad], ors[mitad:]):
            t = " ".join(parte)
            if contar_palabras(t) >= 50:
                docs.append({"texto": t, "ia": 1, "lang": lang, "fuente": "corto-ia-moderna"})
    return docs


def propios() -> list[dict]:
    from slopscope.extraer import leer
    from slopscope.motores.unslop_analizar import detectar_idioma

    docs = []
    for etiqueta, ia in (("humano", 0), ("ia", 1)):
        for ruta in sorted((DATOS / "propios" / etiqueta).glob("*")):
            if ruta.suffix.lower() in (".txt", ".md", ".docx", ".pdf"):
                t = leer(ruta)
                docs.append({"texto": t, "ia": ia, "lang": detectar_idioma(t), "fuente": f"propio-{etiqueta}"})
    return docs


# ------------------------------------------------------------------ rasgos

def calcular_rasgos(docs: list[dict]) -> list[dict]:
    """Corre todos los motores (perfil completo) sobre cada documento; cachea por hash."""
    ruta = CACHE / "rasgos.jsonl"
    hechos = {}
    if ruta.exists():
        for linea in ruta.read_text(encoding="utf-8").splitlines():
            r = json.loads(linea)
            hechos[r["hash"]] = r
    faltan = [d for d in docs if hashlib.sha1(d["texto"].encode()).hexdigest() not in hechos]
    if faltan:
        print(f"Calculando rasgos de {len(faltan)} textos (de {len(docs)})...")
        h = Slopscope("completo", ahorro_memoria=False)
        t0 = time.time()
        with ruta.open("a", encoding="utf-8") as f:
            for i, d in enumerate(faltan, 1):
                r = h.rasgos([d["texto"]], d["lang"])[0]
                r.pop("hallazgos", None)
                fila = {"hash": hashlib.sha1(d["texto"].encode()).hexdigest(), **r}
                hechos[fila["hash"]] = fila
                f.write(json.dumps(fila) + "\n")
                f.flush()
                if i % 10 == 0 or i == len(faltan):
                    eta = (time.time() - t0) / i * (len(faltan) - i)
                    print(f"  {i}/{len(faltan)}  ({eta / 60:.1f} min restantes)", flush=True)
    return [{**d, **hechos[hashlib.sha1(d["texto"].encode()).hexdigest()]} for d in docs]


# ------------------------------------------------------------------ ajuste

def matriz(filas: list[dict], rasgos: list[str]) -> np.ndarray:
    X = np.array([[f.get(r, np.nan) for r in rasgos] for f in filas], dtype=float)
    medias = np.nanmean(X, axis=0)
    idx = np.where(np.isnan(X))
    X[idx] = np.take(medias, idx[1])
    return X


def tpr_a_fpr(y, p, fpr_obj):
    umbral = np.quantile(p[y == 0], 1 - fpr_obj)
    return float((p[y == 1] > umbral).mean())


def ajustar(filas: list[dict], rasgos: list[str]) -> tuple[dict, dict]:
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import StratifiedKFold

    X = matriz(filas, rasgos)
    y = np.array([f["ia"] for f in filas])
    w = np.array([2.0 if f["fuente"] in ("ia-moderna", "wikipedia") or f["fuente"].startswith("propio") else 1.0
                  for f in filas])
    media, desv = X.mean(0), X.std(0) + 1e-9
    Z = (X - media) / desv

    # Validación cruzada: probabilidades "fuera de muestra" para medir con honestidad
    oof = np.zeros(len(y))
    for tr, te in StratifiedKFold(5, shuffle=True, random_state=0).split(Z, y):
        m = LogisticRegression(C=0.5, class_weight="balanced", max_iter=2000)
        m.fit(Z[tr], y[tr], sample_weight=w[tr])
        oof[te] = m.predict_proba(Z[te])[:, 1]
    m = LogisticRegression(C=0.5, class_weight="balanced", max_iter=2000).fit(Z, y, sample_weight=w)

    # Umbral: se prioriza no acusar a humanos (como Turnitin). Se toma el percentil 97
    # de los humanos fuera de muestra, sin bajar de 0.5.
    umbral = float(max(0.5, np.quantile(oof[y == 0], 0.97)))
    pred = oof >= umbral
    metr = {
        "n_humano": int((y == 0).sum()), "n_ia": int((y == 1).sum()),
        "auc": round(float(roc_auc_score(y, oof)), 3),
        "tpr@fpr1%": round(tpr_a_fpr(y, oof, 0.01), 3),
        "tpr@fpr5%": round(tpr_a_fpr(y, oof, 0.05), 3),
        "umbral": round(umbral, 3),
        "fpr_umbral": round(float(pred[y == 0].mean()), 3),
        "tpr_umbral": round(float(pred[y == 1].mean()), 3),
        "auc_por_motor": {r: round(float(max(roc_auc_score(y, X[:, i]), 1 - roc_auc_score(y, X[:, i]))), 3)
                          for i, r in enumerate(rasgos)},
        "por_fuente": {},
    }
    for fuente in sorted({f["fuente"] for f in filas}):
        sel = np.array([f["fuente"] == fuente for f in filas])
        metr["por_fuente"][fuente] = {"n": int(sel.sum()), "ia": int(y[sel][0]),
                                      "marcado": round(float(pred[sel].mean()), 3),
                                      "prob_media": round(float(oof[sel].mean()), 3)}
    params = {"rasgos": rasgos, "media": media.round(6).tolist(), "desv": desv.round(6).tolist(),
              "pesos": m.coef_[0].round(6).tolist(), "sesgo": round(float(m.intercept_[0]), 6), "umbral": umbral}
    return params, metr


def informe(metricas: dict) -> str:
    l = ["# Resultados de la calibración", "",
         "Métricas con validación cruzada de 5 particiones (probabilidades fuera de muestra).",
         "Cada muestra es un **segmento** de 50 a ~250 palabras, la misma unidad que puntúa la herramienta.", ""]
    for perfil, por_lang in metricas.items():
        for lang, m in por_lang.items():
            l += [f"## Perfil `{perfil}` · {lang}", "",
                  f"- Ventanas: {m['n_humano']} humanas, {m['n_ia']} de IA",
                  f"- AUC: **{m['auc']}** · TPR con 1% de falsos positivos: {m['tpr@fpr1%']} · con 5%: {m['tpr@fpr5%']}",
                  f"- Umbral elegido: {m['umbral']} → falsos positivos {m['fpr_umbral']:.1%}, detección {m['tpr_umbral']:.1%}",
                  f"- AUC de cada motor por separado: " + ", ".join(f"{k} {v}" for k, v in m["auc_por_motor"].items()), "",
                  "| Fuente | Etiqueta | n | % marcado como IA | prob. media |", "|---|---|---|---|---|"]
            for fu, d in m["por_fuente"].items():
                l.append(f"| {fu} | {'IA' if d['ia'] else 'humano'} | {d['n']} | {d['marcado']:.0%} | {d['prob_media']} |")
            l.append("")
    return "\n".join(l)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--solo-ajuste", action="store_true", help="no calcula rasgos nuevos")
    ap.add_argument("--n-es", type=int, default=110, help="ventanas por clase de AuTexTification (es)")
    ap.add_argument("--n-en", type=int, default=45)
    a = ap.parse_args()

    docs = (autext("es", a.n_es) + wikipedia("es", 45) + ia_moderna("es")
            + autext("en", a.n_en) + wikipedia("en", 20) + ia_moderna("en") + propios()
            + cortos("es", 45) + cortos("en", 15))
    print(f"{len(docs)} textos: " + ", ".join(f"{l}={sum(d['lang'] == l for d in docs)}" for l in ("es", "en")))
    if a.solo_ajuste:
        ruta = CACHE / "rasgos.jsonl"
        hechos = {json.loads(x)["hash"]: json.loads(x) for x in ruta.read_text(encoding="utf-8").splitlines()}
        filas = [{**d, **hechos[h]} for d in docs if (h := hashlib.sha1(d["texto"].encode()).hexdigest()) in hechos]
    else:
        filas = calcular_rasgos(docs)

    cal = {"version": 1, "fecha": time.strftime("%Y-%m-%d"), "perfiles": {}}
    metricas = {}
    for perfil, rasgos in PERFILES.items():
        cal["perfiles"][perfil], metricas[perfil] = {}, {}
        for lang in ("es", "en"):
            sub = [f for f in filas if f["lang"] == lang]
            if len({f["ia"] for f in sub}) < 2:
                continue
            cal["perfiles"][perfil][lang], metricas[perfil][lang] = ajustar(sub, rasgos)
            m = metricas[perfil][lang]
            print(f"{perfil:9s} {lang}: AUC {m['auc']}  TPR@1%FPR {m['tpr@fpr1%']}  umbral {m['umbral']}"
                  f"  FPR {m['fpr_umbral']:.1%}  TPR {m['tpr_umbral']:.1%}")
    cal["metricas"] = metricas
    CALIBRACION.write_text(json.dumps(cal, indent=1, ensure_ascii=False), encoding="utf-8")
    (RAIZ / "docs").mkdir(exist_ok=True)
    (RAIZ / "docs" / "calibracion.md").write_text(informe(metricas), encoding="utf-8")
    print(f"Escrito {CALIBRACION} y docs/calibracion.md")


if __name__ == "__main__":
    main()
