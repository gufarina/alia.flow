#!/usr/bin/env python3
"""auditar.py - a auditoria no modelo do axe-core: só ACUSA o que tem certeza; o resto vai para A CONFERIR.

Junta o leitor de controles e o mapa de telas e separa:

  ACUSA        SEM AÇÃO (botão, não campo), VAZIO, REPETIDA, SEM TECLADO, ÓRFÃ, VOLTAR PERDE, ERRO ENGOLIDO (catch vazio, R07).
               Cada acusação traz arquivo:linha e vira um teste de jornada que falha (provas/).
  A CONFERIR   o que pode ser defeito mas o código sozinho não decide: campo que ninguém lê, SÓ VISUAL,
               NINGUÉM LÊ, NUNCA USADO, não resolvido, fundo clicável que o Esc fecha, trabalho aberto que
               a troca de contexto não descarta (CONTEXTO PRESO), mapa suspeito, ERRO SÓ NO CONSOLE (R07), SUCESSO ANTES DA RESPOSTA (R08), AÇÃO PRINCIPAL DUPLA (R04),
               ENTRADA DIRETA sem rota '*' (R09), DESTRUTIVO SEM VOLTA (R13),
               e o caminho infeliz (R18): ERRO DESCARTADO, GATE SEM ESTADO DE ERRO, TRAVA PRESA, ATALHO DE TESTE. Não é acusação.

Uso: python auditar.py <pasta do app> [--json saida.json]
Exit 0 sempre que leu; 3 se não achou controle nem tela.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import controles  # noqa: E402
import mapa_telas  # noqa: E402

RE_VOLTAR = re.compile(r"^\s*(?:voltar|back|←|‹|<)\b|^\s*(?:←|‹)", re.I)
RE_ZERA = re.compile(r"\bset[A-Z]\w*\(\s*(?:''|\"\"|null|undefined|\[\]|\{\})\s*\)|"
                     r"(?<![\w.$])[A-Za-z_]\w*\s*=\s*(?:''|\"\"|null|\[\])\s*(?:;|$|\))")
RE_CATCH_VAZIO = re.compile(r"\bcatch\s*(?:\([^)]*\))?\s*\{\s*(?://[^\n]*\s*)?\}|\.catch\(\s*(?:\(\s*\w*\s*\)|\w+)\s*=>\s*\{\s*\}\s*\)")
RE_DECL_ROTA = re.compile(r"\bpath\s*[=:]\s*\{?\s*['\"`][^'\"`]*['\"`]|\bfrom\s*['\"][^'\"]*['\"]|import\(\s*['\"][^'\"]*['\"]")  # declarar a rota ou importar o arquivo não é link para ela
RE_CATCH_CONSOLE =re.compile(r"\bcatch\s*(?:\([^)]*\))?\s*\{\s*console\.\w+\([^;]*\);?\s*\}")
RE_DESTRUTIVO = re.compile(r"\b(?:excluir|apagar|remover|deletar|delete|remove)\b", re.I)
RE_VOLTA = re.compile(r"confirm\(|\bconfirm[A-Z]\w*|\bConfirm\w*|AlertDialog|desfazer|\bundo\b|tem certeza|are you sure", re.I)
RE_SUCESSO = re.compile(r"(?:toast|alert|notify|setMsg|setMensagem|setStatus)\w*\(\s*[`'\"][^`'\"]*(?:salv|sucesso|enviad|exclu[ií]d|conclu[ií]d)", re.I)
RE_PRIMARIO = re.compile(r"variant=[\"']primary[\"']|class(?:Name)?=[\"'][^\"']*\bbtn-primary\b", re.I)
RE_PRESO = re.compile(r"if\s*\(\s*!\s*(\w*(?:[Aa]tual|[Aa]bert[oa]|[Cc]urrent|[Oo]pen)\w*)\s*\)\s*[\w$.]+\(")


RE_DATA_SEM_ERRO = re.compile(r"\b(?:const|let|var)\s*\{\s*data(?:\s*:\s*\w+)?\s*\}\s*=\s*await\s+[\w$.]*(?:supabase|sbClient|client)\w*", re.I)
RE_FETCH_SEM_OK = re.compile(r"\bawait\s+fetch\(")
RE_FETCH_OK = re.compile(r"\.ok\b|\.status\b|\.catch\(")
RE_GATE = re.compile(r"gate|guard|blocked|redirect|<Navigate|protected", re.I)
RE_GATE_ERRO = re.compile(r"\bisError\b|\berror\b|status\s*===?\s*['\"]error")
RE_TRAVA = re.compile(r"\b(\w+Ref)\.current\s*=\s*true\b")
RE_ATALHO = re.compile(r"['\"][\w.-]*(?:test|teste|demo|mock|fake)[\w.-]*(?:@[\w.-]+)?['\"]", re.I)
RE_ATALHO_CTX = re.compile(r"e-?mail|senha|password|login|usuario|user", re.I)
RE_ATALHO_OFF = re.compile(r"placeholder|className|testid|data-test|label|import |describe\(|\bit\(", re.I)
RE_DEV = re.compile(r"import\.meta\.env\.(?:DEV|MODE)|NODE_ENV|__DEV__|\b(?:isDemo|is_demo|demoMode)\w*|slug\s*===?\s*['\"]\w*demo")
RE_TRY_LIMPEZA = re.compile(r"try\s*\{\s*[\w$.?\[\]]+\.(?:cancel|abort|close|remove\w*|disconnect|unobserve|stop|destroy|dispose|release\w*|revoke\w*)\(\s*\)\s*;?\s*\}\s*c$")
RE_AMOSTRA =re.compile(r"\[[^\]]*\b(?:mock|preview|amostra|exemplo|demo)\b[^\]]*\]", re.I)
RE_SEM_PESSOA =re.compile(r"(?:^|/)(?:supabase/functions|functions|server|backend|api|scripts|bin|tools)/|\.(?:mjs|cjs)$", re.I)
RE_ARQ_TESTE =re.compile(r"(?:^|/)(?:__tests__|tests?|e2e|mocks?|fixtures|seed)/|\.(?:test|spec)\.", re.I)


def acusacao(classe, arquivo, linha, texto, locais=()):
    return {"classe": classe, "arquivo": arquivo, "linha": linha, "texto": texto,
            "locais": sorted({f"{arquivo}:{linha}", *locais})}


def elos(c):
    return [x.strip() for x in controles.evidencia(c).split("→")]


def regras_de_texto(lt, acusa, conferir):
    """R04, R07, R08, R09, R13: só ACUSA o que o código decide; o resto vai para A CONFERIR."""
    todo = "\n".join(lt.arquivos.values())
    com_tela = {c["arquivo"] for c in lt.controles}
    for arq, txt in lt.arquivos.items():
        if RE_SEM_PESSOA.search(arq):
            continue  # servidor e script: não há pessoa na tela para a falha alcançar
        for m in RE_CATCH_VAZIO.finditer(txt):  # R07: o erro some sem a pessoa saber
            linha = controles.linha_de(txt, m.start())
            if RE_TRY_LIMPEZA.search(txt[max(0, m.start() - 120):m.start() + 1]):
                continue  # try{a.cancel()}catch{}: limpeza que falha não tem o que dizer à pessoa
            if "//" in m.group(0):  # silêncio comentado: alguém decidiu; conferir se a decisão vale
                conferir.append(acusacao("ERRO SILENCIADO", arq, linha,
                                         "catch vazio com comentário: o silêncio foi decidido; a pessoa precisa saber? (R07)"))
            elif arq in com_tela:
                acusa.append(acusacao("ERRO ENGOLIDO", arq, linha, "catch vazio: a falha não chega à pessoa (R07)"))
            else:  # hook ou serviço: quem chama pode mostrar o erro, o código daqui não decide
                conferir.append(acusacao("ERRO ENGOLIDO", arq, linha,
                                         "catch vazio fora da tela: quem chama avisa a pessoa? (R07)"))
        for m in RE_CATCH_CONSOLE.finditer(txt):
            conferir.append(acusacao("ERRO SÓ NO CONSOLE", arq, controles.linha_de(txt, m.start()),
                                     "o erro só vai ao console: a tela diz o que houve e como sair? (R07)"))
        linhas = txt.splitlines()
        for i, ln in enumerate(linhas):  # R08: sucesso dito antes da resposta
            if RE_SUCESSO.search(ln):
                antes = "\n".join(linhas[max(0, i - 6):i])
                depois = "\n".join(linhas[i + 1:i + 7])
                if re.search(r"\bawait\b|\.then\(", depois) and not re.search(r"\bawait\b|\.then\(", antes):
                    conferir.append(acusacao("SUCESSO ANTES DA RESPOSTA", arq, i + 1,
                                             "diz que deu certo antes do await/then: e se falhar? (R08)"))
        prim = [controles.linha_de(txt, m.start()) for m in RE_PRIMARIO.finditer(txt)]
        if len(prim) > 1:  # R04
            conferir.append(acusacao("AÇÃO PRINCIPAL DUPLA", arq, prim[1],
                                     f"{len(prim)} botões primários neste arquivo: dois competem na mesma tela? (R04)",
                                     [f"{arq}:{n}" for n in prim]))
        if re.search(r"<Route\b", txt) and not re.search(r"path=[\"']\*[\"']", todo):  # R09
            m = re.search(r"<Route\b", txt)
            conferir.append(acusacao("ENTRADA DIRETA", arq, controles.linha_de(txt, m.start()),
                                     "rotas sem a rota '*': link direto errado cai em tela branca? (R09)"))
    if not RE_VOLTA.search(todo):  # R13: sem confirmar nem desfazer no app inteiro (só confere: o código não prova que o item some)
        for c in lt.controles:
            if c["classe"] in controles.ACUSA or c["tag"].lower() in ("input", "textarea", "select"):
                continue
            if RE_DESTRUTIVO.search(c["rotulo"] or "") or RE_DESTRUTIVO.search(controles.nome_ctl(c)):
                conferir.append(acusacao("DESTRUTIVO SEM VOLTA", c["arquivo"], c["linha"],
                                         f"{controles.nome_ctl(c)}: o app não tem confirmar nem desfazer em lugar nenhum (R13)"))


def caminho_infeliz(lt, conferir):
    """R18: o caminho infeliz no código. Só A CONFERIR: o texto sozinho não prova que o erro importa."""
    for arq, txt in lt.arquivos.items():
        if not arq.endswith(controles.EXTS_JS) or RE_ARQ_TESTE.search(arq.replace("\\", "/")):
            continue
        for m in RE_DATA_SEM_ERRO.finditer(txt):  # a consulta devolve { data, error }; o error foi jogado fora
            conferir.append(acusacao("ERRO DESCARTADO", arq, controles.linha_de(txt, m.start()),
                                     "lê só { data } da consulta: falha de rede vira 'não achou'? (R18)"))
        linhas = txt.splitlines()
        for i, ln in enumerate(linhas):
            if RE_FETCH_SEM_OK.search(ln) and not RE_FETCH_OK.search("\n".join(linhas[i:i + 8])):
                conferir.append(acusacao("ERRO DESCARTADO", arq, i + 1,
                                         "fetch sem conferir .ok nem erro: resposta 500 segue como sucesso? (R18)"))
        m = re.search(r"\bisLoading\b", txt)
        if m and re.search(r"useQuery|useSWR", txt) and RE_GATE.search(arq + txt) and not RE_GATE_ERRO.search(txt):
            conferir.append(acusacao("GATE SEM ESTADO DE ERRO", arq, controles.linha_de(txt, m.start()),
                                     "trata isLoading mas não isError: consulta que falha bloqueia ou libera por engano? (R18)"))
        for nome in sorted(set(RE_TRAVA.findall(txt))):
            if len(re.findall(rf"\b{nome}\.current\s*=\s*false\b", txt)) <= 1 \
                    and re.search(rf"if\s*\(\s*{nome}\.current\s*\)\s*(?:return|\{{)", txt):
                m = re.search(rf"\b{nome}\.current\s*=\s*true\b", txt)
                conferir.append(acusacao("TRAVA PRESA", arq, controles.linha_de(txt, m.start()),
                                         f"'{nome}' vira true e só zera em um lugar: a pessoa tem saída enquanto ela está ligada? (R18)"))
        if not RE_DEV.search(txt):
            for i, ln in enumerate(linhas):
                if RE_ATALHO.search(ln) and RE_ATALHO_CTX.search(ln) and not RE_ATALHO_OFF.search(ln) \
                        and not ln.lstrip().startswith(("//", "*", "/*")):
                    conferir.append(acusacao("ATALHO DE TESTE", arq, i + 1,
                                             "e-mail, senha ou apelido de teste sem condição de DEV nem de instância demo (R18)"))


def auditar(raiz):
    acusa, conferir = [], []
    lt = controles.Leitor(raiz)
    lt.analisar()
    todo = lt.todo_js + "".join(t for a, t in lt.arquivos.items() if a.endswith(controles.EXTS_MARCA))
    tem_esc = bool(re.search(r"['\"]Escape['\"]|['\"]Esc['\"]|keyCode\s*===?\s*27", todo))
    for c in lt.controles:
        nome = controles.nome_ctl(c)
        campo = c["tag"].lower() in ("input", "textarea", "select")
        if c["classe"] == "SEM AÇÃO" and RE_AMOSTRA.search(nome):  # botão de amostra (prévia de tema) marcado no código
            conferir.append(acusacao("AMOSTRA", c["arquivo"], c["linha"], f"{nome}: marcado como amostra; a pessoa sabe que não clica?"))
        elif c["classe"] == "SEM AÇÃO":
            (conferir if campo else acusa).append(acusacao(
                "CAMPO NINGUÉM LÊ" if campo else "SEM AÇÃO", c["arquivo"], c["linha"],
                f"{nome}: " + ("ninguém lê o que a pessoa digita" if campo else "ninguém escuta o clique")))
        elif c["classe"] == "VAZIO":
            acusa.append(acusacao("VAZIO", c["arquivo"], c["linha"], f"{nome}: a função do clique não faz nada", elos(c)))
        elif c["classe"] in ("SÓ VISUAL", "NINGUÉM LÊ", "não resolvido"):
            conferir.append(acusacao(c["classe"], c["arquivo"], c["linha"], nome, elos(c)))
        if c.get("sem_teclado") and c["classe"] not in controles.ACUSA | {"barreira", "fecha"}:
            fecha = any(re.search(r"fech|close|hidden|false\)", e["trecho"], re.I) for e in c["efeitos"])
            if tem_esc and fecha:
                conferir.append(acusacao("SEM TECLADO", c["arquivo"], c["linha"], f"{nome}: fundo que fecha; o Esc cobre?"))
            else:
                acusa.append(acusacao("SEM TECLADO", c["arquivo"], c["linha"], f"{nome}: abre com o mouse, o teclado não chega"))
        if RE_VOLTAR.search(c["rotulo"] or "") or re.search(r"voltar|back", c.get("id") or "", re.I):
            zera = [e for e in c["efeitos"] if e["tipo"] in ("estado", "repassa", "navega") and RE_ZERA.search(e["trecho"])]
            if zera and any(e["tipo"] in ("navega", "tela") for e in c["efeitos"]) or (zera and c["classe"] == "navega"):
                acusa.append(acusacao("VOLTAR PERDE", c["arquivo"], c["linha"],
                                      f"{nome}: o voltar apaga o que a pessoa tinha ({zera[0]['trecho'][:50]})",
                                      [f"{e['arquivo']}:{e['linha']}" for e in zera]))
    for r in lt.repetidas():
        lug = r["lugares"]
        acusa.append(acusacao("REPETIDA", lug[-1]["arquivo"], lug[-1]["linha"],
                              f"a escolha '{r['chave']}' é pedida em {len(lug)} lugares",
                              [f"{x['arquivo']}:{x['linha']}" for x in lug]))
    for n, a, l in lt.nunca_usados():
        conferir.append(acusacao("NUNCA USADO", a, l, f"{n}: nenhuma tela monta"))

    # telas órfãs: React pelo mapa; HTML pelas seções que nenhum texto do app cita
    mapa = mapa_telas.extrair(raiz)
    if mapa["telas"]:
        destino = conferir if mapa["confianca"]["nivel"] == "baixa" else acusa
        for tid, t in mapa["telas"].items():
            if not t["entradas"] and not t["inicial"] and not t.get("dinamica") and t["tipo"] != "dialogo":
                seg = [s for s in next((g[5:] for g in t.get("gatilhos", []) if g.startswith("rota=")), "").strip("/").split("/") if s and not s.startswith((":", "["))]
                if t["tipo"] == "rota" and seg:  # rota: outro arquivo cita o caminho (e-mail, notificação, função de servidor)?
                    citada = any(re.search(r"[/'\"`]" + re.escape(seg[0]) + r"(?:/|['\"`$])", RE_DECL_ROTA.sub("", txt))
                                 for arq, txt in lt.arquivos.items() if arq != t["arquivo"])
                else:
                    citada = False  # tela por estado: citar o nome é só o render; vale o estado (abaixo)
                if t["tipo"] == "tela" and not citada:  # tela por estado: só "view/aba/tela..." é navegação; status de dado, não
                    est = next((g.split("=")[0] for g in t.get("gatilhos", []) if "=" in g and not g.startswith("rota=")), "")
                    citada = bool(est) and not mapa_telas.RE_ESTADO_NAV.search(est)
                if t["tipo"] == "rota" and not citada and seg:  # rota só em ambiente de desenvolvimento
                    dev = re.compile(r"(?:env\.DEV|NODE_ENV|__DEV__)[^\n]{0,60}<Route[^>]*path=['\"]/?" + re.escape(seg[0]))
                    citada = bool(dev.search(lt.arquivos.get(t["arquivo"], "")) or any(dev.search(x) for x in lt.arquivos.values()))
                if citada:  # o mapa não prova que é órfã: vai para conferir
                    conferir.append(acusacao("ÓRFÃ", t["arquivo"], t["linha"],
                                             f"{tid}: nenhum link no app leva até ela, mas o caminho é citado em outro arquivo, "
                                             "a rota é só de desenvolvimento ou o estado é dado, não navegação "
                                             "(link de e-mail, notificação?)"))
                else:
                    destino.append(acusacao("ÓRFÃ", t["arquivo"], t["linha"], f"{tid}: nada no app leva até ela"))
    else:
        telas = [(tid, t) for tid, t in lt.telas().items() if t["tipo"] == "tela"]
        for i, (tid, t) in enumerate(telas):
            txt = lt.arquivos[t["arquivo"]]
            decl = txt.splitlines()[t["linha"] - 1] if t["linha"] - 1 < txt.count("\n") + 1 else ""
            if i == 0 or re.search(r"class=[\"'][^\"']*\b(?:on|active|ativa)\b", decl):
                continue  # a primeira tela (ou a marcada ativa) é a de entrada
            nome = tid.split("-", 1)[-1]
            resto = todo.replace(decl, "", 1)
            if not re.search(r"['\"#/=]" + re.escape(nome) + r"\b|\b" + re.escape(tid) + r"\b", resto):
                acusa.append(acusacao("ÓRFÃ", t["arquivo"], t["linha"], f"{tid}: nenhum botão, link ou código leva até ela"))
    for arq, txt in lt.arquivos.items():
        for m in RE_PRESO.finditer(txt):
            conferir.append(acusacao("CONTEXTO PRESO", arq, controles.linha_de(txt, m.start()),
                                     f"só volta ao início se não há '{m.group(1)}' aberto: trocar de cliente ou contexto "
                                     "pode deixar o trabalho do anterior na tela"))
    regras_de_texto(lt, acusa, conferir)
    caminho_infeliz(lt, conferir)
    return {"raiz": os.path.abspath(raiz), "acusa": acusa, "conferir": conferir,
            "controles": len(lt.controles), "telas": len(mapa["telas"]) or len(lt.telas())}


def projeto_acima(raiz):
    """A pasta acima (até 3 níveis) que tem package.json: onde as telas costumam morar."""
    d = os.path.abspath(raiz)
    for _ in range(3):
        d = os.path.dirname(d)
        if os.path.isfile(os.path.join(d, "package.json")):
            return d
    return ""


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("raiz")
    ap.add_argument("--json", default="")
    a = ap.parse_args(argv)
    if not os.path.isdir(a.raiz):
        print(f"ERRO: pasta não existe: {a.raiz}", file=sys.stderr)
        return 2
    r = auditar(a.raiz)
    if not r["controles"] and not r["telas"]:
        print("NADA LIDO: sem controle nem tela web nesta pasta.")
        raiz_proj = projeto_acima(a.raiz)
        if raiz_proj:
            print(f"As telas podem estar no projeto acima: rode de novo em {raiz_proj}")
        else:
            print("App nativo ou canvas: faça o inventário à mão (modelos/relatorio.md).")
        return 3
    print(f"AUDITORIA {r['controles']} controles, {r['telas']} telas")
    print(f"ACUSA ({len(r['acusa'])}, certeza do código; cada uma vira teste de jornada que falha):")
    for x in r["acusa"]:
        print(f"  {x['classe']} {x['arquivo']}:{x['linha']} {x['texto']}")
    print(f"A CONFERIR ({len(r['conferir'])}, não é acusação; abra o código ou rode antes de afirmar):")
    for x in r["conferir"][:15]:
        print(f"  {x['classe']} {x['arquivo']}:{x['linha']} {x['texto']}")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(r, fh, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
