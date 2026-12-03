# -*- coding: utf-8 -*-
"""Provas da F2 (TASK-956): toda decisao sabe quem age. Sandbox em tempdir, nunca escreve no studio real.

- dois atores na mesma sessao: o especialista B nao herda a leitura do mapa do ator A, cada um com o proprio contador;
- a sessao principal nao empresta a leitura ao sub-agente (e o transcript de sub-agente nunca e lido);
- host que nao informa identidade: avisa e grava `furo_identidade`, nunca bloqueia;
- o ledger grava QUEM foi barrado (campo `ator` em graph_scan).
Uso: python test_ator.py  (sai 1 se algo falhar)
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.dirname(HERE)
TMP = tempfile.mkdtemp(prefix="alia-ator-")
os.environ["CLAUDE_PROJECT_DIR"] = TMP
for _k in ("ALIA_LEDGER_PATH", "ALIA_STATE_PATH", "ALIA_GRAPH_GATE_OFF"):
    os.environ.pop(_k, None)
sys.path.insert(0, os.path.join(V2, "flow"))
sys.path.insert(0, os.path.join(V2, "lib"))
import espinha  # noqa: E402
import grafo_gate  # noqa: E402
import ledger  # noqa: E402
import paths  # noqa: E402

FAILS: list[str] = []


def check(nome: str, cond: bool) -> None:
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FAILS.append(nome)


LED = paths.ledger_path()
check("sandbox: o ledger do teste mora no tempdir (nunca no studio real)", os.path.abspath(LED).startswith(os.path.abspath(TMP)))
mapa = os.path.join(TMP, "clients", "acme", "graphify-out", "GRAPH_REPORT.md")
os.makedirs(os.path.dirname(mapa))
with open(mapa, "w", encoding="utf-8") as fh:
    fh.write("# Graph Report\n## God Nodes\n")
alvo = os.path.join(TMP, "clients", "acme", "src")
SESS = "sessao-1"
A, B = "dev:agent-A", "qa:agent-B"


def varre(ator, host="claude", transcript=""):
    try:
        return grafo_gate.checar(ledger, SESS, "Grep", alvo, TMP, host, transcript, ator)
    except espinha.Recusa as r:
        return {"acao": "bloqueia", "regra": r.regra if hasattr(r, "regra") else "recusa"}


def eventos(nome):
    return [e for e in ledger.read_events(LED) if e.get("event") == nome]


# --- principal bloqueia sem leitura (comportamento de sempre) e libera depois de ler
check("principal sem leitura: bloqueia", varre("principal").get("acao") == "bloqueia")
grafo_gate.registrar_leitura(ledger, SESS, path=mapa, cwd=TMP, ator="principal")
check("principal depois de ler: libera", varre("principal").get("acao") == "libera")

# --- ator A nao herda a leitura da principal; B nao herda a de A
ra = varre(A)
check("A nao herda a leitura da principal (avisa, nao libera)", ra.get("acao") == "avisa")
grafo_gate.registrar_leitura(ledger, SESS, path=mapa, cwd=TMP, ator=A)
check("A depois de ler: libera", varre(A).get("acao") == "libera")
rb = varre(B)
check("B nao herda a leitura de A", rb.get("acao") == "avisa")
varre(B)
scans = eventos("graph_scan")
check("ledger grava QUEM foi barrado/avisado (campo ator em graph_scan)",
      {e.get("ator") for e in scans} >= {"principal", A, B})
check("o scan de B registra lido_antes=False", any(e.get("ator") == B and e.get("lido_antes") is False for e in scans))

# --- transcript: de sub-agente a trava nunca le (mesmo com a leitura la dentro)
tr = os.path.join(TMP, "transcript.jsonl")
with open(tr, "w", encoding="utf-8") as fh:
    fh.write(json.dumps({"message": {"content": [{"type": "tool_use", "name": "Read", "input": {"file_path": mapa}}]}}) + "\n")
check("transcript com a leitura vale para a principal em sessao nova",
      grafo_gate.checar(ledger, "sessao-2", "Grep", alvo, TMP, "claude", tr, "").get("acao") == "libera")
check("transcript NAO vale para sub-agente (a trava nao le o transcript de sub-agente)",
      grafo_gate.checar(ledger, "sessao-3", "Grep", alvo, TMP, "claude", tr, "dev:outro").get("acao") == "avisa")

# --- host sem identidade: avisa e registra furo_identidade, nunca bloqueia
rc = grafo_gate.checar(ledger, "sessao-4", "Grep", alvo, TMP, "opencode", "", "")
check("host sem identidade: avisa (nunca bloqueia as cegas)", rc.get("acao") == "avisa" and rc.get("furo_identidade") is True)
check("host sem identidade: aviso cita o furo", "furo_identidade" in str(rc.get("aviso")))
check("host sem identidade: evento furo_identidade no ledger",
      any(e.get("host") == "opencode" and e.get("session_id") == "sessao-4" for e in eventos("furo_identidade")))
grafo_gate.checar(ledger, "sessao-4", "Grep", alvo, TMP, "opencode", "", "")
check("furo_identidade registrado uma vez por sessao e host", len([e for e in eventos("furo_identidade") if e.get("session_id") == "sessao-4"]) == 1)

# --- teto de sub-agentes: contador proprio por ator
spec = importlib.util.spec_from_file_location("_dispatch_ator", os.path.join(V2, "hooks", "dispatch.py"))
disp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(disp)
check("ator do payload: sem agent_id = principal", disp._ator_do_evento({"session_id": "s"}) == "principal")
check("ator do payload: agent_type sem agent_id (claude --agent) segue principal", disp._ator_do_evento({"agent_type": "x"}) == "principal")
check("ator do payload: agent_id + agent_type", disp._ator_do_evento({"agent_id": "1", "agent_type": "dev"}) == "dev:1")


def agent(ator):
    return {"session_id": "sessao-5", "tool_name": "Agent", "_ator": ator}


os.environ["ALIA_ORCAMENTO_SESSAO"] = "1000000000"  # so o disjuntor (100) esta em prova aqui, sem Stop as reservas somariam
neg = [disp._subagent_cap_check({**agent(f"dev:a{i % 7}"), "session_id": "sessao-5b"}) for i in range(disp.DISJUNTOR_SUBAGENTES + 1)]
check("atores diferentes somam no MESMO disjuntor da sessao: o 101o e negado", neg[-1] is not None and all(n is None for n in neg[:-1]))
check("a principal da mesma sessao tambem e barrada (conta unica)", disp._subagent_cap_check({**agent("principal"), "session_id": "sessao-5b"}) is not None)
check("outra sessao tem o proprio contador", disp._subagent_cap_check(agent("principal")) is None)

print("FALHAS:" if FAILS else "OK: todas as provas da F2 passaram", FAILS if FAILS else "")
sys.exit(1 if FAILS else 0)
