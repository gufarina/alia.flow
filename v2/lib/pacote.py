"""pacote.py - F3 (TASK-956): o PACOTE que a Alia monta (ASSEMBLE) e passa ao especialista (DELEGATE).

Problema medido na F0: a trava do mapa nao ve a leitura do sub-agente (205 bloqueios falsos; 19 especialistas
leram o mapa e leram de novo, um deles 22 vezes, 62 KB cada). Solucao: a Alia le o mapa UMA vez, entrega o
trecho certo dentro do brief (campo `mapa`) e o motor registra um RECIBO quando o prompt do Agent carrega
`[pacote:<hash>]`. Com o recibo, a trava libera a busca daquele `agent_type` naquele escopo.

So stdlib + grafo_gate (achar_escopo). Nunca decide nada de gate: monta, grava, confere e le recibo.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re

import grafo_gate
import ledger
import paths
import trava

TETO_LINHAS = 120          # mesmo teto de fatia do brief.py
TETO_TOKENS = 4000         # teto do trecho do mapa no pacote (estimativa bytes/4)
_CAP = {"Summary": 12, "God Nodes": 45, "hub": 40}  # soma 97 <= TETO_LINHAS
_MARCA = re.compile(r"\[pacote:([0-9a-f]{16})\]")
_PALAVRA = re.compile(r"[a-z0-9_]{4,}")
_PARADA = {"para", "com", "uma", "que", "dos", "das", "nao", "como", "task", "this", "that", "from", "mais"}


def tokens_estimados(texto: str) -> int:
    """Estimativa bytes/4 (nao e o tokenizer do modelo; serve para comparar o trecho com o mapa inteiro)."""
    return math.ceil(len(texto.encode("utf-8")) / 4)


def marca(hash_: str) -> str:
    return f"[pacote:{hash_}]"


def achar_hash(prompt: str) -> str | None:
    m = _MARCA.search(prompt or "")
    return m.group(1) if m else None


def _codepath(client_md: str) -> str:
    try:
        with open(client_md, "r", encoding="utf-8", errors="replace") as fh:
            m = re.search(r"\*\*codePath:\*\*\s*`?([^\n`]+)", fh.read())  # o caminho pode ter espaco
        return m.group(1).strip() if m else ""
    except OSError:
        return ""


def achar_mapa(client: str) -> dict | None:
    """Mapa do Client como `grafo_gate.achar_escopo`: o do codePath primeiro (o codigo real), senao o dos docs."""
    base = os.path.join(paths.studio_root(), "clients", client)
    if not os.path.isdir(base):
        return None
    cp = _codepath(os.path.join(base, "client.md"))
    for alvo in ([cp] if cp else []) + [base]:
        achado = grafo_gate.achar_escopo(alvo)
        if achado and achado["tipo"] == "grafo":
            return achado
    return None


def client_do_agente(agent_type: str) -> str | None:
    """`{client}-{id}`: o Client cujo nome e prefixo do agent_type (o mais longo)."""
    try:
        nomes = os.listdir(os.path.join(paths.studio_root(), "clients"))
    except OSError:
        return None
    cand = [n for n in nomes if agent_type.lower().startswith(n.lower() + "-")]
    return max(cand, key=len) if cand else None


def _secoes(linhas: list[str]) -> dict[str, tuple[int, int]]:
    """{titulo: (ini, fim)} 1-based inclusivo, dos blocos `## X` e `### Community N - ...`."""
    cab = [(i, l) for i, l in enumerate(linhas, 1) if l.startswith("## ") or l.startswith("### ")]
    out = {}
    for k, (i, l) in enumerate(cab):
        nivel = 2 if l.startswith("## ") else 3
        fim = len(linhas)
        for j, l2 in cab[k + 1:]:
            if (2 if l2.startswith("## ") else 3) <= nivel:
                fim = j - 1
                break
        out[l.lstrip("# ").strip()] = (i, fim)
    return out


def _palavras(texto: str) -> set[str]:
    return {p for p in _PALAVRA.findall((texto or "").lower()) if p not in _PARADA}


def montar_trecho(mapa_path: str, area: str = "", teto_tokens: int = TETO_TOKENS) -> dict | None:
    """Fatias ancoradas (`caminho#Lx-Ly`): Summary, God Nodes e o hub da area. Soma <= 120 linhas e <= teto de tokens."""
    try:
        with open(mapa_path, "r", encoding="utf-8", errors="replace") as fh:
            linhas = fh.readlines()
    except OSError:
        return None
    sec = _secoes(linhas)
    pedidos: list[tuple[str, int, int]] = []
    for nome in ("Summary", "God Nodes"):
        for t, (i, f) in sec.items():
            if t.startswith(nome):
                pedidos.append((nome, i, min(f, i + _CAP[nome] - 1)))
                break
    chave = _palavras(area)
    melhor, pontos = None, 0
    for t, (i, f) in sec.items():
        if not t.startswith("Community ") or not chave:
            continue
        p = 3 * len(chave & _palavras(t)) + len(chave & _palavras("".join(linhas[i:f])))
        if p > pontos:
            melhor, pontos = (t, i, min(f, i + _CAP["hub"] - 1)), p
    if melhor:
        pedidos.append(("hub", melhor[1], melhor[2]))
    if not pedidos:  # mapa sem os titulos esperados: o comeco dele, para o pacote nunca sair sem `mapa`
        pedidos.append(("inicio", 1, min(len(linhas), 40)))
    fatias, total = [], 0
    for nome, i, f in pedidos:
        f = min(f, i + TETO_LINHAS - total - 1)
        if f < i:
            break
        texto = "".join(linhas[i - 1:f])
        if fatias and sum(x["tokens"] for x in fatias) + tokens_estimados(texto) > teto_tokens:
            break  # estoura o teto: o hub (ultimo) cai primeiro
        fatias.append({"secao": nome, "ref": f"{mapa_path}#L{i}-L{f}", "linhas": f - i + 1,
                       "tokens": tokens_estimados(texto), "conteudo": texto})
        total += f - i + 1
    return {"fatias": fatias, "linhas": total, "tokens": sum(x["tokens"] for x in fatias)}


def _dir() -> str:
    return ledger.sidecar_dir(paths.ledger_path(), "pacotes")


def hash_de(pacote: dict) -> str:
    base = {k: v for k, v in pacote.items() if k != "hash"}
    return hashlib.sha256(json.dumps(base, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def validar(pacote: dict, cliente_tem_mapa: bool) -> str | None:
    """Motivo da recusa ou None. Pacote de Client com mapa sem o campo `mapa` (ou vazio) e recusado."""
    if cliente_tem_mapa:
        m = pacote.get("mapa")
        if not isinstance(m, dict) or not m.get("fatias"):
            return "pacote de Client com mapa sem o campo `mapa` - recusado (o especialista leria o mapa inteiro de novo)"
    return None


def gravar(pacote: dict) -> dict:
    """Carimba o hash e grava em disco (<ledger>.pacotes/<hash>.json). Devolve o pacote com `hash`."""
    out = dict(pacote)
    out["hash"] = hash_de(out)
    os.makedirs(_dir(), exist_ok=True)
    trava.gravar_atomico(os.path.join(_dir(), out["hash"] + ".json"), json.dumps(out, ensure_ascii=False))
    return out


def conferir(hash_: str) -> dict | None:
    """O pacote do disco, so se o conteudo ainda bate com o hash (adulterado ou ausente = None)."""
    try:
        with open(os.path.join(_dir(), hash_ + ".json"), "r", encoding="utf-8") as fh:
            p = json.load(fh)
    except (OSError, json.JSONDecodeError):
        return None
    return p if isinstance(p, dict) and p.get("hash") == hash_ and hash_de(p) == hash_ else None


# --- recibos da delegacao: {sessao: {agent_type: {escopo: hash}}} ---------------------------------------
# LIMITE: no PreToolUse do Agent o `agent_id` ainda nao existe; o recibo vale por `agent_type`. Dois
# especialistas do MESMO tipo na mesma sessao compartilham o recibo.

def _recibos_path() -> str:
    return ledger.sidecar_path(paths.ledger_path(), "recibos")


def _ler_recibos() -> dict:
    try:
        with open(_recibos_path(), "r", encoding="utf-8") as fh:
            d = json.load(fh)
        return d if isinstance(d, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def gravar_recibo(session: str, agent_type: str, escopo: str, hash_: str) -> None:
    with trava.trava(_recibos_path()):
        d = _ler_recibos()
        d.setdefault(session, {}).setdefault(agent_type, {})[escopo] = hash_
        trava.gravar_atomico(_recibos_path(), json.dumps(d))


def tem_recibo(session: str, ator: str, escopo: str) -> str | None:
    """Hash do recibo do ator (`agent_type:agent_id` -> agent_type) para o escopo, ou None."""
    if not session or not ator or ":" not in ator:
        return None
    return ((_ler_recibos().get(session) or {}).get(ator.split(":", 1)[0]) or {}).get(escopo)


# --- F4: de que Task e o sub-agente. Sidecar `#task` no mesmo arquivo: {sessao: {"#task": {agent_type: task_id}}}.
# O `agent_id` nao existe no PreToolUse do Agent, entao vale por `agent_type` (mesmo limite do recibo).

def gravar_task_do_agente(session: str, agent_type: str, task_id: str) -> None:
    if not (session and agent_type and task_id):
        return
    with trava.trava(_recibos_path()):
        d = _ler_recibos()
        d.setdefault(session, {}).setdefault("#task", {})[agent_type] = task_id
        trava.gravar_atomico(_recibos_path(), json.dumps(d))


def task_do_agente(session: str, agent_type: str) -> str | None:
    return (((_ler_recibos().get(session) or {}).get("#task") or {}).get(agent_type)) or None
