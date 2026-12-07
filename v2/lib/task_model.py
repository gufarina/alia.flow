"""task_model.py - Entidade Task (modulo lib, TASK-804 E7 - correcao da revisao independente).

Camada anticorrupcao sobre o state.json legado: absorve flow/risk.py (classificacao pura,
mantida como funcao separada - modulo I6 do CONTRACTS.md) e a logica de abrir/fechar Task que
antes vivia solta em bin/task.py. Normaliza os apelidos do legado (ordem_operator x
operator_order, gate_verdict texto livre, budget_exceeded booleano ou contagem, destino) e
aplica as transicoes validas: open -> review -> done. done NUNCA reabre por cima.

So biblioteca padrao. Toda funcao publica e pura o bastante para testar sem I/O alem da leitura
de arquivo que a propria validacao de fatia exige.
"""
from __future__ import annotations

import hashlib
import os
import re
import sys
from typing import Optional

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "flow"))
import risk as _risk  # noqa: E402 (v2/flow/risk.py, I6 - funcao pura, so chamada daqui)

DESTINOS_VALIDOS = ("publico", "interno")
VEREDITOS_VALIDOS = ("PASS", "FAIL", "CONCERN")
MAX_LINHAS_FATIA = 120
TIPOS_VALIDOS = ("pesquisa", "construcao", "revisao", "correcao")
CAMPOS_TEXTO = ("client", "project", "objetivo", "paths", "consumidor", "destino", "exemplo_falha", "type")

# Transicoes validas por status atual. None = Task ainda nao existe (abertura).
TRANSICOES_VALIDAS = {
    None: {"open"},
    "open": {"review", "done", "retired"},
    "review": {"review", "done", "retired"},
    "retired": set(),  # retirada (superada/abandonada) e definitiva; reabrir = Task NOVA
    "done": set(),  # done nao reabre por cima - a Task de correcao seguinte e uma Task NOVA
}


FAIXAS_VALIDAS = ("curta",)
MOTIVOS_RETIRADA = ("superada", "abandonada")

# Fases do loop (F1, TASK-956). Os 5 nomes do protocolo seguem contrato (CONTRACTS.md, mapeamento 5 -> 7).
FASES = ("analyze", "plan", "assemble", "delegate", "execute", "validate", "report")


def checar_ordem(task: dict, para: str, atalho: bool = False) -> Optional[str]:
    """Ordem das fases, so codigo (sem modelo). Devolve o motivo da recusa ou None se a transicao e
    legal: tem que ser a PROXIMA fase (Task sem fase = antes de analyze). `atalho` (analyze ->
    delegate pulando plan e assemble) so vale para risco R1."""
    if para not in FASES:
        return f"fase desconhecida: {para}"
    atual = task.get("fase")
    i_atual = FASES.index(atual) if atual in FASES else -1
    i_para = FASES.index(para)
    if atalho:
        if task.get("risco") != "R1":
            return "atalho (plan e assemble de uma linha) so vale para risco R1"
        if atual != "analyze" or para != "delegate":
            return "atalho so vale de analyze para delegate"
        return None
    if i_para != i_atual + 1:
        return f"fora de ordem: de {atual or 'sem fase'} para {para} (proxima legal: {FASES[i_atual + 1] if i_atual + 1 < len(FASES) else 'nenhuma'})"
    return None


EXEMPLO_CRITERIOS = '[{"criterio":"o que precisa ser verdade","como_provar":"comando ou arquivo que prova"}]'


def normalizar_criterios(lista) -> list[dict]:
    """F4 (PLAN): criterios verificaveis. Cada item `{criterio, como_provar}` (os dois em texto, nao vazios);
    o motor carimba o `id` (c1, c2...) que o VALIDATE usa para julgar um por um."""
    if not isinstance(lista, list) or not lista:
        raise TaskError("criterios precisa ser uma lista nao vazia", regra="criterios_invalidos", exemplo=EXEMPLO_CRITERIOS)
    out, erros = [], []
    for i, c in enumerate(lista, 1):
        crit = (c.get("criterio") if isinstance(c, dict) else None)
        prova = (c.get("como_provar") if isinstance(c, dict) else None)
        if not (isinstance(crit, str) and crit.strip() and isinstance(prova, str) and prova.strip()):
            erros.append(TaskError(f"criterio {i} precisa de `criterio` e `como_provar` (texto)", regra="criterio_sem_como_provar", indice=i))
            continue
        out.append({"id": f"c{i}", "criterio": crit.strip(), "como_provar": prova.strip()})
    juntar_erros(erros, exemplo=EXEMPLO_CRITERIOS)
    return out


def criterios_do_objetivo(objetivo: str) -> list[dict]:
    """Atalho R1: um criterio unico gerado do objetivo (em codigo, sem modelo)."""
    return [{"id": "c1", "criterio": f"Objetivo atendido: {(objetivo or '').strip()}",
             "como_provar": "artifact existe em disco e o resultado confere com o objetivo", "origem": "gerado_r1"}]


def normalizar_teto(valor) -> Optional[int]:
    if valor in (None, "", 0):
        return None
    try:
        n = int(valor)
    except (TypeError, ValueError):
        raise TaskError("teto_tokens precisa ser inteiro positivo", regra="teto_invalido", recebido=str(valor))
    if n <= 0:
        raise TaskError("teto_tokens precisa ser inteiro positivo", regra="teto_invalido", recebido=str(valor))
    return n


def executores_da_tarefa(task_id: str, events: list[dict]) -> set[str]:
    """Atores que EXECUTARAM a Task, so de evento do motor: sub-agente (`agent_type:agent_id` do post_agent) e a
    sessao principal quando ela editou no dominio (`orquestradora_no_dominio`)."""
    out: set[str] = set()
    for ev in events:
        if ev.get("task_id") != task_id:
            continue
        if ev.get("event") == "post_agent" and ev.get("agent_id"):
            out.add(f"{ev.get('agent_type')}:{ev['agent_id']}" if ev.get("agent_type") else str(ev["agent_id"]))
        elif ev.get("event") == "orquestradora_no_dominio":
            out.add("principal")
    return out


def validar_veredito(task: dict, avaliados, n_orquestradora: int = 0) -> dict:
    """F4 (VALIDATE): veredito critério por critério. Todo criterio do PLAN tem que ser julgado (PASS ou FAIL) e
    todo julgamento leva EVIDENCIA - criterio sem evidencia nao passa (a validacao e recusada). Edicao da sessao
    principal no dominio da tarefa delegada reprova o conjunto."""
    criterios = task.get("criterios") or []
    if not criterios:
        raise TaskError("Task sem criterios: o PLAN nao gravou o que sera medido", regra="validate_sem_criterios", id=task.get("id"),
                        como_resolver=f"python v2/bin/alia.py task phase --id {task.get('id')} --para plan --criterios '{EXEMPLO_CRITERIOS}'")
    exemplo = "[" + ",".join(f'{{"id":"{c["id"]}","veredito":"PASS","evidencia":"<comando ou arquivo:linha que prova>"}}' for c in criterios) + "]"
    if not isinstance(avaliados, list):
        raise TaskError("criterios do validate precisa ser lista de {id, veredito, evidencia}", regra="validate_formato", exemplo=exemplo)
    por_id = {a.get("id"): a for a in avaliados if isinstance(a, dict)}
    julgados, erros = [], []
    for c in criterios:
        a = por_id.get(c["id"])
        if a is None:
            erros.append(TaskError(f"criterio {c['id']} nao foi avaliado", regra="criterio_nao_avaliado", criterio=c["id"]))
            continue
        if a.get("veredito") not in ("PASS", "FAIL"):
            erros.append(TaskError(f"criterio {c['id']}: veredito precisa ser PASS ou FAIL", regra="criterio_veredito_invalido", criterio=c["id"]))
            continue
        ev = a.get("evidencia")
        if not (isinstance(ev, str) and len(ev.strip()) >= 3):
            erros.append(TaskError(f"criterio {c['id']} sem evidencia nao passa", regra="criterio_sem_evidencia", criterio=c["id"]))
            continue
        julgados.append({"id": c["id"], "criterio": c["criterio"], "veredito": a["veredito"], "evidencia": ev.strip()})
    juntar_erros(erros, exemplo=exemplo)
    ok = all(j["veredito"] == "PASS" for j in julgados) and n_orquestradora == 0
    out = {"veredito": "PASS" if ok else "FAIL", "criterios": julgados}
    if n_orquestradora:
        out["orquestradora_no_dominio"] = n_orquestradora
    return out


class TaskError(Exception):
    """Erro de dominio da entidade Task. `extra` vira campos soltos no JSON de erro (o
    chamador - bin/task.py - decide o que completar, como clients_validos)."""

    def __init__(self, msg: str, **extra):
        super().__init__(msg)
        self.msg = msg
        self.extra = extra


def juntar_erros(erros: list, **extra) -> None:
    """TASK-1273: recusa UMA vez com TODOS os problemas (cada um com seu valor valido). O primeiro erro
    segue sendo o cabecalho (regra e campos de sempre); `todos_problemas` lista todos; `extra` traz o exemplo pronto."""
    if not erros:
        return
    primeiro = erros[0]
    todos = [{"erro": e.msg, **e.extra} for e in erros]
    raise TaskError(primeiro.msg, **{**primeiro.extra, "todos_problemas": todos, **extra})


def _ordem_operator(d: dict) -> bool:
    """Le ordem_operator OU operator_order (apelido legado). A divergencia entre os dois nomes
    era o motivo medido de 146 Tasks com o campo true nunca dispararem R2."""
    return bool(d.get("ordem_operator") or d.get("operator_order"))


def budget_exceeded_count(task: dict) -> int:
    """budget_exceeded no legado aparece como booleano OU como contagem (budget_exceeded_count).
    Normaliza os dois formatos para um inteiro unico."""
    v = task.get("budget_exceeded_count")
    if isinstance(v, int):
        return v
    v = task.get("budget_exceeded")
    if isinstance(v, bool):
        return 1 if v else 0
    if isinstance(v, int):
        return v
    return 0


def gate_verdict_normalizado(task: dict) -> Optional[str]:
    """gate_verdict legado e texto livre (comparado igual string em learn/reflector.py).
    Normaliza para PASS/FAIL/CONCERN (maiusculo, sem espaco nas pontas) ou None."""
    v = task.get("gate_verdict")
    if not isinstance(v, str) or not v.strip():
        return None
    v2 = v.strip().upper()
    return v2 if v2 in VEREDITOS_VALIDOS else None


_FATIA_RE = re.compile(r"^(.*?)#L(\d+)(?:-(\d+))?$")


def validar_fatias(paths_field: str, bases: Optional[list[str]] = None) -> list[str]:
    """Recusa fatia de contexto que nao resolve no disco. Cada trecho no formato
    `caminho#L10-40` precisa: arquivo existir, faixa nao invertida, ate MAX_LINHAS_FATIA
    linhas, e o fim da faixa nao passar do total de linhas do arquivo. Trecho sem `#Lx-y`
    (caminho solto, sem fatia declarada) nunca e checado aqui - so quem declara fatia
    assume o contrato dela. Devolve a lista de problemas (vazia = tudo ok)."""
    problemas: list[str] = []
    partes = [p.strip() for p in re.split(r"[;,]", paths_field or "") if p.strip()]
    for parte in partes:
        m = _FATIA_RE.match(parte)
        if not m:
            continue
        caminho, ini = m.group(1), int(m.group(2))
        fim = int(m.group(3)) if m.group(3) else ini  # `#L10` sem faixa = a linha 10 (C9)
        if not os.path.isabs(caminho):  # C9: relativo ao cwd OU a raiz do estudio, nao so ao cwd
            for b in [os.getcwd(), *(bases or [])]:
                if os.path.isfile(os.path.join(b, caminho)):
                    caminho = os.path.join(b, caminho)
                    break
        if fim < ini:
            problemas.append(f"{parte}: faixa invertida (fim antes do inicio)")
            continue
        if (fim - ini + 1) > MAX_LINHAS_FATIA:
            problemas.append(f"{parte}: {fim - ini + 1} linhas, teto e {MAX_LINHAS_FATIA}")
            continue
        if not os.path.isfile(caminho):
            problemas.append(f"{parte}: arquivo nao existe no disco")
            continue
        with open(caminho, "r", encoding="utf-8", errors="replace") as fh:
            n_linhas = sum(1 for _ in fh)
        if fim > n_linhas:
            problemas.append(f"{parte}: arquivo tem {n_linhas} linhas, fatia pede ate L{fim}")
    return problemas


def classificar_risco(brief: dict) -> dict:
    """Ponto unico de classificacao de risco: normaliza o apelido ordem_operator/operator_order
    ANTES de delegar a flow/risk.py (funcao pura, I6), para nao repetir o bug medido pela
    revisao independente."""
    brief_normalizado = dict(brief)
    brief_normalizado["ordem_operator"] = _ordem_operator(brief)
    return _risk.classificar(brief_normalizado)


CAMPOS_OBRIGATORIOS_BRIEF = ("client", "project", "objetivo", "paths", "consumidor", "destino", "exemplo_falha")
EXEMPLO_BRIEF = ('{"client":"<id>","project":"<projeto cadastrado>","objetivo":"<o que entregar>","paths":"<caminho ou caminho#L10-40, texto unico separado por ;>",'
                 '"consumidor":"<quem usa>","destino":"interno|publico","exemplo_falha":"<como isso falharia>"}')


def abrir(brief: dict, clients_validos: list[str], projetos_cadastrados: dict, bases: Optional[list[str]] = None) -> dict:
    """Constroi o registro de uma Task nova (status "open") a partir do brief. Levanta
    TaskError se: checklist incompleto, Client invalido, projeto fora do cadastro do Client
    (client.projects[]), destino fora do enum, ou fatia de contexto (paths) que nao resolve
    no disco."""
    erros: list[TaskError] = []  # TASK-1273: coleta TODOS os problemas; recusa uma vez so
    for campo in CAMPOS_TEXTO:  # B1/C6: tipo errado recusa com regra, nunca vira erro_interno nem passa calado
        if brief.get(campo) not in (None, "") and not isinstance(brief[campo], str):
            erros.append(TaskError(f"campo {campo} precisa ser texto", regra="brief_tipo_invalido", campo=campo,
                                   recebido=type(brief[campo]).__name__,
                                   valido="texto unico" + ("; varios caminhos separados por ;" if campo == "paths" else "")))
    if "coordenacao" in brief and not isinstance(brief["coordenacao"], bool):
        erros.append(TaskError("coordenacao precisa ser booleano (true/false), nao texto", regra="brief_tipo_invalido",
                               campo="coordenacao", recebido=type(brief["coordenacao"]).__name__))
    if brief.get("type") not in (None, "") and brief["type"] not in TIPOS_VALIDOS:
        erros.append(TaskError("type fora do enum", regra="type_invalido", type_recebido=brief["type"], tipos_validos=list(TIPOS_VALIDOS)))
    resultado = classificar_risco(brief) if not erros else {"faltando": [c for c in CAMPOS_OBRIGATORIOS_BRIEF if not brief.get(c)]}
    if resultado["faltando"]:
        erros.append(TaskError("checklist de brief incompleto", faltando=resultado["faltando"]))

    client = brief.get("client")
    client_ok = isinstance(client, str) and client in clients_validos
    if client and not client_ok:
        erros.append(TaskError("client invalido", client_recebido=client, clients_validos=list(clients_validos)))
    cadastrados = (projetos_cadastrados.get(client) or []) if client_ok else []
    if client_ok and brief.get("project") and brief["project"] not in cadastrados:
        erros.append(TaskError(
            "projeto fora do cadastro do Client: cadastre antes (alia project add)",
            regra="projeto_fora_do_cadastro", client=client, projeto_recebido=brief["project"],
            projetos_cadastrados=cadastrados,
            como_resolver=f"alia project add --client {client} --id <id-canonico>",
        ))
    if brief.get("destino") and brief.get("destino") not in DESTINOS_VALIDOS:
        erros.append(TaskError(
            "destino precisa ser um dos valores validos",
            destino_recebido=brief.get("destino"),
            destinos_validos=list(DESTINOS_VALIDOS),
        ))
    if isinstance(brief.get("paths", ""), str):
        problemas_fatia = validar_fatias(brief.get("paths", ""), bases)
        if problemas_fatia:
            erros.append(TaskError("fatia de contexto declarada em paths nao resolve no disco", problemas=problemas_fatia))
    juntar_erros(erros, exemplo_brief=EXEMPLO_BRIEF)
    resultado = resultado if "risco" in resultado else classificar_risco(brief)

    task = {
        "client": client,
        "project": brief["project"],
        "title": brief["objetivo"],
        "paths": brief["paths"],
        "consumidor": brief["consumidor"],
        "destino": brief["destino"],
        "exemplo_falha": brief["exemplo_falha"],
        "type": brief.get("type", "construcao"),
        "status": "open",
        "risco": resultado["risco"],
        "gatilhos": resultado["gatilhos"],
        "modo": resultado["modo"],
        "fase": FASES[0],
        "recibos": [{"fase": FASES[0], "origem": "task_open"}],
    }
    if brief.get("coordenacao") is True:
        task["coordenacao"] = True  # unica forma de o specialist "alia" ser acionado (alia task dispatch)
    if brief.get("supersedes"):
        task["supersedes"] = brief["supersedes"]
    if brief.get("criterio_aceite"):
        task["criterio_aceite"] = brief["criterio_aceite"]
    return task


def _sha_arquivo(caminho: str) -> Optional[str]:
    try:
        with open(caminho, "rb") as fh:
            return hashlib.sha256(fh.read()).hexdigest()
    except OSError:
        return None


def marcar_faixa(task: dict, faixa: str) -> dict:
    """Marca a faixa de execucao da Task (campo proprio; `modo` segue sendo o do risco). Devolve uma COPIA."""
    if faixa not in FAIXAS_VALIDAS:
        raise TaskError("faixa desconhecida", regra="faixa_invalida", faixa_recebida=faixa)
    nova = dict(task)
    nova["faixa"] = faixa
    return nova


def _fonte_evidencia_veredito(task_id: str, events: list[dict], faixa: Optional[str] = None) -> Optional[str]:
    """Evidencia de veredito = evento de revisor no ledger (`review_verdict` com este
    task_id) OU saida do gate-check para este task_id (`gate_check`). O texto que quem fecha
    digita em --veredito NUNCA basta sozinho - e so o rotulo, nao a prova.
    L95: em Task de faixa curta vale tambem o `curta_veredito` do script, se o arquivo AINDA tem o hash_depois
    e o veredito nao foi desfeito (`curta_desfeito`)."""
    curta = None
    for ev in events:
        if ev.get("task_id") != task_id:
            continue
        if ev.get("event") == "review_verdict":
            return "ledger_review"
        if ev.get("event") == "gate_check":
            return "gate_check"
        if faixa == "curta" and ev.get("event") == "curta_veredito" and ev.get("ator") == "script:curta" \
                and ev.get("veredito") == "PASS":
            curta = ev
        if ev.get("event") == "curta_desfeito":
            curta = None
    if curta is not None and curta.get("hash_depois") and _sha_arquivo(curta.get("arquivo") or "") == curta["hash_depois"]:
        return "curta_mecanica"
    return None


def _gate_check_mais_recente(task_id: str, events: list[dict]) -> Optional[dict]:
    """Devolve o evento gate_check MAIS RECENTE deste task_id (o ledger e so-acrescimo,
    entao o ultimo da lista que casa e o mais novo). None se nunca houve gate_check para
    esta Task."""
    mais_recente = None
    for ev in events:
        if ev.get("task_id") == task_id and ev.get("event") == "gate_check":
            mais_recente = ev
    return mais_recente


def artifacts_inexistentes(artifact: str, bases: list[str]) -> list[str]:
    """Itens de `artifact` (separados por `;`) que nao existem em disco. URL http(s) e o prefixo
    `ext:` (repo externo, declarado) valem sem disco. Caminho relativo e tentado em cada base."""
    faltam: list[str] = []
    for item in (artifact or "").split(";"):
        item = item.strip().strip("'\"")
        if not item or item.lower().startswith(("http://", "https://", "ext:")):
            continue
        if not any(os.path.exists(item if os.path.isabs(item) else os.path.join(b, item)) for b in bases):
            faltam.append(item)
    return faltam


def fechar(task: dict, veredito: str, artifact: str, events: list[dict],
           root_cause: str = "", criterio_reprovado: str = "", bases: Optional[list[str]] = None,
           licao: str = "") -> dict:
    """Aplica a transicao de fechamento. Levanta TaskError se: a Task ja esta done (nao reabre
    por cima), falta --artifact, veredito fora do enum, Task de correcao sem root_cause, ou
    falta evidencia de veredito no ledger. Devolve uma COPIA da Task com os campos de
    fechamento aplicados - nunca muta o dict recebido."""
    status_atual = task.get("status")
    if status_atual == "done":
        raise TaskError("Task done nao reabre por cima", id=task.get("id"), status_atual="done")

    erros: list[TaskError] = []  # TASK-1273: coleta TODOS os problemas; recusa uma vez so
    tid = task.get("id")
    if not artifact:
        erros.append(TaskError("close exige --artifact (o que resolve o criterio de aceite)", regra="fechar_sem_artifact",
                               exemplo="--artifact caminho/do/arquivo.md (varios separados por ;)"))
    elif (faltam_disco := artifacts_inexistentes(artifact, bases or [os.getcwd()])):
        erros.append(TaskError("close recusado: artifact nao existe em disco", regra="artifact_inexistente", itens=faltam_disco))
    if veredito not in VEREDITOS_VALIDOS:
        erros.append(TaskError("close exige --veredito em PASS, FAIL ou CONCERN", regra="fechar_sem_veredito",
                               veredito_recebido=veredito, validos=list(VEREDITOS_VALIDOS)))
    elif veredito != "PASS" and not criterio_reprovado:  # C10: o texto dizia obrigatorio e nao exigia
        erros.append(TaskError("close com veredito FAIL/CONCERN exige --criterio-reprovado (qual criterio do gate reprovou)",
                               regra="criterio_reprovado_ausente", veredito=veredito))
    if task.get("type") == "correcao" and not root_cause:
        erros.append(TaskError("Task de correcao exige --root-cause (5 porques)", id=tid))

    fonte_evidencia = _fonte_evidencia_veredito(tid, events, task.get("faixa"))
    if fonte_evidencia is None:
        erros.append(TaskError(
            "close exige evidencia de veredito (evento review_verdict do revisor ou saida do "
            "gate-check no ledger para este task_id) - texto digitado no --veredito nao basta",
            task_id=tid,
            como_resolver=f"revisor INDEPENDENTE (ex. agente macro-prova, que tem Bash) escreve o parecer e roda: "
                          f"python v2/bin/gate.py --task {tid} --parecer <parecer.md> (molde: python v2/bin/gate.py --modelo). "
                          "Quem executou a Task nao grava o proprio veredito.",
        ))
    else:
        # conserto TASK-825/826 B3: confere o gate_check MAIS RECENTE sempre que ele existir, mesmo
        # quando um review_verdict (talvez mais antigo) ja tenha resolvido fonte_evidencia primeiro.
        evento_gate = _gate_check_mais_recente(tid, events)
        if evento_gate is not None:
            veredito_gate = evento_gate.get("veredito")
            if veredito_gate and veredito_gate != veredito:
                erros.append(TaskError(
                    "veredito digitado diverge do veredito do gate_check mais recente desta Task",
                    id=tid, veredito_digitado=veredito, veredito_gate_check=veredito_gate,
                    como_resolver=f"use --veredito {veredito_gate}"))

    # L90: toda Task fecha com a licao (o que aprender com o erro OU o acerto). E o combustivel do RSI
    # por Task; sem ela o aprendizado dependia do CEO reclamar.
    licao = (licao or "").strip()
    if not (15 <= len(licao) <= 400):
        erros.append(TaskError("close exige --licao (15 a 400 caracteres): o que aprender com o erro OU o acerto desta Task",
                               regra="licao_ausente", tamanho=len(licao)))
    juntar_erros(erros, exemplo=f'python v2/bin/alia.py task close --id {tid} --artifact <caminho> --veredito PASS --licao "<15 a 400 caracteres>"')

    novo_status = "done" if veredito == "PASS" else "review"
    permitidas = TRANSICOES_VALIDAS.get(status_atual, set())
    if status_atual is not None and novo_status not in permitidas:
        raise TaskError("transicao invalida", de=status_atual, para=novo_status)

    nova = dict(task)
    nova["artifact"] = artifact
    nova["gate_verdict"] = veredito
    nova["status"] = novo_status
    nova["evidencia_veredito"] = fonte_evidencia
    nova["licao"] = licao
    if root_cause:
        nova["root_cause"] = root_cause
    if veredito != "PASS":
        nova["gate_criteria_failed"] = [criterio_reprovado]
    return nova


def retirar(task: dict, motivo: str, nota: str = "") -> dict:
    """Transicao open/review -> retired (2.1.6). So Task ainda aberta pode ser retirada; o motivo e do enum
    (superada: o Client seguiu sem ela; abandonada: parada sem entrega). Nao apaga nada: o registro e a linhagem
    ficam. Devolve uma COPIA com os campos de retirada; nunca muta o dict recebido."""
    status_atual = task.get("status")
    if "retired" not in TRANSICOES_VALIDAS.get(status_atual, set()):
        raise TaskError("retire so vale para Task open/review", regra="retirar_status_invalido",
                        id=task.get("id"), status_atual=status_atual)
    if motivo not in MOTIVOS_RETIRADA:
        raise TaskError("retire exige --motivo superada|abandonada", regra="retirar_motivo_invalido",
                        motivo_recebido=motivo, motivos_validos=list(MOTIVOS_RETIRADA))
    nova = dict(task)
    nova["status"] = "retired"
    nova["retired_reason"] = motivo
    if nota:
        nova["retired_note"] = nota
    return nova
