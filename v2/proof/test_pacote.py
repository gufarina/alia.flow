# -*- coding: utf-8 -*-
"""Provas da F3 (TASK-956): o PACOTE (ASSEMBLE -> DELEGATE -> EXECUTE). Sandbox em tempdir.

- especialista com pacote busca livre; sem pacote registra o furo (sombra) e segue avisado;
- a Alia leu o mapa, o especialista sem pacote nao herda;
- pacote de Client com mapa sem o campo `mapa` e recusado; pacote adulterado nao gera recibo;
- teto global de sub-agentes por sessao; prova pelo negativo; medida do trecho contra o mapa inteiro.
Uso: python test_pacote.py  (sai 1 se algo falhar)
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
TMP = tempfile.mkdtemp(prefix="alia-pacote-")
os.environ["CLAUDE_PROJECT_DIR"] = TMP
for _k in ("ALIA_LEDGER_PATH", "ALIA_STATE_PATH", "ALIA_GRAPH_GATE_OFF"):
    os.environ.pop(_k, None)
for _d in ("flow", "lib", "bin"):
    sys.path.insert(0, os.path.join(V2, _d))
import espinha  # noqa: E402
import grafo_gate  # noqa: E402
import ledger  # noqa: E402
import pacote  # noqa: E402
import paths  # noqa: E402
import brief  # noqa: E402

FAILS: list[str] = []


def check(nome: str, cond: bool) -> None:
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FAILS.append(nome)


LED = paths.ledger_path()
check("sandbox: ledger no tempdir", os.path.abspath(LED).startswith(os.path.abspath(TMP)))
cdir = os.path.join(TMP, "clients", "acme")
os.makedirs(os.path.join(cdir, "graphify-out"))
os.makedirs(os.path.join(cdir, "src"))
with open(os.path.join(cdir, "client.md"), "w", encoding="utf-8") as fh:
    fh.write("# Acme\n- **codePath:** " + cdir.replace("\\", "/") + "\n")
mapa = os.path.join(cdir, "graphify-out", "GRAPH_REPORT.md")
corpo = ["# Graph Report\n", "## Summary\n", "- 100 nodes\n", "## Community Hubs (Navigation)\n"]
corpo += [f"- [[_COMMUNITY_Community {i}|Community {i}]]\n" for i in range(300)]
corpo += ["## God Nodes (most connected)\n"] + [f"{i}. `No{i}` - 9 edges\n" for i in range(1, 11)]
corpo += ["## Communities\n"]
for i in range(150):
    corpo += [f'### Community {i} - "Tema {i}"\n', f"Nodes: arquivo{i}.kt checkout{i} pagamento\n"] + ["detalhe linha longa " * 5 + "\n"] * 20
corpo += ['### Community 200 - "Captura rapida"\n', "Nodes: widget capturar atalho\n"]
with open(mapa, "w", encoding="utf-8") as fh:
    fh.writelines(corpo)
alvo = os.path.join(cdir, "src")
SESS, ESP, OUTRO = "s1", "acme-dev", "acme-qa"


def eventos(nome):
    return [e for e in ledger.read_events(LED) if e.get("event") == nome]


def varre(sessao, ator):
    try:
        return grafo_gate.checar(ledger, sessao, "Grep", alvo, TMP, "claude", "", ator)
    except espinha.Recusa:
        return {"acao": "bloqueia"}


spec = importlib.util.spec_from_file_location("_dispatch_pacote", os.path.join(V2, "hooks", "dispatch.py"))
disp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(disp)


def abre(objetivo="widget captura rapida"):
    a = argparse.Namespace(brief=json.dumps({"client": "acme", "project": "p", "objetivo": objetivo, "paths": "src/",
                                              "consumidor": "c", "destino": "d", "exemplo_falha": "e"}),
                           state=None, id=None, fatia=None, repo_root=TMP)
    return brief.cmd_open(a)


def delega(sessao, tipo, prompt):
    disp._recibo_delegate({"session_id": sessao, "tool_input": {"subagent_type": tipo, "prompt": prompt}})


# --- ASSEMBLE
pk = abre()
check("assemble: brief de Client com mapa vira pacote (ok, hash, marca)", pk.get("ok") and len(pk.get("hash", "")) == 16 and pk["marca"] == f"[pacote:{pk['hash']}]")
check("assemble: campo `mapa` com fatias ancoradas (#Lx-Ly) de no maximo 120 linhas", pk["mapa"]["fatias"] and all(
    "#L" in f["ref"] for f in pk["mapa"]["fatias"]) and pk["mapa"]["linhas"] <= 120)
check("assemble: Summary, God Nodes e o hub da area", [f["secao"] for f in pk["mapa"]["fatias"]] == ["Summary", "God Nodes", "hub"]
      and "Captura rapida" in pk["mapa"]["fatias"][2]["conteudo"])
check("assemble: teto de tokens no pacote e o trecho cabe nele", pk["teto_tokens"] >= pk["mapa"]["tokens"] > 0)
check("assemble: pacote gravado em disco e confere com o hash", pacote.conferir(pk["hash"]) is not None)
mapa_bytes = os.path.getsize(mapa)
print(f"MEDIDA sintetica: trecho {pk['mapa']['tokens']} tokens (est.) contra mapa inteiro {pacote.tokens_estimados(open(mapa, encoding='utf-8').read())} tokens ({mapa_bytes} bytes)")

# --- pacote de Client com mapa sem o campo `mapa` e recusado
orig = pacote.montar_trecho
pacote.montar_trecho = lambda *a, **k: None
rec = abre()
pacote.montar_trecho = orig
check("pacote de Client com mapa sem `mapa`: open recusado", rec.get("ok") is False and "sem o campo `mapa`" in rec.get("error", ""))
check("validar recusa pacote sem mapa e aceita Client sem mapa", pacote.validar({"brief": {}}, True) and pacote.validar({"brief": {}}, False) is None)

# --- DELEGATE + EXECUTE: com pacote busca livre
check("antes do recibo: especialista avisa", varre(SESS, f"{ESP}:1").get("acao") == "avisa")
delega(SESS, ESP, f"faca X {pk['marca']}")
r = [e for e in eventos("recibo") if e.get("agent_type") == ESP]
check("delegate: recibo no ledger (sessao, agent_type, escopo, hash, fase delegate)", len(r) == 1 and r[0]["fase"] == "delegate"
      and r[0]["pacote"] == pk["hash"] and r[0]["scope"] == "clients/acme" and r[0]["session_id"] == SESS)
check("execute: com recibo, a busca do especialista (novo agent_id) e liberada", varre(SESS, f"{ESP}:2").get("acao") == "libera")
check("execute: ledger grava a leitura com fonte=pacote", any(e.get("fonte") == "pacote" for e in eventos("graph_read")))

# --- sem pacote: registra o furo e segue avisando (sombra, nao bloqueia)
delega(SESS, OUTRO, "faca Y sem marca")
check("sem pacote: registra delegacao_sem_pacote", any(e.get("agent_type") == OUTRO and e.get("scope") == "clients/acme" for e in eventos("delegacao_sem_pacote")))
check("sem pacote: o especialista segue avisado (nao libera, nao bloqueia)", varre(SESS, f"{OUTRO}:1").get("acao") == "avisa")
delega(SESS, "macro-leitor", "sem client")
check("agente sem Client nao gera furo", not [e for e in eventos("delegacao_sem_pacote") if e.get("agent_type") == "macro-leitor"])

# --- a Alia leu o mapa; o especialista sem pacote nao herda
grafo_gate.registrar_leitura(ledger, "s2", path=mapa, cwd=TMP, ator="principal")
check("a principal que leu libera para si", varre("s2", "principal").get("acao") == "libera")
delega("s2", OUTRO, "sem marca")
check("a Alia leu o mapa: o especialista sem pacote nao herda", varre("s2", f"{OUTRO}:9").get("acao") == "avisa")
check("recibo de um tipo nao vale para outro tipo (mesma sessao)", varre(SESS, f"{OUTRO}:2").get("acao") == "avisa")
check("recibo de uma sessao nao vale em outra", varre("s3", f"{ESP}:1").get("acao") == "avisa")

# --- negativo: pacote adulterado ou de outro Client nao gera recibo
p = os.path.join(pacote._dir(), pk["hash"] + ".json")
d = json.load(open(p, encoding="utf-8"))
d["mapa"]["fatias"][0]["conteudo"] = "adulterado"
json.dump(d, open(p, "w", encoding="utf-8"))
delega("s4", ESP, f"x {pk['marca']}")
check("pacote adulterado: pacote_invalido e sem recibo", any(e.get("session_id") == "s4" for e in eventos("pacote_invalido"))
      and varre("s4", f"{ESP}:1").get("acao") == "avisa")
delega("s5", "outro-dev", f"x {pk['marca']}")
check("marca de pacote de outro Client: pacote_invalido", any(e.get("session_id") == "s5" for e in eventos("pacote_invalido")))

# --- prova pelo negativo: quebrando o recibo a busca volta a avisar
orig_tr = pacote.tem_recibo
d["mapa"]["fatias"][0]["conteudo"] = pk["mapa"]["fatias"][0]["conteudo"]
json.dump(d, open(p, "w", encoding="utf-8"))
delega("s6", ESP, f"x {pk['marca']}")
pacote.tem_recibo = lambda *a, **k: None
check("negativo: sem a leitura do recibo a liberacao some (a prova depende dela)", varre("s6", f"{ESP}:1").get("acao") == "avisa")
pacote.tem_recibo = orig_tr
check("negativo: restaurado, libera", varre("s6", f"{ESP}:2").get("acao") == "libera")

# --- teto global
def ag(sessao, ator):
    return {"session_id": sessao, "tool_name": "Agent", "_ator": ator}


os.environ["ALIA_ORCAMENTO_SESSAO"] = "1000000000"  # so o disjuntor (100) esta em prova aqui, sem Stop as reservas somariam
res = [disp._subagent_cap_check(ag("s7", f"dev:a{i // 10}")) for i in range(disp.DISJUNTOR_SUBAGENTES + 1)]
check("disjuntor: atores diferentes somam e o 101o da sessao e negado", all(x is None for x in res[:-1]) and res[-1] is not None
      and "disjuntor" in json.dumps(res[-1]))
check("disjuntor: outra sessao tem o proprio", disp._subagent_cap_check(ag("s8", "dev:z")) is None)

print("FALHAS:" if FAILS else "OK: todas as provas da F3 passaram", FAILS if FAILS else "")
sys.exit(1 if FAILS else 0)
