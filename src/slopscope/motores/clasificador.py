"""Motor 1: clasificador neuronal entrenado (el tipo de detector que usan Turnitin y GPTZero).

Modelo: danibor/oculus-v2.0-multilingual (Apache-2.0). Es un DeBERTa-v3-large
(~434M parámetros) afinado a partir de desklib/ai-text-detector-v1.01 con etiquetas
"blandas" de GPTZero en 8 idiomas, entre ellos español. Lee hasta 512 tokens.
"""
from __future__ import annotations

import torch
from torch import nn

MODELO = "danibor/oculus-v2.0-multilingual"


class _Detector(nn.Module):
    def __init__(self, config):
        super().__init__()
        from transformers import AutoModel

        self.model = AutoModel.from_config(config)
        self.classifier = nn.Linear(config.hidden_size, 1)

    def forward(self, input_ids, attention_mask):
        h = self.model(input_ids=input_ids, attention_mask=attention_mask)[0]
        m = attention_mask.unsqueeze(-1).to(h.dtype)
        pooled = (h * m).sum(1) / m.sum(1).clamp(min=1e-9)   # mean pooling
        return self.classifier(pooled).squeeze(-1)


class Clasificador:
    nombre = "clasificador"

    def __init__(self, modelo: str = MODELO, dispositivo: str = "cpu", dtype=None):
        from huggingface_hub import hf_hub_download
        from safetensors.torch import load_file
        from transformers import AutoConfig, AutoTokenizer

        self.tok = AutoTokenizer.from_pretrained(modelo)
        config = AutoConfig.from_pretrained(modelo)
        self.net = _Detector(config)
        pesos = load_file(hf_hub_download(modelo, "model.safetensors"))
        faltan, sobran = self.net.load_state_dict(pesos, strict=False)
        faltan = [k for k in faltan if "position_ids" not in k]
        if faltan or sobran:
            raise RuntimeError(f"Pesos de {modelo} incompatibles: faltan={faltan[:5]} sobran={sobran[:5]}")
        self.dispositivo = dispositivo
        self.net.to(device=dispositivo, dtype=dtype or torch.float32).eval()

    @torch.inference_mode()
    def puntuar(self, textos: list[str]) -> list[dict]:
        salida = []
        for t in textos:  # de a uno: sin relleno, más rápido en CPU
            enc = self.tok(t, return_tensors="pt", truncation=True, max_length=512)
            enc = {k: v.to(self.dispositivo) for k, v in enc.items()}
            logit = float(self.net(enc["input_ids"], enc["attention_mask"])[0].float())
            salida.append({"clf_logit": logit, "clf_prob": float(torch.sigmoid(torch.tensor(logit)))})
        return salida
