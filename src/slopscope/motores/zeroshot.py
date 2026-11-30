"""Motor 2: detectores estadísticos "zero-shot" (no necesitan ejemplos de entrenamiento).

Usan un par de modelos de lenguaje de la misma familia: uno base (observador) y su
versión instruct (ejecutor). Por defecto Qwen2.5-0.5B, que es multilingüe y corre en CPU.

- Binoculars (Hans et al., 2024): perplejidad del texto dividida por la
  "perplejidad cruzada" entre los dos modelos. El texto de IA es poco sorprendente
  para un modelo *relativo a lo que otro modelo esperaría*; eso corrige el problema de
  la perplejidad sola, que también es baja en textos humanos muy formales.
  Puntaje más BAJO = más parecido a IA.
- Fast-DetectGPT (Bao et al., 2024), versión analítica: compara la log-probabilidad
  de los tokens reales con la que tendrían tokens muestreados del otro modelo.
  Puntaje más ALTO = más parecido a IA.
- Perplejidad logarítmica del observador (señal clásica, débil por sí sola).

Las tres salen de una sola pasada por cada modelo.
"""
from __future__ import annotations

import torch

OBSERVADOR = "Qwen/Qwen2.5-0.5B"
EJECUTOR = "Qwen/Qwen2.5-0.5B-Instruct"


class ZeroShot:
    nombre = "zeroshot"

    def __init__(self, observador: str = OBSERVADOR, ejecutor: str = EJECUTOR, max_tokens: int = 512,
                 dispositivo: str = "cpu", dtype=None):
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self.tok = AutoTokenizer.from_pretrained(observador)
        self.obs = AutoModelForCausalLM.from_pretrained(observador, dtype=dtype or torch.float32).to(dispositivo).eval()
        self.eje = AutoModelForCausalLM.from_pretrained(ejecutor, dtype=dtype or torch.float32).to(dispositivo).eval()
        self.dispositivo = dispositivo
        self.max_tokens = max_tokens

    @torch.inference_mode()
    def puntuar(self, textos: list[str]) -> list[dict]:
        return [self._uno(t) for t in textos]

    def _uno(self, texto: str) -> dict:
        ids = self.tok(texto, return_tensors="pt", truncation=True, max_length=self.max_tokens)["input_ids"].to(self.dispositivo)
        if ids.shape[1] < 8:
            return {"bino": float("nan"), "fdg": float("nan"), "logppl": float("nan")}
        lo = self.obs(ids).logits[0, :-1].float()     # observador
        le = self.eje(ids).logits[0, :-1].float()     # ejecutor
        y = ids[0, 1:]
        v = min(lo.shape[-1], le.shape[-1])            # por si los vocabularios difieren en relleno
        lo, le = lo[:, :v], le[:, :v]

        lp_o = torch.log_softmax(lo, -1)
        lp_e = torch.log_softmax(le, -1)
        p_o = lp_o.exp()

        # --- Binoculars: log-PPL del ejecutor / entropía cruzada observador→ejecutor
        nll_e = -lp_e.gather(-1, y[:, None]).squeeze(-1)          # (T,)
        x_ent = -(p_o * lp_e).sum(-1)                              # (T,)
        bino = float(nll_e.mean() / x_ent.mean())

        # --- Fast-DetectGPT analítico: modelo de puntuación = ejecutor, de muestreo = observador
        ll = -nll_e
        media = (p_o * lp_e).sum(-1)
        var = (p_o * lp_e.pow(2)).sum(-1) - media.pow(2)
        fdg = float((ll.sum() - media.sum()) / var.sum().clamp(min=1e-6).sqrt())

        # --- log-perplejidad del observador
        logppl = float(-lp_o.gather(-1, y[:, None]).squeeze(-1).mean())
        return {"bino": bino, "fdg": fdg, "logppl": logppl}
