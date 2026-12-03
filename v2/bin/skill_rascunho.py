#!/usr/bin/env python3
"""skill_rascunho.py - a Alia rascunha skill sozinha; ATIVAR exige outra mao (TASK-1199, plano TASK-1187 E12).

  detectar [--dia AAAA-MM-DD]   le os `skill_sombra` do dia com escolhida None, agrupa por TIPO e, com 3 ou mais
                                Tasks distintas no mesmo tipo, cria o rascunho. Sem modelo, so stdlib.
  de-audio <arquivo.txt>        mesmo rascunho a partir de uma transcricao (o texto vira "Pedido de origem").

REGRA DE TIPO (simples): chave = `type` da Task no state.json + as 2 primeiras palavras significativas do titulo
(minusculas, sem acento, 4+ letras, fora da lista de palavras vazias). Task fora do state.json nao agrupa.
Gatilho (decisao do CEO): 3 Tasks distintas do mesmo tipo, sem skill, no mesmo dia.

O rascunho nasce em `.claude/skills-rascunho/<nome>/SKILL.md` (FORA de `.claude/skills`, o host nunca o carrega),
passa pelo skill_scan e entra em `v2/lib/skills.lock.json` com estado `rascunho`. Idempotente: nome ja existente
(pasta ou lock) nao e recriado. Promover: `skills_lock.py --promover <nome> --por <outra mao>`.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.dirname(HERE)
ROOT = os.path.dirname(V2)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(V2, "lib"))
import skill_scan  # noqa: E402
import skills_lock  # noqa: E402

MINIMO = 3
VAZIAS = set("""para com sem sobre entre como mais menos mas que uma uns umas dos das nos nas pelo pela este esta esse essa
isso tudo todo toda todos todas fazer faca criar ajustar corrigir novo nova task the and from with into""".split())


def _norm(t: str) -> str:
    return unicodedata.normalize("NFKD", str(t).lower()).encode("ascii", "ignore").decode()


def palavras(titulo: str, n: int = 2) -> list[str]:
    out: list[str] = []
    for w in re.findall(r"[a-z0-9]+", _norm(titulo)):
        if len(w) >= 4 and w not in VAZIAS and not w.isdigit() and w not in out:
            out.append(w)
        if len(out) == n:
            break
    return out


def _dia(ts) -> str:
    return datetime.date.fromtimestamp(float(ts)).isoformat()


def agrupar(eventos: list[dict], tasks: dict, dia: str) -> dict[str, dict]:
    """chave -> {tipo, palavras, tasks:{id: titulo}} so com skill_sombra do dia, escolhida None, Task conhecida."""
    grupos: dict[str, dict] = {}
    for e in eventos:
        if e.get("event") != "skill_sombra" or e.get("escolhida") is not None or not e.get("ts"):
            continue
        if _dia(e["ts"]) != dia:
            continue
        t = tasks.get(e.get("task_id"))
        if not t or not t.get("type"):
            continue
        pal = palavras(t.get("title", ""))
        if not pal:
            continue
        chave = "-".join([_norm(t["type"]).replace(" ", "-")] + pal)
        g = grupos.setdefault(chave, {"tipo": t["type"], "palavras": pal, "tasks": {}})
        g["tasks"][t["id"]] = t.get("title", "")
    return grupos


def _slug(chave: str) -> str:
    return re.sub(r"[^a-z0-9-]+", "-", chave).strip("-")[:50]


def escreve_rascunho(nome: str, descricao: str, origem: str, corpo_origem: str, rasc_dir: str) -> str:
    pasta = os.path.join(rasc_dir, nome)
    os.makedirs(pasta)
    md = (f"---\nname: {nome}\ndescription: {descricao}\n---\n\n"
          f"# {nome} (RASCUNHO, nao ativa)\n\n"
          f"> Rascunho gerado sozinho em {datetime.date.today().isoformat()}. Nao carrega no host. "
          f"Ativar exige scan verde, leitura segura, ledger e outra mao (v2/lib/skill_ativacao.md).\n\n"
          f"## {origem}\n\n{corpo_origem}\n\n"
          "## Quando usar\n\n[A PREENCHER]\n\n## Metodo\n\n1. [A PREENCHER] passo 1\n2. [A PREENCHER] passo 2\n"
          "3. [A PREENCHER] prova de que ficou pronto\n\n## Quando NAO usar\n\n[A PREENCHER]\n")
    with open(os.path.join(pasta, "SKILL.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(md)
    return pasta


def registra(nome: str, pasta: str, lock: str, extra: dict | None = None) -> None:
    por_nome, _ = skills_lock.carrega_lock(lock)
    itens = list(por_nome.values())
    itens.append({"nome": nome, "sha256": skills_lock.hash_agregado(pasta), "estado": "rascunho",
                  "data": datetime.date.today().isoformat(), **(extra or {})})
    os.makedirs(os.path.dirname(lock), exist_ok=True)
    with open(lock, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"versao": 1, "skills": itens}, f, ensure_ascii=False, indent=2)
        f.write("\n")


def cria(nome: str, descricao: str, origem: str, corpo: str, rasc_dir: str, lock: str) -> tuple[str, str]:
    """Devolve (status, detalhe): criado | existe | reprovado."""
    por_nome, _ = skills_lock.carrega_lock(lock)
    if nome in por_nome or os.path.isdir(os.path.join(rasc_dir, nome)):
        return "existe", nome
    pasta = escreve_rascunho(nome, descricao, origem, corpo, rasc_dir)
    r = skill_scan.scan_skill(pasta, None, False, skill_scan.carrega_allow(skill_scan.ALLOW_PADRAO))
    if r["veredito"] != "PASSA":
        import shutil
        shutil.rmtree(pasta, ignore_errors=True)
        return "reprovado", json.dumps(r["motivos"], ensure_ascii=False)[:300]
    registra(nome, pasta, lock)
    return "criado", pasta


def detectar(ledger_path: str, state: str, dia: str, rasc_dir: str, lock: str) -> list[tuple[str, str, str]]:
    sys.path.insert(0, os.path.join(V2, "lib"))
    import ledger
    eventos = ledger.read_events(ledger_path) if os.path.isfile(ledger_path) else []
    tasks = {t["id"]: t for t in json.load(open(state, encoding="utf-8-sig")).get("tasks", []) if t.get("id")}
    saida = []
    for chave, g in sorted(agrupar(eventos, tasks, dia).items()):
        if len(g["tasks"]) < MINIMO:
            continue
        nome = "rascunho-" + _slug(chave)
        lista = "\n".join(f"- {i}: {t}" for i, t in sorted(g["tasks"].items()))
        desc = f"Rascunho: tarefas do tipo {g['tipo']} sobre {' '.join(g['palavras'])} que se repetiram sem skill em {dia}."
        st, det = cria(nome, desc, "Tasks de origem", f"Tipo `{g['tipo']}`, dia {dia}, {len(g['tasks'])} Tasks sem skill:\n\n{lista}",
                       rasc_dir, lock)
        saida.append((nome, st, det))
    return saida


def de_audio(arquivo: str, rasc_dir: str, lock: str) -> tuple[str, str, str]:
    texto = open(arquivo, encoding="utf-8-sig", errors="replace").read().strip()
    if not texto:
        return ("", "vazio", "transcricao vazia")
    pal = palavras(texto, 3) or ["audio"]
    nome = "rascunho-audio-" + _slug("-".join(pal))
    desc = f"Rascunho a partir de transcricao de audio sobre {' '.join(pal)}."
    st, det = cria(nome, desc, "Pedido de origem", texto, rasc_dir, lock)
    return (nome, st, det)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for nome in ("detectar", "de-audio"):
        p = sub.add_parser(nome)
        if nome == "detectar":
            p.add_argument("--dia", default=datetime.date.today().isoformat())
            p.add_argument("--ledger", default=None)
            p.add_argument("--state", default=os.path.join(ROOT, "state.json"))
        else:
            p.add_argument("arquivo")
        p.add_argument("--rascunhos", default=os.path.join(ROOT, ".claude", "skills-rascunho"))
        p.add_argument("--lock", default=os.path.join(V2, "lib", "skills.lock.json"))
    a = ap.parse_args()
    if a.cmd == "detectar":
        import paths
        res = detectar(a.ledger or paths.ledger_path(), a.state, a.dia, a.rascunhos, a.lock)
        for n, st, det in res:
            print(f"{st.upper()} {n} {det}")
        print(f"detectar {a.dia}: {sum(1 for r in res if r[1] == 'criado')} criado(s), {len(res)} grupo(s) com {MINIMO}+ Tasks")
        return 1 if any(r[1] == "reprovado" for r in res) else 0
    n, st, det = de_audio(a.arquivo, a.rascunhos, a.lock)
    print(f"{st.upper()} {n} {det}")
    return 0 if st in ("criado", "existe") else 1


if __name__ == "__main__":
    sys.exit(main())
