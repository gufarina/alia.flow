#!/usr/bin/env python3
"""gate.py - o produtor do modulo gate (I5, TASK-825). Valida um parecer contra o contrato do
Gate e grava o evento `gate_check` no ledger - o unico jeito de fechar Task sem `review_verdict`
manual de revisor.

Contrato usado (a v2 nao declara os 6 criterios em prosa propria - so cita "gate: 6 criterios +
goal-backward" em v2/CONTRACTS.md e v2/LAW-MAP.md L11 "nucleo do modulo", sem listar): os 6
minimos vem de `engine/governance/quality-gate.md` linhas 16-30 (Funciona, Aderente ao DDD,
Frugal, Rastreavel, Simplicidade/Atrito, Fundamentada). O setimo, goal-backward (confere se a
entrega atingiu o OBJETIVO/criterio de aceite da Task, nao so se rodou sem erro), vem de
v2/CONTRACTS.md linha "gate | 6 criterios + goal-backward" e do estudo que originou a 2.0
(artifacts/alia-2.0-2026-09-22/e3-concorrentes-e-estudos.md linha 127, e4-arquitetura-v2.md
linha 54).

Parecer valido (formato): cada um dos 7 rotulos abaixo numa linha propria `rotulo: RESULTADO`
(RESULTADO em PASS, FAIL ou CONCERN, sem distincao de maiusculas), com uma linha `evidencia: ...`
logo na sequencia (pode pular linha em branco, nunca outro texto no meio). No fim do arquivo, uma
linha `veredito: PASS|FAIL|CONCERN` (se aparecer mais de uma vez, vale a ultima). Zero travessao
(U+2014) e zero meia-risca (U+2013) em qualquer ponto do arquivo.

Ponteiro verificavel (padrao copiado do jkudish/jev-mcp, MIT: "o pedido e a afirmacao nao sao
prova; so a evidencia e"): quando o criterio `funciona` ou `goal-backward` vem em PASS, a linha de
evidencia precisa trazer pelo menos UM ponteiro que outra mao reproduz - um comando entre crases
`...` ou um caminho de arquivo (com `:linha`, `:inicio-fim` ou `#Lx-Ly` opcional) que EXISTE no
disco. So o PRIMEIRO CORTE (sem modelo); a conferencia semantica do que a evidencia sustenta fica
para prova futura.

Uso: python gate.py --task TASK-N --parecer <arquivo.md> [--session <id>] [--ledger <caminho>]

So biblioteca padrao. Saida sempre 1 objeto JSON em stdout; exit 0 quando o parecer e valido
(evento gravado), 1 quando invalido (nenhum evento, mensagem lista o que falta).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(V2, "lib"))
import ledger  # noqa: E402  (v2/lib/ledger.py)
import paths  # noqa: E402  (v2/lib/paths.py - resolvedor unico de ledger)
from task_model import VEREDITOS_VALIDOS  # noqa: E402  (PASS/FAIL/CONCERN, mesmo enum da Task)

TRAVESSAO = chr(0x2014)  # em-dash, banido por lei da casa (chr() pra nunca ter o char no fonte)
MEIA_RISCA = chr(0x2013)  # en-dash, mesma lei

CRITERIOS_MINIMOS = ("funciona", "aderente-ddd", "frugal", "rastreavel", "simplicidade", "fundamentada")
CRITERIO_GOAL_BACKWARD = "goal-backward"
TODOS_CRITERIOS = CRITERIOS_MINIMOS + (CRITERIO_GOAL_BACKWARD,)
CRITERIO_FUNCIONA = "funciona"
CRITERIOS_QUE_EXIGEM_PONTEIRO = (CRITERIO_FUNCIONA, CRITERIO_GOAL_BACKWARD)

_COMANDO_ENTRE_CRASES_RE = re.compile(r"`([^`]+)`")
# token com / ou \ e extensao, aceitando sufixo :N, :N-M ou #Lx-Ly (o sufixo fica de fora
# da checagem de existencia no disco - so o caminho antes dele precisa existir).
_CAMINHO_TOKEN_RE = re.compile(
    r"[^\s`]*[/\\][^\s`]*\.[A-Za-z0-9]+(?::\d+(?:-\d+)?|#L\d+(?:-L?\d+)?)?"
)
_PLACEHOLDER_RE = re.compile(r"<[^<>]+>")  # molde colado sem editar (`<comando que reproduz>`)
_SUFIXO_LINHA_RE = re.compile(r"(:\d+(?:-\d+)?|#L\d+(?:-L?\d+)?)$")


def _caminho_sem_sufixo(token: str) -> str:
    return _SUFIXO_LINHA_RE.sub("", token)


def _caminho_existe(caminho: str, dir_parecer: str) -> bool:
    caminho = caminho.strip("'\"(),;:")
    if not caminho:
        return False
    if os.path.isabs(caminho):
        return os.path.isfile(caminho) or os.path.isdir(caminho)
    bases = [os.getcwd()]
    project_dir = os.environ.get("CLAUDE_PROJECT_DIR")
    if project_dir:
        bases.append(project_dir)
    bases.append(dir_parecer)
    for base in bases:
        alvo = os.path.join(base, caminho)
        if os.path.isfile(alvo) or os.path.isdir(alvo):
            return True
    return False


def _tem_ponteiro_verificavel(evidencia: str, dir_parecer: str) -> bool:
    """Um comando entre crases sempre conta (outra mao reproduz o comando). Um caminho de
    arquivo so conta se EXISTIR no disco (absoluto, ou relativo a cwd/CLAUDE_PROJECT_DIR/pasta
    do proprio parecer) - caminho citado de memoria e mais frase que prova."""
    if _COMANDO_ENTRE_CRASES_RE.search(evidencia):
        return True
    for m in _CAMINHO_TOKEN_RE.finditer(evidencia):
        token = m.group(0).strip("'\"(),;")
        if not token:
            continue
        if _caminho_existe(_caminho_sem_sufixo(token), dir_parecer):
            return True
    return False


def _linha_rotulo(rotulo: str, linhas: list[str]) -> tuple[int | None, str | None]:
    padrao = re.compile(r"^\s*" + re.escape(rotulo) + r"\s*:\s*(.*)$", re.IGNORECASE)
    for i, linha in enumerate(linhas):
        m = padrao.match(linha)
        if m:
            return i, m.group(1).strip()
    return None, None


def _evidencia_logo_apos(idx: int, linhas: list[str]) -> str | None:
    """A linha de evidencia precisa ser a proxima linha NAO-VAZIA depois do rotulo - pula
    linha em branco, mas para na primeira linha com conteudo que nao seja `evidencia:`."""
    padrao = re.compile(r"^\s*evidencia\s*:\s*(.+\S)\s*$", re.IGNORECASE)
    for linha in linhas[idx + 1:]:
        if not linha.strip():
            continue
        m = padrao.match(linha)
        return m.group(1).strip() if m else None
    return None


def validar_parecer(texto: str, parecer_path: str | None = None) -> dict:
    """Confere o parecer contra o contrato do gate. Devolve {problemas, criterios, veredito}.
    `problemas` vazio = parecer valido (pode gravar o evento). `parecer_path` (quando dado)
    vira mais uma base de resolucao de caminho relativo no ponteiro verificavel - nunca afeta
    nenhuma outra regra."""
    problemas: list[str] = []
    if TRAVESSAO in texto:
        problemas.append("travessao (em-dash, U+2014) encontrado no parecer")
    if MEIA_RISCA in texto:
        problemas.append("meia-risca (en-dash, U+2013) encontrada no parecer")

    dir_parecer = os.path.dirname(os.path.abspath(parecer_path)) if parecer_path else os.getcwd()

    linhas = texto.splitlines()
    criterios: dict[str, str] = {}
    for rotulo in TODOS_CRITERIOS:
        idx, valor = _linha_rotulo(rotulo, linhas)
        if idx is None:
            problemas.append(f"criterio '{rotulo}' ausente (linha 'rotulo: RESULTADO' nao encontrada)")
            continue
        if valor.upper() not in VEREDITOS_VALIDOS:
            problemas.append(f"criterio '{rotulo}' com resultado invalido: '{valor}' (precisa PASS, FAIL ou CONCERN)")
            continue
        evidencia = _evidencia_logo_apos(idx, linhas)
        if not evidencia:
            problemas.append(f"criterio '{rotulo}' sem linha de evidencia logo abaixo")
            continue
        if _PLACEHOLDER_RE.search(evidencia):
            problemas.append(f"criterio '{rotulo}' com evidencia ainda em placeholder `<...>` (molde colado sem editar): "
                             "troque pela prova real, um comando entre crases ou um caminho que existe")
            continue
        if (rotulo in CRITERIOS_QUE_EXIGEM_PONTEIRO and valor.upper() == "PASS"
                and not _tem_ponteiro_verificavel(evidencia, dir_parecer)):
            problemas.append(
                f"criterio '{rotulo}' em PASS com evidencia so em frase: aponte arquivo, "
                "arquivo:linha ou `comando` que outra mao reproduz"
            )
            continue
        criterios[rotulo] = valor.upper()

    veredito = None
    padrao_veredito = re.compile(r"^\s*veredito\s*:\s*(.*)$", re.IGNORECASE)
    for linha in linhas:
        m = padrao_veredito.match(linha)
        if m:
            veredito = m.group(1).strip().upper()  # ultima ocorrencia vence
    if veredito is None:
        problemas.append("linha 'veredito: PASS|FAIL|CONCERN' ausente")
    elif veredito not in VEREDITOS_VALIDOS:
        problemas.append(f"veredito invalido: '{veredito}' (precisa PASS, FAIL ou CONCERN)")
    elif veredito != "FAIL" and any(v == "FAIL" for v in criterios.values()):
        # conserto B2: quality-gate.md diz "reprovar um reprova o Artifact" - criterio FAIL
        # nunca pode conviver com veredito PASS/CONCERN.
        problemas.append("parecer tem criterio(s) em FAIL mas o veredito nao e FAIL "
                          "(reprovar um criterio reprova o Artifact, quality-gate.md)")
    elif veredito == "PASS" and any(v == "CONCERN" for v in criterios.values()):
        # conserto B2: mesma regra de agregacao de quality-gate.md:119-120 (qualquer SKIP vira
        # CONCERN) aplicada ao gate - CONCERN nunca some dentro de um veredito PASS.
        problemas.append("parecer tem criterio(s) em CONCERN mas o veredito e PASS "
                          "(CONCERN nunca vira PASS, quality-gate.md)")

    return {"problemas": problemas, "criterios": criterios, "veredito": veredito}


def modelo() -> str:
    """Molde de parecer valido (os 7 rotulos + evidencia + veredito), para o revisor nao descobrir o formato por recusa."""
    out = []
    for r in TODOS_CRITERIOS:
        ev = "`<comando que reproduz>` ou caminho/existente.md:10" if r in CRITERIOS_QUE_EXIGEM_PONTEIRO else "<prova em uma linha>"
        out += [f"{r}: PASS", f"evidencia: {ev}", ""]
    out.append("veredito: PASS")
    return chr(10).join(out)


def _print(obj: dict) -> None:
    sys.stdout.write(json.dumps(obj, ensure_ascii=False))
    sys.stdout.write("\n")


def registrar(task: str, parecer: str, session: str = "", ledger_path: str = "") -> tuple[int, dict]:
    """Valida o parecer e grava o gate_check. Ponto unico: gate.py (CLI) e `alia gate record` chamam
    isto. Devolve (exit, objeto): 0 = evento gravado; 1 = recusado (nenhum evento)."""
    if not os.path.isfile(parecer):
        return 1, {"ok": False, "error": "parecer nao encontrado no disco", "parecer": parecer}

    with open(parecer, "rb") as fh:
        bruto = fh.read()
    texto = bruto.decode("utf-8", errors="replace")

    avaliacao = validar_parecer(texto, parecer)
    if avaliacao["problemas"]:
        return 1, {"ok": False, "error": "parecer invalido contra o contrato do gate",
                   "problemas": avaliacao["problemas"]}

    evento = {
        "event": "gate_check",
        "task_id": task,
        "veredito": avaliacao["veredito"],
        "parecer_sha256": hashlib.sha256(bruto).hexdigest(),
        "parecer_path": os.path.abspath(parecer),
        "criterios": avaliacao["criterios"],
    }
    if session:
        evento["session_id"] = session

    gravado = ledger.append_event(ledger_path or paths.ledger_path(), evento)
    return 0, {"ok": True, "event": gravado}


def main() -> int:
    parser = argparse.ArgumentParser(prog="gate.py")
    parser.add_argument("--task", default="")
    parser.add_argument("--parecer", default="", help="caminho do arquivo .md com o parecer")
    parser.add_argument("--modelo", action="store_true", help="imprime um parecer valido de molde e sai")
    parser.add_argument("--session", default="", help="session_id do host, se conhecido")
    parser.add_argument("--ledger", default="", help="caminho do ledger (teste); default = paths.ledger_path()")
    args = parser.parse_args()
    if args.modelo:
        sys.stdout.write(modelo() + chr(10))
        return 0
    if not (args.task and args.parecer):
        parser.error("--task e --parecer sao obrigatorios (molde do parecer: --modelo)")
    codigo, obj = registrar(args.task, args.parecer, args.session, args.ledger)
    _print(obj)
    return codigo


if __name__ == "__main__":
    raise SystemExit(main())
