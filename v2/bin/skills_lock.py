#!/usr/bin/env python3
"""skills_lock.py - lockfile das skills instaladas (TASK-1196, plano TASK-1187 E9).

Lockfile: v2/lib/skills.lock.json = {"versao": 1, "skills": [{"nome", "sha256", "estado", "data"}]}.
Estado do ciclo de vida: rascunho | sombra | ativa | aposentada. O hash e o agregado da pasta da skill,
o MESMO calculo do v2/bin/skill_scan.py (rel + NUL + sha256 do arquivo + LF, ordem alfabetica).

  --check   (padrao) reprova (exit 1) se: o hash de uma skill mudou sem atualizar o lock; skill instalada
            fora do lock; entrada do lock sem pasta (exceto aposentada); estado invalido; o NOME ou a
            DESCRICAO de alguma skill cita um Client ativo (lista de state.json). Nada e executado.
  --write   regrava o lock com os hashes atuais. Skill nova entra com --estado (padrao rascunho);
            skill que ja estava no lock mantem o estado. E o ato consciente de "atualizar o lock".

  --promover <nome> --por <outra mao>  move o rascunho de .claude/skills-rascunho para .claude/skills e o marca
            (--estado sombra|ativa, padrao sombra). RECUSA se --por for vazio ou "alia" (ativar exige outra mao),
            se o nome nao for rascunho no lock ou se o skill_scan reprovar.

  --mesclar <lock do produto>  (update-engine) atualiza no --lock so as skills que o produto entrega; as de oficio da
            instancia ficam intactas. O lock do produto so nasce de --write (nunca a mao) sobre as skills que ele entrega.

  --skills <pasta> --lock <arquivo> --state <state.json>  substituem os caminhos padrao (testes).
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.dirname(HERE)
ROOT = os.path.dirname(V2)
ESTADOS = ("rascunho", "sombra", "ativa", "aposentada")


def hash_agregado(pasta: str) -> str:
    agreg = hashlib.sha256()
    for raiz, dirs, nomes in os.walk(pasta):
        dirs.sort()
        for n in sorted(nomes):
            p = os.path.join(raiz, n)
            if os.path.islink(p):
                continue
            rel = os.path.relpath(p, pasta).replace("\\", "/")
            with open(p, "rb") as f:
                h = hashlib.sha256(f.read()).hexdigest()
            agreg.update(rel.encode() + b"\0" + h.encode() + b"\n")
    return agreg.hexdigest()


def descricao(pasta: str) -> str:
    """Valor de `description:` do frontmatter da SKILL.md (inline, entre aspas ou bloco > / |)."""
    p = os.path.join(pasta, "SKILL.md")
    if not os.path.isfile(p):
        return ""
    t = open(p, encoding="utf-8-sig", errors="replace").read()
    m = re.match(r"---\r?\n(.*?)\r?\n---", t, re.S)
    if not m:
        return ""
    linhas = m.group(1).splitlines()
    for i, ln in enumerate(linhas):
        mk = re.match(r"^description\s*:\s*(.*)$", ln)
        if not mk:
            continue
        partes = [mk.group(1)]
        for nx in linhas[i + 1:]:
            if re.match(r"^\S", nx):
                break
            partes.append(nx)
        return " ".join(x.strip() for x in partes)
    return ""


def clients_ativos(state_path: str) -> list[str]:
    with open(state_path, encoding="utf-8-sig") as f:
        st = json.load(f)
    return [c["id"] for c in st.get("clients", []) if str(c.get("status", "")).lower() == "active" and c.get("id")]


def cita(texto: str, cid: str) -> bool:
    return re.search(r"(?<![\w-])" + re.escape(cid) + r"(?![\w-])", texto, re.I) is not None


def cita_nome(nome: str, cid: str) -> bool:
    # nome de pasta e kebab-case: o hifen separa palavras, entao "zeta-fx-ajuda" cita "zeta-fx"
    return re.search(r"(?<![A-Za-z0-9_])" + re.escape(cid) + r"(?![A-Za-z0-9_])", nome, re.I) is not None


def pastas_skill(skills_dir: str) -> list[str]:
    if not os.path.isdir(skills_dir):
        return []
    return sorted(n for n in os.listdir(skills_dir) if os.path.isdir(os.path.join(skills_dir, n)))


def carrega_lock(lock: str) -> tuple[dict, list[str]]:
    if not os.path.isfile(lock):
        return {}, [f"lockfile ausente: {lock}"]
    try:
        d = json.load(open(lock, encoding="utf-8-sig"))
        itens = d["skills"]
        return {e["nome"]: e for e in itens}, []
    except (ValueError, KeyError, TypeError) as exc:
        return {}, [f"lockfile invalido: {exc!r}"]


def check(skills_dir: str, lock: str, state: str) -> list[str]:
    por_nome, erros = carrega_lock(lock)
    if erros:
        return erros
    try:
        ativos = clients_ativos(state)
    except (OSError, ValueError) as exc:
        return [f"state.json ilegivel ({state}): {exc!r}"]
    if not ativos:
        erros.append("state.json sem Client ativo: a prova de nome/descricao nao tem contra o que rodar")
    pastas = pastas_skill(skills_dir)
    for n in pastas:
        pasta = os.path.join(skills_dir, n)
        e = por_nome.get(n)
        if e is None:
            erros.append(f"{n}: skill instalada fora do lockfile")
        else:
            if e.get("estado") == "rascunho":
                erros.append(f"{n}: estado rascunho dentro de .claude/skills (rascunho mora em skills-rascunho; promover exige --promover {n} --por <outra mao>)")
            if e.get("estado") not in ESTADOS:
                erros.append(f"{n}: estado '{e.get('estado')}' invalido (use {'|'.join(ESTADOS)})")
            if e.get("sha256") != hash_agregado(pasta):
                erros.append(f"{n}: hash mudou sem atualizar o lock (skills_lock.py --write)")
            if not e.get("data"):
                erros.append(f"{n}: entrada do lock sem data")
        desc = descricao(pasta)
        for cid in ativos:
            if cita_nome(n, cid):
                erros.append(f"{n}: o NOME cita o Client ativo '{cid}' (skill e biblioteca de oficio, sem nome de Client)")
            if cita(desc, cid):
                erros.append(f"{n}: a DESCRICAO cita o Client ativo '{cid}'")
    for n, e in por_nome.items():
        if n not in pastas and e.get("estado") not in ("aposentada", "rascunho"):
            erros.append(f"{n}: esta no lock mas a pasta nao existe (marque aposentada ou remova)")
    return erros


def write(skills_dir: str, lock: str, estado_novo: str) -> int:
    antigo, _ = carrega_lock(lock)
    hoje = datetime.date.today().isoformat()
    saida = []
    for n in pastas_skill(skills_dir):
        h = hash_agregado(os.path.join(skills_dir, n))
        e = antigo.get(n)
        if e and e.get("sha256") == h:
            saida.append(e)
        else:
            saida.append({"nome": n, "sha256": h, "estado": e.get("estado", estado_novo) if e else estado_novo, "data": hoje})
    for n, e in antigo.items():  # aposentadas sem pasta ficam registradas
        if e.get("estado") in ("aposentada", "rascunho") and n not in pastas_skill(skills_dir):
            saida.append(e)
    os.makedirs(os.path.dirname(lock), exist_ok=True)
    with open(lock, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"versao": 1, "skills": saida}, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"lock gravado: {len(saida)} skills em {lock}")
    return 0


def mesclar(origem: str, lock: str) -> int:
    """Atualiza em `lock` SO as entradas das skills que `origem` (lock do produto) entrega; as demais ficam intactas."""
    novo, erros = carrega_lock(origem)
    if erros:
        print("RECUSADO: " + "; ".join(erros))
        return 1
    atual, _ = carrega_lock(lock)
    atual.update(novo)
    os.makedirs(os.path.dirname(lock), exist_ok=True)
    with open(lock, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"versao": 1, "skills": list(atual.values())}, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"lock mesclado: {len(novo)} skills do produto, {len(atual) - len(novo)} da instancia intactas")
    return 0


def promover(nome: str, por: str, estado: str, skills_dir: str, rasc_dir: str, lock: str) -> int:
    if not por.strip() or por.strip().lower() == "alia":
        print("RECUSADO: --por tem de ser o nome de OUTRA mao (nem vazio, nem 'alia')")
        return 1
    if estado not in ("sombra", "ativa"):
        print("RECUSADO: promover so para sombra ou ativa")
        return 1
    por_nome, erros = carrega_lock(lock)
    e = por_nome.get(nome)
    origem = os.path.join(rasc_dir, nome)
    if erros or not e or e.get("estado") != "rascunho" or not os.path.isdir(origem):
        print(f"RECUSADO: {nome} nao e rascunho no lock com pasta em {rasc_dir}")
        return 1
    if os.path.exists(os.path.join(skills_dir, nome)):
        print(f"RECUSADO: {nome} ja existe em {skills_dir}")
        return 1
    import skill_scan
    r = skill_scan.scan_skill(origem, None, False, skill_scan.carrega_allow(skill_scan.ALLOW_PADRAO))
    if r["veredito"] != "PASSA":
        print(f"RECUSADO: skill_scan reprovou {nome}: {r['motivos']}")
        return 1
    import shutil
    shutil.move(origem, os.path.join(skills_dir, nome))
    e.update({"estado": estado, "sha256": hash_agregado(os.path.join(skills_dir, nome)),
              "data": datetime.date.today().isoformat(), "promovido_por": por.strip()})
    with open(lock, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"versao": 1, "skills": list(por_nome.values())}, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"PROMOVIDO {nome} -> {estado} por {por.strip()}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--check", action="store_true")
    g.add_argument("--write", action="store_true")
    ap.add_argument("--estado", default=None, choices=ESTADOS)
    ap.add_argument("--promover", default=None)
    ap.add_argument("--mesclar", default=None, help="lock do produto: atualiza so as entradas das skills que ele entrega")
    ap.add_argument("--por", default="")
    ap.add_argument("--rascunhos", default=os.path.join(ROOT, ".claude", "skills-rascunho"))
    ap.add_argument("--skills", default=os.path.join(ROOT, ".claude", "skills"))
    ap.add_argument("--lock", default=os.path.join(V2, "lib", "skills.lock.json"))
    ap.add_argument("--state", default=os.path.join(ROOT, "state.json"))
    a = ap.parse_args()
    if a.mesclar:
        return mesclar(a.mesclar, a.lock)
    if a.promover:
        return promover(a.promover, a.por, a.estado or "sombra", a.skills, a.rascunhos, a.lock)
    if a.write:
        return write(a.skills, a.lock, a.estado or "rascunho")
    erros = check(a.skills, a.lock, a.state)
    for e in erros:
        print("FAIL " + e)
    if not erros:
        print(f"skills_lock: OK ({len(pastas_skill(a.skills))} skills em dia com o lock)")
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
