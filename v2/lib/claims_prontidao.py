#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""claims_prontidao.py - LANCADO derivado do mapa de prontidao (TASK-1144, E5; L101, principios 7.7).

Client com codePath: cada feature LANCADO em docs/CLAIMS.md precisa citar `partes: id1, id2` (ids do registro
maturidade.json) e so vale se, na ultima medicao (ate 7 dias), TODAS as partes citadas estao em nivel 4 E ha
aceite do CEO tipo `lancamento` com alvo = id da feature. Client sem codePath: regra antiga, nada devolvido.

Formato da linha de claim (bullet ou linha de tabela): `- <id da feature> | LANCADO | partes: a, b`.
So biblioteca padrao.
"""
from __future__ import annotations

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maturidade as _mat  # noqa: E402

NIVEL_LANCADO = 4
_LANCADO = re.compile(r"\bLANCADO\b")
_PARTES = re.compile(r"\bpartes\s*:\s*([A-Za-z0-9_, -]+)")


def _id_da_feature(linha: str) -> str:
    primeiro = linha.split("|")[0]
    return primeiro.strip().lstrip("-*>| ").strip().strip("*`").strip()


def features_lancadas_sem_mapa(root: str, client: str, claims_path: str | None = None) -> list[tuple[str, str]]:
    """[(feature, motivo)] das features LANCADO que o mapa nao sustenta. [] se Client sem codePath, sem
    CLAIMS.md ou tudo sustentado."""
    cdir = os.path.join(root, "clients", client)
    if not _mat._fr._codepath(os.path.join(cdir, "client.md")):
        return []
    path = claims_path or os.path.join(cdir, "docs", "CLAIMS.md")
    if not os.path.isfile(path):
        return []
    with open(path, "r", encoding="utf-8") as fh:
        linhas = [ln for ln in fh.read().splitlines() if _LANCADO.search(ln) and not ln.lstrip().startswith("#")]
    if not linhas:
        return []
    docs = _mat._docs(root, client)
    try:
        medida = _mat._json(os.path.join(docs, _mat.ARQ_MEDIDA))
        idade = _mat.medida_idade_dias(medida)
        niveis = {p["parte"]: p["nivel"] for p in medida["partes"]}
    except (OSError, ValueError, KeyError, TypeError):
        medida, idade, niveis = None, None, {}
    aceites = _mat.ler_aceites(docs)
    fora = []
    for ln in linhas:
        fid = _id_da_feature(ln) or ln.strip()[:40]
        m = _PARTES.search(ln)
        ids = [x.strip() for x in m.group(1).split(",") if x.strip()] if m else []
        if not ids:
            fora.append((fid, "sem partes: citadas"))
        elif medida is None or idade is None or idade > _mat.DIAS_MEDICAO_VELHA:
            fora.append((fid, "não medido (sem medição de até 7 dias)"))
        else:
            baixas = [i for i in ids if niveis.get(i, -1) < NIVEL_LANCADO]
            if baixas:
                fora.append((fid, "parte abaixo do nível 4: " + ", ".join(baixas)))
            elif not _mat._aceitou(aceites, "lancamento", fid):
                fora.append((fid, "sem aceite do CEO (lancamento)"))
    return fora
