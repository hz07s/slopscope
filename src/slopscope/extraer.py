"""Lectura de documentos y selección del texto que se evalúa.

Turnitin solo puntúa "prosa larga": párrafos con oraciones completas. Deja fuera
títulos, listas con viñetas, tablas, código y la bibliografía. Aquí se replica esa
idea: cada bloque del documento se clasifica y solo los de tipo "prosa" se analizan.
"""
from __future__ import annotations

import re
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

# ----------------------------------------------------------------- tipos


@dataclass
class Oracion:
    texto: str
    palabras: int
    bloque: int            # índice del bloque (párrafo) al que pertenece
    puntaje: float | None = None   # probabilidad de IA (0-1), se llena al analizar
    ia: bool = False
    detalle: dict = field(default_factory=dict)


@dataclass
class Bloque:
    texto: str
    tipo: str              # prosa | titulo | lista | tabla | codigo | referencias | corto
    oraciones: list[Oracion] = field(default_factory=list)


# ----------------------------------------------------------------- lectura

def _xml_a_texto(xml: str) -> str:
    for ent, ch in (("&amp;", "&"), ("&lt;", "<"), ("&gt;", ">"), ("&quot;", '"'), ("&apos;", "'")):
        xml = xml.replace(ent, ch)
    return xml


def leer_docx(ruta: Path) -> str:
    """Extrae los párrafos de un .docx sin dependencias. Las tablas se marcan para excluirlas."""
    with zipfile.ZipFile(ruta) as z:
        xml = z.read("word/document.xml").decode("utf-8", errors="ignore")
    # Tablas: se reemplazan por un marcador (Turnitin no las evalúa)
    xml = re.sub(r"<w:tbl>.*?</w:tbl>", "<w:p><w:t>\u0000TABLA\u0000</w:t></w:p>", xml, flags=re.S)
    salida = []
    for p in re.findall(r"<w:p[ >].*?</w:p>|<w:p/>", xml, flags=re.S):
        estilo = re.search(r'<w:pStyle w:val="([^"]+)"', p)
        lista = "<w:numPr>" in p
        p = re.sub(r"<w:tab/>", "\t", p)
        p = re.sub(r"<w:br[^>]*/>", " ", p)
        txt = _xml_a_texto("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p))).strip()
        if not txt:
            continue
        nombre = (estilo.group(1).lower() if estilo else "")
        if txt == "\u0000TABLA\u0000":
            salida.append("[[TABLA]]")
        elif nombre.startswith(("heading", "ttulo", "titulo", "title")) or re.match(r"^(t[ií]tulo|heading)\d*$", nombre):
            salida.append("# " + txt)
        elif lista or nombre.startswith(("listparagraph", "prrafodelista", "list")):
            salida.append("- " + txt)
        else:
            salida.append(txt)
    return "\n\n".join(salida)


def leer_pdf(ruta: Path) -> str:
    """Texto de un PDF por bloques (PyMuPDF). Une las líneas cortadas y los guiones de fin de línea."""
    import pymupdf as fitz

    doc = fitz.open(ruta)
    bloques: list[str] = []
    # Encabezados/pies repetidos en muchas páginas se descartan
    conteo: dict[str, int] = {}
    paginas = []
    for pag in doc:
        bs = []
        for b in pag.get_text("blocks", sort=True):
            if b[6] != 0:  # 1 = imagen
                continue
            t = b[4].strip()
            if t:
                bs.append(t)
                clave = re.sub(r"\d+", "#", t)[:60]
                conteo[clave] = conteo.get(clave, 0) + 1
        paginas.append(bs)
    repetidos = {k for k, v in conteo.items() if len(paginas) >= 3 and v >= max(3, len(paginas) // 2)}
    for bs in paginas:
        for t in bs:
            if re.sub(r"\d+", "#", t)[:60] in repetidos:
                continue
            t = re.sub(r"(\w)-\n(\w)", r"\1\2", t)       # guion de corte de línea
            t = re.sub(r"\s*\n\s*", " ", t)
            bloques.append(t)
    # Párrafos partidos entre bloques/páginas: si un bloque no termina en puntuación
    # y el siguiente empieza en minúscula, se unen.
    unidos: list[str] = []
    for t in bloques:
        if unidos and not re.search(r"[.!?:;\"”»)]$", unidos[-1]) and re.match(r"^[a-záéíóúñ(,]", t):
            unidos[-1] += " " + t
        else:
            unidos.append(t)
    return "\n\n".join(unidos)


def leer(ruta: str | Path) -> str:
    ruta = Path(ruta)
    suf = ruta.suffix.lower()
    if suf == ".docx":
        return leer_docx(ruta)
    if suf == ".pdf":
        return leer_pdf(ruta)
    datos = ruta.read_bytes()
    for cod in ("utf-8-sig", "utf-16", "cp1252", "latin-1"):
        try:
            return datos.decode(cod)
        except UnicodeDecodeError:
            continue
    return datos.decode("utf-8", errors="ignore")


# ----------------------------------------------------------------- clasificación de bloques

RE_REFERENCIAS = re.compile(
    r"^#*\s*(\d+[.)]?\s*)?(referencias( bibliogr[aá]ficas)?|bibliograf[ií]a|webgraf[ií]a|fuentes( consultadas)?|"
    r"obras citadas|references|bibliography|works cited|anexos?|ap[eé]ndices?|appendix|appendices)\s*:?\s*$",
    re.IGNORECASE)
RE_VINETA = re.compile(r"^\s*([-*•●▪◦–]|\d+[.)]|[a-z][.)])\s+")
RE_CITA_APA = re.compile(r"^[A-ZÁÉÍÓÚÑ][^\n]{0,120}\(\d{4}[a-z]?\)\.|^[A-ZÁÉÍÓÚÑ][\wáéíóúñ-]+, [A-Z]\.")

ABREV = "".join(r"(?<!\b" + a.replace(".", r"\.") + r"\.)" for a in (
    "Sr", "Sra", "Dr", "Dra", "pp", "p", "al", "vs", "etc", "ej", "Mr", "Mrs", "ed", "eds", "cap", "núm", "fig",
    "Fig", "i.e", "e.g", "Ud", "Uds", "aprox", "art", "Art", "vol", "Vol", "No", "n", "pág", "Ing", "Lic", "Mg"))
RE_ORACION = re.compile(ABREV + r"(?<=[.!?…])[\"”»')\]]*\s+(?=[¿¡\"“«(\[]?[A-ZÁÉÍÓÚÑ0-9])")
RE_PALABRA = re.compile(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9]+(?:['’-][A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+)*")


def contar_palabras(t: str) -> int:
    return len(RE_PALABRA.findall(t))


def _es_codigo(t: str) -> bool:
    simbolos = sum(t.count(c) for c in "{}();=<>[]_/\\#$")
    return t.startswith("```") or (len(t) > 0 and simbolos / max(len(t), 1) > 0.06)


def clasificar(texto: str) -> list[Bloque]:
    """Divide en bloques y marca cuáles son prosa evaluable."""
    crudos = [b.strip() for b in re.split(r"\n\s*\n", texto.replace("\r\n", "\n")) if b.strip()]
    # Un .txt con saltos simples entre párrafos: si casi no hay líneas en blanco, usa saltos simples
    if len(crudos) <= 2 and texto.count("\n") > 10:
        crudos = [b.strip() for b in texto.splitlines() if b.strip()]
    bloques: list[Bloque] = []
    en_referencias = False
    en_codigo = False
    for b in crudos:
        n = contar_palabras(b)
        if b.startswith("```"):
            en_codigo = not (b.count("```") >= 2) and not en_codigo
            bloques.append(Bloque(b, "codigo"))
            continue
        if en_codigo:
            bloques.append(Bloque(b, "codigo"))
            continue
        primera = b.splitlines()[0].strip()
        if RE_REFERENCIAS.match(primera) and contar_palabras(primera) <= 5:
            en_referencias = True
            bloques.append(Bloque(b, "referencias"))
            continue
        if en_referencias:
            bloques.append(Bloque(b, "referencias"))
            continue
        if b == "[[TABLA]]" or b.count("|") >= 4:
            bloques.append(Bloque("[tabla]" if b == "[[TABLA]]" else b, "tabla"))
        elif RE_VINETA.match(b) and (n < 40 or b.count("\n") >= 1):
            bloques.append(Bloque(b, "lista"))
        elif (b.startswith("#") or (n < 15 and not re.search(r"[.!?]$", b))
              or (re.match(r"^\d+(\.\d+)+\.?\s", b) and n < 25 and "\n" not in b)):
            bloques.append(Bloque(b.lstrip("# "), "titulo"))
        elif _es_codigo(b):
            bloques.append(Bloque(b, "codigo"))
        elif RE_CITA_APA.match(b) and n < 60 and re.search(r"https?://|doi|\(\d{4}\)", b):
            bloques.append(Bloque(b, "referencias"))
        elif n < 12:
            bloques.append(Bloque(b, "corto"))
        else:
            bloques.append(Bloque(b, "prosa"))
    for i, bl in enumerate(bloques):
        if bl.tipo != "prosa":
            continue
        limpio = re.sub(r"\s+", " ", RE_VINETA.sub("", bl.texto, count=1))
        for o in RE_ORACION.split(limpio):
            o = o.strip()
            if o:
                bl.oraciones.append(Oracion(o, contar_palabras(o), i))
    return bloques


def oraciones_evaluables(bloques: list[Bloque]) -> list[Oracion]:
    return [o for b in bloques if b.tipo == "prosa" for o in b.oraciones]
