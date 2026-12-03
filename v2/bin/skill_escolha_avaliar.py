#!/usr/bin/env python3
"""skill_escolha_avaliar.py - mede o escolhedor nas 60 tarefas do gabarito E3 (TASK-1197, E10). Sem modelo.
Metade A (indices pares) escolhe limiar e alfa; metade B (impares) so mede. Reporta tambem o inverso (B ajusta, A mede).
Uso: python v2/bin/skill_escolha_avaliar.py [--limiar X --alfa Y]  (sem args: tira da metade A)"""
from __future__ import annotations

import math
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "v2", "lib"))
import skill_escolha as se  # noqa: E402

# Gabarito mora em docs/pesquisa da oficina: na raiz da oficina (ROOT = a propria oficina) ou, na instancia, em clients/alia-flow-lab.
PESQ = next((p for p in (os.path.join(ROOT, "docs", "pesquisa"),
                         os.path.join(ROOT, "clients", "alia-flow-lab", "docs", "pesquisa"))
             if os.path.isfile(os.path.join(p, "e3-entrada-2026-12-01.md"))),
            os.path.join(ROOT, "clients", "alia-flow-lab", "docs", "pesquisa"))


def gabarito() -> list[tuple[str, str | None]]:
    ent = {}
    for ln in open(os.path.join(PESQ, "e3-entrada-2026-12-01.md"), encoding="utf-8"):
        m = re.match(r"\d+\. \[(TASK-\d+)\] \([^)]*\) (.+)", ln.strip())
        if m:
            ent[m.group(1)] = m.group(2)
    out = []
    for ln in open(os.path.join(PESQ, "e3-rotulos-2026-12-01.md"), encoding="utf-8"):
        c = [x.strip() for x in ln.split("|")]
        if len(c) > 4 and re.fullmatch(r"\d+", c[1]) and c[2] in ent:
            out.append((ent[c[2]], None if c[3] == "nenhuma" else c[3]))
    return out


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if not n:
        return 0.0, 0.0
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def medir(itens, limiar, alfa):
    ok = err = 0
    for txt, gold in itens:
        s = se.escolher(txt, limiar=limiar, alfa=alfa)["skill"]
        ok += s == gold
        err += s is not None and s != gold
    return ok, err, len(itens)


def ajustar(itens):
    melhor = None
    for lim in [x / 100 for x in range(4, 61, 2)]:
        for alfa in (0.0, 0.25, 0.5, 0.75, 1.0):
            ok, err, n = medir(itens, lim, alfa)
            sc = (ok - err) / n
            if melhor is None or sc > melhor[0] + 1e-9:
                melhor = (sc, lim, alfa)
    return melhor[1], melhor[2]


def rel(nome, itens, lim, alfa):
    ok, err, n = medir(itens, lim, alfa)
    lo, hi = wilson(ok, n)
    print(f"{nome}: n={n} limiar={lim} alfa={alfa} acerto={ok}/{n}={ok/n:.1%} IC95=[{lo:.1%},{hi:.1%}] "
          f"errada_oferecida={err}/{n}={err/n:.1%}")
    return ok, err, n


def main() -> int:
    if not all(os.path.isfile(os.path.join(PESQ, n)) for n in ("e3-entrada-2026-12-01.md", "e3-rotulos-2026-12-01.md")):
        # o gabarito e dado privado do estudio e nao viaja no pacote: sem ele, sai limpo (nunca traceback)
        print("[SKIP] gabarito ausente: avaliacao de modelo indisponivel nesta instalacao")
        return 0
    g = gabarito()
    assert len(g) == 60, len(g)
    A, B = g[0::2], g[1::2]
    if "--limiar" in sys.argv:
        lim, alfa = float(sys.argv[sys.argv.index("--limiar") + 1]), float(sys.argv[sys.argv.index("--alfa") + 1])
    else:
        lim, alfa = ajustar(A)
    print(f"[MEDIDO] gabarito: {len(g)} tarefas, {sum(1 for _, s in g if s)} com skill, {sum(1 for _, s in g if not s)} nenhuma")
    rel("metade A (ajuste)", A, lim, alfa)
    ok, err, n = rel("metade B (NAO usada para ajustar) <- numero oficial", B, lim, alfa)
    l2, a2 = ajustar(B)
    ok2, err2, n2 = rel("controle invertido: B ajusta, A mede", A, l2, a2)
    lo, hi = wilson(ok + ok2, n + n2)
    print(f"[MEDIDO] validacao cruzada 2-fold (cada metade medida com parametros da outra): "
          f"acerto={(ok+ok2)}/{n+n2}={(ok+ok2)/(n+n2):.1%} IC95=[{lo:.1%},{hi:.1%}] errada_oferecida={(err+err2)/(n+n2):.1%}")
    print("[MEDIDO] metas: acerto>=85% com piso IC95>=75%; errada_oferecida<=5%")
    return 0


if __name__ == "__main__":
    sys.exit(main())
