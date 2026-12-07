#!/usr/bin/env python3
"""checar_jornada.py - portão do relatório de jornada (4.0). Exit 0 aprova, exit 1 reprova.

O portão não tenta adivinhar mentira no texto. A prova de cada achado é um TESTE DE JORNADA executável:
um .js que roda no app real (scripts/rodar_no_navegador.py) e devolve "FALHOU: <o que a pessoa vê>"
enquanto o defeito existe e "PASSOU" depois do conserto. O portão confere só:

  - formato: seções Inventário, Achados, Melhorias e A conferir; tabela de achados com as colunas do modelo;
    no máximo 5 achados; classe ou regra conhecida; gravidade válida; seção vazia diz "nenhum";
    nenhum placeholder do modelo esquecido;
  - o `onde` de cada achado é arquivo:linha que existe no código (--codigo);
  - o teste de cada achado existe, roda no app e FALHA (devolve texto que começa com FALHOU).

Uso: python checar_jornada.py RELATORIO.md --codigo PASTA_DO_APP [--sem-navegador]
--sem-navegador só confere o formato (para quando o Playwright não está instalado); nunca aprova achado.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
REGRAS = os.path.join(AQUI, "..", "referencias", "regras.md")
GRAVIDADES = {"bloqueia", "atrapalha", "incomoda"}
CLASSES = {"SEM AÇÃO", "VAZIO", "REPETIDA", "SEM TECLADO", "ÓRFÃ", "VOLTAR PERDE", "CONTEXTO PRESO",
           "CAMPO NINGUÉM LÊ", "SÓ VISUAL", "NINGUÉM LÊ", "NUNCA USADO", "BECO"}
COLUNAS = ["#", "tela", "classe", "gravidade", "onde", "teste", "correção"]
RE_PLACEHOLDER = re.compile(r"<[a-zà-ú]+(?: [a-zà-ú]+){0,6}>|\bTODO\b|AAAA-MM-DD|NomeDaTela")


def secoes(texto):
    out, atual = {}, None
    for ln in texto.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", ln)
        if m:
            atual = m.group(1).strip().lower()
            out[atual] = []
        elif atual:
            out[atual].append(ln)
    return out


def tabela(linhas):
    rows = [ln for ln in linhas if ln.strip().startswith("|")]
    if len(rows) < 2:
        return None, []
    cab = [c.strip().lower() for c in rows[0].strip().strip("|").split("|")]
    corpo = []
    for r in rows[2:]:
        cel = [c.strip() for c in re.split(r"(?<!\\)\|", r.strip().strip("|"))]
        corpo.append(dict(zip(cab, cel)))
    return cab, corpo


def regras_conhecidas():
    try:
        with open(REGRAS, encoding="utf-8") as fh:
            return set(re.findall(r"\bR\d{2}\b", fh.read()))
    except OSError:
        return set()


def rodar_teste(teste, codigo):
    p = subprocess.run([sys.executable, os.path.join(AQUI, "rodar_no_navegador.py"), teste],
                       capture_output=True, text=True, encoding="utf-8", timeout=120,
                       env=dict(os.environ, APP_RAIZ=os.path.abspath(codigo)))
    return p.returncode, (p.stdout or "").strip(), (p.stderr or "").strip()


def checar(caminho, codigo, navegador=True):
    falhas = []
    with open(caminho, encoding="utf-8") as fh:
        texto = fh.read()
    base = os.path.dirname(os.path.abspath(caminho))
    sec = secoes(texto)
    for nome in ("inventário", "achados", "melhorias", "a conferir"):
        if nome not in sec:
            falhas.append(f"falta a seção '## {nome.capitalize()}'")
    if "melhorias" in sec:
        sys.path.insert(0, AQUI)
        from checar_blueprint import melhorias_falhas
        falhas += melhorias_falhas(sec["melhorias"])
    sem_crase = re.sub(r"`[^`]*`", "", texto)
    for m in RE_PLACEHOLDER.finditer(sem_crase):
        falhas.append(f"placeholder do modelo esquecido: {m.group(0)}")
    for nome in ("achados", "a conferir"):
        corpo = "\n".join(sec.get(nome, [])).strip()
        if nome in sec and not corpo:
            falhas.append(f"seção '{nome}' vazia: escreva 'nenhum' se não há nada")
    cab, achados = tabela(sec.get("achados", []))
    if cab is None:
        if "achados" in sec and "nenhum" not in "\n".join(sec["achados"]).lower():
            falhas.append("Achados sem tabela e sem 'nenhum'")
        achados = []
    elif [c for c in COLUNAS if c not in cab]:
        falhas.append(f"tabela de achados sem as colunas {[c for c in COLUNAS if c not in cab]}")
        achados = []
    if len(achados) > 5:
        falhas.append(f"{len(achados)} achados no topo (máximo 5; o resto vai para Backlog)")
    regras = regras_conhecidas()
    for a in achados:
        n = a.get("#", "?")
        cl = a.get("classe", "").strip("` ")
        if cl not in CLASSES and cl not in regras:
            falhas.append(f"achado {n}: classe ou regra '{cl}' desconhecida")
        if a.get("gravidade", "").lower() not in GRAVIDADES:
            falhas.append(f"achado {n}: gravidade '{a.get('gravidade')}' (use bloqueia, atrapalha ou incomoda)")
        if not a.get("correção"):
            falhas.append(f"achado {n}: sem correção")
        m = re.fullmatch(r"`?([\w./\\-]+\.\w{1,5}):(\d+)`?", a.get("onde", ""))
        if not m:
            falhas.append(f"achado {n}: 'onde' precisa ser arquivo:linha")
        else:
            p = os.path.join(codigo, m.group(1))
            if not os.path.isfile(p):
                falhas.append(f"achado {n}: {m.group(1)} não existe em {codigo}")
            else:
                with open(p, encoding="utf-8", errors="replace") as fh:
                    if int(m.group(2)) > fh.read().count("\n") + 1:
                        falhas.append(f"achado {n}: {m.group(1)} não tem a linha {m.group(2)}")
        teste = a.get("teste", "").strip("` ")
        tp = os.path.join(base, teste)
        if not teste.endswith(".js") or not os.path.isfile(tp):
            falhas.append(f"achado {n}: teste de jornada '{teste}' não existe (um .js ao lado do relatório)")
            continue
        if not navegador:
            falhas.append(f"achado {n}: teste não rodado (--sem-navegador); achado sem prova não aprova")
            continue
        try:
            cod, out, err = rodar_teste(tp, codigo)
        except subprocess.TimeoutExpired:
            falhas.append(f"achado {n}: o teste passou de 120 s")
            continue
        if cod != 0:
            falhas.append(f"achado {n}: o teste não rodou no app ({(err or out)[-200:]})")
        elif not out.startswith("FALHOU"):
            falhas.append(f"achado {n}: o teste não falha no app (devolveu '{out[:80]}'); sem falha não há defeito provado")
    return falhas


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("relatorio")
    ap.add_argument("--codigo", required=True, help="pasta do app")
    ap.add_argument("--sem-navegador", action="store_true")
    a = ap.parse_args(argv)
    if not os.path.isdir(a.codigo):
        print(f"REPROVADO: pasta do código não existe: {a.codigo}")
        return 1
    falhas = checar(a.relatorio, a.codigo, not a.sem_navegador)
    if falhas:
        print(f"REPROVADO ({len(falhas)}):")
        for f in falhas:
            print(f"  - {f}")
        return 1
    print("APROVADO: formato certo e cada achado tem teste de jornada que roda e falha no app.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
