# -*- coding: utf-8 -*-
"""Guarda de prontidao (L99, principios.md 7.7, TASK-1144 E4): resposta que afirma que o produto
esta pronto para lancar SEM citar a medicao datada do prontidao.py e barrada no Stop.

Regra (gatilhos e modo) em engine/governance/response-guard.yaml; este modulo so a aplica.
Falha ABERTO: yaml ausente/ilegivel, modo != bloqueio ou texto vazio nunca bloqueiam.
So biblioteca padrao. Chamado por handle_stop em v2/hooks/dispatch.py (mesmo gancho da guarda de idioma)."""
from __future__ import annotations

import json
import os
import re
import unicodedata

_CODE = re.compile(r"```.*?```", re.DOTALL)
_PATH = re.compile(r"(https?://\S+|(?:[A-Za-z]:)?[./\\][\w./\\-]*\w)")
_DATA = re.compile(r"\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}/\d{1,2}/\d{2,4}\b")
_MEDIDOR = re.compile(r"\[PRODUTO COM BLOQUEIO\]|\bOK [\w.-]+: \d/4")
_NAO_MEDIDO = re.compile(r"\bnao medido\b")
_PERGUNTA = re.compile(r"^\W*(alia[, ]+)?(como estamos|como esta o produto|como anda o produto|(ja )?(da|podemos|pode|posso) (pra |para )?(lancar|publicar)|(o produto )?(esta|ta) pronto)\b")
_ESTADO = re.compile(r"\bno ar\b|\bpronto (pra|para)\b|\blancamento\b|\bnivel \d\b|\b\d/4\b")
_ASPAS = re.compile(r"[\"\u201c\u201d\u2018\u2019][^\"\u201c\u201d\u2018\u2019\n]{1,60}[\"\u201c\u201d\u2018\u2019]|(?<!\w)'[^'\n]{1,60}'")


def sem_acento(t: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")


def _norm(t: str) -> str:
    return sem_acento(_ASPAS.sub(" ", _PATH.sub(" ", _CODE.sub(" ", t)))).lower()


def carregar_regra(yaml_path: str) -> dict | None:
    """Le prontidao_mode e prontidao_gatilhos do yaml (formato simples, sem pyyaml)."""
    try:
        with open(yaml_path, "r", encoding="utf-8") as fh:
            linhas = fh.read().splitlines()
    except OSError:
        return None
    modo, gatilhos, dentro = "", [], False
    for ln in linhas:
        m = re.match(r"^prontidao_mode:\s*(\w+)", ln)
        if m:
            modo = m.group(1)
            dentro = False
            continue
        if re.match(r"^prontidao_gatilhos:\s*$", ln):
            dentro = True
            continue
        if dentro:
            g = re.match(r"^\s+-\s+'(.*)'\s*$", ln)
            if g:
                gatilhos.append(g.group(1))
            elif ln.strip() and not ln.lstrip().startswith("#"):
                dentro = False
    return {"modo": modo, "gatilhos": gatilhos}


def tem_evidencia(resposta: str) -> bool:
    if _NAO_MEDIDO.search(sem_acento(resposta).lower()):
        return True
    return bool(_MEDIDOR.search(resposta) and _DATA.search(resposta))


def violacao(resposta: str, pergunta: str | None, regra: dict | None) -> str | None:
    """Devolve a razao do bloqueio, ou None se passa."""
    if not regra or regra.get("modo") != "bloqueio" or not resposta:
        return None
    if tem_evidencia(resposta):
        return None
    txt = _norm(resposta)
    achou = None
    for g in regra["gatilhos"]:
        try:
            m = re.search(g, txt)
        except re.error:
            continue
        if m:
            achou = m.group(0)
            break
    if achou is None and pergunta and len(pergunta) <= 200 and _PERGUNTA.search(_norm(pergunta)) and _ESTADO.search(txt):
        achou = "pergunta de prontidao respondida com estado do produto"
    if achou is None:
        return None
    return ("Prontidao afirmada sem medicao (L99): '" + achou + "'. Rode `python v2/bin/prontidao.py --client <id>` "
            "e cite a linha com a data ([PRODUTO COM BLOQUEIO] ou OK ... medido AAAA-MM-DD), ou responda 'nao medido'.")


def ultima_mensagem_usuario(transcript_path: str) -> str | None:
    """Ultimo texto genuino do operador (ignora tool_result e texto injetado pelo harness, que comeca com '<')."""
    if not transcript_path or not os.path.exists(transcript_path):
        return None
    ultima = None
    try:
        with open(transcript_path, "r", encoding="utf-8") as fh:
            for raw in fh:
                try:
                    rec = json.loads(raw)
                except (json.JSONDecodeError, ValueError):
                    continue
                if rec.get("type") != "user" or not isinstance(rec.get("message"), dict):
                    continue
                c = rec["message"].get("content")
                if isinstance(c, list):
                    c = "\n".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")
                if isinstance(c, str) and c.strip() and not c.lstrip().startswith("<"):
                    ultima = c
    except OSError:
        return None
    return ultima
