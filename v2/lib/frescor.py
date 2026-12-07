#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""frescor.py - conferencia de FRESCOR do conhecimento de cada Client (TASK-856).

Motivo medido: a 2.0 nao roda nada que diga se o mapa/indice de um Client ficou velho. O sensor
1.x (graph-usage-sensor.ps1) morreu (LAW-MAP L27); L26/L67 apontavam para "memoria | graph-check",
codigo que a 2.0 nunca chamava. Um Client real ficou 45 dias com mapa velho sem nenhum aviso.

So biblioteca padrao, UTF-8 explicito. Funcao pura: recebe a raiz do estudio + o id do Client e
devolve um dict; nunca imprime, nunca decide o que fazer com o resultado (isso e do CLI/hook).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone

CURADOS_EXT = (".md", ".yaml", ".yml", ".json")
DIAS_VELHO = 21
MUDARAM_VELHO = 10  # mudaram > 10 vira VELHO sozinho, sem depender da idade
STATUS_ATIVO = ("ativo", "active")  # estados do Client (2.2.0): so "ativo" e "arquivado"
STATUS_ARQUIVADO = ("arquivado", "retired", "pontual")  # retired/pontual = arquivado, por compatibilidade
PASTA_ARQUIVO = "_arquivo"  # Client arquivado mora em clients/_arquivo/<id>/
INDICE_GERADO = ("MAP.md", "edges.json")
# mapa de CODIGO (absorvido de graph-check.ps1, aposentado na 2.2.2): extensoes que contam e pastas de ruido
CODIGO_EXT = (".md", ".yaml", ".yml", ".json", ".ps1", ".ts", ".tsx", ".js", ".jsx", ".py", ".rs", ".go",
              ".html", ".css", ".sql", ".txt", ".toml", ".sh")
CODIGO_SKIP = (".git", "node_modules", "_backups", "graphify-out", "cache", "dist", "build", ".next",
               "target", "venv", ".venv", "__pycache__", "_retired", "coverage", ".turbo")
CODIGO_VELHO = 10  # mais de 10 arquivos de codigo mais novos que o graph.json = VELHO


def _mtime(path: str) -> float | None:
    try:
        return os.path.getmtime(path)
    except OSError:
        return None


def _iter_curados(knowledge_dir: str):
    """Todo .md/.yaml/.yml/.json sob knowledge_dir, fora graphify-out/cache/loop-reports."""
    for root, dirs, files in os.walk(knowledge_dir):
        dirs[:] = [d for d in dirs if d not in ("graphify-out", "cache", "loop-reports")]
        for fn in files:
            # MAP.md e edges.json sao gerados pelo indice, nao curados: refazer o indice nao envelhece o mapa
            if fn.endswith(CURADOS_EXT) and fn not in INDICE_GERADO:
                yield os.path.join(root, fn)


def _mapa_falso(graph_json: str) -> str | None:
    """Autenticidade minima do mapa (absorvida de InspectGraph): graph.json legivel, com nodes, e
    GRAPH_REPORT.md ao lado. Devolve o motivo, ou None se o mapa e autentico."""
    if not os.path.isfile(os.path.join(os.path.dirname(graph_json), "GRAPH_REPORT.md")):
        return "sem GRAPH_REPORT.md ao lado do graph.json"
    try:
        with open(graph_json, "r", encoding="utf-8") as fh:
            g = json.load(fh)
    except (OSError, ValueError):
        return "graph.json ilegivel"
    if not isinstance(g, dict) or not g.get("nodes"):
        return "graph.json sem nodes"
    return None


def _checar_mapa(client_dir: str, knowledge_dir: str, client_md: str) -> dict:
    candidatos = [
        os.path.join(knowledge_dir, "graphify-out", "graph.json"),
        os.path.join(client_dir, "graphify-out", "graph.json"),
    ]
    mapa_path = next((c for c in candidatos if os.path.isfile(c)), None)
    if mapa_path is None:
        return {"veredito": "AUSENTE", "path": None, "mtime": None, "data": None, "dias": None, "mudaram": 0}
    mtime_mapa = _mtime(mapa_path) or 0.0
    falso = _mapa_falso(mapa_path)
    agora = datetime.now(timezone.utc).timestamp()
    dias_float = (agora - mtime_mapa) / 86400.0
    dias = int(dias_float)  # arredondado para baixo (piso), nunca para cima
    data_mapa = datetime.fromtimestamp(mtime_mapa).strftime("%Y-%m-%d")
    fontes = list(_iter_curados(knowledge_dir)) if os.path.isdir(knowledge_dir) else []
    if os.path.isfile(client_md):
        fontes.append(client_md)
    mudaram = sum(1 for f in fontes if (_mtime(f) or 0) > mtime_mapa)
    veredito = "OK"
    if falso:
        veredito = "FALSO"
    elif mudaram > MUDARAM_VELHO:
        veredito = "VELHO"
    elif dias_float > DIAS_VELHO and mudaram >= 1:
        veredito = "VELHO"
    return {"veredito": veredito, "path": mapa_path, "mtime": mtime_mapa, "data": data_mapa,
            "dias": dias, "mudaram": mudaram, "falso": falso}


def _codepath(client_md: str) -> str | None:
    """codePath declarado no client.md (limpo de crase e barra final), ou None se nao declara."""
    if not os.path.isfile(client_md):
        return None
    with open(client_md, "r", encoding="utf-8") as fh:
        m = _CODEPATH_RE.search(fh.read())
    if not m:
        return None
    return m.group(1).strip().strip("`").rstrip("/\\").strip() or None


def _checar_mapa_codigo(client_md: str) -> dict:
    """Mapa do CODIGO ({codePath}/graphify-out). So existe se o client.md declara codePath.
    Vereditos: SEM_CODIGO (nao conta), CODEPATH_QUEBRADO, AUSENTE, FALSO, VELHO, OK."""
    cp = _codepath(client_md)
    base = {"veredito": "SEM_CODIGO", "code_path": cp, "path": None, "data": None, "novos": 0}
    if cp is None:
        return base
    if not os.path.isdir(cp):
        return dict(base, veredito="CODEPATH_QUEBRADO")
    if os.path.isfile(os.path.join(cp, ".trail", "hook.cjs")):
        # Graft/Trail-code (05/12/2026): mapa tree-sitter que se refaz sozinho a cada consulta, custo zero de modelo
        return dict(base, veredito="OK", path=os.path.join(cp, ".trail"), fonte="graft")
    gj = os.path.join(cp, "graphify-out", "graph.json")
    if not os.path.isfile(gj):
        return dict(base, veredito="AUSENTE")
    mt = _mtime(gj) or 0.0
    novos = 0
    for root, dirs, files in os.walk(cp):
        dirs[:] = [d for d in dirs if d.lower() not in CODIGO_SKIP]
        for fn in files:
            if os.path.splitext(fn)[1].lower() in CODIGO_EXT and (_mtime(os.path.join(root, fn)) or 0) > mt:
                novos += 1
    falso = _mapa_falso(gj)
    dias = (datetime.now().timestamp() - mt) / 86400
    # 05/12: um Client passou 66 dias "OK" com exatamente 10 arquivos novos; agora >= e idade tambem conta
    velho = novos >= CODIGO_VELHO or (dias > DIAS_VELHO and novos >= 1)
    veredito = "FALSO" if falso else ("VELHO" if velho else "OK")
    return dict(base, veredito=veredito, path=gj, data=datetime.fromtimestamp(mt).strftime("%Y-%m-%d"),
                novos=novos, falso=falso)


def _checar_base_externa(studio_root: str, client_id: str, client_dir: str) -> dict:
    """Docs do Client na base de conhecimento externa (05/12/2026), alimentada por script do studio sem custo de modelo.
    Marca de alimentacao = studio/base-docs/<id>.json (tocada a cada rodada). Vereditos: SEM_BASE, OK, VELHO
    (algum .md do Client mais novo que a ultima alimentacao)."""
    marca = os.path.join(studio_root, "studio", "base-docs", f"{client_id}.json")
    if not os.path.isfile(marca):
        return {"veredito": "SEM_BASE", "mudaram": 0}
    mt = _mtime(marca) or 0.0
    mudaram = 0
    for root, dirs, files in os.walk(client_dir):
        dirs[:] = [d for d in dirs if d not in ("graphify-out", "_backups", "node_modules", "cache", ".git", "loop-reports", "dist")]
        for fn in files:
            # MAP.md e regravado pelo proprio fechamento (kb-index): nao conta como doc mudado
            if fn.lower().endswith(".md") and fn not in INDICE_GERADO and (_mtime(os.path.join(root, fn)) or 0) > mt:
                mudaram += 1
    return {"veredito": "VELHO" if mudaram else "OK", "mudaram": mudaram,
            "data": datetime.fromtimestamp(mt).strftime("%Y-%m-%d")}


def _checar_indice(knowledge_dir: str) -> dict:
    indice_path = os.path.join(knowledge_dir, "edges.json")
    if not os.path.isfile(indice_path):
        return {"veredito": "AUSENTE", "path": None}
    mtime_indice = _mtime(indice_path) or 0.0
    mais_novo = False
    if os.path.isdir(knowledge_dir):
        for fn in os.listdir(knowledge_dir):
            full = os.path.join(knowledge_dir, fn)
            # MAP.md nasce na mesma chamada que o edges.json, milissegundos depois: nao conta
            if fn.endswith(".md") and fn not in INDICE_GERADO and os.path.isfile(full) and (_mtime(full) or 0) > mtime_indice:
                mais_novo = True
                break
    return {"veredito": "VELHO" if mais_novo else "OK", "path": indice_path}


def _checar_entregas(client_dir: str) -> dict:
    """Cada subpasta de artifacts/ conta 1, cada arquivo solto conta 1, fora nomes comecando
    com '.' ou '_'. Data do mais recente: para subpasta, o mtime mais novo de arquivo dentro
    dela (2 niveis no maximo)."""
    artifacts_dir = os.path.join(client_dir, "artifacts")
    if not os.path.isdir(artifacts_dir):
        return {"quantidade": 0, "mais_recente": None}
    quantidade = 0
    mais_recente = None
    for nome in os.listdir(artifacts_dir):
        if nome.startswith((".", "_")):
            continue
        full = os.path.join(artifacts_dir, nome)
        quantidade += 1
        if os.path.isfile(full):
            mt = _mtime(full)
        else:
            mt = None
            for root, dirs, files in os.walk(full):
                nivel = root[len(full):].count(os.sep)
                if nivel >= 2:
                    dirs[:] = []
                for fn in files:
                    m = _mtime(os.path.join(root, fn))
                    if m and (mt is None or m > mt):
                        mt = m
        if mt and (mais_recente is None or mt > mais_recente):
            mais_recente = mt
    return {"quantidade": quantidade, "mais_recente": mais_recente}


_VERSAO_CH_RE = re.compile(
    r"^##\s*\[(\d+\.\d+\.\d+)\]\s*-\s*(\d{4}-\d{2}-\d{2})"
    r"|^##\s*(\d+\.\d+\.\d+)\s*-\s*(\d{4}-\d{2}-\d{2})"
)
_CODEPATH_RE = re.compile(r"-\s*\*\*codePath:\*\*\s*(.+)")


def _checar_produto(client_md: str) -> dict | None:
    if not os.path.isfile(client_md):
        return None
    with open(client_md, "r", encoding="utf-8") as fh:
        texto = fh.read()
    code_path = _codepath(client_md)  # aceita crase e barra final
    if code_path is None:
        return None
    changelog = os.path.join(code_path, "CHANGELOG.md")
    if not os.path.isdir(code_path) or not os.path.isfile(changelog):
        return None
    # a MAIOR versao do arquivo, nao a primeira: CHANGELOG fora de ordem existe e ja enganou a medida
    achadas = []
    with open(changelog, "r", encoding="utf-8") as fh:
        for linha in fh:
            m2 = _VERSAO_CH_RE.match(linha.strip())
            if m2:
                achadas.append((m2.group(1) or m2.group(3), m2.group(2) or m2.group(4)))
    if not achadas:
        return None
    versao, data_versao = max(achadas, key=lambda vd: tuple(int(x) for x in vd[0].split(".")))
    # fronteira de numero: "1.0.1" nao pode ser achada dentro de "1.0.10"
    citada = re.search(r"(?<![0-9.])" + re.escape(versao) + r"(?![0-9])", texto)
    ficha = "OK" if citada else "ATRASADA"
    return {"ficha": ficha, "versao": versao, "data": data_versao}


def arquivado(status) -> bool:
    """So existem dois estados de Client: "ativo" e "arquivado" (2.2.0, principio 4). Compatibilidade
    com state.json antigo: "active" = ativo; "retired" e "pontual" = arquivado."""
    return str(status or "").strip().lower() in STATUS_ARQUIVADO


def clientes_ativos(studio_root: str) -> list[str]:
    """Ids de state.json (clients[].id) ativos: status ativo/active (ou vazio) e sem pasta em
    clients/_arquivo/<id>/. Arquivado (arquivado/retired/pontual) fica fora de medidor e de geracao."""
    state_path = os.path.join(studio_root, "state.json")
    if not os.path.isfile(state_path):
        return []
    try:
        with open(state_path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, json.JSONDecodeError):
        return []
    out = []
    for c in data.get("clients", []):
        if not isinstance(c, dict):
            continue
        if arquivado(c.get("status")):
            continue
        cid = c.get("id")
        if not cid:
            continue
        if os.path.isdir(os.path.join(studio_root, "clients", PASTA_ARQUIVO, cid)):
            continue
        out.append(cid)
    return out


DESIGN_FORA = ("DESIGN.md", "docs/DESIGN.md", "brand/DESIGN.md")  # canonico unico: squad/knowledge/DESIGN.md
_TOPO_INI = "<!-- onde-esta:inicio"
_TOPO_FIM = "<!-- onde-esta:fim -->"


def aplicar_topo(client_md: str, client_id: str) -> bool:
    """Grava (ou atualiza) no topo do client.md o bloco fixo "onde esta cada coisa", gerado do template
    v2/lib/client-onde-esta.tmpl. Idempotente. Devolve True se o arquivo mudou."""
    if not os.path.isfile(client_md):
        return False
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "client-onde-esta.tmpl"), "r", encoding="utf-8") as fh:
        bloco = fh.read().strip("\n").replace("{id}", client_id)
    with open(client_md, "r", encoding="utf-8", newline="") as fh:
        texto = fh.read()
    crlf = "\r\n" in texto
    texto = texto.replace("\r\n", "\n")
    ini, fim = texto.find(_TOPO_INI), texto.find(_TOPO_FIM)
    if ini != -1 and fim > ini:
        novo = texto[:ini] + bloco + texto[fim + len(_TOPO_FIM):]
    else:
        linhas = texto.split("\n")
        pos = next((i + 1 for i, ln in enumerate(linhas) if ln.startswith("# ")), 0)
        novo = "\n".join(linhas[:pos] + ["", bloco, ""] + linhas[pos:])
    if novo == texto:
        return False
    with open(client_md, "w", encoding="utf-8", newline="") as fh:
        fh.write(novo.replace("\n", "\r\n") if crlf else novo)
    return True


def _refazer_indice(studio_root: str, client_dir: str, knowledge_dir: str) -> tuple[bool, str]:
    """Roda scripts/kb-index.ps1 (custo zero de modelo) sobre squad/knowledge. (ok, motivo)."""
    raiz_motor = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    script = next((p for p in (os.path.join(studio_root, "scripts", "kb-index.ps1"),
                               os.path.join(raiz_motor, "scripts", "kb-index.ps1")) if os.path.isfile(p)), None)
    exe = shutil.which("powershell") or shutil.which("pwsh")
    if script is None or exe is None:
        return False, "scripts/kb-index.ps1 ou powershell nao encontrado"
    try:
        r = subprocess.run([exe, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", script, "-KnowledgePath", knowledge_dir],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180, cwd=client_dir)
    except (OSError, subprocess.SubprocessError) as exc:
        return False, str(exc)[:200]
    if r.returncode != 0:
        return False, ((r.stdout or "") + (r.stderr or "")).strip()[-300:] or f"exit {r.returncode}"
    if not os.path.isfile(os.path.join(knowledge_dir, "edges.json")):
        return False, "kb-index saiu 0 mas nao gerou edges.json"
    return True, ""


def _marcar_mapa(client_id: str, client_dir: str, knowledge_dir: str, client_md: str) -> dict:
    """Marca o mapa semantico (o que custa modelo) para refazer SO dos arquivos que mudaram depois dele:
    grava squad/knowledge/graphify-out/refazer.json. Mapa ausente = todos. Sem mudanca, apaga a marca."""
    mapa = os.path.join(knowledge_dir, "graphify-out", "graph.json")
    ref = _mtime(mapa)
    fontes = list(_iter_curados(knowledge_dir)) if os.path.isdir(knowledge_dir) else []
    if os.path.isfile(client_md):
        fontes.append(client_md)
    mudados = sorted(os.path.relpath(f, client_dir).replace(os.sep, "/") for f in fontes if ref is None or (_mtime(f) or 0) > ref)
    marca = os.path.join(knowledge_dir, "graphify-out", "refazer.json")
    if ref is not None and not mudados:
        if os.path.isfile(marca):
            os.remove(marca)
        return {"mapa": "EM_DIA", "arquivos": 0}
    os.makedirs(os.path.dirname(marca), exist_ok=True)
    with open(marca, "w", encoding="utf-8") as fh:
        json.dump({"quando": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                   "motivo": "mapa ausente" if ref is None else "arquivos mudaram depois do mapa",
                   "arquivos": mudados,
                   "como": f"/graphify clients/{client_id}/squad/knowledge (refazer so estes arquivos)"},
                  fh, ensure_ascii=False, indent=2)
    return {"mapa": "MARCADO", "arquivos": len(mudados)}


def _graphify_update(code_path: str) -> tuple[bool, str]:
    """Runner padrao do mapa de codigo: `python -m graphify update <codePath>` (custo zero de modelo)."""
    try:
        r = subprocess.run([sys.executable, "-m", "graphify", "update", code_path], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=900)
    except (OSError, subprocess.SubprocessError) as exc:
        return False, str(exc)[:200]
    if r.returncode != 0:
        return False, ((r.stdout or "") + (r.stderr or "")).strip()[-300:] or f"exit {r.returncode}"
    return True, ""


def recibo_de_fechamento(studio_root: str, client_id: str, runner=None) -> dict:
    """Fechamento de entrega do Client (2.2.2): REFAZ e so fecha em dia. Roda o indice (kb-index), marca o
    mapa semantico, grava o topo da ficha, atualiza o mapa de codigo VELHO (`graphify update`, fail-soft com
    motivo; `runner(code_path) -> (ok, motivo)` injetavel) e REAVALIA. TRAVA UNICA: se o Client nao ficou em
    dia, ok=False com `falta` (motivos) e `como`. Client sem pasta no estudio: ok, sem recibo."""
    client_dir = os.path.join(studio_root, "clients", client_id)
    if not os.path.isdir(client_dir):
        return {"ok": True, "recibo": None}
    runner = runner or _graphify_update
    knowledge_dir = os.path.join(client_dir, "squad", "knowledge")
    client_md = os.path.join(client_dir, "client.md")
    falta: list[str] = []
    indice_refeito, mapa_marcado, codigo_refeito = False, None, None
    try:
        aplicar_topo(client_md, client_id)
    except OSError as exc:
        falta.append(f"{client_id}: ficha (bloco 'onde esta cada coisa') nao pode ser gravada ({exc})")
    if os.path.isdir(knowledge_dir):
        indice_refeito, motivo = _refazer_indice(studio_root, client_dir, knowledge_dir)
        if not indice_refeito:
            falta.append(f"{client_id}: indice nao pode ser refeito ({motivo})")
        try:
            mapa_marcado = _marcar_mapa(client_id, client_dir, knowledge_dir, client_md)
        except OSError as exc:
            falta.append(f"{client_id}: mapa semantico nao pode ser marcado para refazer ({exc})")
    codigo = _checar_mapa_codigo(client_md)
    if codigo["veredito"] == "VELHO":
        try:
            codigo_refeito, motivo = runner(codigo["code_path"])
        except Exception as exc:  # fail-soft: o motivo vai para a falta, nunca derruba o fechamento
            codigo_refeito, motivo = False, str(exc)[:200]
        if not codigo_refeito:
            falta.append(f"{client_id}: mapa de codigo nao pode ser atualizado ({motivo})")
    r = avaliar_client(studio_root, client_id)
    if r["veredito"] != "OK":
        falta += [f"{client_id}: {m}" for m in r["motivos"]]
    if falta:
        return {"ok": False, "falta": falta, "como": r["como"]}
    produto = r["produto"] or {}
    return {"ok": True, "recibo": {
        "veredito": r["veredito"], "mapa": r["mapa"].get("data") or r["mapa"]["veredito"],
        "mapa_codigo": r["mapa_codigo"]["veredito"], "codigo_refeito": codigo_refeito,
        "indice": r["indice"]["veredito"], "indice_refeito": indice_refeito, "mapa_marcado": mapa_marcado,
        "design_fora": [rel for rel in DESIGN_FORA if os.path.isfile(os.path.join(client_dir, *rel.split("/")))],
        "produto": produto.get("versao"), "ficha": produto.get("ficha"),
    }}


def _motivos(client_id: str, mapa: dict, indice: dict, codigo: dict, tem_knowledge: bool,
             base_ext: dict | None = None, produto: dict | None = None) -> tuple[list[str], list[str]]:
    """(motivos, como): texto humano do que impede o Client de estar em dia, e como refazer cada coisa."""
    motivos: list[str] = []
    como: list[str] = []
    kn = f"/graphify clients/{client_id}/squad/knowledge"
    base_ext = base_ext or {"veredito": "SEM_BASE"}
    if produto and produto.get("ficha") == "ATRASADA":
        motivos.append(f"ficha do produto atrasada (codigo na {produto.get('versao')}, client.md nao cita)")
        como.append(f"atualizar a ficha em clients/{client_id}/client.md")
    if base_ext["veredito"] == "VELHO":
        motivos.append(f"base de conhecimento desatualizada ({base_ext['mudaram']} documentos mudaram desde {_data_br(base_ext.get('data'))})")
        como.append(f"rodar o alimentador de documentos do studio para {client_id}")
    # docs na base externa: o mapa de documentos do graphify deixa de contar
    docs_no_graphify = base_ext["veredito"] == "SEM_BASE"
    if docs_no_graphify and mapa["veredito"] == "AUSENTE":
        motivos.append("mapa de documentos ausente")
        como.append(kn)
    elif docs_no_graphify and mapa["veredito"] == "FALSO":
        motivos.append(f"mapa de documentos falso ({mapa.get('falso')})")
        como.append(kn)
    elif docs_no_graphify and mapa["veredito"] == "VELHO":
        motivos.append(f"mapa de documentos de {_data_br(mapa['data'])} ({mapa['dias']} dias, {mapa['mudaram']} arquivos mudaram depois)")
        como.append(kn)
    if indice["veredito"] == "AUSENTE" and tem_knowledge:
        motivos.append("indice ausente")
        como.append("scripts/kb-index.ps1")
    elif indice["veredito"] == "VELHO":
        motivos.append("indice desatualizado")
        como.append("scripts/kb-index.ps1")
    cv, cp = codigo["veredito"], codigo.get("code_path")
    if cv == "CODEPATH_QUEBRADO":
        motivos.append(f"codePath quebrado ({cp})")
        como.append("corrigir codePath no client.md")
    elif cv == "AUSENTE":
        motivos.append("mapa de codigo ausente")
        como.append(f"/graphify {cp}")
    elif cv == "FALSO":
        motivos.append(f"mapa de codigo falso ({codigo.get('falso')})")
        como.append(f"/graphify {cp}")
    elif cv == "VELHO":
        motivos.append(f"mapa de codigo de {_data_br(codigo['data'])} ({codigo['novos']} arquivos de codigo mais novos)")
        como.append(f"python -m graphify update {cp}")
    return motivos, como


def avaliar_client(studio_root: str, client_id: str) -> dict:
    """Funcao pura principal e UNICO medidor de frescor (2.2.2): mapa de documentos, mapa de codigo,
    indice, entregas, produto, veredito OK/VELHO e `motivos` (texto humano) + `como`.
    Em dia = os dois mapas e o indice existem, sao autenticos, nao estao velhos e o codePath existe.
    Nunca lanca excecao por dado ausente - tudo em disco e opcional."""
    client_dir = os.path.join(studio_root, "clients", client_id)
    knowledge_dir = os.path.join(client_dir, "squad", "knowledge")
    client_md = os.path.join(client_dir, "client.md")

    mapa = _checar_mapa(client_dir, knowledge_dir, client_md)
    indice = _checar_indice(knowledge_dir)
    entregas = _checar_entregas(client_dir)
    produto = _checar_produto(client_md)
    codigo = _checar_mapa_codigo(client_md)
    base_ext = _checar_base_externa(studio_root, client_id, client_dir)

    if not os.path.isdir(client_dir):
        # arquivado (clients/_arquivo/<id>) ou id sem pasta: nada a medir
        arq = os.path.isdir(os.path.join(studio_root, "clients", PASTA_ARQUIVO, client_id))
        motivos: list[str] = []
        como: list[str] = []
        veredito = "OK"
    else:
        motivos, como = _motivos(client_id, mapa, indice, codigo, os.path.isdir(knowledge_dir), base_ext, produto)
        arq = False
        veredito = "VELHO" if motivos else "OK"

    return {
        "client": client_id,
        "mapa": mapa,
        "mapa_codigo": codigo,
        "base_externa": base_ext,
        "indice": indice,
        "entregas": entregas,
        "produto": produto,
        "veredito": veredito,
        "motivos": motivos,
        "como": como,
        "arquivado": arq,
    }


def _data_br(data_iso: str | None) -> str:
    """AAAA-MM-DD -> DD/MM (formato humano da casa). Sem data reconhecivel, devolve '?'."""
    if not data_iso:
        return "?"
    partes = data_iso.split("-")
    if len(partes) != 3:
        return data_iso
    return f"{partes[2]}/{partes[1]}"


def linha_humana(resultado: dict) -> str:
    """1 linha em portugues de gente para `resultado` (saida de avaliar_client). Reusada pelo
    CLI (bin/frescor.py), pelo hook (SessionStart) e pelo brief (bin/brief.py)."""
    partes: list[str] = list(resultado.get("motivos") or [])
    entregas = resultado["entregas"]
    partes.append(f"{entregas['quantidade']} entregas")
    corpo = "; ".join(partes)
    return f"{resultado['client']}: {resultado['veredito']} - {corpo}"


_SOURCE_HASH_RE = re.compile(r"<!--\s*source_hash:\s*([0-9a-f]{16})\s*-->")


def _hash_fonte(studio_root: str, client: str, agente: str) -> str | None:
    """sha256(bytes de <id>.md + <id>.yaml + squad.yaml)[:16] da fonte do agente (macro: sem
    squad.yaml, em engine/macro/agents). Mesma regra da bridge (v2/squad/bridge.ps1). None se a
    fonte nao existe (agente orfao: nao e 'velho', e outro problema)."""
    if client == "macro":
        base, extra = os.path.join(studio_root, "engine", "macro", "agents"), []
    else:
        sq = os.path.join(studio_root, "clients", client, "squad")
        base, extra = os.path.join(sq, "agents"), [os.path.join(sq, "squad.yaml")]
    partes = [os.path.join(base, agente + ".md"), os.path.join(base, agente + ".yaml")] + extra
    if not all(os.path.isfile(p) for p in partes):
        return None
    h = hashlib.sha256()
    for p in partes:
        with open(p, "rb") as fh:
            h.update(fh.read())
    return h.hexdigest()[:16]


def agentes_velhos(studio_root: str, agents_dir: str | None = None) -> list[dict]:
    """[AGENTE VELHO]: bundle em .claude/agents cujo `source_hash` difere do hash atual da
    fonte (persona editada depois de gerar). Devolve
    [{client, agente, arquivo, esperado, gravado}], so os NAO calados."""
    agents_dir = agents_dir or os.path.join(studio_root, ".claude", "agents")
    clients_dir = os.path.join(studio_root, "clients")
    ids = ["macro"] + (sorted(os.listdir(clients_dir)) if os.path.isdir(clients_dir) else [])
    ids = sorted(ids, key=len, reverse=True)
    if not os.path.isdir(agents_dir):
        return []
    velhos: list[dict] = []
    for nome in sorted(os.listdir(agents_dir)):
        if not nome.endswith(".md"):
            continue
        dono = next((c for c in ids if nome.lower().startswith(c.lower() + "-")), None)
        if dono is None:
            continue
        with open(os.path.join(agents_dir, nome), "r", encoding="utf-8", errors="replace") as fh:
            achados = _SOURCE_HASH_RE.findall(fh.read())
        if not achados:
            continue  # bundle sem hash: gerado antes do hash, nao ha o que comparar
        agente = nome[len(dono) + 1:-3]
        # a fonte guarda o id em minusculas ou no case da pasta: tenta os dois
        esperado = _hash_fonte(studio_root, dono, agente) or _hash_fonte(studio_root, dono, agente.lower())
        if esperado is None or esperado == achados[-1]:
            continue
        velhos.append({"client": dono, "agente": agente, "arquivo": nome, "esperado": esperado, "gravado": achados[-1]})
    return velhos
