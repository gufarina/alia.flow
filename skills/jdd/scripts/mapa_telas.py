#!/usr/bin/env python3
"""mapa_telas.py - mapa de telas e navegação de um app React, lido do código (degrau LIDO).

Pega o que os extratores de rota não pegam: navegação por ESTADO (abas, painéis, diálogos),
o padrão de apps desktop e SPA:
    {view === 'editor' && <NoteEditor />}        -> tela NoteEditor ligada a view=editor
    <Dialog aberto={painel === 'senha'} ...>     -> diálogo Owner/painel=senha
    setView('editor')                            -> aresta de quem chama para NoteEditor
Também lê rotas simples (React Router <Route path element>, <Link to>, navigate(), router.push).

Uso:
    python mapa_telas.py <pasta_src> [--foco busca,nota] [--saida DIR] [--max-linhas 40]

Saída no stdout (para colar no brief do especialista, teto de linhas):
    tabela de telas, origens globais, pendências e "arquivos que decidem" o foco.
Saída em disco (--saida): mapa.json (completo) e mapa.mmd (diagrama). Nunca entram no contexto
por padrão. Só biblioteca padrão. Tudo é heurística sobre texto: o resultado é [LIDO], nunca
[MEDIDO]; o que o script não resolve aparece em PENDENTE com arquivo:linha.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import defaultdict

EXTS = (".tsx", ".jsx", ".ts", ".js")
IGNORAR_DIR = {"node_modules", "dist", "build", ".next", "__tests__", "coverage", ".git", "out"}
IGNORAR_ARQ = re.compile(r"\.(test|spec|stories)\.[jt]sx?$")
EMBRULHO = {"Suspense", "Fragment", "ErrorBoundary", "Trans", "AnimatePresence", "Profiler"}
GENERICO_MODAL = re.compile(r"^(Dialog|Modal|Sheet|Drawer|Popover|Overlay|BottomSheet|AlertDialog)$")
NOME_MODAL = re.compile(r"(Modal|Dialog|Sheet|Drawer|Popover)$")

RE_COMP = re.compile(r"^(?:export\s+(?:default\s+)?)?(?:async\s+)?(?:function|const|class)\s+([A-Z][A-Za-z0-9]*[a-z][A-Za-z0-9]*|use[A-Z][A-Za-z0-9]*)\b", re.M)
RE_HOOK = re.compile(r"\b(use[A-Z][A-Za-z0-9]*)\(")
NOME_TELA = re.compile(r"(View|Panel|Painel|Page|Pagina|Página|Screen|Tela|Editor|Grid|Detail|Detalhe|Box|Settings|Ajustes|Board|Home|Inbox|Lista|List|Onboarding|Conta)$")
RE_VOLTA = re.compile(r"navigateBack\(|goBack\(|history\.back\(|router\.back\(|navigate\(\s*-1|voltar\(")
RE_FECHA = re.compile(r"\b(?:aoFechar|onClose|onOpenChange|onDismiss)=")
RE_COND = re.compile(r"\b([a-z][A-Za-z0-9_]*)\s*===\s*['\"]([\w-]+)['\"]\s*(&&|\?)")
RE_PROP_ABERTO = re.compile(
    r"<([A-Z][A-Za-z0-9_.]*)\b[^>]*?\b(?:aberto|open|isOpen|visible|show|opened)=\{\s*([a-z][A-Za-z0-9_]*)\s*===\s*['\"]([\w-]+)['\"]")
RE_PROP_BOOL = re.compile(
    r"<([A-Z][A-Za-z0-9_.]*)\b[^>]*?\b(?:aberto|open|isOpen|visible|show|opened)=\{\s*([a-z][A-Za-z0-9_]*)\s*\}")
RE_BOOL_AND = re.compile(r"\{\s*([a-z][A-Za-z0-9_]*)\s*&&\s*\(?\s*<([A-Z][A-Za-z0-9_]*)")
RE_SET_LIT = re.compile(r"\b(set[A-Z][A-Za-z0-9_]*)\(\s*['\"]([\w-]+)['\"]")
RE_SET_BOOL = re.compile(r"\b(set[A-Z][A-Za-z0-9_]*)\(\s*true\b")
RE_SET_DIN = re.compile(r"\b(set[A-Z][A-Za-z0-9_]*)\(\s*(?!['\"]|true|false|\))([^)\n]{1,60})")
RE_INICIAL = re.compile(r"\b([a-z][A-Za-z0-9_]*)\s*:\s*['\"]([\w-]+)['\"]")
RE_ALIAS = re.compile(r"const\s+([a-z][A-Za-z0-9_]*)\s*=\s*([a-z][A-Za-z0-9_]*)\s*(?:\?|&&)")
RE_PAR = re.compile(r"const\s*\[\s*([a-z][A-Za-z0-9_]*)\s*,\s*(set[A-Z][A-Za-z0-9_]*)\s*\]")
RE_USESTATE = re.compile(r"const\s*\[\s*([a-z][A-Za-z0-9_]*)\s*,\s*set\w+\s*\]\s*=\s*useState(?:<[^>]*>)?\(\s*['\"]([\w-]+)['\"]")
RE_ROUTE = re.compile(r"<Route\b")
RE_PATH = re.compile(r"\bpath=['\"]([^'\"]*)['\"]|\bpath=\{\s*['\"]([^'\"]*)['\"]\s*\}|\bindex\b")
RE_ROUTE_OBJ = re.compile(r"\bpath:\s*['\"]([^'\"]*)['\"]")
RE_NAV = re.compile(r"(navigate\(|router\.(?:push|replace)\(|\b(?:to|href)=\{?|\b(?:path|to|href|url|rota):)\s*([`'\"])([^`'\"\n]{1,140})\2")
RE_ESTADO_NAV = re.compile(r"^(view|tela|pagina|page|screen|aba|tab|rota|route|modo|mode|etapa|step|secao|section|passo)", re.I)
RE_IDS_ABA =re.compile(r"\b(?:id|key|value|view|aba|tab)\s*:\s*['\"]([\w-]+)['\"]")
RE_TAG = re.compile(r"<([A-Z][A-Za-z0-9_]*)")
RE_FALLBACK = re.compile(r"\b(?:fallback|loading|placeholder)=\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}")
RE_LAZY = re.compile(r"const\s+([A-Z]\w*)\s*=\s*[\w.]*[lL]azy\w*\(\s*(?:async\s*)?\(\)\s*=>\s*import\(\s*['\"]([^'\"]+)['\"]")
# embrulho, guarda e carregador nunca são a tela: a tela é o que eles envolvem
EMBRULHO_NOME = re.compile(r"(Layout|Provider|Protected|Guard|Boundary|Routes?|Navigate|Redirect|Suspense|Fragment|"
                           r"Wrapper|Portal|Transition|Loader|Loading|Spinner|Skeleton|Fallback|"
                           r"Header|Footer|Navbar|NavBar|Sidebar|SideBar|TopBar|Toolbar|Cursor|Background)$"
                           r"|^(Require|Private|Protected|With)[A-Z]")  # moldura (Header, Sidebar) também não
NEXT_APP = re.compile(r"(?:^|/)app/(.*?)/?page\.[jt]sx?$")
NEXT_PAGES = re.compile(r"(?:^|/)pages/(?!api/|_)(.+?)\.[jt]sx?$")


def norm_rota(p):
    """'/t/:id/' e '[id]' viram '/t/:p'; grupos do Next '(x)' somem."""
    partes = [s for s in p.strip().strip("/").split("/") if s and not re.fullmatch(r"\(.*\)", s)]
    partes = [":p" if s.startswith(":") or s.startswith("[") else s for s in partes]
    return "/" + "/".join(partes)


def resolver_import(raiz, arq, spec, arquivos):
    """Caminho relativo (chave de `arquivos`) do módulo importado, ou None."""
    if spec.startswith("."):
        bases = [os.path.join(os.path.dirname(arq), spec)]
    elif spec.startswith(("@/", "~/")):
        bases = [spec[2:], os.path.join("src", spec[2:])]
    else:
        return None
    for b in bases:
        b = os.path.normpath(b).replace("\\", "/")
        for c in [b] + [b + e for e in EXTS] + [b + "/index" + e for e in EXTS]:
            if c in arquivos:
                return c
    return None

SINAIS = {
    "carregando": re.compile(r"loading|carregando|booting|isPending|Skeleton|Spinner|<Suspense", re.I),
    "erro": re.compile(r"\berr(?:o|or)\b|catch\s*\(|ilegivel|ilegível|falh|onError", re.I),
    "vazio": re.compile(r"\.length\s*===\s*0|!\w+(?:\?\.)?\.length|vazi|empty|nenhum|nada encontrado|semItens", re.I),
    "primeiro_uso": re.compile(r"primeir|onboard|firstRun|welcome|boasVindas|tour", re.I),
}
ABREV = {"carregando": "car", "erro": "err", "vazio": "vaz", "primeiro_uso": "1o"}


def ler_arquivos(raiz):
    for pasta, dirs, nomes in os.walk(raiz):
        dirs[:] = [d for d in dirs if d not in IGNORAR_DIR and not d.startswith(".")]
        for n in nomes:
            if n.endswith(EXTS) and not IGNORAR_ARQ.search(n) and not n.endswith(".d.ts"):
                p = os.path.join(pasta, n)
                try:
                    with open(p, encoding="utf-8", errors="replace") as fh:
                        yield os.path.relpath(p, raiz).replace("\\", "/"), fh.read()
                except OSError:
                    continue


def linha_de(texto, pos):
    return texto.count("\n", 0, pos) + 1


def dono(comps_do_arquivo, linha, arquivo):
    """Componente que contém a linha (o último definido antes dela)."""
    atual = None
    for nome, ln in comps_do_arquivo:
        if ln <= linha:
            atual = nome
    if atual:
        return atual
    if comps_do_arquivo:  # menu declarado no topo do arquivo pertence ao componente do arquivo
        return comps_do_arquivo[0][0]
    base = os.path.splitext(os.path.basename(arquivo))[0]
    if base in ("page", "layout", "route", "index", "template", "default"):  # Next: o nome do arquivo não diz nada
        return os.path.dirname(arquivo).replace("\\", "/") + "/" + base
    return base


def janela_jsx(texto, ini, teto=800):
    """Trecho da expressão depois de `&&` ou `?`, até fechar o nível atual."""
    prof, i, fim = 0, ini, min(len(texto), ini + teto)
    while i < fim:
        c = texto[i]
        if c in "({[":
            prof += 1
        elif c in ")}]":
            prof -= 1
            if prof < 0:
                break
        elif c == ":" and prof == 0:
            break  # fim do ramo verdadeiro de um ternário
        elif c == "\n" and prof == 0 and texto[ini:i].strip():
            break
        i += 1
    return texto[ini:i]


def extrair(raiz):
    arquivos = dict(ler_arquivos(raiz))
    comps = {}                      # nome -> (arquivo, linha)
    comps_por_arq = defaultdict(list)
    for arq, txt in arquivos.items():
        for m in RE_COMP.finditer(txt):
            ln = linha_de(txt, m.start())
            nome = m.group(1)
            base = os.path.splitext(os.path.basename(arq))[0]
            if nome not in comps or (base == nome and os.path.splitext(os.path.basename(comps[nome][0]))[0] != nome):
                comps[nome] = (arq, ln)
            comps_por_arq[arq].append((m.group(1), ln))
    # lazy(() => import('./X')): a tela mora no arquivo importado, não no que a declara
    for arq, txt in arquivos.items():
        for m in RE_LAZY.finditer(txt):
            alvo = resolver_import(raiz, arq, m.group(2), arquivos)
            if alvo:
                comps[m.group(1)] = (alvo, 1)

    def tela_aceita(tag):
        """Só é tela o que o app define (ícone e peça de pacote ficam fora) e não é embrulho."""
        return (tag in comps and not EMBRULHO_NOME.search(tag) and not GENERICO_MODAL.match(tag)
                and not tag.endswith(("Icon", "Button")) and tag not in EMBRULHO)

    def primeira_tela(trecho):
        """A tela do bloco: o componente com nome de tela, senão o primeiro real que não é moldura."""
        aceitas = [t for t in RE_TAG.findall(RE_FALLBACK.sub("", trecho)) if tela_aceita(t)]
        com_nome = [t for t in aceitas if NOME_TELA.search(t) or NOME_MODAL.search(t)]
        return (com_nome or aceitas or [None])[0]

    def pode_ser_dialogo(tag, ow):
        """Dialog genérico dentro de um XModal é o próprio XModal; peça de interface (ui/) ou
        sobreposição sem nome de diálogo (SplashScreen, DropdownMenu) não é diálogo."""
        if GENERICO_MODAL.match(tag):
            return not NOME_MODAL.search(ow)
        return tag in comps and NOME_MODAL.search(tag) and "/ui/" not in "/" + comps[tag][0]

    arquivos_de_rota, inline = set(), set()
    es_next = any(re.search(r"from\s+['\"]next/", t) for t in arquivos.values())
    telas = {}                  # id -> dict
    candidatos = []
    ligacao = defaultdict(set)      # (estado, valor) -> {id de tela}
    ligacao_bool = defaultdict(set)  # estado booleano -> {id}
    renderiza = defaultdict(set)    # componente -> {componentes que ele desenha}

    def nova_tela(tid, tipo, arq, ln, estado=None, valor=None, componente=None):
        t = telas.setdefault(tid, {"id": tid, "tipo": tipo, "arquivo": arq, "linha": ln,
                                   "componente": componente or tid, "gatilhos": [], "inicial": False})
        if estado:
            t["gatilhos"].append(f"{estado}={valor}")
        return t

    for arq, txt in arquivos.items():
        cpa = comps_por_arq[arq]
        for rx in (RE_TAG, RE_HOOK):
            for m in rx.finditer(txt):
                ln = linha_de(txt, m.start())
                renderiza[dono(cpa, ln, arq)].add(m.group(1))
        for m in RE_COND.finditer(txt):
            estado, valor = m.group(1), m.group(2)
            trecho = janela_jsx(txt, m.end(), teto=4000)
            tag = primeira_tela(trecho)
            if not tag:
                if re.search(r"<(main|section|article)\b", trecho) and RE_ESTADO_NAV.search(estado):  # tela escrita ali mesmo
                    ln = linha_de(txt, m.start())
                    ow = dono(cpa, ln, arq)
                    tid = f"{ow}:{valor}"
                    comps.setdefault(tid, (arq, ln))
                    candidatos.append((estado, valor, tid, "tela", arq, ln))
                    inline.add(tid)
                continue
            tipo = "dialogo" if NOME_MODAL.search(tag) else "tela"
            carq, cln = comps[tag]
            candidatos.append((estado, valor, tag, tipo, carq, cln))
        for m in RE_PROP_ABERTO.finditer(txt):
            tag, estado, valor = m.groups()
            ln = linha_de(txt, m.start())
            ow = dono(cpa, ln, arq)
            if not pode_ser_dialogo(tag, ow):
                continue
            tid = f"{ow}/{estado}={valor}" if GENERICO_MODAL.match(tag) else tag
            nova_tela(tid, "dialogo", arq, ln, estado, valor, componente=ow)["fecha"] = bool(RE_FECHA.search(txt[m.start():m.start() + 500]))
            ligacao[(estado, valor)].add(tid)
        for m in RE_PROP_BOOL.finditer(txt):
            tag, estado = m.groups()
            ln = linha_de(txt, m.start())
            ow = dono(cpa, ln, arq)
            if estado in ("true", "false") or not pode_ser_dialogo(tag, ow):
                continue
            tid = f"{ow}/{estado}" if GENERICO_MODAL.match(tag) else tag
            nova_tela(tid, "dialogo", arq, ln, estado, "true", componente=ow)["fecha"] = bool(RE_FECHA.search(txt[m.start():m.start() + 500]))
            ligacao_bool[estado].add(tid)
        for m in RE_BOOL_AND.finditer(txt):
            estado, tag = m.groups()
            if NOME_MODAL.search(tag) and (tag in comps or GENERICO_MODAL.match(tag)):
                ln = linha_de(txt, m.start())
                if GENERICO_MODAL.match(tag):
                    ow = dono(cpa, ln, arq)
                    tid = f"{ow}/{estado}"
                    nova_tela(tid, "dialogo", arq, ln, estado, "true", componente=ow)
                else:
                    tid = tag
                    carq, cln = comps.get(tag, (arq, ln))
                    nova_tela(tag, "dialogo", carq, cln, estado, "true")
                ligacao_bool[estado].add(tid)
        # rotas: <Route path element={...}> (v6, aninhada, com guarda), component= (v5), {path, element} (objeto)
        blocos = []
        for m in RE_ROUTE.finditer(txt):
            bloco = txt[m.start():m.start() + 700]
            prox = bloco.find("<Route", 6)
            bloco = bloco[:prox] if prox > 0 else bloco
            p = RE_PATH.search(bloco)
            if p:
                blocos.append((m.start(), (p.group(1) or p.group(2) or ""), bloco[p.end():]))
        for m in RE_ROUTE_OBJ.finditer(txt):
            resto = txt[m.end():m.end() + 300]
            prox = resto.find("path:")
            blocos.append((m.start(), m.group(1), resto[:prox] if prox > 0 else resto))
        for pos, caminho, resto in blocos:
            e = re.search(r"\b(?:element|Component|component)\s*[=:]\s*\{?\s*(<?)([A-Z]\w*)?", resto)
            if not e:
                continue
            tag = (e.group(2) if e.group(2) and not e.group(1) and tela_aceita(e.group(2))
                   else primeira_tela(resto[e.start():]))
            if not tag:
                continue  # <Navigate>, guarda sem filho, rota só de layout
            carq, cln = comps[tag]
            rota = norm_rota(caminho)
            nova_tela(tag, "rota", carq, cln, "rota", rota)
            ligacao[("rota", rota)].add(tag)
            arquivos_de_rota.add(arq)
        # Next.js: cada app/**/page.tsx e pages/*.tsx é uma rota
        for rx in ((NEXT_APP, NEXT_PAGES) if es_next else ()):
            mn = rx.search(arq)
            if mn:
                rota = norm_rota(re.sub(r"(^|/)index$", "", mn.group(1)))
                cpa_nomes = [n for n, _ in cpa if n[:1].isupper()]
                nomes = [n for n in cpa_nomes if n not in ("Page", "Layout", "Default", "Home", "Index")]
                tid = nomes[-1] if nomes else rota  # `export default function Page` em todo arquivo: vale a rota
                comps.setdefault(tid, (arq, 1))
                nova_tela(tid, "rota", arq, 1, "rota", rota)
                ligacao[("rota", rota)].add(tid)
                break

    # telas por estado: fica o que tem cara de tela (nome, diálogo, ou estado que troca 2+ telas)
    por_estado = defaultdict(set)
    for estado, _v, tag, _t, _a, _l in candidatos:
        por_estado[estado].add(tag)
    for estado, valor, tag, tipo, carq, cln in candidatos:
        primitivo = "/ui/" in "/" + carq
        if tipo == "dialogo" or tag in inline or NOME_TELA.search(tag) or (len(por_estado[estado]) >= 2 and not primitivo):
            nova_tela(tag, tipo, carq, cln, estado, valor)
            ligacao[(estado, valor)].add(tag)

    # estado inicial: useState('x') ou `view: 'board'` no arquivo que define setView
    estados_conhecidos = {e for e, _ in ligacao}
    for tid in ligacao.get(("rota", "/"), ()):  # a rota raiz é a porta de entrada
        telas[tid]["inicial"] = True
    for arq, txt in arquivos.items():
        for m in RE_USESTATE.finditer(txt):
            if (m.group(1), m.group(2)) in ligacao:
                for tid in ligacao[(m.group(1), m.group(2))]:
                    telas[tid]["inicial"] = True
        for m in RE_INICIAL.finditer(txt):
            est = m.group(1)
            dono_do_set = re.search(r"\bset" + est[:1].upper() + est[1:] + r"\s*[:=(]", txt)
            if est in estados_conhecidos and dono_do_set and (est, m.group(2)) in ligacao:
                for tid in ligacao[(m.group(1), m.group(2))]:
                    telas[tid]["inicial"] = True

    # setter -> estado: `const [notaRenomeando, setRenomeandoNota]` liga nomes que não batem
    par = {}
    for txt in arquivos.values():
        for m in RE_PAR.finditer(txt):
            par[m.group(2)] = m.group(1)

    # apelido: `const notaRenomeando = renomeandoNota ? ...` -> abrir um abre o outro
    for txt in arquivos.values():
        for m in RE_ALIAS.finditer(txt):
            if m.group(1) in ligacao_bool:
                ligacao_bool[m.group(2)] |= ligacao_bool[m.group(1)]

    def do_setter(nome):
        return par.get(nome) or nome[3].lower() + nome[4:]

    # arestas: quem chama setX('v') leva às telas ligadas a x=v
    arestas, pendentes = [], []
    for arq, txt in arquivos.items():
        cpa = comps_por_arq[arq]
        for m in RE_SET_LIT.finditer(txt):
            estado = do_setter(m.group(1))
            alvo = ligacao.get((estado, m.group(2)))
            if alvo:
                ln = linha_de(txt, m.start())
                for tid in alvo:
                    arestas.append({"de": dono(cpa, ln, arq), "para": tid, "via": f"{m.group(1)}('{m.group(2)}')",
                                    "arquivo": arq, "linha": ln, "condicional": False})
        for m in RE_SET_BOOL.finditer(txt):
            estado = do_setter(m.group(1))
            for tid in ligacao_bool.get(estado, ()):
                ln = linha_de(txt, m.start())
                arestas.append({"de": dono(cpa, ln, arq), "para": tid, "via": f"{m.group(1)}(true)",
                                "arquivo": arq, "linha": ln, "condicional": False})
        for m in RE_SET_DIN.finditer(txt):
            estado = do_setter(m.group(1))
            arg = m.group(2).strip()
            if estado in ligacao_bool and not re.match(r"(null|undefined|false|''|\"\"|\(\)|prev\b|p\s*=>\s*!)", arg):
                ln = linha_de(txt, m.start())
                for tid in ligacao_bool[estado]:  # setX(card): abre o diálogo com um objeto
                    arestas.append({"de": dono(cpa, ln, arq), "para": tid, "via": f"{m.group(1)}({arg[:20]})",
                                    "arquivo": arq, "linha": ln, "condicional": True})
                continue
            if estado not in estados_conhecidos:
                continue
            ln = linha_de(txt, m.start())
            lits = re.findall(r"['\"]([\w-]+)['\"]", m.group(2))
            achou = False
            for v in lits:
                for tid in ligacao.get((estado, v), ()):
                    achou = True
                    arestas.append({"de": dono(cpa, ln, arq), "para": tid, "via": f"{m.group(1)}(…'{v}'…)",
                                    "arquivo": arq, "linha": ln, "condicional": True})
            if not achou:  # setView(tab.id): ids literais da lista de abas no mesmo arquivo
                for v in set(RE_IDS_ABA.findall(txt)):
                    for tid in ligacao.get((estado, v), ()):
                        achou = True
                        arestas.append({"de": dono(cpa, ln, arq), "para": tid, "via": f"{m.group(1)}(…'{v}'…)",
                                        "arquivo": arq, "linha": ln, "condicional": True})
            if not achou:
                for tid in {t for (e, _v), ts in ligacao.items() if e == estado for t in ts}:
                    telas[tid]["dinamica"] = True
                pendentes.append({"arquivo": arq, "linha": ln,
                                  "motivo": f"{m.group(1)}({m.group(2).strip()}) com valor calculado: destino não resolvido"})
        for m in RE_NAV.finditer(txt):  # literal, template `/${slug}/x` e menu em objeto {path: '/x'}
            cru = m.group(3)
            if m.group(1).startswith("path") and (arq in arquivos_de_rota or not re.search(
                    r"\b(label|rotulo|title|titulo|name|nome|icon|icone)\s*:", txt[max(0, m.start() - 200):m.end() + 200])):
                continue  # definição da rota, ou `path:` que não é item de menu (ex.: opção de cookie)
            if es_next and re.search(r"(^|/)route\.[jt]s$", arq):
                continue  # rota de API do Next não é tela
            caminho = norm_rota(re.sub(r"\$\{[^}]*\}", ":p", re.split(r"[?#]", cru)[0]))
            if caminho == "/" and cru.strip() != "/":
                continue
            ln = linha_de(txt, m.start())
            alvo = ligacao.get(("rota", caminho)) or {  # rota aninhada: '/t/:p/dashboard' acha 'dashboard'
                t for (e, r), ts in ligacao.items() if e == "rota" and r != "/" and caminho.endswith(r) for t in ts}
            if alvo:
                for tid in alvo:
                    arestas.append({"de": dono(cpa, ln, arq), "para": tid, "via": f"ir {caminho}",
                                    "arquivo": arq, "linha": ln, "condicional": "${" in cru})
            elif cru.startswith("/") and "${" not in cru and not m.group(1).endswith(":"):  # menu em objeto não vira pendência
                pendentes.append({"arquivo": arq, "linha": ln, "motivo": f"navega para {caminho}: rota não achada"})

    # a aresta sai do componente; se ele é desenhado por uma tela, a saída é da tela também
    comp_para_tela = defaultdict(set)
    for tid, t in telas.items():
        if "/" not in tid:  # diálogo genérico (Dono/estado) não herda as saídas da tela dona
            comp_para_tela[t["componente"]].add(tid)

    def telas_que_contem(comp, vistos=None):
        vistos = vistos or set()
        if comp in vistos:
            return set()
        vistos.add(comp)
        achadas = set(comp_para_tela.get(comp, ()))
        if not achadas:
            for pai, filhos in renderiza.items():
                if comp in filhos:
                    achadas |= telas_que_contem(pai, vistos)
        return achadas

    entradas, saidas, globais = defaultdict(set), defaultdict(set), defaultdict(set)
    for a in arestas:
        donas = telas_que_contem(a["de"]) - {a["para"]}
        entradas[a["para"]].add(a["de"])
        if donas:
            for d in donas:
                saidas[d].add(a["para"])
        elif a["de"] not in telas:
            pais = sorted(p for p, f in renderiza.items() if a["de"] in f and p[:1].isupper())
            rotulo = a["de"] + (f"@{pais[0]}" if pais and not a["de"][:1].isupper() else "")
            globais[rotulo].add(a["para"])

    def corpo(t):
        """Só o código da tela (do componente até o próximo), para o sinal de estado não vir do arquivo todo."""
        txt = arquivos.get(t["arquivo"], "")
        linhas = txt.splitlines()
        ini = t["linha"]
        if t["id"] in inline:
            return "\n".join(linhas[ini - 1:ini + 80])
        if ini <= 1:
            return txt
        prox = min([ln for _, ln in comps_por_arq[t["arquivo"]] if ln > ini], default=len(linhas) + 1)
        return "\n".join(linhas[ini - 1:prox - 1])

    for tid, t in telas.items():
        txt = corpo(t)
        t["estados"] = [k for k, rx in SINAIS.items() if rx.search(txt)]
        t["entradas"] = sorted(entradas[tid])
        extra = (["←voltar"] if t["tipo"] != "dialogo" and RE_VOLTA.search(txt) else []) +                 (["fechar"] if t.get("fecha") or (t["tipo"] == "dialogo" and RE_FECHA.search(txt)) else [])
        t["saidas"] = sorted(saidas[tid]) + extra
        t["gatilhos"] = sorted(set(t["gatilhos"]))
    # confiança: o mapa avisa quando provavelmente não entendeu o app, em vez de errar calado
    motivos = []
    principais = [t for t in telas.values() if t["tipo"] != "dialogo"]  # diálogo abre por prop do pai
    orfas = [t for t in principais if not t["entradas"] and not t["inicial"] and not t.get("dinamica")]
    if len(principais) >= 4 and len(orfas) * 2 > len(principais):
        motivos.append(f"{len(orfas)} de {len(principais)} telas sem entrada lida (navegação por caminho calculado ou menu não reconhecido)")
    if len(telas) <= 2 and len(arquivos) >= 30:
        motivos.append(f"só {len(telas)} tela(s) em {len(arquivos)} arquivos: o padrão de navegação do app não foi reconhecido")
    # telas trocadas só por estado, sem nada que mexa na URL: o voltar do navegador sai do app e o link não abre a tela
    todo = "\n".join(arquivos.values())
    por_estado = sorted(tid for tid, t in telas.items() if t["tipo"] == "tela")
    sem_endereco = por_estado if len(por_estado) >= 2 and not any(t["tipo"] == "rota" for t in telas.values()) and not re.search(
        r"pushState|replaceState|popstate|location\.hash|useNavigate|useRouter|next/navigation|<Route\b|createBrowserRouter|"
        r"useSearchParams|wouter|@tanstack/react-router|@tauri-apps|from ['\"]electron", todo) else []  # app de mesa não tem URL
    return {"confianca": {"nivel": "baixa" if motivos else "ok", "motivos": motivos}, "sem_endereco": sem_endereco,
"raiz": os.path.abspath(raiz), "telas": telas, "arestas": arestas, "pendentes": pendentes,
            "globais": {k: sorted(v) for k, v in globais.items()},
            "componentes": sorted(c for c in comps if c[:1].isupper()),
            "arquivos_lidos": len(arquivos)}


def casa_foco(t, foco):
    alvo = (t["id"] + " " + t["arquivo"] + " " + " ".join(t["gatilhos"])).lower()
    return any(f in alvo for f in foco)


def resumo(mapa, foco, max_linhas):
    telas = mapa["telas"]
    escolhidas = list(telas)
    if foco:
        nucleo = {tid for tid, t in telas.items() if casa_foco(t, foco)}
        viz = set()
        for tid in nucleo:
            viz |= set(telas[tid]["saidas"]) | {e for e in telas[tid]["entradas"] if e in telas}
        escolhidas = [tid for tid in telas if tid in nucleo | viz]
    ordem = {"rota": 0, "tela": 0, "dialogo": 1}  # telas e rotas antes dos diálogos
    escolhidas.sort(key=lambda tid: (not telas[tid]["inicial"], ordem.get(telas[tid]["tipo"], 2), tid))
    out = [f"MAPA DE TELAS [LIDO, heurística] {len(telas)} telas, {len(mapa['arestas'])} ligações, "
           f"{mapa['arquivos_lidos']} arquivos" + (f", foco: {','.join(foco)}" if foco else ""),
           "tela | tipo | chega de | vai para | estados | onde"]
    corte = max(5, max_linhas - 12)
    for tid in escolhidas[:corte]:
        t = telas[tid]
        chega = ",".join(t["entradas"][:4]) + ("…" if len(t["entradas"]) > 4 else "")
        if t["inicial"]:
            chega = "INICIAL" + ("," + chega if chega else "")
        vai = ",".join(t["saidas"][:4]) + ("…" if len(t["saidas"]) > 4 else "")
        est = "+".join(ABREV[e] for e in t["estados"]) or "-"
        out.append(f"{tid} | {t['tipo']} | {chega or ('via valor calculado (PENDENTE)' if t.get('dinamica') else 'ÓRFÃ?')} | {vai or 'só global?'} | {est} | {t['arquivo']}:{t['linha']}")
    if len(escolhidas) > corte:
        out.append(f"(+{len(escolhidas) - corte} telas no mapa.json)" +
                   ("; app grande: rode de novo com --foco <palavras do fluxo>" if not foco and len(telas) > 30 else ""))
    if mapa["globais"]:
        itens = list(mapa["globais"].items())
        if foco:
            itens.sort(key=lambda kv: not any(f in kv[0].lower() for f in foco))
        g = "; ".join(f"{k}->{','.join(v[:5])}" for k, v in itens[:5])
        out.append(f"ORIGENS GLOBAIS (menu, barra, atalho; valem para toda tela): {g}")
    if mapa.get("sem_endereco"):
        out.append(f"SEM ENDEREÇO ({len(mapa['sem_endereco'])} telas trocadas só por estado, nada muda a URL): o voltar "
                   "do navegador sai do app e o link direto não abre a tela (R09, R14)")
    pend = mapa["pendentes"]
    if foco:
        arqs_foco = {telas[t]["arquivo"] for t in escolhidas}
        pend = [p for p in pend if p["arquivo"] in arqs_foco] or pend[:3]
    out.append(f"PENDENTE ({len(mapa['pendentes'])}): " + ("nenhum" if not pend else ""))
    for p in pend[:4]:
        out.append(f"  {p['arquivo']}:{p['linha']} {p['motivo']}")
    if foco:
        decide = sorted({f"{a['arquivo']}:{a['linha']}" for a in mapa["arestas"]
                         if a["para"] in escolhidas or any(a["para"] in telas[t]["saidas"] for t in escolhidas)},
                        key=lambda x: (not any(f in x.lower() for f in foco), x))
        out.append("ARQUIVOS QUE DECIDEM O FOCO (leia só estes): " + ", ".join(decide[:8]))
    out.append("Legenda: car=carregando err=erro vaz=vazio 1o=primeiro uso (sinal no arquivo, não prova). "
               "ÓRFÃ?=ninguém leva até ela pelo código lido. só global?=sem saída própria.")
    return out[:max_linhas]


def mermaid(mapa):
    def nid(s):
        return re.sub(r"\W", "_", s)
    linhas = ["flowchart LR"]
    for tid, t in mapa["telas"].items():
        forma = f'(["{tid}"])' if t["tipo"] == "dialogo" else f'["{tid}"]'
        linhas.append(f"  {nid(tid)}{forma}")
    vistos = set()
    for a in mapa["arestas"]:
        k = (a["de"], a["para"])
        if k in vistos:
            continue
        vistos.add(k)
        seta = "-.->" if a["condicional"] else "-->"
        linhas.append(f"  {nid(a['de'])} {seta} {nid(a['para'])}")
    return "\n".join(linhas) + "\n"


RE_TABELA = re.compile(r"[.]from[(]\s*[\x27\x22]([\w.-]+)[\x27\x22]")
RE_API = re.compile(r"fetch[(]\s*[`\x27\x22](/[\w/.${}-]+)")
RE_SERVICO = re.compile(r"from\s*[\x27\x22][^\x27\x22]*/(?:services?|api)/([\w-]+)[\x27\x22]")


def teia(mapa, raiz):
    """Fios que o código mostra, no formato da tabela de fios do JORNADA.md (de | fio | para)."""
    fios = ["| de | fio | para |", "|---|---|---|"]
    vistos = set()

    def add(de, fio, para):
        if (de, fio, para) not in vistos:
            vistos.add((de, fio, para))
            fios.append(f"| {de} | {fio} | {para} |")

    for tid, t in sorted(mapa["telas"].items()):
        for s in t["saidas"]:
            if s in mapa["telas"]:
                add(tid, "leva a", s)
        try:
            with open(os.path.join(raiz, t["arquivo"]), encoding="utf-8", errors="replace") as fh:
                txt = fh.read()
        except OSError:
            continue
        for rx in (RE_TABELA, RE_API, RE_SERVICO):
            for m in rx.finditer(txt):
                add(tid, "usa", m.group(1))
    return fios


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("raiz")
    ap.add_argument("--foco", nargs="+", default=[], help="palavras separadas por vírgula ou por espaço (nome de tela, arquivo ou estado)")
    ap.add_argument("--saida", default="", help="pasta para mapa.json e mapa.mmd")
    ap.add_argument("--teia", action="store_true", help="só os fios que o código mostra (de | fio | para), para colar na Teia")
    ap.add_argument("--max-linhas", type=int, default=40)
    a = ap.parse_args(argv)
    if not os.path.isdir(a.raiz):
        print(f"ERRO: pasta não existe: {a.raiz}", file=sys.stderr)
        return 2
    raiz = a.raiz
    mapa = extrair(raiz)
    pai = os.path.dirname(os.path.abspath(raiz))
    if not mapa["telas"] and os.path.isfile(os.path.join(pai, "package.json")):
        outro = extrair(pai)  # app que mora na raiz do projeto (App.tsx e routes/ fora de src)
        if outro["telas"]:
            print(f"AVISO: nada em {raiz}; o app mora em {pai} e foi lido de lá.")
            raiz, mapa = pai, outro
    if not mapa["telas"]:
        print("NENHUMA TELA ACHADA: o app não usa estado === 'valor' && <Tela/>, <Route>, rotas em objeto "
              "nem app/page do Next. Caia para o degrau LIDO manual (escada-e-contrato.md).")
        return 3
    if a.teia:
        print("\n".join(teia(mapa, raiz)))
        return 0
    foco = [f.strip().lower() for f in ",".join(a.foco).split(",") if f.strip()]
    linhas = resumo(mapa, foco, a.max_linhas)
    if mapa["confianca"]["nivel"] == "baixa":
        linhas = ["MAPA SUSPEITO: " + "; ".join(mapa["confianca"]["motivos"]) +
                  ". Use como índice de telas, não como prova de ligação (escada-e-contrato.md, mapa suspeito)."] + linhas
    print("\n".join(linhas[:a.max_linhas]))
    if a.saida:
        os.makedirs(a.saida, exist_ok=True)
        with open(os.path.join(a.saida, "mapa.json"), "w", encoding="utf-8") as fh:
            json.dump(mapa, fh, ensure_ascii=False, indent=1)
        with open(os.path.join(a.saida, "mapa.mmd"), "w", encoding="utf-8") as fh:
            fh.write(mermaid(mapa))
    return 4 if mapa["confianca"]["nivel"] == "baixa" else 0


if __name__ == "__main__":
    sys.exit(main())
