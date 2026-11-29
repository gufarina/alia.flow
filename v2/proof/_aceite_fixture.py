# -*- coding: utf-8 -*-
"""Ajuda das provas (L100): aceite de fixture so entra pela porta unica, contra um transcript falso."""
from __future__ import annotations

import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
import maturidade as _M  # noqa: E402

SESSAO = "sessao-fixture"
CITACAO = "aceito, CEO"
_DIR = tempfile.mkdtemp(prefix="alia-transcripts-")
os.environ["ALIA_MODO_PROVA"] = "1"
os.environ["ALIA_TRANSCRIPTS_DIR"] = _DIR
os.environ["ALIA_LEDGER_PATH"] = os.path.join(_DIR, "activity.jsonl")  # evento aceite_registrado sem sujar o ledger real


def transcript(base, session, linhas):
    """Grava <base>/proj/<session>.jsonl com as entradas dadas (dicts); devolve o caminho."""
    d = os.path.join(base, "proj")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, session + ".jsonl")
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        for e in linhas:
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")
    return p


def user(texto):
    return {"type": "user", "message": {"role": "user", "content": texto}}


def grava_aceites(root, client, itens, data=None):
    """itens: (tipo, alvo). Cria o transcript com a citacao digitada e registra cada aceite pela porta unica."""
    transcript(_DIR, SESSAO, [user("ola"), user("Sim, " + CITACAO + ", pode seguir")])
    for tipo, alvo in itens:
        ok, msg = _M.registrar_aceite(root, client, tipo, alvo, "fixture", CITACAO, SESSAO)
        assert ok, msg
