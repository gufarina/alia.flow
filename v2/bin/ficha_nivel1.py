#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ficha_nivel1.py - confere a ficha de nivel 1 de cada Client ativo (TASK-1191).

Cada Client ativo do state.json exige clients/<id>/squad/knowledge/ficha-nivel1.md com as 4
secoes abaixo, cada uma nao vazia, e no maximo 4000 caracteres no arquivo.
Uso: python v2/bin/ficha_nivel1.py --check   (sai 1 e lista o que falta)
So biblioteca padrao.
"""
from __future__ import annotations

import json
import os
import re
import sys

SECOES = ("Linguagem do dominio", "Vetos", "Decisoes", "Ultimos erros")
TETO = 4000
_ACENTO = str.maketrans("áàâãéêíóôõúüçÁÀÂÃÉÊÍÓÔÕÚÜÇ", "aaaaeeiooouucAAAAEEIOOOUUC")


def _norm(t: str) -> str:
    return t.translate(_ACENTO).strip().lower()


def problemas_ficha(texto: str) -> list[str]:
    """Lista o que falta em UMA ficha (vazia = ok). Aceita o titulo com ou sem acento."""
    falhas: list[str] = []
    if len(texto) > TETO:
        falhas.append(f"acima do teto ({len(texto)} > {TETO} caracteres)")
    corpo: dict[str, list[str]] = {}
    atual = None
    for linha in texto.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", linha)
        if m:
            atual = _norm(m.group(1))
            corpo.setdefault(atual, [])
        elif atual is not None:
            corpo[atual].append(linha)
    for s in SECOES:
        k = _norm(s)
        if k not in corpo:
            falhas.append(f"falta a secao '## {s}'")
        elif not "".join(corpo[k]).strip():
            falhas.append(f"secao '## {s}' vazia")
    return falhas


def clientes_ativos(raiz: str) -> list[str]:
    try:
        with open(os.path.join(raiz, "state.json"), encoding="utf-8") as f:
            st = json.load(f)
    except FileNotFoundError:  # produto recem-instalado: sem state.json nao ha Client ativo
        return []
    return [c["id"] for c in st.get("clients", []) if c.get("status") == "active"]


def checar(raiz: str) -> list[str]:
    out: list[str] = []
    for cid in clientes_ativos(raiz):
        p = os.path.join(raiz, "clients", cid, "squad", "knowledge", "ficha-nivel1.md")
        if not os.path.isfile(p):
            out.append(f"{cid}: ficha-nivel1.md ausente")
            continue
        with open(p, encoding="utf-8") as f:
            for pr in problemas_ficha(f.read()):
                out.append(f"{cid}: {pr}")
    return out


def main(argv: list[str]) -> int:
    raiz = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
    falhas = checar(raiz)
    if falhas:
        print("FICHAS NIVEL 1 INCOMPLETAS:")
        for x in falhas:
            print("  - " + x)
        return 1
    print(f"OK: {len(clientes_ativos(raiz))} fichas de nivel 1 completas (4 secoes, ate {TETO} caracteres)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
