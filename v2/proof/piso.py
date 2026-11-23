# -*- coding: utf-8 -*-
"""piso.py - o PISO da maquina, para as provas de TEMPO nao reprovarem por carga alheia (TASK-1069).

Mede a mediana de N partidas de `python -c pass` AGORA e calcula fator = max(1, piso_medido / PISO_REFERENCIA).
Os limites de tempo (150 ms, 300 ms, 300 ms, 30 s) viram `limite * fator`; cada linha imprime piso, fator e limite
efetivo, para ninguem achar que o portao foi desligado. Acima de TETO_FATOR a prova FALHA ("maquina carregada
demais para medir"): maquina absurda nao aprova tudo.

PISO_REFERENCIA = 45.0 ms. ORIGEM (honesta): e a partida do CPython 3.12 em SSD no Windows, valor de partida; NAO
foi medido com a maquina ociosa (no dia 23/11/2026 a CPU estava em 56 a 65% com dois RuneLite abertos e o piso
medido era 80 a 92 ms). Referencia menor = limite mais frouxo; REMEDIR com a maquina ociosa
(`python proof/piso.py`, rode 3 vezes e use a menor mediana) e trocar a constante.
"""
from __future__ import annotations

import statistics
import subprocess
import sys
import time

PISO_REFERENCIA = 45.0
TETO_FATOR = 3.0
N_PARTIDAS = 15


def medir_piso(n: int = N_PARTIDAS) -> float:
    ts = []
    for _ in range(n):
        t0 = time.perf_counter()
        subprocess.run([sys.executable, "-c", "pass"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        ts.append((time.perf_counter() - t0) * 1000)
    return statistics.median(ts)


def calcular(piso: float, referencia: float = PISO_REFERENCIA, teto: float = TETO_FATOR) -> tuple[float, bool]:
    """(fator, carregada_demais)"""
    fator = max(1.0, piso / referencia)
    return fator, fator > teto


def medir() -> tuple[float, float, bool]:
    piso = medir_piso()
    fator, demais = calcular(piso)
    return piso, fator, demais


def rotulo(piso: float, fator: float) -> str:
    return f"[piso {piso:.0f} ms, referencia {PISO_REFERENCIA:.0f} ms, fator x{fator:.2f}, teto x{TETO_FATOR:g}]"


if __name__ == "__main__":
    p, f, d = medir()
    print(f"piso={p:.1f} ms fator={f:.2f}" + (" MAQUINA CARREGADA DEMAIS PARA MEDIR" if d else ""))
