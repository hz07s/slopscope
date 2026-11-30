# Resultados de la calibración

Métricas con validación cruzada de 5 particiones (probabilidades fuera de muestra).
Cada muestra es un **segmento** de 50 a ~250 palabras, la misma unidad que puntúa la herramienta.

## Perfil `completo` · es

- Ventanas: 222 humanas, 195 de IA
- AUC: **0.961** · TPR con 1% de falsos positivos: 0.646 · con 5%: 0.831
- Umbral elegido: 0.772 → falsos positivos 3.2%, detección 73.8%
- AUC de cada motor por separado: clf_logit 0.901, bino 0.904, fdg 0.89, logppl 0.731, estilo 0.687

| Fuente | Etiqueta | n | % marcado como IA | prob. media |
|---|---|---|---|---|
| autext-legal | humano | 22 | 0% | 0.162 |
| autext-legal-A | IA | 3 | 33% | 0.493 |
| autext-legal-B | IA | 3 | 33% | 0.525 |
| autext-legal-C | IA | 3 | 100% | 0.894 |
| autext-legal-D | IA | 3 | 67% | 0.866 |
| autext-legal-E | IA | 3 | 67% | 0.858 |
| autext-legal-F | IA | 3 | 67% | 0.9 |
| autext-news | humano | 22 | 0% | 0.18 |
| autext-news-A | IA | 3 | 0% | 0.147 |
| autext-news-B | IA | 3 | 33% | 0.696 |
| autext-news-C | IA | 3 | 67% | 0.742 |
| autext-news-D | IA | 3 | 100% | 0.959 |
| autext-news-E | IA | 3 | 100% | 0.986 |
| autext-news-F | IA | 3 | 100% | 0.989 |
| autext-reviews | humano | 22 | 0% | 0.039 |
| autext-reviews-A | IA | 3 | 0% | 0.217 |
| autext-reviews-B | IA | 3 | 33% | 0.815 |
| autext-reviews-C | IA | 3 | 100% | 0.927 |
| autext-reviews-D | IA | 3 | 100% | 0.951 |
| autext-reviews-E | IA | 3 | 100% | 0.973 |
| autext-reviews-F | IA | 3 | 100% | 0.994 |
| autext-tweets | humano | 22 | 0% | 0.205 |
| autext-tweets-A | IA | 3 | 0% | 0.667 |
| autext-tweets-B | IA | 3 | 0% | 0.51 |
| autext-tweets-C | IA | 3 | 33% | 0.735 |
| autext-tweets-D | IA | 3 | 33% | 0.543 |
| autext-tweets-E | IA | 3 | 0% | 0.638 |
| autext-tweets-F | IA | 3 | 33% | 0.473 |
| autext-wiki | humano | 22 | 9% | 0.271 |
| autext-wiki-A | IA | 3 | 0% | 0.665 |
| autext-wiki-B | IA | 3 | 67% | 0.857 |
| autext-wiki-C | IA | 3 | 67% | 0.857 |
| autext-wiki-D | IA | 3 | 100% | 0.991 |
| autext-wiki-E | IA | 3 | 100% | 0.973 |
| autext-wiki-F | IA | 3 | 100% | 0.938 |
| corto-autext-legal | humano | 7 | 0% | 0.146 |
| corto-autext-legal-ia | IA | 8 | 50% | 0.625 |
| corto-autext-news | humano | 15 | 0% | 0.235 |
| corto-autext-news-ia | IA | 18 | 72% | 0.829 |
| corto-autext-reviews | humano | 6 | 0% | 0.097 |
| corto-autext-reviews-ia | IA | 10 | 70% | 0.794 |
| corto-autext-wiki | humano | 17 | 24% | 0.458 |
| corto-autext-wiki-ia | IA | 9 | 89% | 0.877 |
| corto-ia-moderna | IA | 40 | 100% | 0.982 |
| corto-wikipedia | humano | 22 | 4% | 0.123 |
| ia-moderna | IA | 20 | 100% | 0.996 |
| wikipedia | humano | 45 | 0% | 0.058 |

## Perfil `completo` · en

- Ventanas: 87 humanas, 63 de IA
- AUC: **0.974** · TPR con 1% de falsos positivos: 0.921 · con 5%: 0.921
- Umbral elegido: 0.506 → falsos positivos 3.4%, detección 92.1%
- AUC de cada motor por separado: clf_logit 0.961, bino 0.807, fdg 0.834, logppl 0.657, estilo 0.657

| Fuente | Etiqueta | n | % marcado como IA | prob. media |
|---|---|---|---|---|
| autext-legal | humano | 9 | 11% | 0.139 |
| autext-legal-A | IA | 1 | 0% | 0.353 |
| autext-legal-B | IA | 1 | 0% | 0.118 |
| autext-legal-C | IA | 1 | 0% | 0.104 |
| autext-legal-D | IA | 1 | 100% | 0.998 |
| autext-legal-E | IA | 1 | 100% | 0.855 |
| autext-legal-F | IA | 1 | 100% | 0.826 |
| autext-news | humano | 9 | 0% | 0.045 |
| autext-news-A | IA | 1 | 100% | 0.956 |
| autext-news-B | IA | 1 | 100% | 0.893 |
| autext-news-C | IA | 1 | 100% | 0.971 |
| autext-news-D | IA | 1 | 100% | 0.969 |
| autext-news-E | IA | 1 | 100% | 0.75 |
| autext-news-F | IA | 1 | 100% | 0.866 |
| autext-reviews | humano | 9 | 0% | 0.034 |
| autext-reviews-A | IA | 1 | 100% | 0.996 |
| autext-reviews-B | IA | 1 | 100% | 0.969 |
| autext-reviews-C | IA | 1 | 100% | 0.996 |
| autext-reviews-D | IA | 1 | 100% | 0.991 |
| autext-reviews-E | IA | 1 | 100% | 0.969 |
| autext-reviews-F | IA | 1 | 100% | 0.963 |
| autext-tweets | humano | 9 | 0% | 0.05 |
| autext-tweets-A | IA | 1 | 100% | 0.958 |
| autext-tweets-B | IA | 1 | 100% | 0.953 |
| autext-tweets-C | IA | 1 | 100% | 0.896 |
| autext-tweets-D | IA | 1 | 100% | 0.885 |
| autext-tweets-E | IA | 1 | 100% | 0.719 |
| autext-tweets-F | IA | 1 | 100% | 0.873 |
| autext-wiki | humano | 9 | 0% | 0.185 |
| autext-wiki-A | IA | 1 | 100% | 0.991 |
| autext-wiki-B | IA | 1 | 100% | 0.988 |
| autext-wiki-C | IA | 1 | 100% | 0.934 |
| autext-wiki-D | IA | 1 | 100% | 0.977 |
| autext-wiki-E | IA | 1 | 100% | 0.988 |
| autext-wiki-F | IA | 1 | 100% | 0.891 |
| corto-autext-legal | humano | 4 | 25% | 0.408 |
| corto-autext-legal-ia | IA | 5 | 100% | 0.908 |
| corto-autext-news | humano | 5 | 20% | 0.327 |
| corto-autext-news-ia | IA | 1 | 100% | 0.981 |
| corto-autext-reviews | humano | 2 | 0% | 0.327 |
| corto-autext-reviews-ia | IA | 5 | 80% | 0.662 |
| corto-autext-wiki | humano | 4 | 0% | 0.239 |
| corto-autext-wiki-ia | IA | 4 | 75% | 0.749 |
| corto-ia-moderna | IA | 12 | 100% | 0.948 |
| corto-wikipedia | humano | 7 | 0% | 0.107 |
| ia-moderna | IA | 6 | 100% | 0.977 |
| wikipedia | humano | 20 | 0% | 0.078 |

## Perfil `rapido` · es

- Ventanas: 222 humanas, 195 de IA
- AUC: **0.902** · TPR con 1% de falsos positivos: 0.467 · con 5%: 0.61
- Umbral elegido: 0.848 → falsos positivos 3.2%, detección 49.2%
- AUC de cada motor por separado: clf_logit 0.901, estilo 0.687

| Fuente | Etiqueta | n | % marcado como IA | prob. media |
|---|---|---|---|---|
| autext-legal | humano | 22 | 0% | 0.272 |
| autext-legal-A | IA | 3 | 33% | 0.793 |
| autext-legal-B | IA | 3 | 0% | 0.513 |
| autext-legal-C | IA | 3 | 67% | 0.852 |
| autext-legal-D | IA | 3 | 0% | 0.454 |
| autext-legal-E | IA | 3 | 0% | 0.633 |
| autext-legal-F | IA | 3 | 33% | 0.785 |
| autext-news | humano | 22 | 0% | 0.268 |
| autext-news-A | IA | 3 | 0% | 0.413 |
| autext-news-B | IA | 3 | 0% | 0.671 |
| autext-news-C | IA | 3 | 0% | 0.611 |
| autext-news-D | IA | 3 | 67% | 0.721 |
| autext-news-E | IA | 3 | 0% | 0.561 |
| autext-news-F | IA | 3 | 33% | 0.837 |
| autext-reviews | humano | 22 | 0% | 0.096 |
| autext-reviews-A | IA | 3 | 0% | 0.595 |
| autext-reviews-B | IA | 3 | 0% | 0.542 |
| autext-reviews-C | IA | 3 | 0% | 0.632 |
| autext-reviews-D | IA | 3 | 0% | 0.353 |
| autext-reviews-E | IA | 3 | 0% | 0.491 |
| autext-reviews-F | IA | 3 | 100% | 0.947 |
| autext-tweets | humano | 22 | 0% | 0.221 |
| autext-tweets-A | IA | 3 | 0% | 0.186 |
| autext-tweets-B | IA | 3 | 0% | 0.183 |
| autext-tweets-C | IA | 3 | 0% | 0.227 |
| autext-tweets-D | IA | 3 | 0% | 0.202 |
| autext-tweets-E | IA | 3 | 0% | 0.108 |
| autext-tweets-F | IA | 3 | 0% | 0.349 |
| autext-wiki | humano | 22 | 4% | 0.325 |
| autext-wiki-A | IA | 3 | 67% | 0.854 |
| autext-wiki-B | IA | 3 | 33% | 0.736 |
| autext-wiki-C | IA | 3 | 33% | 0.866 |
| autext-wiki-D | IA | 3 | 33% | 0.772 |
| autext-wiki-E | IA | 3 | 33% | 0.617 |
| autext-wiki-F | IA | 3 | 67% | 0.844 |
| corto-autext-legal | humano | 7 | 0% | 0.46 |
| corto-autext-legal-ia | IA | 8 | 50% | 0.747 |
| corto-autext-news | humano | 15 | 7% | 0.394 |
| corto-autext-news-ia | IA | 18 | 39% | 0.741 |
| corto-autext-reviews | humano | 6 | 0% | 0.316 |
| corto-autext-reviews-ia | IA | 10 | 40% | 0.738 |
| corto-autext-wiki | humano | 17 | 29% | 0.629 |
| corto-autext-wiki-ia | IA | 9 | 44% | 0.771 |
| corto-ia-moderna | IA | 40 | 98% | 0.985 |
| corto-wikipedia | humano | 22 | 0% | 0.208 |
| ia-moderna | IA | 20 | 100% | 0.998 |
| wikipedia | humano | 45 | 0% | 0.111 |

## Perfil `rapido` · en

- Ventanas: 87 humanas, 63 de IA
- AUC: **0.955** · TPR con 1% de falsos positivos: 0.683 · con 5%: 0.794
- Umbral elegido: 0.622 → falsos positivos 3.4%, detección 74.6%
- AUC de cada motor por separado: clf_logit 0.961, estilo 0.657

| Fuente | Etiqueta | n | % marcado como IA | prob. media |
|---|---|---|---|---|
| autext-legal | humano | 9 | 0% | 0.249 |
| autext-legal-A | IA | 1 | 100% | 0.775 |
| autext-legal-B | IA | 1 | 0% | 0.329 |
| autext-legal-C | IA | 1 | 0% | 0.429 |
| autext-legal-D | IA | 1 | 100% | 0.982 |
| autext-legal-E | IA | 1 | 100% | 0.787 |
| autext-legal-F | IA | 1 | 0% | 0.326 |
| autext-news | humano | 9 | 0% | 0.161 |
| autext-news-A | IA | 1 | 100% | 0.926 |
| autext-news-B | IA | 1 | 100% | 0.662 |
| autext-news-C | IA | 1 | 100% | 0.922 |
| autext-news-D | IA | 1 | 100% | 0.887 |
| autext-news-E | IA | 1 | 0% | 0.195 |
| autext-news-F | IA | 1 | 0% | 0.548 |
| autext-reviews | humano | 9 | 0% | 0.086 |
| autext-reviews-A | IA | 1 | 100% | 0.993 |
| autext-reviews-B | IA | 1 | 100% | 0.889 |
| autext-reviews-C | IA | 1 | 100% | 0.967 |
| autext-reviews-D | IA | 1 | 100% | 0.871 |
| autext-reviews-E | IA | 1 | 100% | 0.736 |
| autext-reviews-F | IA | 1 | 100% | 0.741 |
| autext-tweets | humano | 9 | 0% | 0.066 |
| autext-tweets-A | IA | 1 | 100% | 0.873 |
| autext-tweets-B | IA | 1 | 100% | 0.672 |
| autext-tweets-C | IA | 1 | 0% | 0.32 |
| autext-tweets-D | IA | 1 | 0% | 0.604 |
| autext-tweets-E | IA | 1 | 0% | 0.286 |
| autext-tweets-F | IA | 1 | 0% | 0.56 |
| autext-wiki | humano | 9 | 0% | 0.352 |
| autext-wiki-A | IA | 1 | 100% | 0.994 |
| autext-wiki-B | IA | 1 | 100% | 0.941 |
| autext-wiki-C | IA | 1 | 100% | 0.695 |
| autext-wiki-D | IA | 1 | 100% | 0.826 |
| autext-wiki-E | IA | 1 | 100% | 0.869 |
| autext-wiki-F | IA | 1 | 100% | 0.814 |
| corto-autext-legal | humano | 4 | 25% | 0.589 |
| corto-autext-legal-ia | IA | 5 | 80% | 0.809 |
| corto-autext-news | humano | 5 | 20% | 0.437 |
| corto-autext-news-ia | IA | 1 | 100% | 0.886 |
| corto-autext-reviews | humano | 2 | 0% | 0.395 |
| corto-autext-reviews-ia | IA | 5 | 20% | 0.471 |
| corto-autext-wiki | humano | 4 | 25% | 0.501 |
| corto-autext-wiki-ia | IA | 4 | 50% | 0.724 |
| corto-ia-moderna | IA | 12 | 100% | 0.978 |
| corto-wikipedia | humano | 7 | 0% | 0.15 |
| ia-moderna | IA | 6 | 100% | 0.999 |
| wikipedia | humano | 20 | 0% | 0.106 |

## Perfil `estilo` · es

- Ventanas: 222 humanas, 195 de IA
- AUC: **0.682** · TPR con 1% de falsos positivos: 0.118 · con 5%: 0.287
- Umbral elegido: 0.785 → falsos positivos 3.2%, detección 22.1%
- AUC de cada motor por separado: estilo 0.687, estilo_lexico 0.676

| Fuente | Etiqueta | n | % marcado como IA | prob. media |
|---|---|---|---|---|
| autext-legal | humano | 22 | 0% | 0.349 |
| autext-legal-A | IA | 3 | 0% | 0.399 |
| autext-legal-B | IA | 3 | 0% | 0.393 |
| autext-legal-C | IA | 3 | 0% | 0.428 |
| autext-legal-D | IA | 3 | 0% | 0.335 |
| autext-legal-E | IA | 3 | 0% | 0.307 |
| autext-legal-F | IA | 3 | 0% | 0.516 |
| autext-news | humano | 22 | 0% | 0.388 |
| autext-news-A | IA | 3 | 0% | 0.503 |
| autext-news-B | IA | 3 | 33% | 0.566 |
| autext-news-C | IA | 3 | 0% | 0.587 |
| autext-news-D | IA | 3 | 0% | 0.439 |
| autext-news-E | IA | 3 | 0% | 0.459 |
| autext-news-F | IA | 3 | 33% | 0.685 |
| autext-reviews | humano | 22 | 0% | 0.366 |
| autext-reviews-A | IA | 3 | 33% | 0.663 |
| autext-reviews-B | IA | 3 | 0% | 0.389 |
| autext-reviews-C | IA | 3 | 0% | 0.51 |
| autext-reviews-D | IA | 3 | 0% | 0.385 |
| autext-reviews-E | IA | 3 | 0% | 0.54 |
| autext-reviews-F | IA | 3 | 67% | 0.866 |
| autext-tweets | humano | 22 | 4% | 0.551 |
| autext-tweets-A | IA | 3 | 0% | 0.524 |
| autext-tweets-B | IA | 3 | 0% | 0.415 |
| autext-tweets-C | IA | 3 | 0% | 0.445 |
| autext-tweets-D | IA | 3 | 0% | 0.508 |
| autext-tweets-E | IA | 3 | 0% | 0.402 |
| autext-tweets-F | IA | 3 | 0% | 0.392 |
| autext-wiki | humano | 22 | 9% | 0.527 |
| autext-wiki-A | IA | 3 | 33% | 0.664 |
| autext-wiki-B | IA | 3 | 0% | 0.675 |
| autext-wiki-C | IA | 3 | 0% | 0.571 |
| autext-wiki-D | IA | 3 | 0% | 0.505 |
| autext-wiki-E | IA | 3 | 33% | 0.629 |
| autext-wiki-F | IA | 3 | 33% | 0.643 |
| corto-autext-legal | humano | 7 | 0% | 0.324 |
| corto-autext-legal-ia | IA | 8 | 0% | 0.37 |
| corto-autext-news | humano | 15 | 13% | 0.399 |
| corto-autext-news-ia | IA | 18 | 11% | 0.483 |
| corto-autext-reviews | humano | 6 | 0% | 0.344 |
| corto-autext-reviews-ia | IA | 10 | 20% | 0.448 |
| corto-autext-wiki | humano | 17 | 12% | 0.527 |
| corto-autext-wiki-ia | IA | 9 | 0% | 0.376 |
| corto-ia-moderna | IA | 40 | 48% | 0.704 |
| corto-wikipedia | humano | 22 | 0% | 0.37 |
| ia-moderna | IA | 20 | 60% | 0.817 |
| wikipedia | humano | 45 | 0% | 0.382 |

## Perfil `estilo` · en

- Ventanas: 87 humanas, 63 de IA
- AUC: **0.613** · TPR con 1% de falsos positivos: 0.222 · con 5%: 0.349
- Umbral elegido: 0.757 → falsos positivos 3.4%, detección 27.0%
- AUC de cada motor por separado: estilo 0.657, estilo_lexico 0.682

| Fuente | Etiqueta | n | % marcado como IA | prob. media |
|---|---|---|---|---|
| autext-legal | humano | 9 | 0% | 0.389 |
| autext-legal-A | IA | 1 | 0% | 0.367 |
| autext-legal-B | IA | 1 | 0% | 0.334 |
| autext-legal-C | IA | 1 | 0% | 0.34 |
| autext-legal-D | IA | 1 | 0% | 0.357 |
| autext-legal-E | IA | 1 | 0% | 0.365 |
| autext-legal-F | IA | 1 | 0% | 0.48 |
| autext-news | humano | 9 | 0% | 0.37 |
| autext-news-A | IA | 1 | 100% | 0.862 |
| autext-news-B | IA | 1 | 0% | 0.602 |
| autext-news-C | IA | 1 | 0% | 0.561 |
| autext-news-D | IA | 1 | 0% | 0.383 |
| autext-news-E | IA | 1 | 0% | 0.36 |
| autext-news-F | IA | 1 | 0% | 0.398 |
| autext-reviews | humano | 9 | 11% | 0.428 |
| autext-reviews-A | IA | 1 | 100% | 0.822 |
| autext-reviews-B | IA | 1 | 0% | 0.379 |
| autext-reviews-C | IA | 1 | 0% | 0.357 |
| autext-reviews-D | IA | 1 | 0% | 0.612 |
| autext-reviews-E | IA | 1 | 0% | 0.376 |
| autext-reviews-F | IA | 1 | 0% | 0.699 |
| autext-tweets | humano | 9 | 0% | 0.399 |
| autext-tweets-A | IA | 1 | 0% | 0.716 |
| autext-tweets-B | IA | 1 | 0% | 0.701 |
| autext-tweets-C | IA | 1 | 0% | 0.488 |
| autext-tweets-D | IA | 1 | 0% | 0.38 |
| autext-tweets-E | IA | 1 | 0% | 0.334 |
| autext-tweets-F | IA | 1 | 0% | 0.699 |
| autext-wiki | humano | 9 | 0% | 0.401 |
| autext-wiki-A | IA | 1 | 0% | 0.349 |
| autext-wiki-B | IA | 1 | 0% | 0.39 |
| autext-wiki-C | IA | 1 | 0% | 0.59 |
| autext-wiki-D | IA | 1 | 0% | 0.364 |
| autext-wiki-E | IA | 1 | 0% | 0.361 |
| autext-wiki-F | IA | 1 | 100% | 0.946 |
| corto-autext-legal | humano | 4 | 0% | 0.364 |
| corto-autext-legal-ia | IA | 5 | 0% | 0.365 |
| corto-autext-news | humano | 5 | 0% | 0.367 |
| corto-autext-news-ia | IA | 1 | 0% | 0.334 |
| corto-autext-reviews | humano | 2 | 0% | 0.371 |
| corto-autext-reviews-ia | IA | 5 | 0% | 0.358 |
| corto-autext-wiki | humano | 4 | 0% | 0.411 |
| corto-autext-wiki-ia | IA | 4 | 25% | 0.475 |
| corto-ia-moderna | IA | 12 | 67% | 0.739 |
| corto-wikipedia | humano | 7 | 0% | 0.379 |
| ia-moderna | IA | 6 | 83% | 0.887 |
| wikipedia | humano | 20 | 10% | 0.463 |
