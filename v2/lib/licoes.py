# -*- coding: utf-8 -*-
"""licoes.py - F5 (TASK-956): o REPORT fecha o loop. Registro estruturado de licoes por Client.

Mora ao lado do ledger (`<ledger>.licoes.json`, {client: [licao]}), nunca no state.json: o gancho
(dispatch.py) nao le este arquivo; so a CLI da espinha (task.py) e o brief. Licao: id (LIC-001, por
Client), task, motivo, titulo (o que falhou), causa, trava (a prova/trava instalada ou "nenhuma"),
status (aberta|fechada), evidencia (so quando fechada). Fechar exige o NOME da prova ou trava.
So biblioteca padrao.
"""
from __future__ import annotations

import json
import re

import trava

MOTIVOS = ("validate_fail", "teto_estourado", "orquestradora_no_dominio", "recusa_de_trava")
_VAZIO = {"", "nenhuma", "nenhum", "n/a", "na", "-", "nada", "todo", "tbd"}
_RECUSAS = ("phase_refused", "validador_igual_executor", "pacote_invalido")


def caminho(ledger_path: str) -> str:
    return ledger_path + ".licoes.json"


def ler(ledger_path: str) -> dict:
    try:
        with open(caminho(ledger_path), "r", encoding="utf-8") as fh:
            d = json.load(fh)
        return d if isinstance(d, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def abertas(ledger_path: str, client: str, exceto_task: str = "") -> list[dict]:
    return [l for l in ler(ledger_path).get(client, []) if l.get("status") == "aberta" and l.get("task") != exceto_task]


def resumo(licoes: list[dict]) -> list[dict]:
    """So id, titulo e causa (curto) - o que entra no pacote e no recibo de analyze."""
    return [{"id": l["id"], "titulo": l.get("titulo", "")[:120], "causa": l.get("causa", "")[:160]} for l in licoes]


def motivos_da_tarefa(task: dict, events: list[dict]) -> list[tuple[str, str]]:
    """[(motivo, causa)] do que deu errado nesta Task, lido do veredito e dos eventos do ledger."""
    tid = task.get("id")
    meus = [e for e in events if e.get("task_id") == tid]
    out: list[tuple[str, str]] = []
    val = task.get("validacao") or {}
    if val.get("veredito") == "FAIL":
        falhos = [f"{c.get('id')}: {c.get('evidencia', '')}" for c in val.get("criterios", []) if c.get("veredito") == "FAIL"]
        out.append(("validate_fail", task.get("root_cause") or "; ".join(falhos) or "validate reprovou"))
    for e in meus:
        if e.get("event") == "teto_estourado":
            out.append(("teto_estourado", f"{e.get('tokens')} tokens contra teto {e.get('teto_tokens')}"))
            break
    if any(e.get("event") == "orquestradora_no_dominio" for e in meus):
        out.append(("orquestradora_no_dominio", "a sessao principal editou no codePath durante o execute"))
    rec = [e for e in meus if e.get("event") in _RECUSAS]
    if rec:
        out.append(("recusa_de_trava", ", ".join(sorted({e["event"] for e in rec}))))
    return out


def registrar(ledger_path: str, task: dict, events: list[dict]) -> list[dict]:
    """Grava uma licao ABERTA por (Task, motivo) ainda nao registrada. Idempotente. Falha de escrita nunca
    desfaz a transicao (devolve o que conseguiu)."""
    cli = task.get("client") or ""
    novos = motivos_da_tarefa(task, events)
    if not cli or not novos:
        return []
    criadas: list[dict] = []
    p = caminho(ledger_path)
    try:
        with trava.trava(p):
            d = ler(ledger_path)
            lista = d.setdefault(cli, [])
            for motivo, causa in novos:
                if any(l.get("task") == task.get("id") and l.get("motivo") == motivo for l in lista):
                    continue
                lic = {"id": f"LIC-{len(lista) + 1:03d}", "task": task.get("id"), "motivo": motivo,
                       "titulo": f"{motivo}: {task.get('title') or task.get('id')}", "causa": causa,
                       "trava": "nenhuma", "status": "aberta"}
                lista.append(lic)
                criadas.append(lic)
            if criadas:
                trava.gravar_atomico(p, json.dumps(d, ensure_ascii=False))
    except Exception:
        pass
    return criadas


def fechar(ledger_path: str, client: str, licao_id: str, evidencia: str) -> dict:
    """Fecha a licao SO com a evidencia: o nome da prova ou trava que a cobre. Devolve {ok, ...}."""
    ev = (evidencia or "").strip()
    if len(ev) < 4 or ev.lower() in _VAZIO:
        return {"ok": False, "regra": "licao_sem_evidencia",
                "error": "fechar licao exige --evidencia: o nome da prova ou trava que a cobre"}
    p = caminho(ledger_path)
    with trava.trava(p):
        d = ler(ledger_path)
        lic = next((l for l in d.get(client, []) if l.get("id") == licao_id), None)
        if lic is None:
            return {"ok": False, "regra": "licao_inexistente", "error": "licao nao encontrada", "id_recebido": licao_id}
        lic.update({"status": "fechada", "trava": ev, "evidencia": ev})
        trava.gravar_atomico(p, json.dumps(d, ensure_ascii=False))
    return {"ok": True, "licao": lic}


def citadas(abertas_: list[dict], *textos: str) -> list[str]:
    """Criterio de relevancia (deterministico): o id da licao aparece no plano ou nos criterios."""
    t = "\n".join(x for x in textos if x)
    return [l["id"] for l in abertas_ if re.search(r"(?<![A-Za-z0-9-])" + re.escape(l["id"]) + r"(?![0-9])", t)]


def reincidencias(d: dict) -> list[dict]:
    """Insumo do RSI: (Client, motivo) com 2+ licoes. `trava_nao_fez_efeito` = uma ja FECHADA e o mesmo
    motivo voltou depois (a trava instalada nao segurou)."""
    out = []
    for cli, lista in d.items():
        por: dict[str, list[dict]] = {}
        for l in lista:
            por.setdefault(l.get("motivo", ""), []).append(l)
        for motivo, ls in por.items():
            if len(ls) >= 2:
                out.append({"client": cli, "motivo": motivo, "n": len(ls), "ids": [l["id"] for l in ls],
                            "trava_nao_fez_efeito": any(l.get("status") == "fechada" for l in ls[:-1])})
    return out
