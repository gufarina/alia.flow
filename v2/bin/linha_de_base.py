#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""linha_de_base.py - linha de base MEDIDA de custo, releitura, travas e Gate (TASK-956, F0).

Custo zero de modelo: so le disco local, nada sai da maquina. Biblioteca padrao. UTF-8.

Uso:
  python linha_de_base.py [--root <estudio>] [--dias 30] [--projects <dir de transcripts>]
                          [--out <arquivo.json>] [--grande-bytes 20000] [--janela-min 10]
  python linha_de_base.py --selftest            # prova pelo negativo em fixture sintetica
  python linha_de_base.py --selftest --quebrar  # tem de sair 1: prova que a prova enxerga o furo

Saida: 1 objeto JSON (stdout, e --out se dado) com por_client e total para 5 itens:
  1 tokens_por_tarefa        state.json (tokens, fonte ledger) + activity.jsonl (post_agent) +
                             transcripts de sub-agente (usage somado por mensagem)
  2 releituras_arquivo       Read do mesmo file_path 2+ vezes pelo MESMO sub-agente (GRAPH_REPORT.md em destaque)
  3 bloqueios_travas         graph_scan acao=bloqueia (activity.jsonl) + recusas "hook error: espinha" nos
                             transcripts, separadas em sessao principal x sub-agente
  4 gate_primeira_entrega    1o gate_check de cada Task != PASS (activity.jsonl)
  5 orquestradora_no_dominio ESTIMATIVA: Grep/Glob/Edit/Write da sessao principal no codePath de um Client
                             logo depois de uma recusa de sub-agente do mesmo Client/sessao
Cada item leva "tipo" (MEDIDO ou ESTIMATIVA) e "fonte".
"""
from __future__ import annotations

import argparse
import json
import os
import re
import statistics
import sys
import tempfile
import time
from collections import defaultdict
from datetime import datetime, timezone

GRANDE_BYTES = 20000
JANELA_MIN = 10
TOOLS_DOMINIO = ("Grep", "Glob", "Edit", "Write", "MultiEdit")
RE_TASK = re.compile(rb"TASK-\d{2,5}")


def norm(p: str) -> str:
    return (p or "").replace("\\", "/").lower().rstrip("/")


def iso_ts(s):
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
    except Exception:
        return None


def achar_root(start=None):
    d = os.path.abspath(start or os.getcwd())
    while True:
        if os.path.isfile(os.path.join(d, "state.json")):
            return d
        pai = os.path.dirname(d)
        if pai == d:
            return None
        d = pai


def projects_dir_de(root):
    slug = re.sub(r"[^A-Za-z0-9]", "-", os.path.abspath(root))
    return os.path.join(os.path.expanduser("~"), ".claude", "projects", slug)


# ---------------------------------------------------------------- clients / codePath
def carregar_clients(root):
    """{id: [prefixos de codePath normalizados]} lendo `codePath` de clients/<id>/client.md."""
    out = {}
    cdir = os.path.join(root, "clients")
    for nome in sorted(os.listdir(cdir)) if os.path.isdir(cdir) else []:
        f = os.path.join(cdir, nome, "client.md")
        if not os.path.isfile(f):
            continue
        paths = []
        with open(f, encoding="utf-8", errors="replace") as fh:
            for ln in fh:
                if "codepath" not in ln.lower():
                    continue
                for m in re.finditer(r"[A-Za-z]:[\\/](?:[^`)\\/]+[\\/])*?(?:Projetos|Documents)[\\/][^\\/`)\s]+", ln):
                    paths.append(norm(m.group(0)))
        out[nome.lower()] = sorted(set(paths))
    return out


def client_do_path(path, clients, root):
    p = norm(path)
    if not p:
        return None
    r = norm(root)
    if p.startswith(r + "/clients/"):
        return p[len(r) + 9:].split("/")[0]
    m = re.match(r"(?:\./)?clients/([^/]+)", p)
    if m:
        return m.group(1)
    for cid, pref in clients.items():
        for x in pref:
            if p == x or p.startswith(x + "/"):
                return cid
    return None


def client_do_escopo(escopo, clients, root):
    e = (escopo or "").lower()
    if e.startswith("clients/"):
        return e.split("/")[1]
    if e.startswith("external:"):
        return client_do_path(e[9:], clients, root) or "externo-sem-client"
    return None


def client_do_agente(agent_type, clients):
    t = (agent_type or "").lower()
    melhor = None
    for cid in clients:
        if t.startswith(cid + "-") and (melhor is None or len(cid) > len(melhor)):
            melhor = cid
    return melhor


# ---------------------------------------------------------------- acumuladores
def novo_cliente():
    return {
        "tokens": {"tarefas_com_tokens_no_state": [], "agentes_transcript": [], "post_agent_ledger": []},
        "reler": {"agentes_com_releitura": 0, "releituras": 0, "releituras_identicas": 0,
                  "releituras_grandes": 0, "bytes_relidos_grandes": 0, "por_arquivo": defaultdict(int),
                  "graph_report": {"agentes_que_leram": 0, "leituras": 0, "agentes_que_releram": 0, "releituras": 0}},
        "bloq": {"ledger_graph_scan_bloqueia": 0, "ledger_graph_scan_avisa_ou_libera": 0,
                 "transcript_recusas_sub": defaultdict(int), "transcript_recusas_principal": defaultdict(int)},
        "gate": {"tarefas_com_gate": 0, "reprovadas_na_primeira": 0, "ids_reprovados": [],
                 "fechadas_sem_veredito": 0},
        "orq": {"acoes_principal_no_codepath": 0, "acoes_apos_bloqueio_sub": 0, "exemplos": []},
        "n_agentes": 0,
    }


def resumo_lista(xs):
    if not xs:
        return {"n": 0}
    xs = sorted(xs)
    return {"n": len(xs), "soma": sum(xs), "media": round(sum(xs) / len(xs)), "mediana": round(statistics.median(xs)),
            "p90": xs[min(len(xs) - 1, int(len(xs) * 0.9))], "max": xs[-1]}


# ---------------------------------------------------------------- varredura de transcripts
def varrer_arquivo(path, sub, cut, ctx):
    """Le 1 transcript (linha a linha, prefiltro por substring: so parseia o que interessa)."""
    clients, root = ctx["clients"], ctx["root"]
    id_info = {}          # tool_use_id -> (tool, path)
    leituras = {}         # path -> [(offset, limit, path)]  (zerado por Edit/Write no mesmo path)
    usos = {}             # message.id -> usage
    task = None
    agent_type = None
    t0 = None
    recusas = []          # (ts, codigo, client, tool)
    dominio = []          # (ts, client, tool, path) - so sessao principal
    sessao = None
    if sub:
        try:
            agent_type = json.load(open(path[:-6] + ".meta.json", encoding="utf-8")).get("agentType")
        except Exception:
            pass
    with open(path, "rb") as fh:
        for i, raw in enumerate(fh):
            if i == 0 and sub:
                try:
                    e0 = json.loads(raw)
                    t0 = iso_ts(e0.get("timestamp"))
                    sessao = e0.get("sessionId")
                    m = RE_TASK.search(raw)
                    task = m.group(0).decode() if m else None
                except Exception:
                    pass
                if t0 is not None and t0 < cut:
                    return None
                continue
            tem_tool = b'"type":"tool_use"' in raw
            tem_rec = b"hook error: espinha" in raw
            tem_usage = sub and b'"usage":' in raw and b'"type":"assistant"' in raw
            if not (tem_tool or tem_rec or tem_usage):
                continue
            try:
                e = json.loads(raw)
            except Exception:
                continue
            ts = iso_ts(e.get("timestamp"))
            sessao = sessao or e.get("sessionId")
            if not sub and (ts is None or ts < cut):
                continue
            msg = e.get("message") or {}
            cont = msg.get("content") if isinstance(msg, dict) else None
            if tem_usage and isinstance(msg, dict) and msg.get("usage") and msg.get("id"):
                usos[msg["id"]] = msg["usage"]
            if not isinstance(cont, list):
                continue
            for b in cont:
                if not isinstance(b, dict):
                    continue
                if b.get("type") == "tool_use":
                    nome, inp = b.get("name"), b.get("input") or {}
                    p = inp.get("file_path") or inp.get("path") or ""
                    id_info[b.get("id")] = (nome, p)
                    if sub and nome == "Read" and p:
                        leituras.setdefault(norm(p), []).append((inp.get("offset"), inp.get("limit"), p))
                    elif sub and nome in ("Edit", "Write", "MultiEdit") and p:
                        leituras.pop(norm(p), None)
                    if (not sub) and nome in TOOLS_DOMINIO and ts:
                        alvo = p or inp.get("pattern") or ""
                        c = client_do_path(alvo, clients, root)
                        if c and not norm(alvo).startswith(norm(root) + "/clients/"):
                            dominio.append((ts, c, nome, p))
                elif b.get("type") == "tool_result" and b.get("is_error") and tem_rec:
                    txt = b.get("content")
                    if isinstance(txt, list):
                        txt = " ".join(x.get("text", "") for x in txt if isinstance(x, dict))
                    txt = str(txt or "")
                    if "hook error: espinha" not in txt:
                        continue
                    mc = re.search(r"\[([a-z_]+)\]\s*$", txt.strip())
                    codigo = mc.group(1) if mc else "sem_codigo"
                    tool, p = id_info.get(b.get("tool_use_id"), (None, ""))
                    mt = re.search(r"PreToolUse:(\w+)", txt)
                    tool = tool or (mt.group(1) if mt else None)
                    ms = re.search(r"Antes de varrer (\S+?),", txt)
                    c = client_do_escopo(ms.group(1), clients, root) if ms else client_do_path(p, clients, root)
                    recusas.append((ts, codigo, c or "sem-client", tool))
    return {"sub": sub, "sessao": sessao, "task": task, "agent_type": agent_type, "t0": t0, "usos": usos,
            "leituras": leituras, "recusas": recusas, "dominio": dominio}


def tamanho(p):
    try:
        return os.path.getsize(p)
    except OSError:
        return None


def consolidar(root, projects, dias, grande, janela_min, ledger_path=None, agora=None):
    agora = agora or time.time()
    cut = agora - dias * 86400
    clients = carregar_clients(root)
    ctx = {"clients": clients, "root": root}
    state = json.load(open(os.path.join(root, "state.json"), encoding="utf-8"))
    tasks = {t["id"]: t for t in state.get("tasks", [])}
    C = defaultdict(novo_cliente)
    nao_medido = []

    def cli_task(tid, fallback=None):
        t = tasks.get(tid)
        if t:
            return t.get("client", "sem-client").lower()
        return fallback or "sem-client"

    # ---- ledger (activity.jsonl)
    lp = ledger_path or os.path.join(root, "activity.jsonl")
    gates = defaultdict(list)
    pa = []
    n_ledger = 0
    if os.path.isfile(lp):
        for ln in open(lp, encoding="utf-8", errors="replace"):
            try:
                e = json.loads(ln)
            except Exception:
                continue
            if (e.get("ts") or 0) < cut:
                continue
            n_ledger += 1
            ev = e.get("event")
            if ev == "graph_scan":
                c = client_do_escopo(e.get("scope"), clients, root) or "sem-client"
                k = "ledger_graph_scan_bloqueia" if e.get("acao") == "bloqueia" else "ledger_graph_scan_avisa_ou_libera"
                C[c]["bloq"][k] += 1
            elif ev == "gate_check":
                gates[e.get("task_id")].append((e["ts"], e.get("veredito")))
            elif ev == "task_fechado_sem_veredito":
                C[cli_task(e.get("task_id"))]["gate"]["fechadas_sem_veredito"] += 1
            elif ev == "post_agent" and e.get("tokens_total"):
                pa.append(e)
    # ---- item 4: Gate na primeira entrega
    for tid, lst in gates.items():
        lst.sort()
        g = C[cli_task(tid)]["gate"]
        g["tarefas_com_gate"] += 1
        if lst[0][1] != "PASS":
            g["reprovadas_na_primeira"] += 1
            g["ids_reprovados"].append(tid)
    # ---- item 1 (a): tokens por tarefa no state (Tasks fechadas ou criadas na janela)
    de = datetime.fromtimestamp(cut, timezone.utc).strftime("%Y-%m-%d")
    for t in tasks.values():
        if t.get("tokens") and (t.get("closed_at") or t.get("created", "")) >= de:
            C[t["client"].lower()]["tokens"]["tarefas_com_tokens_no_state"].append(t["tokens"])
    # ---- item 1 (b): post_agent com tokens_total
    for e in pa:
        fb = client_do_agente(e.get("agent_type"), clients) or "sem-client"
        c = cli_task(e.get("task_id"), fb) if e.get("task_id") else fb
        C[c]["tokens"]["post_agent_ledger"].append({"task": e.get("task_id"), "tokens_total": e["tokens_total"]})

    # ---- transcripts
    recusas_sub = []      # (sessao, ts, cliente)
    dominio_main = []     # (sessao, ts, client, tool, path)
    n_sub = n_main = 0
    if os.path.isdir(projects):
        for d in os.scandir(projects):
            if d.is_file() and d.name.endswith(".jsonl") and d.stat().st_mtime >= cut:
                r = varrer_arquivo(d.path, False, cut, ctx)
                n_main += 1
                for (ts, cod, c, tool) in r["recusas"]:
                    C[c]["bloq"]["transcript_recusas_principal"][cod] += 1
                for (ts, c, tool, p) in r["dominio"]:
                    dominio_main.append((r["sessao"] or d.name[:-6], ts, c, tool, p))
            elif d.is_dir():
                sd = os.path.join(d.path, "subagents")
                if not os.path.isdir(sd):
                    continue
                for f in os.scandir(sd):
                    if not (f.name.endswith(".jsonl") and f.stat().st_mtime >= cut):
                        continue
                    r = varrer_arquivo(f.path, True, cut, ctx)
                    if r is None:
                        continue
                    n_sub += 1
                    c = (cli_task(r["task"]) if r["task"] in tasks else None) or client_do_agente(r["agent_type"], clients) or "sem-client"
                    X = C[c]
                    X["n_agentes"] += 1
                    fresh = cache = 0
                    for u in r["usos"].values():
                        fresh += (u.get("input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0) + (u.get("output_tokens") or 0)
                        cache += u.get("cache_read_input_tokens") or 0
                    if r["usos"]:
                        X["tokens"]["agentes_transcript"].append({"task": r["task"], "fresh": fresh, "cache_read": cache})
                    gr = [l for k, l in r["leituras"].items() if k.endswith("/graph_report.md")]
                    ngr = sum(len(l) for l in gr)
                    if ngr:
                        G = X["reler"]["graph_report"]
                        G["agentes_que_leram"] += 1
                        G["leituras"] += ngr
                        if any(len(l) > 1 for l in gr):
                            G["agentes_que_releram"] += 1
                            G["releituras"] += sum(len(l) - 1 for l in gr if len(l) > 1)
                    rel = 0
                    for k, lst in r["leituras"].items():
                        if len(lst) < 2:
                            continue
                        rel += len(lst) - 1
                        ident = len(lst) - len(set((o, l) for o, l, _ in lst))
                        X["reler"]["releituras"] += len(lst) - 1
                        X["reler"]["releituras_identicas"] += ident
                        sz = tamanho(lst[0][2])
                        if sz is not None and sz >= grande and ident:
                            X["reler"]["releituras_grandes"] += ident
                            X["reler"]["bytes_relidos_grandes"] += sz * ident
                            X["reler"]["por_arquivo"][lst[0][2]] += ident
                    if rel:
                        X["reler"]["agentes_com_releitura"] += 1
                    for (ts, cod, cc, tool) in r["recusas"]:
                        C[cc]["bloq"]["transcript_recusas_sub"][cod] += 1
                        recusas_sub.append((r["sessao"], ts, cc))
    # ---- item 5: heuristica
    por_sessao = defaultdict(list)
    for s, ts, c in recusas_sub:
        if ts:
            por_sessao[s].append((ts, c))
    for (s, ts, c, tool, p) in dominio_main:
        C[c]["orq"]["acoes_principal_no_codepath"] += 1
        for (tr, cr) in por_sessao.get(s, []):
            if cr == c and 0 <= ts - tr <= janela_min * 60:
                C[c]["orq"]["acoes_apos_bloqueio_sub"] += 1
                if len(C[c]["orq"]["exemplos"]) < 5:
                    C[c]["orq"]["exemplos"].append({"sessao": (s or "")[:8], "tool": tool, "path": p,
                                                    "seg_apos_bloqueio": round(ts - tr)})
                break

    def fecha(X):
        T = X["tokens"]
        fr = [x["fresh"] for x in T["agentes_transcript"]]
        cr = [x["cache_read"] for x in T["agentes_transcript"]]
        por_t = defaultdict(int)
        for x in T["agentes_transcript"]:
            if x["task"]:
                por_t[x["task"]] += x["fresh"] + x["cache_read"]
        pa_t = defaultdict(int)
        for x in T["post_agent_ledger"]:
            if x["task"]:
                pa_t[x["task"]] += x["tokens_total"]
        R, B, G = X["reler"], X["bloq"], X["gate"]
        gtot = G["tarefas_com_gate"]
        return {
            "n_subagentes_na_janela": X["n_agentes"],
            "1_tokens_por_tarefa": {
                "tipo": "MEDIDO",
                "por_tarefa_state_ledger": {"fonte": "state.json tasks[].tokens (fonte=ledger), Tasks fechadas/criadas na janela",
                                            **resumo_lista(T["tarefas_com_tokens_no_state"])},
                "por_tarefa_post_agent": {"fonte": "activity.jsonl post_agent.tokens_total somado por task_id (inclui cache_read)",
                                          **resumo_lista(list(pa_t.values()))},
                "por_tarefa_transcript": {"fonte": "usage por mensagem dos transcripts de sub-agente somado por Task lida do 1o prompt (inclui cache_read)",
                                          **resumo_lista(list(por_t.values()))},
                "por_subagente_transcript_fresh": {"fonte": "input+cache_creation+output", **resumo_lista(fr)},
                "por_subagente_transcript_cache_read": resumo_lista(cr),
                "subagentes_sem_tarefa_no_prompt": sum(1 for x in T["agentes_transcript"] if not x["task"]),
            },
            "2_releituras_arquivo": {
                "tipo": "MEDIDO", "fonte": "Read repetido no mesmo transcript de sub-agente (Edit/Write no arquivo zera a conta)",
                "agentes_com_releitura": R["agentes_com_releitura"],
                "releituras_total": R["releituras"],
                "releituras_identicas_mesmo_offset_limit": R["releituras_identicas"],
                "releituras_identicas_de_arquivo_grande": R["releituras_grandes"],
                "bytes_relidos_arquivo_grande": R["bytes_relidos_grandes"],
                "tokens_relidos_estimados": {"tipo": "ESTIMATIVA", "valor": R["bytes_relidos_grandes"] // 4,
                                             "regra": "bytes/4, tamanho do arquivo hoje em disco"},
                "top_arquivos": sorted(R["por_arquivo"].items(), key=lambda kv: -kv[1])[:5],
                "GRAPH_REPORT_md": R["graph_report"],
            },
            "3_bloqueios_travas": {
                "tipo": "MEDIDO",
                "ledger_graph_scan_bloqueia": B["ledger_graph_scan_bloqueia"],
                "ledger_graph_scan_avisa_ou_libera": B["ledger_graph_scan_avisa_ou_libera"],
                "transcript_recusas_sessao_principal": dict(B["transcript_recusas_principal"]),
                "transcript_recusas_subagente": dict(B["transcript_recusas_sub"]),
                "nota": "o ledger nao grava ator (F2 corrige); a separacao principal x sub-agente vem so dos transcripts",
            },
            "4_gate_primeira_entrega": {
                "tipo": "MEDIDO", "fonte": "1o gate_check por task_id no activity.jsonl; veredito != PASS",
                "tarefas_com_gate": gtot, "reprovadas_na_primeira": G["reprovadas_na_primeira"],
                "taxa_reprovada_primeira": round(G["reprovadas_na_primeira"] / gtot, 3) if gtot else None,
                "ids_reprovados": sorted(G["ids_reprovados"]),
                "tarefas_fechadas_sem_veredito": G["fechadas_sem_veredito"],
            },
            "5_orquestradora_no_dominio": {
                "tipo": "ESTIMATIVA",
                "fonte": f"principal: {'/'.join(TOOLS_DOMINIO)} no codePath, ate {janela_min} min apos recusa de sub-agente do mesmo Client e sessao",
                "acoes_principal_no_codepath_total": X["orq"]["acoes_principal_no_codepath"],
                "acoes_logo_apos_bloqueio_de_subagente": X["orq"]["acoes_apos_bloqueio_sub"],
                "exemplos": X["orq"]["exemplos"],
            },
        }

    def somar(ids):
        T = novo_cliente()
        for cid in ids:
            X = C[cid]
            T["n_agentes"] += X["n_agentes"]
            for k in T["tokens"]:
                T["tokens"][k] += X["tokens"][k]
            for k, v in X["reler"].items():
                if k == "graph_report":
                    for kk in v:
                        T["reler"][k][kk] += v[kk]
                elif k == "por_arquivo":
                    for a, n in v.items():
                        T["reler"][k][a] += n
                else:
                    T["reler"][k] += v
            for k in ("transcript_recusas_sub", "transcript_recusas_principal"):
                for a, n in X["bloq"][k].items():
                    T["bloq"][k][a] += n
            for k in ("ledger_graph_scan_bloqueia", "ledger_graph_scan_avisa_ou_libera"):
                T["bloq"][k] += X["bloq"][k]
            for k in ("tarefas_com_gate", "reprovadas_na_primeira", "fechadas_sem_veredito"):
                T["gate"][k] += X["gate"][k]
            T["gate"]["ids_reprovados"] += X["gate"]["ids_reprovados"]
            T["orq"]["acoes_principal_no_codepath"] += X["orq"]["acoes_principal_no_codepath"]
            T["orq"]["acoes_apos_bloqueio_sub"] += X["orq"]["acoes_apos_bloqueio_sub"]
            T["orq"]["exemplos"] += X["orq"]["exemplos"][:2]
        return T

    return {
        "gerado_em": datetime.fromtimestamp(agora, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "janela": {"dias": dias, "de": de, "ate": datetime.fromtimestamp(agora, timezone.utc).strftime("%Y-%m-%d")},
        "fontes": {"ledger": os.path.basename(lp), "eventos_ledger_na_janela": n_ledger, "state": "state.json",
                   "transcripts_principais": n_main, "transcripts_subagente": n_sub, "grande_bytes": grande},
        "por_client": {cid: fecha(C[cid]) for cid in sorted(C)},
        "total": fecha(somar(list(C))),
        "nao_medido": nao_medido,
    }


# ---------------------------------------------------------------- selftest (prova pelo negativo)
def selftest(quebrar):
    """Fixture sintetica: Read duplicado (esperado 1), agente limpo (esperado 0), recusa em sub-agente,
    ledger com bloqueio e Gate. --quebrar remove o Read duplicado: a prova tem de FALHAR (exit 1)."""
    d = tempfile.mkdtemp(prefix="lb-selftest-")
    root = os.path.join(d, "studio")
    os.makedirs(os.path.join(root, "clients", "x"))
    with open(os.path.join(root, "clients", "x", "client.md"), "w", encoding="utf-8") as fh:
        fh.write("- **codePath:** C:/dev/Projetos/xcode/\n")
    big = os.path.join(d, "grande.txt")
    with open(big, "w") as fh:
        fh.write("a" * 30000)
    with open(os.path.join(root, "state.json"), "w") as fh:
        json.dump({"tasks": [{"id": "TASK-1", "client": "x", "created": "2026-11-10"}]}, fh)
    agora = time.time()
    js = lambda o: json.dumps(o, separators=(",", ":"))  # formato compacto, igual ao do host

    def iso(dt):
        return datetime.fromtimestamp(agora - dt, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")

    with open(os.path.join(root, "activity.jsonl"), "w") as f:
        f.write(json.dumps({"event": "graph_scan", "acao": "bloqueia", "scope": "clients/x", "ts": agora - 60}) + "\n")
        f.write(json.dumps({"event": "gate_check", "task_id": "TASK-1", "veredito": "CONCERN", "ts": agora - 50}) + "\n")
        f.write(json.dumps({"event": "gate_check", "task_id": "TASK-1", "veredito": "PASS", "ts": agora - 40}) + "\n")
    sd = os.path.join(d, "proj", "sess1", "subagents")
    os.makedirs(sd)

    def tu(i, nome, inp):
        return {"type": "assistant", "timestamp": iso(30), "message": {"id": "m" + i, "usage": {"input_tokens": 1, "output_tokens": 2},
                "content": [{"type": "tool_use", "id": "t" + i, "name": nome, "input": inp}]}}

    def abre(n):
        return {"type": "user", "timestamp": iso(100), "sessionId": "sess1", "message": {"content": n}}

    linhas = [abre("TASK-1 faca"), tu("1", "Read", {"file_path": big}),
              tu("2", "Read", {"file_path": big if not quebrar else big + ".outro"}),
              tu("3", "Read", {"file_path": "C:/x/GRAPH_REPORT.md"}),
              {"type": "user", "timestamp": iso(20), "message": {"content": [{"type": "tool_result", "tool_use_id": "t3", "is_error": True,
               "content": "PreToolUse:Grep hook error: espinha: Antes de varrer clients/x, leia mapa. [grafo_nao_lido]"}]}}]
    with open(os.path.join(sd, "agent-a1.jsonl"), "w") as f:
        for l in linhas:
            f.write(js(l) + "\n")
    with open(os.path.join(sd, "agent-a1.meta.json"), "w") as f:
        json.dump({"agentType": "x-dev"}, f)
    with open(os.path.join(sd, "agent-a2.jsonl"), "w") as f:   # agente limpo: sem releitura (negativo)
        f.write(js(abre("TASK-1")) + "\n")
        f.write(js(tu("9", "Read", {"file_path": big})) + "\n")
        f.write(js(tu("8", "Read", {"file_path": big + ".b"})) + "\n")
    with open(os.path.join(d, "proj", "sess1.jsonl"), "w") as f:  # principal: Grep no codePath logo apos a recusa
        f.write(js({"type": "assistant", "timestamp": iso(10), "sessionId": "sess1", "message": {"id": "p", "content": [
            {"type": "tool_use", "id": "p1", "name": "Grep", "input": {"path": "C:/dev/Projetos/xcode/src", "pattern": "a"}}]}}) + "\n")
    r = consolidar(root, os.path.join(d, "proj"), 30, 20000, 10, agora=agora)
    X = r["por_client"]["x"]
    esperado = {
        "releitura_identica_grande": (X["2_releituras_arquivo"]["releituras_identicas_de_arquivo_grande"], 1),
        "agentes_com_releitura": (X["2_releituras_arquivo"]["agentes_com_releitura"], 1),
        "recusa_sub": (X["3_bloqueios_travas"]["transcript_recusas_subagente"].get("grafo_nao_lido", 0), 1),
        "ledger_bloqueia": (X["3_bloqueios_travas"]["ledger_graph_scan_bloqueia"], 1),
        "gate_reprovada_1a": (X["4_gate_primeira_entrega"]["reprovadas_na_primeira"], 1),
        "orq_apos_bloqueio": (X["5_orquestradora_no_dominio"]["acoes_logo_apos_bloqueio_de_subagente"], 1),
        "graph_report_lido": (X["2_releituras_arquivo"]["GRAPH_REPORT_md"]["leituras"], 1),
    }
    falhas = {k: v for k, v in esperado.items() if v[0] != v[1]}
    print(json.dumps({"selftest": "PASS" if not falhas else "FAIL", "quebrar": quebrar,
                      "falhas(obtido,esperado)": falhas}, ensure_ascii=False))
    return 0 if not falhas else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root")
    ap.add_argument("--dias", type=int, default=30)
    ap.add_argument("--projects")
    ap.add_argument("--ledger")
    ap.add_argument("--out")
    ap.add_argument("--grande-bytes", type=int, default=GRANDE_BYTES)
    ap.add_argument("--janela-min", type=int, default=JANELA_MIN)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--quebrar", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest(a.quebrar)
    root = a.root or achar_root()
    if not root:
        print("studio nao achado (state.json); use --root", file=sys.stderr)
        return 2
    out = consolidar(root, a.projects or projects_dir_de(root), a.dias, a.grande_bytes, a.janela_min, a.ledger)
    txt = json.dumps(out, ensure_ascii=False, indent=2)
    if a.out:
        with open(a.out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(txt + "\n")
    print(txt)
    return 0


if __name__ == "__main__":
    sys.exit(main())
