# -*- coding: utf-8 -*-
"""Provas da F4 (TASK-956): PLAN com criterios, VALIDATE por outro ator, custo por tarefa, orquestradora no dominio.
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
TMP = tempfile.mkdtemp(prefix="alia-validate-")
os.environ["CLAUDE_PROJECT_DIR"] = TMP
for _k in ("ALIA_LEDGER_PATH", "ALIA_STATE_PATH", "ALIA_GRAPH_GATE_OFF", "ALIA_FASE_MODO"):
    os.environ.pop(_k, None)
os.environ["ALIA_CURRENT_TASK_PATH"] = os.path.join(TMP, ".alia-current-task.json")
for _d in ("flow", "lib", "bin"):
    sys.path.insert(0, os.path.join(V2, _d))
import brief  # noqa: E402
import ledger  # noqa: E402
import paths  # noqa: E402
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

# --- 1. PLAN grava criterios e teto no recibo
grava_state(tarefa("TASK-P1"), tarefa("TASK-P2"), tarefa("TASK-P3"))
r = task_cli.cmd_phase(ns(id="TASK-P1", para="plan", atalho=False, estrito=True, criterios=json.dumps(CRIT), teto_tokens="50000"))
t = le("TASK-P1")
check("plan: criterios (com id) e teto_tokens gravados na Task", r.get("ok") and [c["id"] for c in t["criterios"]] == ["c1", "c2"]
      and t["teto_tokens"] == 50000)
check("plan: o recibo da fase plan leva criterios e teto", t["recibos"][-1]["fase"] == "plan" and t["recibos"][-1]["criterios"] == 2
      and t["recibos"][-1]["teto_tokens"] == 50000)
r = task_cli.cmd_phase(ns(id="TASK-P2", para="plan", atalho=False, estrito=False, criterios='[{"criterio":"x"}]', teto_tokens=None))
check("plan: criterio sem como_provar e recusado", r.get("ok") is False and r.get("regra") == "criterio_sem_como_provar")
task_cli.cmd_phase(ns(id="TASK-P2", para="plan", atalho=False, estrito=False, criterios="", teto_tokens=None))
check("plan sem criterios: sombra registra plan_sem_criterios", len(eventos("plan_sem_criterios")) == 1)
grava_state({**tarefa("TASK-R1"), "risco": "R1"})
r = task_cli.cmd_phase(ns(id="TASK-R1", para="delegate", atalho=True, estrito=True, criterios="", teto_tokens=None))
t = le("TASK-R1")
check("R1: atalho gera 1 criterio do objetivo", r.get("ok") and len(t["criterios"]) == 1 and "entregar widget" in t["criterios"][0]["criterio"]
      and t["criterios"][0]["origem"] == "gerado_r1")

# --- 2. criterios entram no pacote
grava_state(tarefa("TASK-K1", fase="plan", criterios=[{"id": "c1", "criterio": "a", "como_provar": "b"}], teto_tokens=777))
pk = brief.cmd_open(argparse.Namespace(brief=None, state=STATE, id="TASK-K1", fatia=None, repo_root=TMP))
check("pacote: leva criterios, task_id e o teto da tarefa", pk.get("ok") and pk["criterios"][0]["id"] == "c1"
      and pk["task_id"] == "TASK-K1" and pk["teto_tokens_tarefa"] == 777)

# --- 3. VALIDATE: validador igual ao executor
AV_OK = [{"id": "c1", "veredito": "PASS", "evidencia": "teste e2e verde: 12 passed"},
         {"id": "c2", "veredito": "PASS", "evidencia": "suite do atalho: 40 passed"}]
t3 = tarefa("TASK-V1", fase="execute", criterios=[{"id": "c1", "criterio": "a", "como_provar": "x"}, {"id": "c2", "criterio": "b", "como_provar": "y"}])
grava_state(t3)
ledger.append_event(LED, {"event": "post_agent", "task_id": "TASK-V1", "agent_id": "A1", "agent_type": "acme-dev", "tokens_total": 10})
r = task_cli.cmd_validate(ns(id="TASK-V1", criterios=json.dumps(AV_OK), ator="acme-dev:A1", estrito=True))
check("validate estrito: validador igual ao executor e RECUSADO", r.get("ok") is False and r.get("regra") == "validador_igual_executor"
      and "validacao" not in le("TASK-V1"))
check("validate: validador igual ao executor gera evento", len(eventos("validador_igual_executor")) == 1)
r = task_cli.cmd_validate(ns(id="TASK-V1", criterios=json.dumps(AV_OK), ator="acme-dev:A1", estrito=False))
check("validate sombra: igual ao executor REGISTRA (marca na validacao) e segue", r.get("ok") and le("TASK-V1")["validacao"]["validador_igual_executor"] is True)
grava_state(t3)
r = task_cli.cmd_validate(ns(id="TASK-V1", criterios=json.dumps(AV_OK), ator="acme-qa:Q1", estrito=True))
v = le("TASK-V1")
check("validate: outro ator passa em estrito, veredito PASS criterio a criterio, fase validate",
      r.get("ok") and v["validacao"]["veredito"] == "PASS" and len(v["validacao"]["criterios"]) == 2 and v["fase"] == "validate"
      and v["recibos"][-1]["fase"] == "validate")
check("validate: o veredito vai ao ledger (validate_verdict)", len(eventos("validate_verdict")) >= 1)

# --- 4. criterio sem evidencia nao passa
grava_state(t3)
sem = [AV_OK[0], {"id": "c2", "veredito": "PASS", "evidencia": ""}]
r = task_cli.cmd_validate(ns(id="TASK-V1", criterios=json.dumps(sem), ator="acme-qa:Q1", estrito=True))
check("criterio PASS sem evidencia e recusado", r.get("ok") is False and r.get("criterio") == "c2" and "validacao" not in le("TASK-V1"))
r = task_cli.cmd_validate(ns(id="TASK-V1", criterios=json.dumps([AV_OK[0]]), ator="acme-qa:Q1", estrito=True))
check("criterio nao avaliado e recusado", r.get("ok") is False and r.get("regra") == "criterio_nao_avaliado" and r.get("criterio") == "c2")
fail = [AV_OK[0], {"id": "c2", "veredito": "FAIL", "evidencia": "atalho quebrou: 3 failed"}]
r = task_cli.cmd_validate(ns(id="TASK-V1", criterios=json.dumps(fail), ator="acme-qa:Q1", estrito=True))
check("um criterio FAIL com evidencia reprova o conjunto", r.get("ok") and le("TASK-V1")["validacao"]["veredito"] == "FAIL")

# --- 5. close sem validate registra fechou_sem_veredito (sombra)
ART = os.path.join(TMP, "art.md")
open(ART, "w").write("x")
grava_state(tarefa("TASK-C1"), tarefa("TASK-C2", validacao={"veredito": "PASS", "criterios": []}))
for i in ("TASK-C1", "TASK-C2"):
    ledger.append_event(LED, {"event": "review_verdict", "task_id": i, "veredito": "FAIL"})
    rc = task_cli.cmd_close(ns(id=i, artifact=ART, veredito="FAIL", root_cause="", criterio_reprovado="c1",
                               licao="licao de prova: validar antes", studio_root=TMP))
    check(f"close {i}: fecha (sombra nunca recusa)", rc.get("ok") is True)
check("close sem recibo de validate: evento fechou_sem_veredito so para a Task sem validacao",
      [e["task_id"] for e in eventos("fechou_sem_veredito")] == ["TASK-C1"] and le("TASK-C1").get("fechou_sem_veredito") is True
      and "fechou_sem_veredito" not in le("TASK-C2"))

# --- 6. custo do sub-agente na Task certa + teto
spec = importlib.util.spec_from_file_location("_dispatch_f4", os.path.join(V2, "hooks", "dispatch.py"))
disp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(disp)
SESS = "s1"


def transcript(nome, tokens):
    p = os.path.join(TMP, nome)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"message": {"id": "m1", "usage": {"output_tokens": tokens}}}) + "\n")
    return p


grava_state(tarefa("TASK-901", fase="execute", teto_tokens=1000), tarefa("TASK-902", fase="execute"))
paths.write_current_task("TASK-902", session_id=SESS)  # a Task corrente da sessao e OUTRA: o custo tem que ir pra TASK-901
disp._recibo_delegate({"session_id": SESS, "tool_input": {"subagent_type": "acme-dev", "prompt": "faca X da TASK-901"}})
disp.handle_subagent_stop({"session_id": SESS, "agent_id": "G1", "agent_type": "acme-dev", "agent_transcript_path": transcript("t1.jsonl", 600)})
custo = json.load(open(LED + ".custo.json", encoding="utf-8"))
check("custo: o do sub-agente cai na Task do recibo (TASK-901), nao na corrente (TASK-902)",
      custo.get("TASK-901", {}).get("tokens") == 600 and "TASK-902" not in custo)
check("teto: abaixo do teto nao gera evento", not eventos("teto_estourado"))
disp.handle_subagent_stop({"session_id": SESS, "agent_id": "G1", "agent_type": "acme-dev", "agent_transcript_path": transcript("t1.jsonl", 600)})
check("custo: o mesmo agent_id nunca soma duas vezes", json.load(open(LED + ".custo.json", encoding="utf-8"))["TASK-901"]["tokens"] == 600)
disp.handle_subagent_stop({"session_id": SESS, "agent_id": "G2", "agent_type": "acme-dev", "agent_transcript_path": transcript("t2.jsonl", 700)})
ev = eventos("teto_estourado")
check("teto: somou 1300 > 1000 e gerou teto_estourado (1x, com tokens e teto)", len(ev) == 1 and ev[0]["task_id"] == "TASK-901"
      and ev[0]["tokens"] == 1300 and ev[0]["teto_tokens"] == 1000)
disp.handle_subagent_stop({"session_id": SESS, "agent_id": "G3", "agent_type": "acme-dev", "agent_transcript_path": transcript("t3.jsonl", 50)})
check("teto: ja estourado nao repete o evento", len(eventos("teto_estourado")) == 1)

# --- 7. E7: orquestradora no dominio
grava_state(tarefa("TASK-E7", fase="execute", recibos=[{"fase": "delegate"}]), tarefa("TASK-E8", fase="plan"))
paths.write_current_task("TASK-E7", session_id="s7")
dentro = os.path.join(CP, "src", "a.kt")
fora = os.path.join(TMP, "outro", "a.kt")
disp.handle_post_orquestradora({"session_id": "s7", "tool_name": "Edit", "tool_input": {"file_path": dentro}})
ev = eventos("orquestradora_no_dominio")
check("E7: a Alia editando no codePath durante o execute gera orquestradora_no_dominio", len(ev) == 1 and ev[0]["task_id"] == "TASK-E7")
disp.handle_post_orquestradora({"session_id": "s7", "tool_name": "Edit", "tool_input": {"file_path": fora}})
disp.handle_post_orquestradora({"session_id": "s7", "agent_id": "X1", "tool_name": "Edit", "tool_input": {"file_path": dentro}})
disp.handle_post_orquestradora({"session_id": "s7", "tool_name": "Read", "tool_input": {"file_path": dentro}})
paths.write_current_task("TASK-E8", session_id="s8")
disp.handle_post_orquestradora({"session_id": "s8", "tool_name": "Edit", "tool_input": {"file_path": dentro}})
check("E7: fora do codePath, sub-agente, leitura e fase != execute nao geram o evento", len(eventos("orquestradora_no_dominio")) == 1)
# o VALIDATE reprova por causa do evento, e a principal que editou nao valida a propria entrega
r = task_cli.cmd_validate(ns(id="TASK-E7", criterios="[]", ator="principal", estrito=True))
check("E7: sem criterios no PLAN o validate recusa", r.get("ok") is False)
grava_state(tarefa("TASK-E7", fase="execute", criterios=[{"id": "c1", "criterio": "a", "como_provar": "b"}]))
r = task_cli.cmd_validate(ns(id="TASK-E7", criterios=json.dumps([AV_OK[0]]), ator="principal", estrito=True))
check("E7: a principal que executou no dominio nao pode validar (estrito)", r.get("ok") is False and r.get("regra") == "validador_igual_executor")
r = task_cli.cmd_validate(ns(id="TASK-E7", criterios=json.dumps([AV_OK[0]]), ator="acme-qa:Q1", estrito=True))
check("E7: o validate reprova (FAIL) uma tarefa com orquestradora_no_dominio, mesmo com todos os criterios PASS",
      r.get("ok") and le("TASK-E7")["validacao"]["veredito"] == "FAIL" and le("TASK-E7")["validacao"]["orquestradora_no_dominio"] == 1)

print("\n" + ("TUDO PASSOU" if not FAILS else f"{len(FAILS)} FALHA(S): {FAILS}"))
raise SystemExit(1 if FAILS else 0)
