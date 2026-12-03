"""Ledger - unico escritor de activity.jsonl (schema v1, modulo 4 da arquitetura).

So esta biblioteca escreve activity.jsonl. Qualquer outro modulo LE, nunca escreve.
Toda funcao aqui e pura o bastante para testar sem rede nem estado global.
"""
from __future__ import annotations

import json
import os
import sys

SCHEMA_VERSION = 1

# Sidecars do ledger: UM lugar so (2.1.12). Arquivo `<ledger>.<nome>.json` ao lado do activity.jsonl.
# Sidecar novo = acrescentar o nome aqui; o portao de layout e o smoke do estudio aceitam por este padrao.
LEDGER_NOME = "activity.jsonl"
SIDECARS = ("idx", "grafo", "subagentes", "custo", "recibos", "tarefas", "licoes", "amostra")
# Sidecars que sao PASTA: `<ledger>.<nome>/` (pacotes do P1). Mesma lista unica, lida pelo portao de layout.
SIDECARS_PASTA = ("pacotes",)


def sidecar_path(path: str, nome: str) -> str:
    if nome not in SIDECARS:
        raise ValueError(f"sidecar do ledger nao declarado: {nome}")
    return f"{path}.{nome}.json"


def sidecar_dir(path: str, nome: str) -> str:
    if nome not in SIDECARS_PASTA:
        raise ValueError(f"sidecar-pasta do ledger nao declarado: {nome}")
    return f"{path}.{nome}"


def e_sidecar_pasta(pasta: str) -> bool:
    """True se o NOME de pasta e um sidecar-pasta declarado do ledger (`activity.jsonl.<nome>`)."""
    return any(pasta == f"{LEDGER_NOME}.{n}" for n in SIDECARS_PASTA)


def e_sidecar(arquivo: str) -> bool:
    """True se o NOME de arquivo e um sidecar declarado do ledger (`activity.jsonl.<nome>.json`)."""
    return any(arquivo == f"{LEDGER_NOME}.{n}.json" for n in SIDECARS)


def append_event(path: str, event: dict) -> dict:
    """Acrescenta 1 linha JSON a activity.jsonl. So-acrescimo, nunca reescreve.

    Retorna o evento gravado (com "v" e "ts" preenchidos se faltarem). Tambem atualiza o
    indice pequeno ao lado do ledger (`<path>.idx.json`) para pre_agent/post_agent, para que
    cost_already_recorded/session_has_agent_prefix nunca precisem reler o arquivo inteiro.
    """
    import time

    out = dict(event)
    out.setdefault("v", SCHEMA_VERSION)
    out.setdefault("ts", time.time())
    if ATOR_CORRENTE:
        out.setdefault("ator", ATOR_CORRENTE)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    line = json.dumps(out, ensure_ascii=False, sort_keys=True)
    # abre em modo append binario com encoding utf-8 explicito; um write() por
    # linha e curto o bastante para ficar atomico no NTFS/ext4 no caso comum.
    with open(path, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
    if out.get("event") in ("pre_agent", "post_agent"):
        _update_index(path, out)
    return out


# ---------------------------------------------------------------------------
# Indice (modulo 4/9, I9): sidecar pequeno ao lado do ledger, atualizado a cada
# pre_agent/post_agent. cost_already_recorded e session_has_agent_prefix consultam SO o
# indice (tamanho O(sessoes/agentes distintos), nao O(linhas do ledger)) - a leitura do
# ledger inteiro a cada evento (achado da revisao independente) so acontece 1x, se o
# indice ainda nao existir, para reconstrui-lo.
# ---------------------------------------------------------------------------

# F2 (TASK-956): toda decisao sabe QUEM age. O ator e `principal` (sessao principal) ou `<agent_type>:<agent_id>`
# (sub-agente, dado do PROPRIO payload do hook - nunca de arquivo interno do host). A chave das travas e
# sessao + ator; o ator principal usa a chave antiga (so a sessao), entao o que ja esta em disco segue valendo.
ATOR_PRINCIPAL = "principal"
_ATORES_SEM_CHAVE = ("", ATOR_PRINCIPAL, "desconhecido")
ATOR_CORRENTE = ""  # definido por processo (dispatch.py / alia.py); append_event carimba `ator` nos eventos


def chave_ator(session_id, ator=None):
    if not session_id or not ator or ator in _ATORES_SEM_CHAVE:
        return session_id
    return f"{session_id}#{ator}"


def _index_path(path: str) -> str:
    return sidecar_path(path, "idx")


def _load_index(path: str) -> dict:
    """`agent_ids` vive como `set()` EM MEMORIA (nunca lista) - checar pertencimento numa
    lista que so cresce e O(n) por chamada, O(n^2) num rebuild de N eventos (era o gargalo
    real por tras da prova de 50 mil linhas, TASK-812/2.0.1: 50 mil checagens contra uma
    lista de ate 50 mil itens). No disco continua lista (JSON nao serializa set)."""
    idx_path = _index_path(path)
    if not os.path.exists(idx_path):
        return {"agent_ids": set(), "session_prefixes": {}}
    try:
        with open(idx_path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
    except (json.JSONDecodeError, OSError):
        return {"agent_ids": set(), "session_prefixes": {}}
    data["agent_ids"] = set(data.get("agent_ids") or [])
    data.setdefault("session_prefixes", {})
    return data


def _save_index(path: str, idx: dict) -> None:
    idx_path = _index_path(path)
    os.makedirs(os.path.dirname(idx_path) or ".", exist_ok=True)
    on_disk = dict(idx)
    on_disk["agent_ids"] = sorted(idx.get("agent_ids") or [])
    with open(idx_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(on_disk, fh, ensure_ascii=False)


def _apply_event_to_index(idx: dict, event: dict) -> None:
    """Mutacao PURA em memoria, sem I/O - reusada por _update_index (1 evento, tempo real,
    load+apply+save) e por _rebuild_index (N eventos, um load/save so no fim). Antes desta
    separacao, _rebuild_index chamava a versao com I/O por evento - com 50 mil linhas isso
    era 50 mil leituras+escritas do idx.json (achado do CEO/prova de performance, 2.0.1)."""
    # E18: so marca "custo gravado" quando o post_agent TRAZ custo. O async_launched/pending_background
    # (sem usage) marcava o agente e o SubagentStop nunca gravava o custo real (todo custo se perdia).
    if event.get("event") == "post_agent" and event.get("agent_id") and (event.get("usage") or event.get("tokens_total")):
        idx["agent_ids"].add(event["agent_id"])
    session_id = chave_ator(event.get("session_id"), event.get("ator"))
    agent_type = event.get("agent_type")
    if session_id and agent_type:
        lst = idx["session_prefixes"].setdefault(session_id, [])
        if agent_type not in lst:
            lst.append(agent_type)
    # TASK-812/2.0.1: a trava de fim (Stop) precisa da ULTIMA entrega (post_agent) de cada
    # sessao sem escanear o ledger inteiro a cada Stop - so o indice, O(1).
    if event.get("event") == "post_agent" and session_id:
        idx["_post_agent_seq"] = idx.get("_post_agent_seq", 0) + 1
        idx.setdefault("session_last_post_agent", {})[session_id] = {
            "task_id": event.get("task_id"),
            "seq": idx["_post_agent_seq"],
        }


def _update_index(path: str, event: dict) -> None:
    idx = _load_index(path)
    _apply_event_to_index(idx, event)
    _save_index(path, idx)


def _rebuild_index(path: str) -> dict:
    """Reconstroi o indice lendo o ledger 1 unica vez (ledger antigo, gravado antes deste
    indice existir, ou indice apagado). Aplica todo evento EM MEMORIA e so grava o idx.json
    UMA VEZ no fim - N leituras+escritas do sidecar por rebuild (uma por evento) virava o
    proprio gargalo que o indice existe pra evitar; medido com ledger de 50 mil linhas."""
    idx = _load_index(path)
    for ev in read_events(path):
        if ev.get("event") in ("pre_agent", "post_agent"):
            _apply_event_to_index(idx, ev)
    _save_index(path, idx)
    return idx


def read_events(path: str) -> list[dict]:
    if not os.path.exists(path):
        return []
    events = []
    with open(path, "r", encoding="utf-8") as fh:
        for raw in fh:
            raw = raw.strip()
            if not raw:
                continue
            try:
                events.append(json.loads(raw))
            except json.JSONDecodeError:
                # linha corrompida por escrita concorrente nao derruba a leitura;
                # fica de fora, quem le a prova cross-check pode contar como furo.
                continue
    return events


def read_events_from(path: str, offset: int) -> tuple[list[dict], int]:
    """Le SO as linhas gravadas depois do byte `offset` - nunca reconstroi o ledger inteiro a
    cada chamada. Usado por `pulso.py` (Operacao Deep, TASK-847) para recalcular o PULSO no Stop
    sem repetir o gargalo de 50 mil linhas que o indice pre_agent/post_agent acima ja resolveu
    para outro caso (TASK-812/2.0.1). Offset invalido (arquivo truncado/rotacionado, menor que o
    offset pedido) cai para 0 e relê do inicio - nunca lança, sempre devolve algo consistente.
    Devolve (eventos_novos, novo_offset) - `novo_offset` e o byte onde a proxima leitura comeca.
    """
    if not os.path.exists(path):
        return [], 0
    tamanho = os.path.getsize(path)
    if offset > tamanho:
        offset = 0
    eventos: list[dict] = []
    with open(path, "r", encoding="utf-8") as fh:
        fh.seek(offset)
        for raw in fh:
            raw = raw.strip()
            if not raw:
                continue
            try:
                eventos.append(json.loads(raw))
            except json.JSONDecodeError:
                continue
        novo_offset = fh.tell()
    return eventos, novo_offset


def cost_already_recorded(path: str, agent_id: str) -> bool:
    """True se ja existe post_agent com custo gravado para este agent_id.

    Usado para a prova negativa: 2 Tasks na mesma sessao nunca colapsam no
    mesmo custo, e o mesmo agent_id nunca grava custo duas vezes (o bug do
    78.504.999 nao volta). Le so o indice (sidecar), nunca o ledger inteiro -
    se o indice nao existir ainda (ledger antigo), reconstroi 1 vez.
    """
    idx = _load_index(path) if os.path.exists(_index_path(path)) else _rebuild_index(path)
    return agent_id in idx.get("agent_ids", [])


def session_has_agent_prefix(path: str, session_id: str, prefix: str) -> bool:
    """True se a sessao ja viu um pre_agent/post_agent com agent_type comecando
    por `prefix` (ex.: "acme-" para o Client "acme"). Base da 4a negacao do
    guard (herdeira do delegation-gate L33/L45). Le so o indice, nao o ledger inteiro.
    """
    idx = _load_index(path) if os.path.exists(_index_path(path)) else _rebuild_index(path)
    prefix = prefix.lower()
    for agent_type in idx.get("session_prefixes", {}).get(session_id, []):
        if str(agent_type).lower().startswith(prefix):
            return True
    return False


def session_last_post_agent(path: str, session_id: str) -> dict | None:
    """Ultima entrega (post_agent) desta sessao - {"task_id":..., "seq": N} - lida SO do
    indice (nunca o ledger inteiro). None se a sessao nunca teve um post_agent. `seq` e um
    contador monotonico global de post_agent (identifica UMA entrega, nunca se repete)."""
    idx = _load_index(path) if os.path.exists(_index_path(path)) else _rebuild_index(path)
    return idx.get("session_last_post_agent", {}).get(session_id)


def delivery_already_notified(path: str, session_id: str, seq: int) -> bool:
    """True se a trava de fim ja avisou sobre ESTA entrega (seq) desta sessao - "uma vez por
    entrega", nunca repete o aviso pra mesma entrega mesmo que o Stop dispare de novo."""
    idx = _load_index(path) if os.path.exists(_index_path(path)) else _rebuild_index(path)
    return idx.get("session_notified_seq", {}).get(session_id) == seq


def mark_delivery_notified(path: str, session_id: str, seq: int) -> None:
    idx = _load_index(path) if os.path.exists(_index_path(path)) else _rebuild_index(path)
    idx.setdefault("session_notified_seq", {})[session_id] = seq
    _save_index(path, idx)


if __name__ == "__main__":
    # uso manual: python ledger.py <path> read  -> imprime os eventos
    if len(sys.argv) >= 3 and sys.argv[2] == "read":
        for ev in read_events(sys.argv[1]):
            print(json.dumps(ev, ensure_ascii=False))
