# slopscope

> Estima qué porcentaje de un documento parece escrito por IA, al estilo del reporte de Turnitin, en tu propia PC.
>
> Repo hermano de [unslop](https://github.com/hz07s/unslop): unslop quita el *AI slop* de un texto; slopscope lo mide.

Turnitin no es público y no se puede usar fuera de una institución. `slopscope` es una aproximación abierta: lee tu informe, artículo o tesis (`.docx`, `.pdf`, `.txt`, `.md`), lo puntúa con varios detectores y te devuelve un porcentaje y un informe HTML con las oraciones resaltadas. Todo corre en local: el texto no sale de tu computadora.

**No es Turnitin ni pretende serlo.** Es una referencia para revisar tu trabajo antes de entregarlo. Ningún detector, tampoco Turnitin, es prueba de que un texto fue escrito con IA.

![Informe de slopscope sobre un documento mixto: los dos párrafos de IA aparecen resaltados y el texto humano no](docs/captura.png)

## Cómo funciona

1. **Lee el documento y elige qué evaluar**, como Turnitin: solo la prosa (párrafos con oraciones completas). Los títulos, listas, tablas, código y todo lo que sigue a "Referencias" o "Bibliografía" quedan fuera y se muestran en gris.
2. **Lo divide en segmentos**, como Turnitin, pero usando el **párrafo** como unidad: cada párrafo de 50 a 330 palabras se puntúa entero; los muy cortos se juntan con el siguiente y los muy largos se parten en ventanas solapadas de ~220 palabras. Cada oración recibe el puntaje de su segmento. Así una frase suelta no decide nada, y un párrafo de IA en medio de un texto propio aparece resaltado sin "contagiar" a los párrafos vecinos.
3. **Tres motores** puntúan cada segmento:

   | Motor | Qué es | Modelo |
   |---|---|---|
   | Clasificador | Un modelo entrenado con textos humanos y de IA, del mismo tipo que usan Turnitin y GPTZero | [`danibor/oculus-v2.0-multilingual`](https://huggingface.co/danibor/oculus-v2.0-multilingual) (DeBERTa-v3-large, 8 idiomas, etiquetas destiladas de GPTZero) |
   | Estadístico | [Binoculars](https://arxiv.org/abs/2401.12070) y [Fast-DetectGPT](https://arxiv.org/abs/2310.05130): miden cuán "predecible" es el texto para un modelo de lenguaje en comparación con otro. No necesitan entrenamiento | [`Qwen2.5-0.5B`](https://huggingface.co/Qwen/Qwen2.5-0.5B) + [`-Instruct`](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct) (multilingüe) |
   | Estilo | Léxico típico de los LLM, ritmo parejo de las oraciones, conectores, tríadas | analizador de [unslop](https://github.com/hz07s/unslop) (sin modelos) |

4. **Combina los motores** con una regresión logística calibrada sobre textos humanos y de IA en español e inglés (ver [Calibración](#calibración)). La combinación acierta más que cualquier motor solo. El umbral está elegido para **no acusar a textos humanos**: se acepta ~3% de falsos positivos por segmento.
5. **Reporta como Turnitin**: el % es la parte del texto evaluable marcada como IA. Entre 1% y 19% muestra `*%`, porque en ese rango los falsos positivos son frecuentes. Con menos de 300 palabras de prosa no da cifra (`--`).

## Instalación

Necesitas [uv](https://docs.astral.sh/uv/) y unos 5 GB libres en disco (los modelos se descargan la primera vez).

```bash
git clone https://github.com/hz07s/slopscope.git
cd slopscope
uv sync --extra cpu     # PC sin GPU NVIDIA (Windows o Linux)
uv sync --extra cuda    # PC con GPU NVIDIA
uv sync                 # Mac (usa la aceleración de Apple Silicon)
```

## Uso

```bash
uv run slopscope informe.docx                # resumen en la terminal + informe.slopscope.html
uv run slopscope tesis.pdf --abrir           # abre el informe en el navegador
uv run slopscope cap1.docx cap2.docx         # varios archivos
uv run slopscope ensayo.txt --json           # salida JSON (para scripts)
uv run slopscope --diagnostico               # qué detectó de tu PC y qué perfil usará
```

## Funciona en cualquier PC

`slopscope` mira tu RAM y si tienes GPU, y elige el perfil más completo que tu equipo aguanta. La calibración es la misma en todos los equipos: lo que cambia es el tiempo y, en el perfil más ligero, la precisión.

| Perfil | Motores | Memoria | Tiempo aprox. (informe de 3000 palabras) | Cuándo se elige |
|---|---|---|---|---|
| `completo` | los tres | ~4-6 GB | CPU de 8 núcleos: ~2-3 min · GPU: segundos | ≥ 4.5 GB de RAM libre y CPU de 6+ hilos, o GPU |
| `rapido` | clasificador + estilo | ~2 GB | CPU: ~1 min | 2.5-4.5 GB libres, o CPU de menos de 6 hilos |
| `estilo` | solo estilo | casi nada | instantáneo | PCs muy limitadas (poco fiable) |

- Referencia medida en un Ryzen 7 7730U (8 núcleos, sin GPU), perfil `completo`: ~4 s por segmento; un informe de 4900 palabras (59 segmentos) tardó 3 min 47 s. La primera vez se suma la descarga de los modelos (~4 GB).
- Con poca memoria, `slopscope` **carga los modelos por turnos** y libera cada uno antes del siguiente, para que el pico de memoria sea menor.
- Puedes forzar un perfil con `--perfil completo|rapido|estilo` (o `--rapido` y `--solo-estilo`), y `--cpu` para no usar la GPU.
- En GPU los modelos corren en float16; en CPU, en float32, que es la precisión con la que se calibró.

## Cómo leer el resultado

- **0% o `*%`**: no hay señales fuertes. Lo normal en un texto propio.
- **20-50%**: hay tramos que suenan a IA. Mira cuáles resalta el informe; suelen ser la introducción, las definiciones y la conclusión.
- **Más de 50%**: buena parte del texto tiene la forma típica de un LLM.
- Pasa el cursor sobre una oración para ver qué dijo cada motor.
- **Los textos humanos también salen marcados** a veces, sobre todo la prosa muy formal o de plantilla (definiciones de libro, marcos teóricos, resúmenes). Si escribiste tú el texto y sale alto, guarda tus borradores y el historial de versiones: es lo que de verdad te respalda.
- Si un tramo sale alto y quieres mejorarlo, la skill [unslop](https://github.com/hz07s/unslop) explica qué patrones lo delatan.

## Calibración

`scripts/calibrar.py` arma un conjunto etiquetado, corre los motores y ajusta los pesos. Métricas completas en [docs/calibracion.md](docs/calibracion.md).

Validación cruzada de 5 particiones, por segmento (50-250 palabras), con el umbral elegido:

| Perfil | Idioma | AUC | Falsos positivos | Detección | Detección con 1% de falsos positivos |
|---|---|---|---|---|---|
| `completo` | es | **0.961** | 3.2% | 73.8% | 64.6% |
| `completo` | en | **0.974** | 3.4% | 92.1% | 92.1% |
| `rapido` | es | 0.902 | 3.2% | 49.2% | 46.7% |
| `rapido` | en | 0.955 | 3.4% | 74.6% | 68.3% |
| `estilo` | es | 0.682 | 3.2% | 22.1% | 11.8% |

- **Texto de IA de un modelo actual** (informes, ensayos, tesis): detectado el 100% de los segmentos, largos y cortos.
- **Prosa humana de Wikipedia**: 0% marcado en segmentos largos y 4% en párrafos sueltos.
- Lo que más cuesta: texto de modelos pequeños de 2023 (BLOOM) y párrafos humanos cortos de estilo enciclopédico (24% marcados).
- En un documento de prueba con dos párrafos de IA entre cuatro humanos (~23% de IA), `slopscope` marcó exactamente los dos párrafos de IA: 23%.

**Datos** (en segmentos de ~220 palabras y también en párrafos sueltos de 50-150 palabras, que es lo que la herramienta evalúa):
- [AuTexTification 2023](https://huggingface.co/datasets/symanto/autextification2023) (IberLEF): textos humanos y generados (BLOOM, GPT-3) en noticias, reseñas, legal, tuits y wiki, en español e inglés.
- Wikipedia en español e inglés: prosa humana densa, la que más falsos positivos provoca.
- `datos/ia-moderna-*.txt`: informes, ensayos y resúmenes de tesis escritos por un LLM actual.

**Para mejorarla con tus propios textos**: pon archivos en `datos/propios/humano/` (textos tuyos anteriores a 2023, o que sepas que son humanos) y `datos/propios/ia/` (textos generados con ChatGPT, Gemini, Claude…) y vuelve a correr:

```bash
uv sync --extra cpu --group dev
uv run python scripts/calibrar.py
```

## Limitaciones (léelas)

- **No es Turnitin.** Turnitin usa un modelo propio, entrenado con muchos más datos y actualizado cada pocos meses. `slopscope` se acerca en el método (segmentos, prosa evaluable, `*%`) y en el tipo de detector, pero el número puede diferir.
- **Los datos de calibración son pocos** (cientos de segmentos, no millones) y los textos de IA modernos vienen de un solo modelo. Agrega tus propios textos para mejorarla.
- **El inglés tiene menos datos de calibración** que el español.
- El clasificador aprendió de las etiquetas de GPTZero, así que hereda sus sesgos.
- Los párrafos cortos de estilo enciclopédico (definiciones, marco teórico) son los que más falsos positivos dan.
- El perfil `estilo` (sin modelos) es poco fiable: úsalo solo si tu PC no puede con los otros.
- Textos de IA reescritos a mano o con "humanizadores" se detectan peor, como en cualquier detector.
- Los textos muy cortos (< 300 palabras) dan resultados poco fiables.

## Créditos

- Clasificador: [Oculus 2.0](https://huggingface.co/danibor/oculus-v2.0-multilingual) (Apache-2.0), basado en [desklib/ai-text-detector-v1.01](https://huggingface.co/desklib/ai-text-detector-v1.01).
- Binoculars: Hans et al. (2024), *Spotting LLMs With Binoculars: Zero-Shot Detection of Machine-Generated Text*.
- Fast-DetectGPT: Bao et al. (2024), *Fast-DetectGPT: Efficient Zero-Shot Detection of Machine-Generated Text via Conditional Probability Curvature*.
- Datos: Sarvazyan et al. (2023), *Overview of AuTexTification at IberLEF 2023*.
- Qwen2.5 (Apache-2.0), Alibaba Cloud.
- Ideas de agregación: [SlopTotal](https://github.com/pablocaeg/sloptotal) y la documentación pública de Turnitin.

## In English
**slopscope** is a local, Turnitin-style AI-writing estimator for Spanish and English documents (`.docx`, `.pdf`, `.txt`, `.md`). Like Turnitin, it scores only qualifying prose (no headings, lists, tables or references), works segment by segment (one paragraph per segment, long ones split into overlapping windows) and reports the share of text flagged as AI, with `*%` for 1-19%. Each segment is scored by three engines combined with a calibrated logistic regression: a DeBERTa-v3 classifier distilled from GPTZero labels ([Oculus 2.0](https://huggingface.co/danibor/oculus-v2.0-multilingual)), Binoculars and Fast-DetectGPT on the Qwen2.5-0.5B base/instruct pair, and the pattern analyzer from [unslop](https://github.com/hz07s/unslop). It picks a profile from your hardware (CUDA, Apple MPS or CPU; RAM), so it runs on low-end laptops too. Cross-validated AUC: 0.961 (es), 0.974 (en). It is not Turnitin, and no detector is proof that a text was AI-written. Install with `uv sync --extra cpu` (or `--extra cuda`), then `uv run slopscope report.docx --abrir`.

## Licencia

MIT (el código). Los modelos conservan sus propias licencias.
