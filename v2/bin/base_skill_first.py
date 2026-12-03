"""base_skill_first.py - linha de base do plano skill-first (TASK-1189, E2). Stdlib, so leitura.
Mede: (1) tokens de entrada por delegacao por type da Task, (2) texto repetido entre agentes,
(3) delegacoes por dia (30d), (4) contagens. Cada numero leva a fonte. `--md` gera tabela."""
from __future__ import annotations
import argparse, collections, glob, json, os, statistics, sys, time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import paths  # noqa: E402


def pct(v, p):
    v = sorted(v)
    return v[min(len(v) - 1, int(round(p * (len(v) - 1))))] if v else None


def entrada(u):
    return sum(int(u.get(k) or 0) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", action="store_true")
    ap.add_argument("--root", default=paths.studio_root())
    ap.add_argument("--extra-post", default="", help="jsonl de post_agent recuperados (E18), somados ao ledger SO na leitura")
    ap.add_argument("--corte", default="", help="ISO UTC (ex 2026-12-01T20:48:30Z, E8 TASK-1196 closed_at): separa antes/depois")
    a = ap.parse_args()
    root = a.root
    led = os.path.join(root, "activity.jsonl") if a.root != paths.studio_root() else paths.ledger_path()
    sp = os.path.join(root, "state.json")
    state = json.load(open(sp, encoding="utf-8"))
    ttype = {t["id"]: (t.get("type") or "(sem type)") for t in state["tasks"]}

    pre, post, bad = [], {}, 0
    for l in open(led, encoding="utf-8"):
        try:
            d = json.loads(l)
        except ValueError:
            bad += 1
            continue
        if d.get("event") == "pre_agent":
            pre.append(d)
        elif d.get("event") == "post_agent":
            post[d.get("agent_id") or id(d)] = d  # dedup por agent_id
    if a.extra_post:
        for l in open(a.extra_post, encoding="utf-8"):
            if l.strip():
                d = json.loads(l)
                if d.get("usage") and d.get("agent_id") and not (post.get(d["agent_id"]) or {}).get("usage"):
                    post[d["agent_id"]] = d
    # 1
    por = collections.defaultdict(list)
    sem_task = sem_custo = 0
    for d in post.values():
        u = d.get("usage")
        if not u:
            sem_custo += 1
            continue
        tid = d.get("task_id")
        if not tid:
            sem_task += 1
            continue
        por[ttype.get(tid, "(task fora do state)")].append(entrada(u))
    tipos = {k: {"n": len(v), "mediana": int(statistics.median(v)), "p90": pct(v, 0.9)} for k, v in sorted(por.items(), key=lambda x: -len(x[1]))}
    t1 = {"fonte": f"{led} (post_agent.usage: input+cache_creation+cache_read, dedup por agent_id) + {sp} (tasks[].type)",
          "delegacoes_pre_agent": len(pre), "post_agent_unicos": len(post),
          "post_sem_usage_lacuna": sem_custo, "post_com_usage_sem_task_id_lacuna": sem_task,
          "pre_sem_post_lacuna": max(0, len(pre) - len(post)), "linhas_ilegiveis_no_ledger": bad, "por_tipo": tipos}
    # 2
    arqs = [f for f in sorted(glob.glob(os.path.join(root, ".claude", "agents", "*.md"))) if ".context-load" not in f]
    cont = collections.Counter()
    for f in arqs:
        ls = {x.strip() for x in open(f, encoding="utf-8").read().splitlines() if x.strip()}
        cont.update(ls)
    tot_l = sum(cont.values())
    rep = {k: v for k, v in cont.items() if v >= 2}
    rep_l = sum(rep.values())
    rep_c = sum(len(k) * v for k, v in rep.items())
    tot_c = sum(len(k) * v for k, v in cont.items())
    t2 = {"fonte": ".claude/agents/*.md (sem .context-load), linhas nao vazias unicas por arquivo, strip",
          "agentes": len(arqs), "linhas_ocorrencias": tot_l, "linhas_em_2plus_agentes": rep_l,
          "fracao_linhas_repetidas": round(rep_l / tot_l, 4) if tot_l else 0,
          "chars_total": tot_c, "chars_repetidos": rep_c, "fracao_chars_repetidos": round(rep_c / tot_c, 4) if tot_c else 0,
          "chars_repetidos_unicos_contados_1x": sum(len(k) for k in rep)}
    # 3
    lim = time.time() - 30 * 86400
    dias = collections.Counter(time.strftime("%Y-%m-%d", time.localtime(d["ts"])) for d in pre if d.get("ts", 0) >= lim)
    t3 = {"fonte": f"{led} pre_agent ultimos 30 dias", "total": sum(dias.values()), "dias_com_delegacao": len(dias),
          "media_por_dia_30d": round(sum(dias.values()) / 30, 1), "por_dia": dict(sorted(dias.items()))}
    # 4
    ativos = [c["id"] for c in state["clients"] if c.get("status") == "active"]
    com = [i for i in ativos if os.path.exists(os.path.join(root, "clients", i, "squad", "knowledge", "ubiquitous-language.md"))]
    sk = [d for d in glob.glob(os.path.join(root, ".claude", "skills", "*")) if os.path.isdir(d)]
    t4 = {"fonte": "agentes: .claude/agents/*.md; skills: dirs de .claude/skills; clients: state.json status=active; ficha: clients/<id>/squad/knowledge/ubiquitous-language.md",
          "agentes": len(arqs), "skills": len(sk), "clients_ativos": len(ativos),
          "clients_com_ficha_linguagem": len(com), "com_ficha": com, "sem_ficha": [i for i in ativos if i not in com]}
    ab = None
    if a.corte:
        import datetime
        c = datetime.datetime.strptime(a.corte, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).timestamp()
        ab = {"corte": a.corte, "entrada_por_delegacao_construcao": {}, "custo_por_task_construcao_state_tokens": {}}
        lado = {"antes": [], "depois": []}
        for d in post.values():
            u = d.get("usage")
            if u and d.get("task_id") and ttype.get(d["task_id"]) == "construcao":
                lado["antes" if d.get("ts", 0) < c else "depois"].append(entrada(u))
        for k, v in lado.items():
            ab["entrada_por_delegacao_construcao"][k] = {"n": len(v), "mediana": int(statistics.median(v)) if v else None,
                                                         "p10": pct(v, 0.1), "p90": pct(v, 0.9)}
        cu = {"antes": [], "depois": []}
        for t in state["tasks"]:
            tk, ca = t.get("tokens"), t.get("closed_at")
            if t.get("type") == "construcao" and tk and ca:
                cu["antes" if ca < a.corte else "depois"].append(int(tk))
        for k, v in cu.items():
            ab["custo_por_task_construcao_state_tokens"][k] = {"n": len(v), "mediana": int(statistics.median(v)) if v else None,
                                                               "p10": pct(v, 0.1), "p90": pct(v, 0.9), "media": int(sum(v) / len(v)) if v else None}
        led_t = collections.defaultdict(int)
        for d in post.values():
            if d.get("usage") and d.get("task_id"):
                led_t[d["task_id"]] += sum(int(d["usage"].get(k) or 0) for k in ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
        cl = {"antes": [], "depois": []}
        for t in state["tasks"]:
            if t.get("type") == "construcao" and t["id"] in led_t and t.get("created"):
                cl["antes" if t["created"] < a.corte else "depois"].append(led_t[t["id"]])
        ab["custo_por_task_construcao_ledger_tokens_por_created"] = {k: {"n": len(v), "mediana": int(statistics.median(v)) if v else None,
            "p10": pct(v, 0.1), "p90": pct(v, 0.9), "media": int(sum(v) / len(v)) if v else None} for k, v in cl.items()}
        pc = {"antes": [], "depois": []}
        for d in pre:
            if d.get("task_id") and ttype.get(d["task_id"]) == "construcao" and d.get("prompt_chars"):
                pc["antes" if d.get("ts", 0) < c else "depois"].append(d["prompt_chars"])
        ab["prompt_chars_pre_agent_construcao"] = {k: {"n": len(v), "mediana": int(statistics.median(v)) if v else None} for k, v in pc.items()}
    out = {"gerado": time.strftime("%Y-%m-%d"), "1_tokens_entrada_por_tipo": t1, "2_texto_repetido": t2, "3_delegacoes_por_dia": t3, "4_contagens": t4}
    if ab:
        out["5_antes_depois"] = ab
    if not a.md:
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return
    m = ["| type da Task | n | mediana (tokens de entrada) | p90 |", "|---|---|---|---|"]
    m += [f"| {k} | {v['n']} | {v['mediana']:,} | {v['p90']:,} |" for k, v in tipos.items()]
    m += ["", f"Lacunas (nao inventadas): {sem_custo} post_agent sem usage; {sem_task} com custo mas sem task_id; "
          f"{t1['pre_sem_post_lacuna']} delegacoes (pre_agent) sem post_agent. Delegacoes: {len(pre)}; post unicos: {len(post)}.",
          f"Fonte: {t1['fonte']}.", "",
          "| Texto repetido entre agentes | valor |", "|---|---|",
          f"| agentes | {t2['agentes']} |", f"| linhas em 2+ agentes / total | {rep_l} / {tot_l} ({t2['fracao_linhas_repetidas']:.1%}) |",
          f"| chars repetidos / total | {rep_c:,} / {tot_c:,} ({t2['fracao_chars_repetidos']:.1%}) |",
          f"| alvo E8 (cortar 60% dos chars repetidos) | {int(rep_c*0.6):,} chars |", "", f"Fonte: {t2['fonte']}.", "",
          f"Delegacoes ultimos 30 dias: {t3['total']} em {t3['dias_com_delegacao']} dias com atividade (media {t3['media_por_dia_30d']}/dia). Por dia:", "",
          "| dia | n |", "|---|---|"] + [f"| {k} | {v} |" for k, v in t3["por_dia"].items()]
    m += ["", "| Contagem | valor |", "|---|---|", f"| agentes | {t4['agentes']} |", f"| skills | {t4['skills']} |",
          f"| Clients ativos | {t4['clients_ativos']} |", f"| com ficha de linguagem | {t4['clients_com_ficha_linguagem']} ({', '.join(com)}) |",
          f"| sem ficha | {', '.join(t4['sem_ficha'])} |", "", f"Fonte: {t4['fonte']}."]
    print("\n".join(m))


if __name__ == "__main__":
    main()
