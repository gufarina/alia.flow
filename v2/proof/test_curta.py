# -*- coding: utf-8 -*-
"""Provas da faixa curta (L95): `alia task curta`. Sandbox em tempdir, nunca toca o studio real.
Uso: python test_curta.py  (sai 1 se algo falhar)
"""
from __future__ import annotations

import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.dirname(HERE)
TMP = tempfile.mkdtemp(prefix="alia-curta-")
os.environ["CLAUDE_PROJECT_DIR"] = TMP
for _k in ("ALIA_LEDGER_PATH", "ALIA_STATE_PATH", "ALIA_GRAPH_GATE_OFF", "ALIA_FASE_MODO"):
    os.environ.pop(_k, None)
os.environ["ALIA_CURRENT_TASK_PATH"] = os.path.join(TMP, ".alia-current-task.json")
for _d in ("flow", "lib", "bin"):
    sys.path.insert(0, os.path.join(V2, _d))
import alia  # noqa: E402
import curta  # noqa: E402
import ledger  # noqa: E402
import paths  # noqa: E402

FAILS: list[str] = []


def check(nome: str, cond: bool) -> None:
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FAILS.append(nome)


LED, STATE = paths.ledger_path(), paths.state_path()
check("sandbox: ledger e state no tempdir", all(os.path.abspath(p).startswith(os.path.abspath(TMP)) for p in (LED, STATE)))
os.makedirs(os.path.dirname(STATE), exist_ok=True)
with open(STATE, "w", encoding="utf-8") as fh:
    json.dump({"clients": [{"id": "acme", "projects": ["p"]}], "tasks": []}, fh)
os.makedirs(os.path.join(TMP, "clients", "acme"), exist_ok=True)

NOTAS = os.path.join(TMP, "notas.md")
ORIG = "# Notas\nlinha um\nlinha dois\nfim\n"
TXT = os.path.join(TMP, "novo.txt")
LICAO = "texto pequeno passa pela faixa curta com conferencia mecanica"


def grava(p, s):
    with open(p, "w", encoding="utf-8", newline="") as fh:
        fh.write(s)


def le(p):
    with open(p, "r", encoding="utf-8", newline="") as fh:
        return fh.read()


def estado():
    with open(STATE, "r", encoding="utf-8") as fh:
        return json.load(fh)["tasks"]


def rodar(arquivo=NOTAS, ancora=("--depois-de", "linha um"), texto="inserido\n", extra=()):
    grava(TXT, texto)
    return alia.run(["--state", STATE, "--ledger", LED, "task", "curta", "--client", "acme", "--project", "p",
                     "--arquivo", arquivo, *ancora, "--texto-arquivo", TXT, "--motivo", "registrar nota ditada",
                     "--licao", LICAO, *extra])


def recusa(nome, rc, regra, arquivo=NOTAS, antes=None):
    ok = rc[0] == 1 and rc[1].get("regra") == regra and (antes is None or le(arquivo) == antes) and not estado()
    check(nome, ok)


# --- caminho feliz
grava(NOTAS, ORIG)
rc, r = rodar()
t = estado()[0] if estado() else {}
check("feliz: aplica, fecha PASS e a Task fica done em modo curta",
      rc == 0 and r.get("ok") and t.get("status") == "done" and t.get("faixa") == "curta" and t.get("modo") != "curta" and t.get("evidencia_veredito") == "curta_mecanica")
check("feliz: texto entra logo depois da ancora e o resto fica igual", le(NOTAS) == "# Notas\nlinha um\ninserido\nlinha dois\nfim\n")
ev = [e for e in ledger.read_events(LED) if e.get("event") == "curta_veredito"]
check("feliz: ledger leva veredito com ator script:curta e hashes antes/depois",
      len(ev) == 1 and ev[0]["ator"] == "script:curta" and ev[0]["hash_antes"] != ev[0]["hash_depois"] and ev[0]["veredito"] == "PASS")
# troca
rc, r = rodar(ancora=("--troca", "linha dois"), texto="LINHA 2")
check("troca: substitui o trecho unico", rc == 0 and le(NOTAS) == "# Notas\nlinha um\ninserido\nLINHA 2\nfim\n")
# CRLF preservado
grava(NOTAS, "a\r\nb\r\n")
rc, r = rodar(ancora=("--depois-de", "a"), texto="x")
check("crlf: preserva as quebras do arquivo", rc == 0 and le(NOTAS) == "a\r\nx\r\nb\r\n")

# --- recusas (arquivo e state intactos)
def zera():
    with open(STATE, "w", encoding="utf-8") as fh:
        json.dump({"clients": [{"id": "acme", "projects": ["p"]}], "tasks": []}, fh)
    grava(NOTAS, ORIG)


zera()
recusa("recusa: arquivo inexistente", rodar(arquivo=os.path.join(TMP, "nao.md")), "arquivo_inexistente")
cod = os.path.join(TMP, "x.py")
grava(cod, "a = 1\n")
recusa("recusa: extensao de codigo", rodar(arquivo=cod), "curta_so_texto", cod, "a = 1\n")
recusa("recusa: ancora que nao aparece", rodar(ancora=("--depois-de", "nao existe")), "ancora_nao_unica", NOTAS, ORIG)
grava(NOTAS, "x\nx\n")
recusa("recusa: ancora que aparece 2 vezes", rodar(ancora=("--depois-de", "x")), "ancora_nao_unica", NOTAS, "x\nx\n")
zera()
recusa("recusa: texto com mais de 20 linhas", rodar(texto="\n".join(f"l{i}" for i in range(21))), "texto_longo", NOTAS, ORIG)
kern = os.path.join(TMP, "AGENTS.md")
grava(kern, "# k\nlinha um\n")
recusa("recusa: caminho de kernel (AGENTS.md)", rodar(arquivo=kern), "kernel_protegido", kern, "# k\nlinha um\n")
bad = alia.run(["--state", STATE, "--ledger", LED, "task", "curta", "--client", "zzz", "--project", "p", "--arquivo", NOTAS,
                "--depois-de", "linha um", "--texto-arquivo", TXT, "--motivo", "m", "--licao", LICAO])
check("recusa: client invalido (validacao do open) sem tocar o arquivo", bad[0] == 1 and le(NOTAS) == ORIG and not estado())
veredito = alia.run(["--state", STATE, "--ledger", LED, "task", "curta", "--client", "acme", "--project", "p", "--arquivo", NOTAS,
                     "--depois-de", "linha um", "--texto-arquivo", TXT, "--motivo", "m", "--licao", LICAO, "--veredito", "PASS"])
check("sem --veredito: o comando nao aceita veredito da sessao", veredito[0] == 1 and veredito[1].get("regra") == "uso_invalido" and le(NOTAS) == ORIG)

# --- conferencia que falha restaura o original
_orig_conferir = curta.conferir
curta.conferir = lambda *a, **k: "falha simulada"
zera()
rc, r = rodar()
curta.conferir = _orig_conferir
check("conferencia falha: restaura o arquivo, sai 1 e a Task nao fica done",
      rc == 1 and r.get("regra") == "conferencia_falhou" and le(NOTAS) == ORIG and all(x.get("status") != "done" for x in estado()))

# --- aplicacao errada de verdade e pega pela conferencia real
check("conferir real: texto fora do lugar e reprovado", curta.conferir(ORIG, ORIG + "inserido", "linha um", "inserido\n", "depois_de") is not None)
check("conferir real: alteracao alheia ao trecho e reprovada",
      curta.conferir(ORIG, "# Notas\nlinha um\ninserido\nlinha DOIS\nfim\n", "linha um", "inserido\n", "depois_de") is not None)

# --- o curta nao fecha Task de modo normal
import task as task_cli  # noqa: E402
zera()
with open(STATE, "w", encoding="utf-8") as fh:
    json.dump({"clients": [{"id": "acme", "projects": ["p"]}], "tasks": [
        {"id": "TASK-N1", "client": "acme", "project": "p", "title": "t", "paths": "p", "consumidor": "c", "destino": "interno",
         "exemplo_falha": "e", "type": "construcao", "status": "open", "modo": "direto"}]}, fh)
import hashlib as _h
ledger.append_event(LED, {"event": "curta_veredito", "task_id": "TASK-N1", "veredito": "PASS", "ator": "script:curta",
                          "arquivo": NOTAS, "hash_depois": _h.sha256(open(NOTAS, "rb").read()).hexdigest()})
rc, r = alia.run(["--state", STATE, "--ledger", LED, "task", "close", "--id", "TASK-N1", "--artifact", NOTAS,
                  "--veredito", "PASS", "--licao", LICAO])
check("close normal: evento curta_veredito NAO vale para Task fora do modo curta", rc == 1 and estado()[0]["status"] == "open")

# --- revisao: lista branca, teto da troca, faixa propria, hash, ator, kernel publico, desfeito
import hashlib  # noqa: E402
import importlib.util  # noqa: E402
zera()
for ext in (".json", ".html", ".csv", ""):
    arq = os.path.join(TMP, "dado" + ext)
    grava(arq, "linha um\n")
    recusa(f"lista branca: extensao {ext or '(sem)'} recusada", rodar(arquivo=arq), "curta_so_texto", arq, "linha um\n")
grava(NOTAS, "\n".join(f"l{i}" for i in range(25)) + "\nfim\n")
longa = "\n".join(f"l{i}" for i in range(25))
recusa("troca: trecho de mais de 20 linhas recusado", rodar(ancora=("--troca", longa), texto="x"), "troca_longa", NOTAS, le(NOTAS))
zera()
rc, r = rodar()
t = estado()[0]
check("faixa: o open classifica o risco (modo nao e sobrescrito) e a faixa vai em campo proprio",
      t.get("faixa") == "curta" and t.get("modo") in ("direto", "gateway"))
check("faixa: o evento faixa_marcada fica no ledger", any(e.get("event") == "faixa_marcada" and e.get("task_id") == t["id"] for e in ledger.read_events(LED)))
check("ator: ATOR_CORRENTE restaurado depois do comando", ledger.ATOR_CORRENTE == "desconhecido")
spec = importlib.util.spec_from_file_location("dispatch_t", os.path.join(V2, "hooks", "dispatch.py"))
dmod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dmod)
check("kernel: dispatch expoe is_kernel_path publico e nega o kernel da raiz do studio",
      dmod.is_kernel_path(os.path.join(TMP, "AGENTS.md"), TMP) and not dmod.is_kernel_path(os.path.join(TMP, "notas.md"), TMP))


def tarefa_faixa(i):
    return {"id": i, "client": "acme", "project": "p", "title": "t", "paths": "p", "consumidor": "c", "destino": "interno",
            "exemplo_falha": "e", "type": "construcao", "status": "open", "modo": "direto", "faixa": "curta"}


def fecha_com(i, arquivo, hash_depois, desfeito=False):
    with open(STATE, "w", encoding="utf-8") as fh:
        json.dump({"clients": [{"id": "acme", "projects": ["p"]}], "tasks": [tarefa_faixa(i)]}, fh)
    ledger.append_event(LED, {"event": "curta_veredito", "task_id": i, "veredito": "PASS", "ator": "script:curta",
                              "arquivo": arquivo, "hash_depois": hash_depois})
    if desfeito:
        ledger.append_event(LED, {"event": "curta_desfeito", "task_id": i, "ator": "script:curta"})
    return alia.run(["--state", STATE, "--ledger", LED, "task", "close", "--id", i, "--artifact", NOTAS, "--veredito", "PASS", "--licao", LICAO])


grava(NOTAS, "conteudo atual\n")
sha = hashlib.sha256(le(NOTAS).encode("utf-8")).hexdigest()
rc, r = fecha_com("TASK-H1", NOTAS, "0" * 64)
check("hash: hash_depois que nao bate com o arquivo atual nao vale", rc == 1 and estado()[0]["status"] == "open")
rc, r = fecha_com("TASK-H2", os.path.join(TMP, "sumiu.md"), sha)
check("hash: evento sem arquivo correspondente nao vale", rc == 1 and estado()[0]["status"] == "open")
rc, r = fecha_com("TASK-H3", NOTAS, sha)
check("hash: hash que bate (faixa curta) vale para o close", rc == 0 and estado()[0]["evidencia_veredito"] == "curta_mecanica")
rc, r = fecha_com("TASK-H4", NOTAS, sha, desfeito=True)
check("desfeito: curta_desfeito posterior ao veredito anula a evidencia", rc == 1 and estado()[0]["status"] == "open")

# close que falha depois do veredito: grava curta_desfeito com o mesmo task_id
zera()
_orig_close = task_cli.cmd_close
task_cli.cmd_close = lambda a: {"ok": False, "regra": "close_simulado", "error": "falha simulada"}
rc, r = rodar()
task_cli.cmd_close = _orig_close
tid_f = r.get("task")
check("close falha: arquivo restaurado e ator restaurado", rc == 1 and le(NOTAS) == ORIG and ledger.ATOR_CORRENTE == "desconhecido")
check("close falha: evento curta_desfeito com o mesmo task_id do PASS orfao",
      any(e.get("event") == "curta_desfeito" and e.get("task_id") == tid_f for e in ledger.read_events(LED))
      and any(e.get("event") == "curta_veredito" and e.get("task_id") == tid_f for e in ledger.read_events(LED)))

print("\n" + ("TUDO PASSOU" if not FAILS else f"{len(FAILS)} FALHA(S): {FAILS}"))
raise SystemExit(1 if FAILS else 0)
