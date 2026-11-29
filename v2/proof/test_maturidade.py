# -*- coding: utf-8 -*-
"""Prova (TASK-1144, E2): maturidade.py calcula o nivel rodando a prova. Fixtures temporarias, sem rede.
Casos a-h do desenho; cada regra se prova pelo negativo (quebrar a regra em lib/maturidade.py faz o caso
FALHAR). Sai 1 se falhar."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(V2, "lib"))
import maturidade as M  # noqa: E402
sys.path.insert(0, HERE)
from _aceite_fixture import grava_aceites  # noqa: E402

FAILS = []
PY = sys.executable


def check(nome, cond, det=""):
    print(("PASS " if cond else "FAIL ") + nome + ((" | " + det) if (det and not cond) else ""))
    if not cond:
        FAILS.append(nome)


def escreve(p, txt):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(txt)


def jw(p, obj):
    escreve(p, json.dumps(obj))


# runners de mentira via echo (portavel e rapido: sem subir python a cada prova)
SAIDAS = {"ok.py": "Ran 3 tests in 0.001s OK", "zero.py": "Ran 0 tests in 0.000s OK",
          "falha.py": "Ran 3 tests FAILED (failures=1)"}


def teste(script):
    return {"tipo": "teste", "cmd": f'echo "{SAIDAS[script]}"'}


def fixture(tmp, partes, blocos_ok=True, dispensa=True):
    """Studio minimo: client x com codePath, agente dono, scripts de prova e registro."""
    root = os.path.join(tmp, "studio")
    code = os.path.join(root, "codigo")
    os.makedirs(code, exist_ok=True)
    escreve(os.path.join(root, "clients", "x", "client.md"), f"# x\n- **codePath:** `{code}`\n")
    escreve(os.path.join(root, "clients", "x", "squad", "agents", "ephemeris.yaml"), "id: ephemeris\n")
    # dispensa=True: os 7 blocos dispensados COM aceite (zero processos); False: blocos com prova real
    blocos = ({b: {"dispensado": True, "motivo": "fixture"} for b in M.BLOCOS} if dispensa
              else {b: {"prova": teste("ok.py")} for b in M.BLOCOS})
    jw(os.path.join(root, "clients", "x", "docs", "maturidade.json"), {"partes": partes, "blocos": blocos})
    if dispensa:
        grava_aceites(root, "x", [("dispensa_bloco", b) for b in M.BLOCOS])
    return root


def parte(pid, provas, bloqueia=True, exigido=None, dono="ephemeris"):
    d = {"id": pid, "dono": dono, "bloqueia": bloqueia, "provas": provas}
    if exigido is not None:
        d["exigido"] = exigido
    return d


VERDE = {"1": teste("ok.py"), "2": teste("ok.py"), "3": teste("ok.py"), "4": teste("ok.py")}


def docs(root, nome):
    return os.path.join(root, "clients", "x", "docs", nome)


def aceite(root, *itens):
    grava_aceites(root, "x", list(itens))


tmp = tempfile.mkdtemp(prefix="alia-v2-maturidade-")
try:
    # (h) tudo verde sai 0, nivel 4, e check le a medida gravada
    r0 = fixture(os.path.join(tmp, "h"), [parte("a", VERDE), parte("b", VERDE)], dispensa=False)
    r = M.avaliar_client(r0, "x")
    check("h: tudo verde sai 0 com nivel 4/4", r["exit"] == 0 and r["resultado"]["nivel_produto"] == 4, r["linha"])
    check("h: linha OK curta", r["linha"].startswith("OK x: 4/4"), r["linha"])
    check("h: --check le a medida gravada e sai 0", M.avaliar_client(r0, "x", check=True)["exit"] == 0)

    # (g) JSON gravado so tem chaves permitidas (e nada de texto livre/URL/host)
    med = json.load(open(docs(r0, M.ARQ_MEDIDA), encoding="utf-8"))
    ok_g = (set(med) <= set(M.CAMPOS_RAIZ) and all(set(p) <= set(M.CAMPOS_PARTE) for p in med["partes"])
            and all(set(pr) <= set(M.CAMPOS_PROVA) for p in med["partes"] for pr in p["provas"])
            and all(pr["veredito"] in M.VEREDITOS_PROVA for p in med["partes"] for pr in p["provas"]))
    txt = open(docs(r0, M.ARQ_MEDIDA), encoding="utf-8").read()
    check("g: JSON gravado so tem chaves da lista fechada", ok_g)
    check("g: JSON nao leva cmd, url, host nem caminho", "ok.py" not in txt and "http" not in txt and "codigo" not in txt)
    leaked = M.so_campos_fechados({"partes": [{"parte": "p", "provas": [{"nivel": 1, "veredito": "passou", "cmd": "SEGREDO",
                                                                        "texto": "livre"}], "x": 1}], "host": "h"})
    check("g: filtro descarta chave desconhecida (host, cmd, texto)", "SEGREDO" not in json.dumps(leaked) and "host" not in leaked)

    # (a) 2 partes bloqueantes abaixo do exigido: exit 1 e conta 2
    r1 = fixture(os.path.join(tmp, "a"), [parte("a", {"1": teste("ok.py")}, exigido=2),
                                          parte("b", {"1": teste("ok.py")}, exigido=2), parte("c", VERDE)])
    r = M.avaliar_client(r1, "x")
    check("a: 2 partes abaixo do exigido sai 1 e conta 2", r["exit"] == 1 and r["resultado"]["bloqueiam"] == 2, r["linha"])
    check("a: linha de bloqueio no formato", r["linha"].startswith("[PRODUTO COM BLOQUEIO] x: 1/4 | pior: ")
          and "| 2 bloqueiam | medido " in r["linha"] and r["linha"].endswith("aceite CEO: não"), r["linha"])

    # (b) teste com exit 0 e 0 testes nao sobe nivel; teste que falha tambem nao
    r2 = fixture(os.path.join(tmp, "b"), [parte("a", {"1": teste("zero.py")}, exigido=1)])
    r = M.avaliar_client(r2, "x")
    check("b: exit 0 com 0 testes NAO sobe nivel (parte fica 0, bloqueia)",
          r["exit"] == 1 and r["resultado"]["partes"][0]["nivel"] == 0, r["linha"])
    r2f = fixture(os.path.join(tmp, "b2"), [parte("a", {"1": teste("falha.py")}, exigido=1)])
    check("b: teste que falha nao sobe nivel", M.avaliar_client(r2f, "x")["resultado"]["partes"][0]["nivel"] == 0)

    # (c) parte bloqueante apagada sem aceite sai 2 (com aceite passa)
    r3 = fixture(os.path.join(tmp, "c"), [parte("a", VERDE), parte("b", VERDE)])
    M.avaliar_client(r3, "x")  # grava a base com 2 bloqueantes
    jw(docs(r3, "maturidade.json"), {"partes": [parte("a", VERDE)], "blocos": {b: {"dispensado": True, "motivo": "fixture"} for b in M.BLOCOS}})
    r = M.avaliar_client(r3, "x")
    check("c: parte bloqueante apagada sem aceite sai 2", r["exit"] == 2, r["linha"])
    aceite(r3, ("mudanca_bloqueio", "b"), *[("dispensa_bloco", b) for b in M.BLOCOS])
    check("c: com aceite da mudanca a remocao passa", M.avaliar_client(r3, "x")["exit"] == 0)

    # (c2) numero de partes cai sem aceite: 3 -> 2 partes bloqueantes sem aceite sai 2; com aceite da removida passa
    r3b = fixture(os.path.join(tmp, "c2"), [parte("a", VERDE), parte("b", VERDE), parte("c", VERDE)])
    M.avaliar_client(r3b, "x")
    jw(docs(r3b, "maturidade.json"), {"partes": [parte("a", VERDE), parte("b", VERDE)],
                                      "blocos": {b: {"dispensado": True, "motivo": "fixture"} for b in M.BLOCOS}})
    r = M.avaliar_client(r3b, "x")
    check("c2: numero de partes bloqueantes cai de 3 para 2 sem aceite sai 2", r["exit"] == 2, r["linha"])
    aceite(r3b, ("mudanca_bloqueio", "c"), *[("dispensa_bloco", b) for b in M.BLOCOS])
    check("c2: com aceite da parte removida a queda passa", M.avaliar_client(r3b, "x")["exit"] == 0)

    # (d) bloqueia true->false sem aceite sai 2; exigido que baixa tambem
    r4 = fixture(os.path.join(tmp, "d"), [parte("a", VERDE), parte("b", VERDE)])
    M.avaliar_client(r4, "x")
    bl = {b: {"dispensado": True, "motivo": "fixture"} for b in M.BLOCOS}
    jw(docs(r4, "maturidade.json"), {"partes": [parte("a", VERDE), parte("b", VERDE, bloqueia=False)], "blocos": bl})
    r = M.avaliar_client(r4, "x")
    check("d: bloqueia true->false sem aceite sai 2", r["exit"] == 2, r["linha"])
    jw(docs(r4, "maturidade.json"), {"partes": [parte("a", VERDE), parte("b", VERDE, exigido=3)], "blocos": bl})
    check("d: exigido que baixa sem aceite sai 2", M.avaliar_client(r4, "x")["exit"] == 2)

    # (e) dono inexistente sai 2
    r5 = fixture(os.path.join(tmp, "e"), [parte("a", VERDE, dono="fantasma")])
    r = M.avaliar_client(r5, "x")
    check("e: dono inexistente em squad/agents sai 2", r["exit"] == 2 and "dono inexistente" in r["linha"], r["linha"])

    # (f) dispensa de bloco sem aceite e ignorada; com aceite vale
    r6 = fixture(os.path.join(tmp, "f"), [parte("a", {"1": teste("ok.py")}, exigido=1)], dispensa=False)
    reg = json.load(open(docs(r6, "maturidade.json"), encoding="utf-8"))
    reg["blocos"]["b3"] = {"dispensado": True, "motivo": "sem banco"}  # sem prova, so dispensa
    jw(docs(r6, "maturidade.json"), reg)
    r = M.avaliar_client(r6, "x")
    check("f: dispensa de bloco sem aceite e ignorada (bloco sem prova = PROVA INEXECUTAVEL, exit 3, continua exigido)",
          r["exit"] == 3 and r["resultado"]["bloqueiam"] >= 1, r["linha"])
    aceite(r6, ("dispensa_bloco", "b3"))
    r = M.avaliar_client(r6, "x")
    check("f: com aceite escrito a dispensa vale (exit 0)", r["exit"] == 0, r["linha"])

    # extras: tipo inexecutavel = exit 3; medicao ausente = 2; SEM_CODIGO = 0; CLI de ponta a ponta
    r7 = fixture(os.path.join(tmp, "i"), [parte("a", {"1": teste("ok.py"), "2": {"tipo": "banco_distinto"}})])
    check("prova inexecutavel (tipo de banco) sai 3", M.avaliar_client(r7, "x")["exit"] == 3)
    r8 = fixture(os.path.join(tmp, "j"), [parte("a", VERDE)])
    check("--check sem medicao sai 2", M.avaliar_client(r8, "x", check=True)["exit"] == 2)
    escreve(os.path.join(r8, "clients", "y", "client.md"), "# y\n")
    check("Client sem codePath e SEM_CODIGO exit 0", M.avaliar_client(r8, "y")["exit"] == 0)
    proc = subprocess.run([PY, os.path.join(V2, "bin", "prontidao.py"), "--client", "x", "--studio-root", r8, "--json"],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    check("CLI --json sai 0 e imprime 1 objeto JSON", proc.returncode == 0 and json.loads(proc.stdout)["exit"] == 0,
          proc.stderr.decode("utf-8", "replace")[-200:])
finally:
    shutil.rmtree(tmp, ignore_errors=True)

if FAILS:
    print(f"{len(FAILS)} FALHA(S)")
    sys.exit(1)
print("maturidade: todas as provas passaram")
