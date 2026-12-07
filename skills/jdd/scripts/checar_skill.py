#!/usr/bin/env python3
"""checar_skill.py - autoteste da skill jdd e do contrato com quem a usa.

Reprova (exit 1):
  - SKILL.md acima do orçamento (120 linhas, 7.000 caracteres) ou sem name/description/trigger/provenance;
  - referência acima de 90 linhas;
  - arquivo citado entre crases que não existe (link morto);
  - a seção "## Especialista" mandando rodar comando (especialista pode não ter Bash);
  - consumidor sem Read (não consegue nem ler o pacote).
Mostra o que cada consumidor consegue fazer pelas ferramentas reais dele.

Uso: python checar_skill.py [--agentes .claude/agents] [--consumidores a,b,c]
"""
from __future__ import annotations

import argparse
import os
import re
import sys

RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
CONSUMIDORES = ""  # vazio: acha sozinho os especialistas de UX (citam a skill ou "UX" na descrição)
RE_CITADO = re.compile(r"`((?:scripts|referencias|modelos|exemplos|testes)/[^`\s]+)`")
RE_COMANDO = re.compile(r"\bpython\b|\bnode\b|\bnpx\b|\bbash\b|\.py\b|\.mjs\b", re.I)


def achar_agentes():
    d = RAIZ
    for _ in range(8):
        cand = os.path.join(d, ".claude", "agents")
        if os.path.isdir(cand):
            return cand
        d = os.path.dirname(d)
    return None


def consumidores_de_ux(agentes):
    achados = []
    for arq in sorted(os.listdir(agentes)):
        if arq.endswith(".md"):
            with open(os.path.join(agentes, arq), encoding="utf-8", errors="replace") as fh:
                t = fh.read()
            desc = re.search(r"^description:\s*(.+)$", t, re.M)
            if re.search(r"\bjdd\b|jornada-primeiro", t) or (desc and re.search(r"\bUX\b", desc.group(1))):
                achados.append(arq[:-3])
    return achados


def checar(agentes=None, consumidores=CONSUMIDORES):
    falhas, notas = [], []
    with open(os.path.join(RAIZ, "SKILL.md"), encoding="utf-8") as fh:
        skill = fh.read()
    linhas = skill.count("\n") + 1
    if linhas > 120 or len(skill) > 7000:
        falhas.append(f"SKILL.md acima do orçamento: {linhas} linhas, {len(skill)} caracteres (teto 120 e 7000)")
    fm = re.match(r"---\n(.*?)\n---", skill, re.S)
    for campo in ("name", "description", "trigger", "provenance"):
        if not fm or not re.search(rf"^{campo}:", fm.group(1), re.M):
            falhas.append(f"frontmatter sem '{campo}'")
    ref = os.path.join(RAIZ, "referencias")
    for nome in sorted(os.listdir(ref)) if os.path.isdir(ref) else []:
        with open(os.path.join(ref, nome), encoding="utf-8") as fh:
            n = fh.read().count("\n") + 1
        if n > 90:
            falhas.append(f"referencias/{nome} com {n} linhas (teto 90)")
    for c in sorted(set(RE_CITADO.findall(skill))):
        alvo = c.split(" ")[0].rstrip(".,;:")
        if not os.path.exists(os.path.join(RAIZ, alvo)):
            falhas.append(f"link morto no SKILL.md: {alvo}")
    m = re.search(r"^## Especialista.*?(?=^## |\Z)", skill, re.S | re.M)
    if not m:
        falhas.append("SKILL.md sem a seção '## Especialista'")
    else:
        for ln in m.group(0).splitlines()[1:]:  # o título pode citar Bash; o corpo não pode mandar rodar
            if RE_COMANDO.search(ln):
                falhas.append(f"seção Especialista manda rodar comando: {ln.strip()[:80]}")

    agentes = agentes or achar_agentes()
    if agentes and os.path.isdir(agentes):
        nomes = [c.strip() for c in consumidores.split(",") if c.strip()] or consumidores_de_ux(agentes)
        if not nomes:
            notas.append("nenhum especialista de UX achado: contrato dos consumidores não conferido")
        for nome in nomes:
            p = os.path.join(agentes, nome + ".md")
            if not os.path.isfile(p):
                notas.append(f"{nome}: persona não achada (pulado)")
                continue
            with open(p, encoding="utf-8") as fh:
                m = re.search(r"^tools:\s*(.+)$", fh.read(), re.M)
            tools = {t.strip() for t in (m.group(1) if m else "").split(",")}
            if "Read" not in tools:
                falhas.append(f"{nome}: sem Read, não consegue ler o pacote")
                continue
            degrau = ("roda a auditoria e os testes de jornada sozinho" if "Bash" in tools
                      else "recebe a auditoria no brief; os testes de jornada rodam na sessão principal")
            notas.append(f"{nome}: {degrau}")
    else:
        notas.append("pasta de agentes não achada: contrato dos consumidores não conferido")
    return falhas, notas


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--agentes")
    ap.add_argument("--consumidores", default=CONSUMIDORES)
    a = ap.parse_args(argv)
    falhas, notas = checar(a.agentes, a.consumidores)
    for n in notas:
        print(f"  · {n}")
    if falhas:
        print(f"REPROVADO ({len(falhas)}):")
        for f in falhas:
            print(f"  - {f}")
        return 1
    print("APROVADO: skill dentro do orçamento, sem link morto, contrato com consumidores ok.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
