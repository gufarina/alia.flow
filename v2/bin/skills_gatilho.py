#!/usr/bin/env python3
"""skills_gatilho.py - exige .claude/skills/<n>/gatilho.json em 100% das skills (TASK-1196, E9).

Formato: {"skill": "<n>", "deve": [3 frases que DEVEM acionar], "nao_deve": [2 frases que NAO devem]}.
Deterministico: so valida arquivo e formato, nao chama modelo. Exit 1 se faltar ou estiver invalido.
  --skills <pasta>  troca a pasta (testes).
"""
from __future__ import annotations

import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def valida(pasta: str) -> list[str]:
    nome = os.path.basename(pasta)
    p = os.path.join(pasta, "gatilho.json")
    if not os.path.isfile(p):
        return [f"{nome}: falta gatilho.json"]
    try:
        d = json.load(open(p, encoding="utf-8-sig"))
    except ValueError as exc:
        return [f"{nome}: gatilho.json nao e JSON ({exc})"]
    if not isinstance(d, dict):
        return [f"{nome}: gatilho.json deve ser objeto"]
    erros = []
    if d.get("skill") != nome:
        erros.append(f"{nome}: campo 'skill' deve ser '{nome}'")
    for chave, n in (("deve", 3), ("nao_deve", 2)):
        v = d.get(chave)
        if (not isinstance(v, list) or len(v) != n or not all(isinstance(x, str) and 3 <= len(x.strip()) <= 160 for x in v)
                or len({x.strip().lower() for x in v}) != n):
            erros.append(f"{nome}: '{chave}' deve ter {n} frases distintas (3 a 160 caracteres)")
    if not erros and {x.strip().lower() for x in d["deve"]} & {x.strip().lower() for x in d["nao_deve"]}:
        erros.append(f"{nome}: frase em 'deve' e 'nao_deve' ao mesmo tempo")
    return erros


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skills", default=os.path.join(ROOT, ".claude", "skills"))
    a = ap.parse_args()
    pastas = sorted(n for n in os.listdir(a.skills) if os.path.isdir(os.path.join(a.skills, n))) if os.path.isdir(a.skills) else []
    erros = [e for n in pastas for e in valida(os.path.join(a.skills, n))]
    if not pastas:
        erros.append(f"nenhuma skill em {a.skills}")
    for e in erros:
        print("FAIL " + e)
    if not erros:
        print(f"skills_gatilho: OK ({len(pastas)}/{len(pastas)} skills com gatilho.json valido)")
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
