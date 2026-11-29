# -*- coding: utf-8 -*-
"""Prova (TASK-1144, E7a): executores de banco e isolamento (blocos 3 e 4), bloco 7, aviso de abertura (L4) e
gate de fechamento de Task (L1). TUDO em processo: adaptador de banco FALSO (a ponte real psycopg nao e da stdlib
e nao e exercitada aqui), fixtures em disco temporario, nenhum subprocesso. Cada regra tem o negativo no
desenho: quebrar a regra em lib/prontidao_blocos.py, lib/maturidade.py, hooks/dispatch.py ou bin/task.py
faz o caso FALHAR. Sai 1 se falhar."""
from __future__ import annotations

import argparse
import contextlib
import importlib.util
import io
import json
import os
import sys
import tempfile
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(V2, "lib"))
sys.path.insert(0, HERE)
import maturidade as M  # noqa: E402
import prontidao_blocos as PB  # noqa: E402
from _aceite_fixture import grava_aceites  # noqa: E402

FAILS = []
SEGREDO = "postgres://papel_ro:SENHA-SECRETA-9X@db.projetoabc123.supabase.co:5432/postgres"
HOST = "projetoabc123"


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


class Falso:
    """Adaptador falso. dados[cred] = {sql: linhas}; `explode` levanta erro bruto carregando segredo e host."""

    def __init__(self, dados, explode=False):
        self.dados, self.explode, self.chamadas = dados, explode, 0

    def consultar(self, cred, sql):
        self.chamadas += 1
        if self.explode:
            raise RuntimeError(f'FATAL: password authentication failed for "{cred}" host {HOST}')
        return self.dados[cred][sql]


def banco(identidade, marcador, escrita=0, sem_rls=0, politica=0):
    return {PB.SQL_ESCRITA: [(escrita,)], PB.SQL_IDENTIDADE: [identidade], PB.SQL_CANARIO: [(marcador,)],
            PB.SQL_SEM_RLS: [(sem_rls,)], PB.SQL_POLITICA_TRUE: [(politica,)]}


ENV = {"X_PRONTIDAO_RO_PROD": "cred-prod", "X_PRONTIDAO_RO_PREVIEW": "cred-prev"}
PROVA_B3 = {"tipo": "banco", "env_prod": "X_PRONTIDAO_RO_PROD", "env_preview": "X_PRONTIDAO_RO_PREVIEW"}
PROVA_B4 = {"tipo": "isolamento", "env_prod": "X_PRONTIDAO_RO_PROD"}


def studio(tmp, blocos_extra=None, partes=None):
    root = os.path.join(tmp, "studio")
    code = os.path.join(root, "codigo")
    os.makedirs(code, exist_ok=True)
    escreve(os.path.join(root, "clients", "x", "client.md"), f"# x\n- **codePath:** `{code}`\n")
    for ag in ("ephemeris", "zodiac"):
        escreve(os.path.join(root, "clients", "x", "squad", "agents", ag + ".yaml"), f"id: {ag}\n")
    outros = ("b1", "b2", "b5", "b6", "b7")
    blocos = {b: {"dispensado": True, "motivo": "fixture"} for b in outros}
    blocos.update(blocos_extra or {})
    partes = partes or [{"id": "a", "dono": "ephemeris", "bloqueia": True, "exigido": 0, "provas": {}}]
    jw(os.path.join(root, "clients", "x", "docs", "maturidade.json"), {"partes": partes, "blocos": blocos})
    grava_aceites(root, "x", [("dispensa_bloco", b) for b in outros if blocos[b].get("dispensado")])
    return root


def med(root):
    return json.load(open(os.path.join(root, "clients", "x", "docs", ".maturidade-medida.json"), encoding="utf-8"))


def bloco(r, bid):
    return next(p for p in r["partes"] if p["parte"] == "bloco-" + bid)


def usa(adaptador):
    PB.ADAPTADOR = adaptador
    for k, v in ENV.items():
        os.environ[k] = v


OK_PROD, OK_PREV = banco(("producao", "111"), "canario-prod"), banco(("preview", "222"), "canario-prev")
BOM = {"cred-prod": OK_PROD, "cred-prev": OK_PREV}

with tempfile.TemporaryDirectory() as tmp:
    # --- 1. credencial com escrita: exit 3 CREDENCIAL COM ESCRITA (medindo e no --check)
    usa(Falso({"cred-prod": banco(("p", "1"), "a", escrita=3), "cred-prev": OK_PREV}))
    r1 = studio(os.path.join(tmp, "1"), {"b3": {"prova": PROVA_B3}})
    r = M.avaliar_client(r1, "x")
    check("1a papel com escrita: exit 3 e veredito CREDENCIAL COM ESCRITA",
          r["exit"] == 3 and r["veredito"] == "CREDENCIAL COM ESCRITA", r["linha"])
    check("1a o bloco 3 nao passa", bloco(med(r1), "b3")["nivel"] == 0)
    usa(Falso(BOM))
    M.avaliar_client(r1, "x")  # medida limpa gravada
    r = M.avaliar_client(r1, "x", check=True)
    check("1b --check com credencial limpa nao acusa escrita", r["veredito"] != "CREDENCIAL COM ESCRITA", r["linha"])
    usa(Falso({"cred-prod": banco(("p", "1"), "a", escrita=1), "cred-prev": OK_PREV}))
    r = M.avaliar_client(r1, "x", check=True)
    check("1c --check: papel com escrita sondado de novo = exit 3 CREDENCIAL COM ESCRITA",
          r["exit"] == 3 and r["veredito"] == "CREDENCIAL COM ESCRITA", r["linha"])

    # --- 2. bloco 3: identidade do banco, nunca so host
    usa(Falso(BOM))
    ok = PB.exec_banco(PROVA_B3, "", ENV, Falso(BOM))
    check("2a bancos com identidade e canario distintos passam", ok["ok"] and ok["bancos_distintos"] is True)
    igual = {"cred-prod": banco(("postgres", "777"), "m1"), "cred-prev": banco(("postgres", "777"), "m2")}
    r = PB.exec_banco(PROVA_B3, "", ENV, Falso(igual))
    check("2b dois hosts, MESMA identidade de banco: reprova o bloco 3", not r["ok"] and r["bancos_distintos"] is False)
    mesmo_canario = {"cred-prod": banco(("a", "1"), "mesmo"), "cred-prev": banco(("b", "2"), "mesmo")}
    check("2c identidade diferente mas canario igual: reprova", not PB.exec_banco(PROVA_B3, "", ENV, Falso(mesmo_canario))["ok"])
    sem_canario = {"cred-prod": banco(("a", "1"), None), "cred-prev": banco(("b", "2"), "x")}
    check("2d sem canario num dos lados: nao passa", not PB.exec_banco(PROVA_B3, "", ENV, Falso(sem_canario))["ok"])
    ref = dict(PROVA_B3, ref_prod="refA", ref_preview="refA")
    check("2e project_ref igual nos dois ambientes: reprova mesmo com bancos distintos",
          not PB.exec_banco(ref, "", ENV, Falso(BOM))["ok"])
    try:
        PB.exec_banco(PROVA_B3, "", {}, Falso(BOM))
        sem = None
    except PB.ErroProva as e:
        sem = e.args[0]
    check("2f sem credencial: ErroProva sem_credencial (exit 3), nunca passa", sem == "sem_credencial")
    for k in ENV:
        os.environ.pop(k, None)
    r = M.avaliar_client(studio(os.path.join(tmp, "2"), {"b3": {"prova": PROVA_B3}}), "x")
    check("2g sem variavel do cofre: medidor sai 3 PROVA INEXECUTAVEL", r["exit"] == 3 and r["veredito"] == "PROVA INEXECUTAVEL", r["linha"])

    # --- 3. bloco 4: RLS e politica true; depende do bloco 3
    ok4 = PB.exec_isolamento(PROVA_B4, "", ENV, Falso(BOM))
    check("3a tudo com RLS e sem politica true: passa", ok4["ok"] and ok4["tabelas_sem_rls"] == 0)
    sem_rls = {"cred-prod": banco(("a", "1"), "m", sem_rls=2), "cred-prev": OK_PREV}
    r = PB.exec_isolamento(PROVA_B4, "", ENV, Falso(sem_rls))
    check("3b tabela sem RLS reprova o bloco 4", not r["ok"] and r["tabelas_sem_rls"] == 2)
    perm = {"cred-prod": banco(("a", "1"), "m", politica=1), "cred-prev": OK_PREV}
    check("3c politica com predicado true em tabela com dono reprova", not PB.exec_isolamento(PROVA_B4, "", ENV, Falso(perm))["ok"])
    usa(Falso(BOM))
    ra = studio(os.path.join(tmp, "3"), {"b3": {"prova": PROVA_B3}, "b4": {"prova": PROVA_B4}})
    r = M.avaliar_client(ra, "x")
    m = med(ra)
    check("3d b3 e b4 verdes: ambos nivel 4", bloco(m, "b3")["nivel"] == 4 and bloco(m, "b4")["nivel"] == 4, r["linha"])
    f = Falso(BOM)
    b4 = M.medir_bloco("b4", {"b4": {"prova": PROVA_B4}}, [], "", {"b3": {"nivel": 0}})
    PB.ADAPTADOR = f
    check("3e bloco 4 sem bloco 3 passando NAO passa (e nem consulta o banco)",
          b4["nivel"] == 0 and b4["provas"][0]["codigo"] == "depende_bloco_3" and f.chamadas == 0)
    usa(Falso({"cred-prod": banco(("a", "1"), "m"), "cred-prev": banco(("a", "1"), "m")}))
    rb = studio(os.path.join(tmp, "3b"), {"b3": {"prova": PROVA_B3}, "b4": {"prova": PROVA_B4}})
    M.avaliar_client(rb, "x")
    mb = med(rb)
    check("3f medindo: b3 reprovado arrasta o b4 (depende_bloco_3)",
          bloco(mb, "b3")["nivel"] == 0 and bloco(mb, "b4")["nivel"] == 0
          and bloco(mb, "b4")["provas"][0].get("codigo") == "depende_bloco_3")

    # --- 4. verbos: lista fechada
    check("4a so SELECT: DELETE, INSERT, ;, SELECT INTO fora",
          not any(PB.sql_permitido(q) for q in ("DELETE FROM t", "insert into t values (1)", "SELECT 1; DROP TABLE t",
                                                "SELECT * INTO nova FROM t", "UPDATE t SET a=1")))
    check("4b as consultas reais do medidor estao dentro da lista",
          all(PB.sql_permitido(q) for q in (PB.SQL_ESCRITA, PB.SQL_IDENTIDADE, PB.SQL_CANARIO, PB.SQL_SEM_RLS, PB.SQL_POLITICA_TRUE)))
    try:
        PB._consultar(Falso(BOM), "cred-prod", "DELETE FROM t")
        v = None
    except PB.ErroProva as e:
        v = e.args[0]
    check("4c verbo fora da lista = ErroProva verbo_fora_da_lista (PROVA INEXECUTAVEL)", v == "verbo_fora_da_lista")

    # --- 5. falha forcada nao vaza valor de credencial nem host
    usa(Falso(BOM, explode=True))
    rv = studio(os.path.join(tmp, "5"), {"b3": {"prova": PROVA_B3}, "b4": {"prova": PROVA_B4}})
    os.environ["X_PRONTIDAO_RO_PROD"] = SEGREDO
    r = M.avaliar_client(rv, "x")
    bruto = open(os.path.join(rv, "clients", "x", "docs", ".maturidade-medida.json"), encoding="utf-8").read()
    todo = bruto + r["linha"] + json.dumps(r["resultado"])
    check("5a falha forcada: exit 3", r["exit"] == 3, r["linha"])
    check("5b JSON e linha nao carregam valor de credencial, senha, host nem project_ref",
          not any(x in todo for x in (SEGREDO, "SENHA-SECRETA", HOST, "supabase", "cred-prod", "password")), todo[:300])
    check("5c a prova gravou so o codigo fechado", bloco(med(rv), "b3")["provas"][0].get("codigo") == "erro_consulta")

    # --- 6. blocos 1/2/5/6 sem prova caem em PROVA INEXECUTAVEL; bloco 7 mede rotas e promessas
    usa(Falso(BOM))
    b = M.medir_bloco("b1", {}, [], "")
    check("6a bloco sem prova registrada: inexecutavel prova_ausente, nao passa",
          b["nivel"] == 0 and b["provas"][0]["veredito"] == "inexecutavel" and b["provas"][0]["codigo"] == "prova_ausente")
    ids, niveis = {"a", "b"}, {"a": 4, "b": 2}
    r7 = lambda reg: M.medir_bloco("b7", {"b7": reg}, [], "", {}, ids, niveis)  # noqa: E731
    check("6b rota publica sem parte registrada reprova", r7({"rotas": [{"rota": "/prototipo", "parte": None}]})["nivel"] == 0)
    check("6c rota apontando parte inexistente reprova", r7({"rotas": [{"rota": "/x", "parte": "fantasma"}]})["nivel"] == 0)
    check("6d promessa apontando parte abaixo do nivel 4 reprova",
          r7({"rotas": [{"rota": "/", "parte": "a"}], "promessas": [{"feature": "f", "partes": ["b"]}]})["nivel"] == 0)
    check("6e rotas com parte e promessa em nivel 4 passam",
          r7({"rotas": [{"rota": "/", "parte": "a"}], "promessas": [{"feature": "f", "partes": ["a"]}]})["nivel"] == 4)
    check("6f bloco 7 sem rotas declaradas: sem evidencia, inexecutavel",
          r7({})["provas"][0]["veredito"] == "inexecutavel")

    # --- 7. linha de saida e apoio
    rr = {"nivel_produto": 1, "bloqueiam": 3, "pior_parte": "a", "data": "2026-11-28", "aceite_ceo": False,
          "partes": [{"parte": "a", "nivel": 0, "exigido": 4, "bloqueia": True}, {"parte": "b", "nivel": 0, "exigido": 4, "bloqueia": True},
                     {"parte": "bloco-b3", "nivel": 0, "exigido": 4, "bloqueia": True}]}
    check("7a linha separa partes de blocos", "| 2 partes + 1 blocos bloqueiam |" in M.linha_humana("x", rr), M.linha_humana("x", rr))
    rap = studio(os.path.join(tmp, "7"), partes=[{"id": "a", "dono": "ephemeris", "apoio": ["zodiac"], "bloqueia": True,
                                                  "exigido": 0, "provas": {}}])
    check("7b apoio com agente existente e aceito", M.avaliar_client(rap, "x")["exit"] != 2)
    rap2 = studio(os.path.join(tmp, "7b"), partes=[{"id": "a", "dono": "ephemeris", "apoio": ["fantasma"], "bloqueia": True,
                                                    "exigido": 0, "provas": {}}])
    check("7c apoio com id inexistente: registro invalido (exit 2)", M.avaliar_client(rap2, "x")["exit"] == 2)
    spec = importlib.util.spec_from_file_location("prontidao_cli", os.path.join(V2, "bin", "prontidao.py"))
    cli = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cli)
    buf = io.StringIO()
    argv0 = sys.argv
    sys.argv = ["prontidao.py", "--client", "x", "--claims", "--studio-root", rap]
    with contextlib.redirect_stdout(buf):
        rc = cli.main()
    sys.argv = argv0
    check("7d --claims em Client sem CLAIMS.md diz SEM CLAIMS (nao OK)", rc == 0 and buf.getvalue().startswith("SEM CLAIMS"), buf.getvalue())

    # --- 7e. exit 3 nao esconde os bloqueios reais
    usa(Falso(BOM))
    rx = studio(os.path.join(tmp, "7e"), {"b1": {}},
                partes=[{"id": "a", "dono": "ephemeris", "bloqueia": True, "exigido": 1, "provas": {}}])
    r = M.avaliar_client(rx, "x")
    check("7e parte bloqueante + bloco inexecutavel: exit 3 e a linha traz nivel, pior parte, as duas contagens e as inexecutaveis",
          r["exit"] == 3 and r["linha"].startswith("[PRODUTO COM BLOQUEIO] x: 0/4 | pior: ")
          and "1 partes + 3 blocos bloqueiam | 2 provas inexecutáveis |" in r["linha"], r["linha"])

    # --- 8. aviso de abertura (L4)
    hoje = date.today()

    def medida(root, bloqueiam, dias=0, desde=None):
        p = [{"parte": "a", "nivel": 1 if bloqueiam else 4, "exigido": 4, "bloqueia": True, "provas": []}]
        jw(os.path.join(root, "clients", "x", "docs", ".maturidade-medida.json"),
           {"versao_medidor": "1", "data": (hoje - timedelta(days=dias)).isoformat(), "nivel_produto": 1 if bloqueiam else 4,
            "pior_parte": "a", "bloqueiam": bloqueiam, "aceite_ceo": False, "partes": p})
        reg = {"partes": [{"id": "a", "dono": "ephemeris", "bloqueia": True, "provas": {}, **({"bloqueio_desde": desde} if desde else {})}], "blocos": {}}
        jw(os.path.join(root, "clients", "x", "docs", "maturidade.json"), reg)

    ro = studio(os.path.join(tmp, "8"))
    medida(ro, 1, dias=2, desde=(hoje - timedelta(days=5)).isoformat())
    av = M.aviso_abertura(ro, env={})
    check("8a com bloqueio: aparece [PRODUTO COM BLOQUEIO] com Client e idade", av.startswith("[PRODUTO COM BLOQUEIO] x:") and "medição de 2 dia(s)" in av, av)
    check("8b bloqueio aberto ha mais de 1 dia: alerta", "ALERTA x: a bloqueada há 5 dias" in av, av)
    medida(ro, 0)
    check("8c tudo em dia: silencio", M.aviso_abertura(ro, env={}) == "", M.aviso_abertura(ro, env={}))
    medida(ro, 0, dias=9)
    check("8d medicao velha nao e silencio (NAO MEDIDO)", "NÃO MEDIDO" in M.aviso_abertura(ro, env={}))
    medida(ro, 0)
    pd = M.aviso_abertura(ro, env={M.TOKEN_ENV: "tok"}, fetch=lambda *a: (_ for _ in ()).throw(M.Inexecutavel("x")))
    check("8e com token e provedor mudo: pos_deploy entra no aviso (exit 3)", "PROVA INEXECUTAVEL" in pd, pd)
    os.environ["CLAUDE_PROJECT_DIR"] = ro
    medida(ro, 1, dias=1, desde=hoje.isoformat())
    spec = importlib.util.spec_from_file_location("dispatch_e7", os.path.join(V2, "hooks", "dispatch.py"))
    dsp = importlib.util.module_from_spec(spec)
    sys.modules["dispatch_e7"] = dsp
    spec.loader.exec_module(dsp)
    check("8f o despachante liga o aviso (resposta de _prontidao_bloco com bloqueio)", "[PRODUTO COM BLOQUEIO] x" in dsp._prontidao_bloco())
    fonte = open(os.path.join(V2, "hooks", "dispatch.py"), encoding="utf-8").read()
    check("8g handle_session_start usa _prontidao_bloco no startup/resume",
          "bloco_frescor, _prontidao_bloco()," in fonte)

    # --- 9. fechamento de Task (L1), em processo com apoio stubado
    spec = importlib.util.spec_from_file_location("task_e7", os.path.join(V2, "bin", "task.py"))
    T = importlib.util.module_from_spec(spec)
    sys.modules["task_e7"] = T
    spec.loader.exec_module(T)
    T.task_model.fechar = lambda t, *a, **k: dict(t, status="done", artifact="a", gate_verdict="PASS")
    T.bases_de_artifact = lambda a: []
    T.frescor.recibo_de_fechamento = lambda r, c: {"ok": True, "recibo": None}
    T.espinha.validar_task_nova = lambda *a, **k: []
    T._espelhar = lambda *a, **k: None
    T._licao_para_rsi = lambda *a, **k: None
    T.licoes.registrar = lambda *a, **k: []

    def fecha(root, client):
        st = os.path.join(root, "state.json")
        jw(st, {"tasks": [{"id": "T1", "client": client, "status": "open", "validacao": {"ok": True}}]})
        a = argparse.Namespace(state=st, id="T1", veredito="PASS", artifact="a", root_cause="", criterio_reprovado="",
                               ledger=os.path.join(root, "l.jsonl"), licao="", studio_root=root)
        return T._close(a), json.load(open(st, encoding="utf-8"))["tasks"][0]["status"]

    rf = studio(os.path.join(tmp, "9"))
    os.remove(os.path.join(rf, "clients", "x", "docs", ".maturidade-medida.json")) if os.path.isfile(
        os.path.join(rf, "clients", "x", "docs", ".maturidade-medida.json")) else None
    res, st = fecha(rf, "x")
    check("9a --check exit 2 (nao medido): Task NAO fecha PASS", res.get("ok") is False and res.get("regra") == "prontidao_produto" and st == "open", str(res)[:200])
    medida(rf, 1)
    res, st = fecha(rf, "x")
    check("9b --check exit 1: fecha e a linha [PRODUTO COM BLOQUEIO] entra no resultado",
          res.get("ok") is True and st == "done" and res["produto"][0].startswith("[PRODUTO COM BLOQUEIO] x"), str(res)[:200])
    jw(os.path.join(rf, "clients", "x", "docs", ".maturidade-medida.json"), {"data": "lixo"})
    res, st = fecha(rf, "x")
    check("9c medida ilegivel (exit 2): nao fecha", res.get("ok") is False and st == "open")
    os.remove(os.path.join(rf, "clients", "x", "docs", "maturidade.json"))
    res, st = fecha(rf, "x")
    check("9d Client sem registro: fecha como antes, sem linha de produto", res.get("ok") is True and "produto" not in res and st == "done", str(res)[:200])

print("\n" + (f"{len(FAILS)} FALHA(S): " + "; ".join(FAILS) if FAILS else "TODAS AS PROVAS DO E7a PASSARAM"))
sys.exit(1 if FAILS else 0)
