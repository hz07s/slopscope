# slopscope

Estimador local del % de texto generado por IA, al estilo del reporte de Turnitin. Python + uv.

## Comandos
- `uv sync --extra cpu --group dev` (o `--extra cuda` con GPU NVIDIA)
- `uv run slopscope archivo.docx` · `uv run slopscope --diagnostico`
- `uv run pytest -q` (no necesita modelos)
- `uv run python scripts/calibrar.py` (reajusta `src/slopscope/calibracion.json`; `--solo-ajuste` reusa la caché de rasgos)

## Estructura
- `extraer.py`: lee docx/pdf/txt y clasifica bloques (solo "prosa" se evalúa).
- `segmentar.py`: segmentos por párrafo (50-330 palabras; los largos en ventanas solapadas de ~220).
- `motores/`: `clasificador.py` (Oculus DeBERTa), `zeroshot.py` (Binoculars + Fast-DetectGPT con Qwen2.5-0.5B), `estilo.py` (analizador de unslop, copiado en `unslop_analizar.py`).
- `detector.py`: combina rasgos con la regresión logística de `calibracion.json` y calcula el %.
- `hardware.py`: detecta CPU/GPU/RAM y elige perfil (`completo`, `rapido`, `estilo`).
- `informe.py`: informe HTML.

## Reglas
- Si cambias un motor o el tamaño de ventana, recalibra: los pesos dependen de la escala de cada rasgo.
- Los textos de `datos/propios/` son privados y están en `.gitignore`.
- Interfaz y documentación en español.
