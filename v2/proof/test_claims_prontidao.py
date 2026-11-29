# -*- coding: utf-8 -*-
"""Prova (TASK-1144, E5; L101): LANCADO em CLAIMS.md e derivado do mapa. Fixtures temporarias, sem rede.
Cada regra se prova pelo negativo (quebrar a regra em lib/claims_prontidao.py faz o caso FALHAR)."""
from __future__ import annotations

import json
import os
import sys
import tempfile
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))
import claims_prontidao as C  # noqa: E402
from _aceite_fixture import grava_aceites  # noqa: E402

FAILS = []


def check(nome, cond, det=""):
    print(("PASS " if cond else "FAIL ") + nome + ((" | " + det) if (det and not cond) else ""))
    if not cond:
        FAILS.append(nome)


def escreve(p, txt):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(txt)


def fixture(tmp, nivel, claim, idade=0, aceite=False, codepath=True):
    root = os.path.join(tmp, "studio")
    cli = os.path.join(root, "clients", "x")
    escreve(os.path.join(cli, "client.md"), "# x\n" + ("- **codePath:** `" + tmp + "`\n" if codepath else ""))
    escreve(os.path.join(cli, "docs", "CLAIMS.md"), "# claims\n" + claim + "\n")
    data = (date.today() - timedelta(days=idade)).isoformat()
    escreve(os.path.join(cli, "docs", ".maturidade-medida.json"), json.dumps(
        {"data": data, "partes": [{"parte": "p1", "nivel": nivel}]}))
    if aceite:
        grava_aceites(root, "x", [("lancamento", "feat-a")])
    return root


def fora(root):
    return C.features_lancadas_sem_mapa(root, "x")


OK = "- feat-a | LANCADO | partes: p1"
with tempfile.TemporaryDirectory() as t:
    r = fora(fixture(os.path.join(t, "a"), 3, OK, aceite=True))
    check("L101 a: LANCADO com parte em nivel 3 reprova", len(r) == 1 and "nível 4" in r[0][1], str(r))
    r = fora(fixture(os.path.join(t, "b"), 4, OK))
    check("L101 b: nivel 4 sem aceite do CEO reprova", len(r) == 1 and "aceite" in r[0][1], str(r))
    r = fora(fixture(os.path.join(t, "c"), 4, OK, aceite=True))
    check("L101 c: nivel 4 com aceite passa", r == [], str(r))
    r = fora(fixture(os.path.join(t, "d"), 4, "- feat-a | LANCADO", aceite=True))
    check("L101 d: sem partes: reprova", len(r) == 1 and "partes" in r[0][1], str(r))
    r = fora(fixture(os.path.join(t, "e"), 4, OK, idade=8, aceite=True))
    check("L101 e: medicao de 8 dias reprova como nao medido", len(r) == 1 and "não medido" in r[0][1], str(r))
    r = fora(fixture(os.path.join(t, "f"), 0, "- feat-a | LANCADO", codepath=False))
    check("L101 f: Client sem codePath nao e afetado", r == [], str(r))

if FAILS:
    sys.exit(1)
