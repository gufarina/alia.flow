# -*- coding: utf-8 -*-
"""Provas da F5 (TASK-956): REPORT fecha o loop - licao estruturada por Client, no pacote, licao_ignorada, fechar com evidencia.
Sandbox em tempdir, nunca toca o studio real. Uso: python test_validate.py  (sai 1 se algo falhar)
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.dirname(HERE)
TMP = tempfile.mkdtemp(prefix="alia-licoes-")
os.environ["CLAUDE_PROJECT_DIR"] = TMP
for _k in ("ALIA_LEDGER_PATH", "ALIA_STATE_PATH", "ALIA_GRAPH_GATE_OFF", "ALIA_FASE_MODO"):
    os.environ.pop(_k, None)
os.environ["ALIA_CURRENT_TASK_PATH"] = os.path.join(TMP, ".alia-current-task.json")
for _d in ("flow", "lib", "bin"):
    sys.path.insert(0, os.path.join(V2, _d))
import brief  # noqa: E402
import ledger  # noqa: E402
import paths  # noqa: E402
import licoes  # noqa: E402
import task as task_cli  # noqa: E402

FAILS: list[str] = []


def check(nome: str, cond: bool) -> None:
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FAILS.append(nome)


LED = paths.ledger_path()
STATE = paths.state_path()
check("sandbox: ledger e state no tempdir", all(os.path.abspath(p).startswith(os.path.abspath(TMP)) for p in (LED, STATE)))
CP = os.path.join(TMP, "codigo-acme")
os.makedirs(CP)
cdir = os.path.join(TMP, "clients", "acme")
os.makedirs(cdir)
with open(os.path.join(cdir, "client.md"), "w", encoding="utf-8") as fh:
    fh.write("# Acme\n- **codePath:** " + CP.replace("\\", "/") + "\n")


def tarefa(i, fase="analyze", **kw):
    return {"id": i, "client": "acme", "project": "p", "title": "entregar widget", "paths": "src/", "consumidor": "c",
            "destino": "interno", "exemplo_falha": "e", "type": "construcao", "status": "open", "fase": fase,
            "recibos": [{"fase": "analyze", "origem": "task_open"}], **kw}


def grava_state(*ts):
    with open(STATE, "w", encoding="utf-8") as fh:
        json.dump({"tasks": list(ts)}, fh)
    for t in ts:
        task_cli._espelhar(LED, t)


def le(i):
    with open(STATE, "r", encoding="utf-8") as fh:
        return next(t for t in json.load(fh)["tasks"] if t["id"] == i)


def eventos(nome):
    return [e for e in ledger.read_events(LED) if e.get("event") == nome] if os.path.exists(LED) else []


def ns(**kw):
    return argparse.Namespace(state=STATE, ledger=LED, **kw)


CRIT = [{"criterio": "botao salva a nota", "como_provar": "rodar teste e2e do botao"},
        {"criterio": "sem regressao no atalho", "como_provar": "suite do atalho verde"}]


FAIL_V = {"veredito": "FAIL", "criterios": [{"id": "c1", "veredito": "FAIL", "evidencia": "botao nao salva: 2 failed"}]}
PLANO_OK = json.dumps([{"criterio": "botao salva", "como_provar": "e2e do botao"}])

# --- 1. FAIL no validate gera licao ABERTA ao ir para report
grava_state(tarefa("TASK-L1", fase="validate", validacao=FAIL_V), tarefa("TASK-L0", fase="validate", validacao={"veredito": "PASS", "criterios": []}))
r = task_cli.cmd_phase(ns(id="TASK-L1", para="report", atalho=False, estrito=False, criterios="", teto_tokens=None))
lic = licoes.ler(LED).get("acme", [])
check("FAIL no validate: report grava licao aberta (o que falhou, causa, trava nenhuma)",
      r.get("ok") and len(lic) == 1 and lic[0]["status"] == "aberta" and lic[0]["motivo"] == "validate_fail"
      and "botao nao salva" in lic[0]["causa"] and lic[0]["trava"] == "nenhuma" and lic[0]["titulo"])
task_cli.cmd_phase(ns(id="TASK-L1", para="report", atalho=False, estrito=False, criterios="", teto_tokens=None))
check("licao e idempotente por (Task, motivo)", len(licoes.ler(LED)["acme"]) == 1)
task_cli.cmd_phase(ns(id="TASK-L0", para="report", atalho=False, estrito=False, criterios="", teto_tokens=None))
check("Task sem falha nao gera licao", len(licoes.ler(LED)["acme"]) == 1)
ledger.append_event(LED, {"event": "teto_estourado", "task_id": "TASK-L0", "tokens": 9, "teto_tokens": 5})
ledger.append_event(LED, {"event": "orquestradora_no_dominio", "task_id": "TASK-L0"})
ledger.append_event(LED, {"event": "phase_refused", "task_id": "TASK-L0"})
grava_state(tarefa("TASK-L1", fase="validate", validacao=FAIL_V), tarefa("TASK-L0", fase="validate", validacao={"veredito": "PASS", "criterios": []}))
task_cli.cmd_phase(ns(id="TASK-L0", para="report", atalho=False, estrito=False, criterios="", teto_tokens=None))
check("teto_estourado, orquestradora_no_dominio e recusa de trava tambem geram licao",
      sorted(l["motivo"] for l in licoes.ler(LED)["acme"] if l["task"] == "TASK-L0")
      == ["orquestradora_no_dominio", "recusa_de_trava", "teto_estourado"])
ART = os.path.join(TMP, "art.md")
open(ART, "w").write("x")
ledger.append_event(LED, {"event": "review_verdict", "task_id": "TASK-L2", "veredito": "FAIL"})
grava_state(tarefa("TASK-L2", fase="report", validacao=FAIL_V))
rc = task_cli.cmd_close(ns(id="TASK-L2", artifact=ART, veredito="FAIL", root_cause="", criterio_reprovado="c1",
                           licao="licao de prova: validar antes", studio_root=TMP))
check("close tambem registra a licao (FAIL no validate)", rc.get("ok") and rc.get("licoes_registradas") == ["LIC-005"])

# --- 2. tarefa nova do mesmo Client recebe a licao no pacote e no recibo de analyze
grava_state(tarefa("TASK-N1"))
pk = brief.cmd_open(argparse.Namespace(brief=None, state=STATE, id="TASK-N1", fatia=None, repo_root=TMP))
ids = [l["id"] for l in pk.get("licoes_abertas", [])]
check("pacote da tarefa nova leva as licoes abertas do Client (id, titulo, causa, curto)",
      pk.get("ok") and ids == ["LIC-001", "LIC-002", "LIC-003", "LIC-004", "LIC-005"] and set(pk["licoes_abertas"][0]) == {"id", "titulo", "causa"})
ab = task_cli._licoes_no_open({"client": "acme"}, ns())
check("open: o recibo de analyze recebe as mesmas licoes", [l["id"] for l in ab["licoes_abertas"]] == ids)
check("pacote de outro Client nao recebe licao de acme", not licoes.abertas(LED, "outro"))

# --- 3. plan sem citar a licao: licao_ignorada (sombra); citando, nao
grava_state(tarefa("TASK-N1"), tarefa("TASK-N2"))
r = task_cli.cmd_phase(ns(id="TASK-N1", para="plan", atalho=False, estrito=False, criterios=PLANO_OK, teto_tokens=None))
ev = eventos("licao_ignorada")
check("plan sem citar licao aberta: evento licao_ignorada (sombra, nao recusa)", r.get("ok") and len(ev) == 1 and ev[0]["task_id"] == "TASK-N1"
      and ev[0]["modo"] == "sombra")
r = task_cli.cmd_phase(ns(id="TASK-N2", para="plan", atalho=False, estrito=False, criterios=PLANO_OK, teto_tokens=None,
                          plano="evitar LIC-001: rodar o e2e antes"))
check("plan que cita o id de uma licao aberta nao gera licao_ignorada", r.get("ok") and len(eventos("licao_ignorada")) == 1)

# --- 4. fechar exige evidencia
for ev_ in ("", "nenhuma", "  "):
    r = licoes.fechar(LED, "acme", "LIC-001", ev_)
    check(f"fechar licao com evidencia {ev_!r} e recusado", r.get("ok") is False and r["regra"] == "licao_sem_evidencia")
r = task_cli.cmd_licao_fechar(ns(client="acme", id="LIC-999", evidencia="test_licoes.py"))
check("fechar licao inexistente e recusado", r.get("ok") is False and r["regra"] == "licao_inexistente")
check("licao recusada continua aberta", licoes.ler(LED)["acme"][0]["status"] == "aberta")
r = task_cli.cmd_licao_fechar(ns(client="acme", id="LIC-001", evidencia="test_validate.py: criterio FAIL com evidencia"))
l1 = licoes.ler(LED)["acme"][0]
check("fechar com o nome da prova: fechada e trava preenchida", r.get("ok") and l1["status"] == "fechada" and "test_validate.py" in l1["trava"])
check("licao fechada sai do pacote", "LIC-001" not in [l["id"] for l in licoes.abertas(LED, "acme")])

# --- 5. RSI le o registro; o gancho nao
rei = licoes.reincidencias(licoes.ler(LED))
check("RSI: motivo repetido no Client e reincidencia (validate_fail 2x, a 1a fechada = trava nao fez efeito)",
      any(x["motivo"] == "validate_fail" and x["n"] == 2 and x["trava_nao_fez_efeito"] for x in rei))
src = open(os.path.join(V2, "hooks", "dispatch.py"), encoding="utf-8").read()
check("o gancho (dispatch.py) nao le o registro de licoes", "licoes" not in src)

print("\n" + ("TUDO PASSOU" if not FAILS else f"{len(FAILS)} FALHA(S): {FAILS}"))
raise SystemExit(1 if FAILS else 0)
