"""Detecta el hardware y elige cómo correr los modelos.

slopscope debe funcionar en cualquier PC: desde una laptop con 4 GB de RAM hasta un equipo
con GPU. Lo que cambia entre equipos es *qué motores* se pueden cargar y *dónde* corren;
los parámetros de calibración son los mismos, así que el resultado no depende del equipo
(solo el tiempo y, en el perfil más ligero, la precisión).

Memoria aproximada que necesita cada perfil (pesos en float32 en CPU, float16 en GPU):
    estilo    ~0 GB    sin redes neuronales
    rapido    ~2 GB    clasificador DeBERTa-v3-large
    completo  ~4-6 GB  + par Qwen2.5-0.5B (se cargan por turnos si hay poca RAM)
"""
from __future__ import annotations

import os
import platform
import sys
from dataclasses import dataclass

# GB de RAM libre que conviene tener para cada perfil (pico con carga por turnos)
REQUISITOS = {"completo": 4.5, "rapido": 2.5, "estilo": 0.0}


@dataclass
class Equipo:
    so: str
    cpus: int
    ram_total: float
    ram_libre: float
    dispositivo: str          # cuda | mps | cpu
    gpu: str | None = None
    vram: float | None = None

    @property
    def ahorro_memoria(self) -> bool:
        """Con poca memoria, los modelos se cargan de a uno y se liberan al terminar."""
        if self.dispositivo == "cuda":
            return (self.vram or 0) < 7
        return self.ram_libre < 8


def _ram() -> tuple[float, float]:
    try:
        if sys.platform == "win32":
            import ctypes

            class MEM(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                            ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
            m = MEM()
            m.dwLength = ctypes.sizeof(MEM)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            return m.ullTotalPhys / 2**30, m.ullAvailPhys / 2**30
        if sys.platform == "darwin":
            import subprocess
            total = int(subprocess.check_output(["sysctl", "-n", "hw.memsize"])) / 2**30
            return total, total * 0.6   # macOS no expone "libre" de forma simple; estimación
        datos = dict(l.split(":", 1) for l in open("/proc/meminfo"))
        kb = lambda k: int(datos[k].split()[0]) / 2**20
        return kb("MemTotal"), kb("MemAvailable")
    except Exception:
        return 8.0, 4.0


def detectar(forzar_cpu: bool = False) -> Equipo:
    total, libre = _ram()
    eq = Equipo(platform.system(), os.cpu_count() or 2, round(total, 1), round(libre, 1), "cpu")
    if forzar_cpu:
        return eq
    try:
        import torch
        if torch.cuda.is_available():
            eq.dispositivo = "cuda"
            eq.gpu = torch.cuda.get_device_name(0)
            eq.vram = round(torch.cuda.get_device_properties(0).total_memory / 2**30, 1)
        elif getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
            eq.dispositivo = "mps"
            eq.gpu = "Apple Silicon (MPS)"
    except ImportError:
        pass
    return eq


def perfil_recomendado(eq: Equipo) -> str:
    if eq.dispositivo == "cuda" and (eq.vram or 0) >= 3:
        return "completo"
    memoria = eq.ram_libre if eq.dispositivo == "cpu" else max(eq.ram_libre, eq.ram_total * 0.5)
    # En CPU, el perfil completo cuesta ~8 s por segmento con 8 hilos; con menos de 6
    # hilos un informe largo tardaría muchos minutos, así que se prefiere el rápido.
    cpu_lenta = eq.dispositivo == "cpu" and eq.cpus < 6
    if memoria >= REQUISITOS["completo"] and not cpu_lenta:
        return "completo"
    if memoria >= REQUISITOS["rapido"]:
        return "rapido"
    return "estilo"


def hilos_cpu(eq: Equipo) -> int:
    # PyTorch rinde mejor con los núcleos físicos (aprox. la mitad de los lógicos)
    return max(1, min(16, eq.cpus // 2 if eq.cpus >= 4 else eq.cpus))


def dtype_para(dispositivo: str):
    import torch
    # En GPU float16 ahorra la mitad de memoria y el resultado prácticamente no cambia.
    # En CPU se mantiene float32: es más rápido en la mayoría de procesadores y es
    # la precisión con la que se calibró.
    return torch.float16 if dispositivo in ("cuda", "mps") else torch.float32


def describir(eq: Equipo) -> str:
    l = [f"Sistema: {eq.so} · {eq.cpus} hilos de CPU · RAM {eq.ram_total} GB (libre {eq.ram_libre} GB)"]
    if eq.gpu:
        l.append(f"Acelerador: {eq.gpu}" + (f" · {eq.vram} GB VRAM" if eq.vram else ""))
    else:
        l.append("Acelerador: ninguno (se usa CPU)")
    p = perfil_recomendado(eq)
    l.append(f"Perfil recomendado: {p}" + (" · carga los modelos por turnos para ahorrar memoria"
                                           if eq.ahorro_memoria and p == "completo" else ""))
    return "\n".join(l)
