# -*- coding: utf-8 -*-
"""Prova E18: o post_agent async_launched (sem usage) NAO marca o custo como gravado; o SubagentStop grava 1 vez.
Negativo: o mutante (indice marcando todo post_agent) faz o custo se perder e a prova reprova.
Sandbox em tempdir. Uso: python test_custo_async.py (sai 1 se algo falhar)"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.dirname(HERE)
TMP = tempfile.mkdtemp(prefix="alia-custo-async-")
os.environ["CLAUDE_PROJECT_DIR"] = TMP
for _k in ("ALIA_LEDGER_PATH", "ALIA_STATE_PATH", "ALIA_GRAPH_GATE_OFF"):
    os.environ.pop(_k, None)
for _d in ("flow", "lib", "bin"):
    sys.path.insert(0, os.path.join(V2, _d))
import ledger  # noqa: E402
import paths  # noqa: E402

FAILS: list[str] = []


def check(nome, cond):
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FAILS.append(nome)


spec = importlib.util.spec_from_file_location("_dispatch_e18", os.path.join(V2, "hooks", "dispatch.py"))
disp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(disp)
LED = paths.ledger_path()
SESS = "s1"


def transcript(nome, tokens):
    p = os.path.join(TMP, nome)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"message": {"id": "m1", "usage": {"output_tokens": tokens}}}) + "\n")
    return p


def custos(aid):
    return [e for e in ledger.read_events(LED) if e.get("event") == "post_agent" and e.get("agent_id") == aid and e.get("usage")]


def cenario(aid, tok):
    disp.handle_post_agent({"session_id": SESS, "tool_use_id": "tu" + aid, "tool_input": {"subagent_type": "acme-dev"},
                            "tool_response": {"agentId": aid, "status": "async_launched"}})
    ev = {"session_id": SESS, "agent_id": aid, "agent_type": "acme-dev", "agent_transcript_path": transcript(aid + ".jsonl", tok)}
    disp.handle_subagent_stop(ev)
    disp.handle_subagent_stop(ev)
    return custos(aid)


r = cenario("A1", 500)
check("async_launched sem usage + SubagentStop grava o custo", len(r) == 1 and r[0].get("tokens_total") == 500)
check("dois SubagentStop do mesmo agente nao dobram (78.504.999)", len(r) == 1)

# negativo: mutante = indice marca todo post_agent (comportamento antigo)
_orig = ledger._apply_event_to_index


def _mut(idx, event):
    if event.get("event") == "post_agent" and event.get("agent_id"):
        idx["agent_ids"].add(event["agent_id"])
    _orig(idx, event)


ledger._apply_event_to_index = _mut
r2 = cenario("A2", 700)
ledger._apply_event_to_index = _orig
check("NEGATIVO: o mutante (indice marcando sem custo) perde o custo e e pego", len(r2) == 0)
sys.exit(1 if FAILS else 0)
