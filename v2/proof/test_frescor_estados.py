# -*- coding: utf-8 -*-
"""Prova (2.2.2, TASK-1097): frescor.py e o UNICO medidor. Estados do Client (so ativo/arquivado), os DOIS mapas
(documentos e codigo), mapa falso, codePath quebrado, teto de 10 arquivos de codigo, fechamento que refaz e so
fecha em dia (graphify update simulado). Sai 1 se falhar."""
from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
import time
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))
import frescor  # noqa: E402

FAILS = []


def check(nome, cond):
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FAILS.append(nome)


def toca(p, dias=0.0, txt="x"):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(txt)
    t = time.time() - dias * 86400
    os.utime(p, (t, t))


def mapa(pasta_out, dias=0.0, autentico=True):
    """graphify-out: graph.json (+ GRAPH_REPORT.md se autentico), com a data pedida."""
    toca(os.path.join(pasta_out, "graph.json"), dias=dias, txt=json.dumps({"nodes": [{"id": "a"}], "links": []}))
    if autentico:
        toca(os.path.join(pasta_out, "GRAPH_REPORT.md"), dias=dias)


def indexador(raiz, ok=True):
    d = os.path.join(raiz, "scripts")
    os.makedirs(d, exist_ok=True)
    corpo = "param([string]$KnowledgePath)\n" + (
        "Set-Content -LiteralPath (Join-Path $KnowledgePath 'edges.json') -Value '{}'\nexit 0\n" if ok else "exit 1\n")
    with open(os.path.join(d, "kb-index.ps1"), "w", encoding="utf-8") as fh:
        fh.write(corpo)


def cliente(raiz, cid, codigo=None):
    """Client em dia: ficha, mapa de docs autentico e novo, indice. `codigo` = pasta do codebase (ou None)."""
    cd = os.path.join(raiz, "clients", cid)
    kn = os.path.join(cd, "squad", "knowledge")
    ficha = "# " + cid + "\n" + (("\n- **codePath:** " + codigo + "\n") if codigo else "")
    toca(os.path.join(cd, "client.md"), dias=2, txt=ficha)
    toca(os.path.join(kn, "nota.md"), dias=2)
    mapa(os.path.join(kn, "graphify-out"), dias=1)
    toca(os.path.join(kn, "edges.json"), dias=0, txt="{}")
    return cd, kn


def codebase(raiz, nome="code", novos=0, dias_mapa=5, autentico=True):
    """Codebase com graph.json de `dias_mapa` dias atras e `novos` arquivos de codigo mais novos."""
    cb = os.path.join(raiz, nome)
    mapa(os.path.join(cb, "graphify-out"), dias=dias_mapa, autentico=autentico)
    toca(os.path.join(cb, "velho.py"), dias=dias_mapa + 3)
    for i in range(novos):
        toca(os.path.join(cb, "src", f"n{i}.py"), dias=1)
    return cb


def motivos(r):
    return " | ".join(r["motivos"])


d = tempfile.mkdtemp(prefix="alia-frescor-est-")
try:
    # B1: estados
    with open(os.path.join(d, "state.json"), "w", encoding="utf-8") as fh:
        json.dump({"clients": [{"id": "a", "status": "ativo"}, {"id": "b", "status": "active"}, {"id": "c", "status": "arquivado"},
                               {"id": "d", "status": "retired"}, {"id": "e", "status": "pontual"}, {"id": "f", "status": "ativo"}]}, fh)
    os.makedirs(os.path.join(d, "clients", "_arquivo", "f"))
    check("ativo e active entram; arquivado, retired, pontual e pasta _arquivo/ ficam fora",
          frescor.clientes_ativos(d) == ["a", "b"])
    rf = frescor.avaliar_client(d, "f")
    check("arquivado em clients/_arquivo/<id> fora do medidor (OK, sem motivos, arquivado=True)",
          rf["veredito"] == "OK" and rf["motivos"] == [] and rf["arquivado"] is True)

    # B2: lista de dividas morreu
    cd_x, kn = cliente(d, "x")
    toca(os.path.join(kn, "nota.md"), dias=0)
    mapa(os.path.join(kn, "graphify-out"), dias=30)
    toca(os.path.join(d, "studio", "conhecimento-dividas.txt"), txt="x " + (date.today() + timedelta(days=5)).isoformat() + " mapa\n")
    check("divida com prazo NAO cala mais (veredito VELHO, nunca CALADO_ATE)", frescor.avaliar_client(d, "x")["veredito"] == "VELHO")
    check("frescor nao tem mais _checar_divida", not hasattr(frescor, "_checar_divida"))

    # em dia: os dois mapas, indice, codePath
    cb = codebase(d, "code-ok", novos=0)
    cliente(d, "ok1", codigo=cb)
    r = frescor.avaliar_client(d, "ok1")
    check("Client com os dois mapas, indice e codePath em dia = OK, sem motivos",
          r["veredito"] == "OK" and r["motivos"] == [] and r["mapa_codigo"]["veredito"] == "OK")
    cliente(d, "sem1")
    r = frescor.avaliar_client(d, "sem1")
    check("sem codePath = SEM_CODIGO e nao conta (OK)", r["mapa_codigo"]["veredito"] == "SEM_CODIGO" and r["veredito"] == "OK")

    # negativos do mapa de documentos
    cd, kn = cliente(d, "semmapa")
    shutil.rmtree(os.path.join(kn, "graphify-out"))
    r = frescor.avaliar_client(d, "semmapa")
    check("NEGATIVO: mapa de docs AUSENTE = VELHO", r["veredito"] == "VELHO" and "mapa de documentos ausente" in motivos(r))
    cd, kn = cliente(d, "falso1")
    os.remove(os.path.join(kn, "graphify-out", "GRAPH_REPORT.md"))
    r = frescor.avaliar_client(d, "falso1")
    check("NEGATIVO: mapa sem GRAPH_REPORT.md = FALSO = VELHO", r["veredito"] == "VELHO" and r["mapa"]["veredito"] == "FALSO")
    cd, kn = cliente(d, "falso2")
    toca(os.path.join(kn, "graphify-out", "graph.json"), dias=1, txt="{nao e json")
    check("NEGATIVO: graph.json ilegivel = FALSO", frescor.avaliar_client(d, "falso2")["mapa"]["veredito"] == "FALSO")
    cd, kn = cliente(d, "falso3")
    toca(os.path.join(kn, "graphify-out", "graph.json"), dias=1, txt=json.dumps({"nodes": []}))
    check("NEGATIVO: graph.json sem nodes = FALSO", frescor.avaliar_client(d, "falso3")["mapa"]["veredito"] == "FALSO")
    cd, kn = cliente(d, "semidx")
    os.remove(os.path.join(kn, "edges.json"))
    r = frescor.avaliar_client(d, "semidx")
    check("NEGATIVO: edges.json AUSENTE com squad/knowledge = VELHO", r["veredito"] == "VELHO" and "indice ausente" in motivos(r))

    # negativos do mapa de codigo
    cliente(d, "quebrado", codigo=os.path.join(d, "nao-existe"))
    r = frescor.avaliar_client(d, "quebrado")
    check("NEGATIVO: codePath inexistente = CODEPATH_QUEBRADO = VELHO",
          r["veredito"] == "VELHO" and r["mapa_codigo"]["veredito"] == "CODEPATH_QUEBRADO")
    cliente(d, "crase", codigo="`" + cb + "/`")
    check("codePath com crase e barra final e aceito (OK)", frescor.avaliar_client(d, "crase")["mapa_codigo"]["veredito"] == "OK")
    cb11 = codebase(d, "code-11", novos=11)
    cliente(d, "c11", codigo=cb11)
    r = frescor.avaliar_client(d, "c11")
    check("NEGATIVO: 11 arquivos de codigo mais novos que o mapa = VELHO", r["veredito"] == "VELHO" and r["mapa_codigo"]["novos"] == 11)
    cb10 = codebase(d, "code-10", novos=10)
    cliente(d, "c10", codigo=cb10)
    check("NEGATIVO: limite 10 arquivos de codigo mais novos = VELHO (05/12: 10 passava calado)", frescor.avaliar_client(d, "c10")["veredito"] == "VELHO")
    cb9 = codebase(d, "code-9", novos=9)
    cliente(d, "c9", codigo=cb9)
    check("9 arquivos de codigo mais novos, mapa de 5 dias = OK", frescor.avaliar_client(d, "c9")["veredito"] == "OK")
    toca(os.path.join(cb9, "node_modules", "x", "ruido.js"), dias=0)
    check("ruido (node_modules) nao conta no mapa de codigo", frescor.avaliar_client(d, "c9")["veredito"] == "OK")
    cbid = codebase(d, "code-idoso", novos=1, dias_mapa=30)
    cliente(d, "cidoso", codigo=cbid)
    check("NEGATIVO: mapa de codigo de 30 dias com 1 arquivo novo = VELHO (idade conta)", frescor.avaliar_client(d, "cidoso")["veredito"] == "VELHO")
    cbg = os.path.join(d, "code-graft")
    toca(os.path.join(cbg, "a.py"))
    toca(os.path.join(cbg, ".trail", "hook.cjs"))
    cliente(d, "cgraft", codigo=cbg)
    r = frescor.avaliar_client(d, "cgraft")
    check("Graft ligada (.trail/hook.cjs) sem graphify = mapa de codigo OK, fonte graft",
          r["mapa_codigo"]["veredito"] == "OK" and r["mapa_codigo"].get("fonte") == "graft" and r["veredito"] == "OK")
    cbau = os.path.join(d, "code-ausente")
    toca(os.path.join(cbau, "a.py"))
    cliente(d, "cau", codigo=cbau)
    r = frescor.avaliar_client(d, "cau")
    check("NEGATIVO: codigo declarado sem graph.json = AUSENTE = VELHO", r["veredito"] == "VELHO" and r["mapa_codigo"]["veredito"] == "AUSENTE")
    cbf = codebase(d, "code-falso", autentico=False)
    cliente(d, "cfalso", codigo=cbf)
    check("NEGATIVO: mapa de codigo sem GRAPH_REPORT.md = FALSO", frescor.avaliar_client(d, "cfalso")["mapa_codigo"]["veredito"] == "FALSO")

    # linha humana diz os dois mapas e o motivo
    check("linha_humana diz o motivo do mapa de codigo", "mapa de codigo" in frescor.linha_humana(frescor.avaliar_client(d, "c11")))

    # ficha atrasada nao reprova
    os.makedirs(os.path.join(d, "code"))
    with open(os.path.join(d, "code", "CHANGELOG.md"), "w", encoding="utf-8") as fh:
        fh.write("## [0.28.2] - 2026-11-24\n")
    mapa(os.path.join(d, "code", "graphify-out"), dias=0)
    d2, _ = cliente(d, "y", codigo=os.path.join(d, "code"))
    with open(os.path.join(d2, "client.md"), "a", encoding="utf-8") as fh:
        fh.write("\nversao 0.25.2\n")
    os.utime(os.path.join(d2, "client.md"), (time.time() - 2 * 86400,) * 2)
    r = frescor.avaliar_client(d, "y")
    check("NEGATIVO: ficha ATRASADA reprova (veredito VELHO, 05/12)", r["produto"]["ficha"] == "ATRASADA" and r["veredito"] == "VELHO"
          and "ficha do produto atrasada" in motivos(r))
    with open(os.path.join(d2, "client.md"), "a", encoding="utf-8") as fh:
        fh.write("\nversao 0.28.2\n")
    check("ficha que cita a versao do CHANGELOG = OK", frescor.avaliar_client(d, "y")["produto"]["ficha"] == "OK")
    os.utime(os.path.join(d2, "client.md"), (time.time() - 2 * 86400,) * 2)

    # docs na base externa: alimentacao marcada substitui o mapa de documentos do graphify
    dd, kdd = cliente(d, "cdoc")
    toca(os.path.join(kdd, "graphify-out", "graph.json"), dias=60)  # mapa de docs velho: nao conta mais
    toca(os.path.join(d, "studio", "base-docs", "cdoc.json"), dias=0, txt="{}")
    r = frescor.avaliar_client(d, "cdoc")
    check("base alimentada depois do ultimo .md = OK, mapa de docs velho nao conta", r["base_externa"]["veredito"] == "OK" and r["veredito"] == "OK")
    toca(os.path.join(dd, "nova.md"), dias=-1)
    r = frescor.avaliar_client(d, "cdoc")
    check("NEGATIVO: .md mais novo que a alimentacao da base = VELHO, com o como",
          r["veredito"] == "VELHO" and "base de conhecimento desatualizada" in motivos(r) and any("alimentador" in c for c in r["como"]))
    # TASK-1270: MAP.md regravado pelo proprio fechamento (kb-index) nao conta como doc mudado
    os.remove(os.path.join(dd, "nova.md"))
    toca(os.path.join(kdd, "MAP.md"), dias=-1)
    r = frescor.avaliar_client(d, "cdoc")
    check("MAP.md mais novo que a marca da base NAO conta (gerado pelo fechamento)", r["base_externa"]["mudaram"] == 0 and r["base_externa"]["veredito"] == "OK")
    toca(os.path.join(dd, "nova.md"), dias=-1)
    r = frescor.avaliar_client(d, "cdoc")
    check("outro .md mais novo que a marca continua contando (so o MAP.md e ignorado)", r["base_externa"]["mudaram"] == 1 and r["base_externa"]["veredito"] == "VELHO")
    os.remove(os.path.join(dd, "nova.md"))
    os.remove(os.path.join(kdd, "MAP.md"))

    # fechamento: refaz indice, marca mapa, grava topo, so fecha em dia
    indexador(d, ok=True)
    rec = frescor.recibo_de_fechamento(d, "x")  # x: mapa de docs de 30 dias, nota nova
    marca = os.path.join(kn_x := os.path.join(d, "clients", "x", "squad", "knowledge"), "graphify-out", "refazer.json")
    check("recibo refaz o indice mesmo recusando (edges.json criado)", os.path.isfile(os.path.join(kn_x, "edges.json")))
    check("recibo marca o mapa para refazer so dos arquivos mudados",
          os.path.isfile(marca) and json.load(open(marca, encoding="utf-8"))["arquivos"] == ["client.md", "squad/knowledge/nota.md"])
    check("NEGATIVO: recibo RECUSA quando o Client nao fica em dia (mapa de docs velho), com o como",
          rec["ok"] is False and "mapa de documentos" in str(rec["falta"]) and "/graphify clients/x/squad/knowledge" in rec["como"])
    _indice_real = frescor._refazer_indice
    frescor._refazer_indice = lambda *a, **k: (True, "")  # o indice real so e o assunto no 1o recibo e no negativo
    rec_y = frescor.recibo_de_fechamento(d, "y")
    txt = open(os.path.join(d2, "client.md"), encoding="utf-8").read()
    bloco = txt[txt.find("<!-- onde-esta:inicio"):txt.find("<!-- onde-esta:fim -->") + 22]
    check("topo da ficha gerado por template, ate 10 linhas, depois do titulo", rec_y["ok"] and txt.startswith("# y") and 0 < len(bloco.splitlines()) <= 10)
    check("topo idempotente (2a aplicacao nao muda)", frescor.aplicar_topo(os.path.join(d2, "client.md"), "y") is False)
    toca(os.path.join(d2, "DESIGN.md"))
    check("DESIGN.md fora de squad/knowledge e acusado no recibo", frescor.recibo_de_fechamento(d, "y")["recibo"]["design_fora"] == ["DESIGN.md"])

    # negativo: indice que falha recusa
    indexador(d, ok=False)
    frescor._refazer_indice = _indice_real
    rec = frescor.recibo_de_fechamento(d, "x")
    check("NEGATIVO: indice que nao pode ser refeito recusa o fechamento", rec["ok"] is False and "indice" in str(rec["falta"]))
    indexador(d, ok=True)
    # daqui em diante o indice nao e o assunto: troca o powershell por um stub (a prova inteira cabe no tempo)
    frescor._refazer_indice = lambda *a, **k: (True, "")

    # recibo com mapa de codigo VELHO: runner simulado de `graphify update`
    cbr = codebase(d, "code-rec", novos=11)
    cliente(d, "rec1", codigo=cbr)
    chamadas = []

    def update_que_nao_conserta(cp):
        chamadas.append(cp)
        return False, "graphify ausente"

    rec = frescor.recibo_de_fechamento(d, "rec1", runner=update_que_nao_conserta)
    check("NEGATIVO: graphify update que falha recusa, com o motivo e o como",
          rec["ok"] is False and chamadas == [cbr] and "graphify ausente" in str(rec["falta"]) and any("graphify update" in c for c in rec["como"]))

    def update_que_conserta(cp):
        chamadas.append(cp)
        mapa(os.path.join(cp, "graphify-out"), dias=0)  # o update regrava o graph.json: agora e mais novo que o codigo
        return True, ""

    rec = frescor.recibo_de_fechamento(d, "rec1", runner=update_que_conserta)
    check("recibo ACEITA quando o graphify update deixa o Client em dia",
          rec["ok"] is True and rec["recibo"]["codigo_refeito"] is True and rec["recibo"]["mapa_codigo"] == "OK")
    chamadas.clear()
    frescor.recibo_de_fechamento(d, "ok1", runner=update_que_nao_conserta)
    check("mapa de codigo em dia NAO chama o graphify update", chamadas == [])
    cliente(d, "rec2", codigo=os.path.join(d, "nao-existe"))
    rec = frescor.recibo_de_fechamento(d, "rec2", runner=update_que_conserta)
    check("NEGATIVO: codePath quebrado recusa com 'corrigir codePath no client.md'",
          rec["ok"] is False and "corrigir codePath no client.md" in rec["como"])
    cdu, _ = cliente(d, "rec3", codigo=cbau)
    rec = frescor.recibo_de_fechamento(d, "rec3", runner=update_que_conserta)
    check("NEGATIVO: mapa de codigo ausente recusa e manda /graphify <codePath>",
          rec["ok"] is False and ("/graphify " + cbau) in rec["como"])
finally:
    shutil.rmtree(d, ignore_errors=True)

print("FALHAS:", FAILS or "nenhuma")
sys.exit(1 if FAILS else 0)
