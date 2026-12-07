#!/usr/bin/env python3
"""controles.py - cada controle da interface, o que o clique faz e o caminho no código (degrau TRAÇADO).

Lê HTML, JS puro e React/JSX. Para cada botão, interruptor, campo, aba ou link acha quem escuta o
clique, segue a função até o efeito e classifica: navega, abre, fecha, servidor, estado, só visual
tela (tema, animação), só visual ou VAZIO. Depois aponta sozinho os cinco defeitos que uma pessoa
não perdoa:

  SEM AÇÃO     controle que ninguém escuta (o interruptor que não faz nada)
  VAZIO        alguém escuta, mas a função não faz nada (onPick: () => {})
  SÓ VISUAL    o clique só troca a aparência do próprio controle; nada lê o que mudou
  NINGUÉM LÊ   o clique grava um estado que nenhuma parte do app lê (setAberto sem ler aberto)
  REPETIDA     a mesma escolha feita em dois lugares (mesmo estado, ou mesma lista de opções)

Não é defeito: botão dentro de link, campo dentro de formulário, gatilho de menu de biblioteca
(asChild, inclusive por variável), alça de arraste (data-x-handle), painel com nome de aba, quem
repassa ao pai, pasta de protótipo ou teste (fica de fora e a saída conta quantas).

Uso:
    python controles.py <pasta> [--saida DIR] [--max-linhas 40]
    python controles.py <pasta> --tracar "<texto, id ou arquivo:linha do controle>"

--tracar imprime a cadeia arquivo:linha do controle até o efeito, pronta para a coluna de
evidência do relatório com degrau TRAÇADO; checar_jornada.py confere cada elo.
Só biblioteca padrão. É leitura de texto: o que não resolve sai como "não resolvido", nunca chute.
"""
from __future__ import annotations

import argparse
import bisect
import json
import os
import re
import sys
from collections import defaultdict

EXTS_JS = (".js", ".jsx", ".ts", ".tsx", ".mjs")
EXTS_MARCA = (".html", ".htm", ".vue", ".svelte")
IGNORAR_DIR = {"node_modules", "dist", "build", ".next", "coverage", ".git", "out", "vendor", "_ref",
               "__pycache__", ".venv", "venv", "target", "skills", "testes", "tests", "__tests__", "graphify-out"}
IGNORAR_ARQ = re.compile(r"\.(test|spec|stories|min)\.[jt]sx?$|\.d\.ts$")

ACUSA = {"SEM AÇÃO", "VAZIO", "SÓ VISUAL", "NINGUÉM LÊ"}  # classes que viram acusação
_ZONAS = {}


def _zonas_template(txt):
    """Intervalos [ini, fim) de texto de template literal, com ${...} aninhado, strings e comentários pulados."""
    zonas, pilha, i, n = [], [], 0, len(txt)   # pilha: profundidade de chaves de cada ${ aberto
    modo, ini = "code", 0
    while i < n:
        c = txt[i]
        if modo == "code":
            if c in "'\"":
                j = i + 1
                while j < n and txt[j] != c and txt[j] != "\n":
                    j += 2 if txt[j] == "\\" else 1
                i = j + 1
                continue
            if txt.startswith("//", i):
                j = txt.find("\n", i)
                i = n if j < 0 else j
                continue
            if txt.startswith("/*", i):
                j = txt.find("*/", i + 2)
                i = n if j < 0 else j + 2
                continue
            if c == "`":
                modo, ini = "tpl", i + 1
            elif c == "{" and pilha:
                pilha[-1] += 1
            elif c == "}" and pilha:
                if pilha[-1] == 0:
                    pilha.pop()
                    modo, ini = "tpl", i + 1
                else:
                    pilha[-1] -= 1
            i += 1
            continue
        if c == "\\":
            i += 2
            continue
        if c == "`":
            zonas.append((ini, i))
            modo = "code"
        elif txt.startswith("${", i):
            zonas.append((ini, i))
            pilha.append(0)
            modo = "code"
            i += 2
            continue
        i += 1
    if modo == "tpl":
        zonas.append((ini, n))
    return zonas
EVENTOS = r"click|change|input|submit|toggle|keydown|keyup|dblclick|pointerdown|mousedown|select"
# chaves até 3 níveis: onClick={() => abrir({ alt: `${p.titulo}` })} (revisão 4: com 2 níveis o div sumia)
_CHAVES = r"\{(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*\}"
RE_TAG = re.compile(r"<([A-Za-z][\w.-]*)\b((?:[^<>{}]|" + _CHAVES + r")*?)/?>", re.S)
RE_ATTR = re.compile(r"([:@\w$-]+(?:\{\w+\})?)\s*=\s*(\"[^\"]*\"|'[^']*'|" + _CHAVES + r")|\s([\w-]+)(?=[\s/>]|$)")
NATIVOS = {"button", "select", "input", "textarea", "a", "summary"}
PAPEIS = re.compile(r"^(button|switch|checkbox|tab|menuitem|radio|option|link)$")
CLASSE_CONTROLE = {"btn", "button", "tgl", "toggle", "switch", "chip", "opt", "tab"}  # token exato da classe
COMP_CONTROLE = re.compile(r"(Button|Switch|Toggle|Checkbox|Select|Tab|MenuItem|Chip|Link|Radio)$")
HANDLER_PROP = re.compile(r"^on[A-Z]?[a-z]+$|^on[A-Z]\w*$|^@click$|^v-on:\w+$|^on:\w+$")

NAV = re.compile(r"\b(irPara|irpara|setView|setTela|setPagina|setPage|setScreen|setAba|setTab|navigate|navegar)\s*\(|"
                 r"router\.(push|replace)\(|location\.(hash|href)\s*=|location\.reload\(|history\.pushState\(|window\.open\(|"
                 r"(?:\$\$|querySelectorAll)\(\s*['\"]\.(?:view|tela|page|screen|pagina)['\"]\s*\).*classList\.toggle\(")
AVISA = re.compile(r"dispatchEvent\(|\.emit\(|postMessage\(|getCurrentWindow\(\)|navigator\.\w+\.\w+\(|\bshell\.open\(")
ABRE = re.compile(r"classList\.add\(\s*['\"](on|open|aberto|ativo|show|visible)['\"]|\.hidden\s*=\s*false|showModal\(|"
                  r"\bset\w*(Open|Abert[oa]|Visible)\(\s*true|\.open\s*=\s*true|scrollIntoView\(")
FECHA = re.compile(r"classList\.remove\(\s*['\"](on|open|aberto|ativo|show|visible)['\"]|\.hidden\s*=\s*true|\.close\(\)|"
                   r"(?<![\w$])(?!classList\b)\w+\.remove\(\)|"  # ov.remove(): tira o diálogo da tela
                   r"\bset\w*(Open|Abert[oa]|Visible)\(\s*false")
SERVIDOR = re.compile(r"\bfetch\(|\bapi\(|\baxios\b|\binvoke\(|\.(post|put|patch|delete)\(|\bsupabase\.|\bmutate\(")
VISUAL = re.compile(r"classList\.(toggle|add|remove)\(|\.style\.|\.textContent\s*=|\.innerHTML\s*=|\.disabled\s*=")
RE_FUNC_DEF = r"(?:(?:async\s+)?function\s+{n}\s*\(|(?:const|let|var)\s+{n}\s*=\s*(?:(?:React\.)?useCallback\(\s*)?(?:async\s*)?(?:\([^)]*\)|\w+)(?:\s*:\s*[\w<>\[\]|. ]+?)?\s*=>|^[ \t]*(?:async\s+)?{n}\s*\([^)]*\)\s*\{{)"  # [ \t]: \s* atravessa linhas e trava
RE_LITERAL = re.compile(r"""^\s*(?:'[^']*'|"[^"]*"|`[^`$]*`|-?\d[\d.]*|true|false|null|undefined|\[\]|\{\})\s*(?:[;,)}]|$)""")
RE_VALOR = re.compile(r"dataset|\.value\b|\.checked\b|\be\.target\b|selectedIndex|\.files\b")
PALAVRAS_JS = {"const", "let", "var", "function", "return", "async", "await", "this", "true", "false", "null",
               "undefined", "new", "class", "export", "default", "import", "from", "if", "else", "for", "while",
               "document", "window", "event", "target", "value", "length", "then", "catch", "try", "html",
               "div", "span", "button", "class", "type", "data", "the", "and"}


DEMO = re.compile(r"(^|/)(lab|labs|demo|demos|examples?|playground|showcase|sandbox|storybook|mockups?|"
                  r"prototip[^/]*|prototyp[^/]*|mockup[^/]*|teste[^/]*|design-system[^/]*|styleguide|vitrine)(/|$)|"
                  r"(^|/)(design-system|prototipo|prototype|mockup|styleguide|vitrine)[^/]*\.(html?|[jt]sx?)$", re.I)
RE_HASH = re.compile(r"[-.][A-Za-z0-9_]{8,}\.m?js$")  # nome com hash de build: index-C1VmVu5y.js
IGNORADOS = []  # arquivos de demonstração deixados de fora (a saída diz quantos)


def ler(raiz):
    for pasta, dirs, nomes in os.walk(raiz):
        dirs[:] = [d for d in dirs if d not in IGNORAR_DIR and not d.startswith(".")]
        for n in nomes:
            if n.endswith(EXTS_JS + EXTS_MARCA) and not IGNORAR_ARQ.search(n) and not (
                    n.endswith(EXTS_JS) and RE_HASH.search(n) and re.search(r"\d", RE_HASH.search(n).group(0)) and re.search(r"[A-Z]", RE_HASH.search(n).group(0))):
                p = os.path.join(pasta, n)
                rel = os.path.relpath(p, raiz).replace("\\", "/")
                if n.endswith(EXTS_JS) and "assets" in rel.split("/")[:-1]:
                    continue  # JS dentro de assets/ é saída de build; HTML em assets/ (app nativo) continua
                if DEMO.search(rel):  # vitrine do design system, laboratório, protótipo: não é o produto
                    IGNORADOS.append(rel)
                    continue
                try:
                    with open(p, encoding="utf-8", errors="replace") as fh:
                        txt = fh.read()
                    if n.endswith(EXTS_JS) and any(len(ln) > 500 for ln in txt.split("\n")):
                        continue  # linha longa: código minificado ou compilado, não é do app
                    yield rel, txt
                except OSError:
                    continue


def linha_de(txt, pos):
    return txt.count("\n", 0, pos) + 1


def apelidos_de_id(txt):
    """Nomes que só embrulham getElementById: const $ = id => document.getElementById(id),
    function el(x) { return document.getElementById(x) }. Chamar um deles com 'fechar' é o id #fechar."""
    a = re.findall(r"\b(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*\(?\s*([A-Za-z_$][\w$]*)\s*\)?\s*=>\s*\{?\s*(?:return\s+)?"
                   r"document\.getElementById\(\s*\2\s*\)", txt)
    a += re.findall(r"\bfunction\s+([A-Za-z_$][\w$]*)\s*\(\s*([A-Za-z_$][\w$]*)\s*\)\s*\{\s*return\s+document\.getElementById\(\s*\2\s*\)", txt)
    return {n for n, _ in a}


def _pula_texto(txt, i, fim):
    """Índice da aspa que fecha. Template `...${ expr }...` pula a expressão inteira; aspa simples não cruza linha."""
    q, i = txt[i], i + 1
    while i < fim:
        ch = txt[i]
        if ch == "\\":
            i += 2
            continue
        if ch == q:
            return i
        if q == "`" and txt.startswith("${", i):
            i += 1 + len(balanceado(txt, i + 1, teto=max(1, fim - i - 1)))
            continue
        if q != "`" and ch == "\n":
            return i
        i += 1
    return i


def _pula_barra(txt, j, fim):
    """Comentário (// e /* */) ou regex literal (/[&<>"']/g) começando em j: índice do último caractere, ou None."""
    if txt.startswith("//", j):
        k = txt.find("\n", j)
        return (k if k >= 0 else fim) - 1
    if txt.startswith("/*", j):
        k = txt.find("*/", j + 2)
        return k + 1 if k >= 0 else fim
    antes = txt[max(0, j - 12):j].rstrip()
    if txt[j + 1:j + 2] == ">" or not (antes == "" or antes[-1] in "(,=:[!&|?{};+-*%~^" or re.search(r"\breturn$", antes)):
        return None
    k, classe = j + 1, False
    while k < fim and txt[k] != "\n":
        if txt[k] == "\\":
            k += 2
            continue
        if txt[k] == "[":
            classe = True
        elif txt[k] == "]":
            classe = False
        elif txt[k] == "/" and not classe:
            return k
        k += 1
    return None


def balanceado(txt, i, teto=8000):
    """De txt[i] em '({[' até o fecho que casa (inclusive)."""
    prof, fim = 0, min(len(txt), i + teto)
    j = i
    while j < fim:
        c = txt[j]
        if c in "'\"`":
            j = _pula_texto(txt, j, fim)
        elif c == "/" and _pula_barra(txt, j, fim) is not None:
            j = _pula_barra(txt, j, fim)
        elif c in "({[":
            prof += 1
        elif c in ")}]":
            prof -= 1
            if prof == 0:
                return txt[i:j + 1]
        j += 1
    return txt[i:j]


def expressao(txt, i, teto=4000):
    """Expressão a partir de i até ',' ';' ou fim de linha no nível 0, ou o ')' que fecha a chamada de fora."""
    prof, fim, j = 0, min(len(txt), i + teto), i
    while j < fim:
        c = txt[j]
        if c in "'\"`":
            j = _pula_texto(txt, j, fim)
        elif c == "/" and _pula_barra(txt, j, fim) is not None:
            j = _pula_barra(txt, j, fim)
        elif c in "({[":
            prof += 1
        elif c in ")}]":
            if prof == 0:
                break
            prof -= 1
        elif c in ",;\n" and prof == 0:
            break
        j += 1
    return txt[i:j]


def bloco(txt, ini):
    """Corpo do que roda: pula 'async', 'function nome(...)' ou '(params) =>', e pega o corpo {..} ou a expressão."""
    i = ini
    while i < len(txt) and txt[i] in " \t\r\n":
        i += 1
    m = re.match(r"async\b\s*", txt[i:])
    if m:
        i += m.end()
    m = re.match(r"function\b[^(]*", txt[i:])
    if m:
        i += m.end()
        i += len(balanceado(txt, i)) if i < len(txt) and txt[i] == "(" else 0
    else:
        m = re.match(r"(\((?:[^()]|\([^()]*\))*\)|[A-Za-z_$][\w$]*)\s*(?::\s*[\w<>\[\]|, ]+)?\s*=>\s*", txt[i:])
        if m:
            i += m.end()
    while i < len(txt) and txt[i] in " \t\r\n":
        i += 1
    if i < len(txt) and txt[i] == "{":
        return balanceado(txt, i)
    return expressao(txt, i)


def corpo_vazio(corpo):
    s = re.sub(r"//[^\n]*|/\*.*?\*/", "", corpo, flags=re.S)
    s = re.sub(r"^\s*(?:async\s*)?(?:\([^)]*\)|\w+)\s*=>\s*", "", s.strip())
    s = re.sub(r"^\s*(?:async\s+)?function\s*\w*\s*\([^)]*\)\s*", "", s)
    s = s.strip()
    if s.startswith("{") and s.endswith("}"):
        s = s[1:-1]
    s = re.sub(r"\b\w+\.(preventDefault|stopPropagation)\(\)\s*;?|\bconsole\.\w+\([^)]*\)\s*;?|\breturn\s*;?", "", s)
    return s.strip() in ("", "undefined", "null", "noop", "() => {}", "void 0")


def fechou(txt, ini, pos, tag):
    """O elemento <tag> aberto em `ini` já fechou antes de `pos`? Conta abre e fecha NA ORDEM."""
    prof = 0
    for m in re.finditer(r"<(/?)" + re.escape(tag) + r"\b", txt[ini:pos]):
        prof += -1 if m.group(1) else 1
        if prof <= 0:
            return True
    return False


def seletor_casa(sel, ctl):
    """Casa o último pedaço simples de um seletor CSS com o controle (tag, id, classes, data-*)."""
    for alt in sel.split(","):
        ultimo = re.split(r"[\s>+~]+", alt.strip())[-1] if alt.strip() else ""
        if not ultimo:
            continue
        m_tag = re.match(r"^([a-zA-Z][\w-]*)", ultimo)
        if m_tag and m_tag.group(1).lower() != ctl["tag"].lower():
            continue
        ok = True
        for i in re.findall(r"#([\w-]+)", ultimo):
            ok &= ctl.get("id") == i
        for c in re.findall(r"\.([\w-]+)", ultimo):
            ok &= c in ctl.get("classes", [])
        for nome, val in re.findall(r"\[([\w-]+)(?:[~|^$*]?=\s*['\"]?([^'\"\]]*)['\"]?)?\]", ultimo):
            if nome not in ctl.get("attrs", {}):
                ok = False
            elif val and ctl["attrs"][nome] != val and not ctl["attrs"][nome].startswith("${"):
                ok = False
        if ok and (m_tag or "#" in ultimo or "." in ultimo or "[" in ultimo):
            return True
    return False


class Leitor:
    def __init__(self, raiz):
        self.raiz = raiz
        self.arquivos = dict(ler(raiz))
        self.js = {a: t for a, t in self.arquivos.items() if a.endswith(EXTS_JS)}
        for a, t in self.arquivos.items():  # <script> embutido no HTML: código do app; o resto vira espaço (linhas e posições batem)
            if not a.endswith(EXTS_JS) and "<script" in t:
                s = re.sub(r"(?s)(?:^|</script>).*?(?:<script\b[^>]*>|$)", lambda m: re.sub(r"[^\n]", " ", m.group(0)), t)
                if s.strip():
                    self.js[a] = s
        self.todo_js = "\n".join(self.js.values())
        self.globais = set()
        for t in self.js.values():
            self.globais |= set(re.findall(r"^(?:let|var)\s+([A-Za-z_]\w*)", t, re.M))
            for m in re.finditer(r"^(?:let|var)\s+([^;\n]+)", t, re.M):
                self.globais |= set(re.findall(r"(?:^|,)\s*([A-Za-z_]\w*)\s*=", m.group(1)))
        self.objetos = set()  # const ACT = { ... }: objetos de funções do app (despacho por nome)
        for t in self.js.values():
            for m in re.finditer(r"^\s*(?:const|let|var)\s+([^;\n]+)", t, re.M):  # const PAGES = {}, DB = { aba: '' }
                self.objetos |= set(re.findall(r"(?:^|,)\s*([A-Za-z_$][\w$]*)\s*=\s*\{", m.group(1)))
        self.setters = {}  # setX -> x, de useState e de stores (zustand: set({ x }))
        self.locais = defaultdict(set)  # arquivo -> setters de useState dele (estado local: nome igual em outra tela é outro estado)
        for arq_t, t in self.js.items():
            for m in re.finditer(r"const\s*\[\s*(\w+)\s*,\s*(set\w+)\s*\]\s*=\s*(?:React\.)?use(?:State|Reducer)", t):
                self.setters[m.group(2)] = m.group(1)
                self.locais[arq_t].add(m.group(2))
            for m in re.finditer(r"\b(set[A-Z]\w*)\s*:\s*\(", t):
                self.setters.setdefault(m.group(1), m.group(1)[3:4].lower() + m.group(1)[4:])
        self.funcs = {}
        self.regioes = []
        self.controles = []
        self.ligacoes = []
        self.props_atual = set()
        self.comps = {}

    # ---------- regiões (telas, modais, menu) ----------
    def ler_regioes(self):
        for arq, txt in self.arquivos.items():
            if not arq.endswith(EXTS_MARCA):
                continue
            for m in re.finditer(r"<(div|section|main|aside|nav|header|dialog|form)\b([^>]*)>", txt):
                at = m.group(2)
                ident = re.search(r"\bid=\"([^\"]+)\"", at)
                cls = re.search(r"\bclass=\"([^\"]*)\"", at)
                cls = cls.group(1) if cls else ""
                tipo = None
                if m.group(1) == "dialog" or re.search(r"\b(veil|modal|dialog|drawer|sheet|overlay)\b", cls):
                    tipo = "dialogo"
                elif re.search(r"\b(view|tela|page|screen|pagina)\b", cls):
                    tipo = "tela"
                elif m.group(1) in ("aside", "nav") or re.search(r"\b(side|sidebar|menu|lateral)\b", cls):
                    tipo = "menu"
                if tipo and (ident or tipo == "menu"):
                    self.regioes.append({"id": ident.group(1) if ident else f"menu@{arq}:{linha_de(txt, m.start())}",
                                         "tipo": tipo, "arquivo": arq, "linha": linha_de(txt, m.start()), "pos": m.start(), "tag": m.group(1)})

    def regiao_de(self, arq, pos, alvo_id=None):
        if alvo_id:
            for arq2, txt in self.arquivos.items():
                if arq2.endswith(EXTS_MARCA):
                    m = re.search(r"\bid=\"" + re.escape(alvo_id) + "\"", txt)
                    if m:
                        return self.regiao_de(arq2, m.start())
            return None
        cands = [r for r in self.regioes if r["arquivo"] == arq and r["pos"] <= pos
                 and not fechou(self.arquivos[arq], r["pos"], pos, r.get("tag", "div"))]  # a região ainda aberta no controle
        return max(cands, key=lambda r: r["pos"])["id"] if cands else None

    # ---------- controles ----------
    def ler_controles(self):
        for arq, txt in self.arquivos.items():
            jsx = arq.endswith((".jsx", ".tsx"))
            for m in RE_TAG.finditer(txt):
                tag, resto = m.group(1), m.group(2)
                if arq.endswith(EXTS_JS) and not jsx and not self.dentro_de_template(txt, m.start()):
                    continue
                if not arq.endswith(EXTS_JS) and (txt.rfind("<!--", 0, m.start()) > txt.rfind("-->", 0, m.start())
                                                  or txt.rfind("<style", 0, m.start()) > txt.rfind("</style>", 0, m.start())):
                    continue  # <input> citado num comentário do HTML ou do CSS embutido
                if arq.endswith(EXTS_JS) and (re.match(r"[\w.$]", txt[m.start() - 1:m.start()]) or self.em_comentario(txt, m.start())):
                    continue  # useState<Modo>(...) é tipo, não tag; <button> citado em comentário não é controle
                attrs = {}
                for a in RE_ATTR.finditer(resto):
                    if a.group(1):
                        v = a.group(2)
                        attrs[a.group(1)] = v[1:-1] if v[:1] in "\"'" else v
                    elif a.group(3):
                        attrs[a.group(3)] = ""
                classes = (attrs.get("class") or attrs.get("className") or "").replace("{", " ").replace("}", " ").split()
                handlers = {k: v for k, v in attrs.items() if HANDLER_PROP.match(k) and k not in ("on",)}
                papel = attrs.get("role", "")
                nativo = tag.lower() in NATIVOS
                if tag.lower() == "input" and attrs.get("type") == "hidden":
                    continue
                e_controle = (nativo or PAPEIS.match(papel) or CLASSE_CONTROLE & set(classes)
                              or (tag[:1].isupper() and (COMP_CONTROLE.search(tag) or handlers))
                              or (handlers and not tag[:1].isupper()))
                if not e_controle or tag.lower() in ("label", "option", "form"):
                    continue
                fim0 = txt.find(f"</{tag}>", m.end())
                if PAPEIS.match(papel) and not nativo and not handlers and 0 <= fim0 - m.end() < 600 and \
                        re.search(r"<(button|a|input|select)\b|<[A-Z]\w*(Button|Link)\b", txt[m.end():fim0]):
                    continue  # <li role="option"><button>: o controle é o botão de dentro, não a moldura
                if tag.lower() == "a" and not attrs.get("href") and not handlers:
                    pass
                fim_tag = txt.find(f"</{tag}>", m.end())
                rot = txt[m.end():fim_tag] if 0 <= fim_tag - m.end() < 400 else ""
                rot = re.sub(r"<[^>]+>|\{[^}]*\}|\$\{[^}]*\}", " ", rot)
                rot = " ".join(rot.split())[:50] or attrs.get("aria-label") or attrs.get("title") or attrs.get("placeholder") or ""
                alvo = None
                if arq.endswith(EXTS_JS) and not jsx:
                    antes = txt[max(0, m.start() - 600):m.start()]
                    t = list(re.finditer(r"\$\(\s*['\"]#([\w-]+)['\"]\s*\)\.innerHTML\s*=|getElementById\(\s*['\"]([\w-]+)['\"]\s*\)\.innerHTML\s*=", antes))
                    alvo = (t[-1].group(1) or t[-1].group(2)) if t else None
                fonte = None
                if arq.endswith(EXTS_JS):
                    antes = txt[max(0, m.start() - 300):m.start()]
                    f = list(re.finditer(r"([\w$.]+)\s*(?:\?\.)?\.(?:map|forEach|filter\([^)]*\)\.map)\(", antes))
                    fonte = f[-1].group(1) if f else None
                ctl = {"n": len(self.controles) + 1, "arquivo": arq, "linha": linha_de(txt, m.start()), "tag": tag, "_pos": m.start(),
                       "id": attrs.get("id"), "classes": classes, "attrs": {k: v for k, v in attrs.items() if k.startswith("data-")},
                       "tipo_input": attrs.get("type", ""), "papel": papel, "rotulo": rot, "handlers": handlers,
                       "nome_campo": attrs.get("name"),
                       # <div onClick> sem papel, foco nem tecla: o mouse abre, o teclado e o leitor de tela não
                       "sem_teclado": bool(not nativo and not tag[:1].isupper() and tag.lower() != "label"  # role sem tabindex também
                                           and any(k.lower() in ("onclick", "@click", "v-on:click", "on:click") for k in handlers)
                                           and not re.search(r"tabindex|onkey(?:down|up|press)", resto, re.I)
                                           and not self.tecla_chama(txt, handlers)),
                       "conteudo": tag.lower() == "textarea" and bool(txt[m.end():fim_tag].strip()) if fim_tag > m.end() else False,
                       "href": attrs.get("href"), "fonte": fonte, "jsx": jsx,
                       "desligado": bool(re.search(r"(?<![\w-])disabled(?![\w-])(?!\s*=\s*\{)", resto)),
                       "destino": attrs.get("to") or attrs.get("href"),
                       "espalha": bool(re.search(r"\{\s*\.\.\.", resto)),
                       # <SheetTrigger asChild><Button/>: quem cuida do clique é o gatilho da biblioteca
                       "gatilho": bool(jsx and re.search(r"<[\w.]*(?:Trigger|Close|Action|Cancel)\b[^<>]*\basChild\b[^<>]*>\s*$",
                                                         txt[max(0, m.start() - 300):m.start()])
                                       or self.gatilho_por_nome(txt, m.start())),
                       "props": sorted(self.props_de(txt, m.start())) if jsx else [],
                       "em_rotulo": txt.rfind("<label", 0, m.start()) > txt.rfind("</label>", 0, m.start()),
                       # <a href><Button/></a>: quem navega é o link em volta; <form> com envio: o campo vai junto
                       "em_link": any(bool(re.search(r"<" + t + r"\s[^<>]*\b(?:href|to)=", txt[max(0, txt.rfind("<" + t + " ", 0, m.start())):m.start()]))
                                      and txt.rfind("<" + t + " ", 0, m.start()) > txt.rfind("</" + t + ">", 0, m.start())
                                      for t in ("a", "Link", "NavLink")),  # <Link to><button/></Link> também (bateria 4.0)
                       "em_form": txt.rfind("<form", 0, m.start()) > txt.rfind("</form>", 0, m.start()),
                       "biblioteca_attr": any(re.match(r"data-[\w-]+-(?:handle|trigger|item)$", k) for k in attrs),
                       "regiao": self.regiao_de(arq, m.start(), alvo) if not jsx else self.dono_jsx(txt, m.start(), arq)}
                self.controles.append(ctl)

    @staticmethod
    def dentro_de_template(txt, pos):
        """pos cai no TEXTO de um template literal (não em ${...}, string, nem comentário). Lido por varredura,
        nunca por paridade de crases: crase em comentário ou ${`aninhado`} deslocava tudo (revisão 4)."""
        zonas = _ZONAS.get(id(txt))
        if zonas is None or zonas[0] is not txt:
            zonas = (txt, _zonas_template(txt))
            _ZONAS[id(txt)] = zonas
        i = bisect.bisect_right(zonas[1], (pos, float("inf"))) - 1
        return i >= 0 and zonas[1][i][0] <= pos < zonas[1][i][1]

    @staticmethod
    def tecla_chama(txt, handlers):
        """O clique chama f, e uma tecla (Esc, Enter) no mesmo arquivo também chama f: o teclado chega
        (fundo do lightbox que fecha no clique e no Esc; revisão 4)."""
        if not re.search(r"keydown|keyup|['\"](?:Escape|Enter)['\"]", txt):
            return False
        for v in handlers.values():
            for f in re.findall(r"([A-Za-z_$][\w$]*)\s*\(|^\{\s*([A-Za-z_$][\w$.]*)\s*\}$", v or ""):
                nome = next(x for x in f if x)
                if re.search(r"(?:Escape|Enter)['\"][^\n]{0,80}\b" + re.escape(nome.split(".")[-1]) + r"\s*\(", txt):
                    return True
        return False

    @staticmethod
    def em_comentario(txt, pos):
        ini = txt.rfind("\n", 0, pos) + 1
        return txt.rfind("/*", 0, pos) > txt.rfind("*/", 0, pos) or "//" in re.sub(r"(['\"`]).*?\1", "", txt[ini:pos])

    @staticmethod
    def gatilho_por_nome(txt, pos):
        """`const Perfil = (<button>` usado depois como `<XTrigger asChild>{Perfil}</XTrigger>`."""
        d = re.search(r"\bconst\s+([A-Za-z_]\w*)\s*=\s*\(?\s*$", txt[max(0, pos - 120):pos])
        return bool(d and re.search(r"<[\w.]*(?:Trigger|Close|Action|Cancel)\b[^<>]*\basChild\b[^<>]*>\s*\{\s*" + d.group(1) + r"\s*\}", txt))

    @staticmethod
    def props_de(txt, pos):
        """Nomes que o componente dono recebe de quem o usa: ({ onClose, onPick }) ou (props) -> props.x."""
        donos = [m for m in re.finditer(r"^\s*(?:export\s+(?:default\s+)?)?(?:function\s+([A-Z]\w*)\s*(?:<[^>]*>)?\s*\(|"
                                        r"const\s+([A-Z]\w*)\s*(?::(?:[^=]|=>)+?)?=(?!>)\s*(?:React\.)?(?:(?:memo|forwardRef)(?:<[^>]*>)?\()?\s*(?:function\s*\w*\s*)?\()",
                                        txt[:pos], re.M)]
        if not donos:
            return set()
        params = balanceado(txt, donos[-1].end() - 1)
        nomes = set(re.findall(r"(?<![\w.:])([a-zA-Z_]\w*)\s*(?=[,}=:)])", params.split(")")[0] + ")" if "{" not in params else params[:params.rfind("}") + 1]))
        simples = re.match(r"\(\s*(\w+)\s*(?::[^,)]*)?\s*[,)]", params.strip())
        if simples:  # (props) => props.onClose
            nomes |= {simples.group(1) + "." + n for n in re.findall(r"\b" + simples.group(1) + r"\.(\w+)", txt[donos[-1].end():pos + 2000])}
            nomes.add(simples.group(1))
        return nomes

    @staticmethod
    def dono_jsx(txt, pos, arq):
        donos = [m for m in re.finditer(r"^(?:export\s+(?:default\s+)?)?(?:async\s+)?(?:function|const|class)\s+([A-Z]\w*)", txt, re.M) if m.start() <= pos]
        return donos[-1].group(1) if donos else os.path.splitext(os.path.basename(arq))[0]

    # ---------- ligações (quem escuta) ----------
    def ler_ligacoes(self):
        for arq, txt in self.js.items():
            # delegação ou listener com seletor literal: ao('click','[data-x]', fn) / on('click', '#id', fn)
            for m in re.finditer(r"\(\s*['\"](" + EVENTOS + r")['\"]\s*,\s*['\"]([^'\"]+)['\"]\s*,", txt):
                self.ligacoes.append({"evento": m.group(1), "seletor": m.group(2), "arquivo": arq,
                                      "linha": linha_de(txt, m.start()), "handler_pos": m.end()})
            # $('#x').onclick = / querySelector('#x').addEventListener('click', ...)
            # TypeScript: querySelector<T>(...), getElementById(x)!.on..., "[data-x='v']" (aspas dentro de aspas)
            # apelido de getElementById (const $ = id => document.getElementById(id)): o argumento é id, não seletor
            apelidos = apelidos_de_id(txt)
            chamadores = "|".join(sorted({r"\$", "querySelector", "getElementById"} | {re.escape(a) for a in apelidos}))
            for m in re.finditer(r"(?<![\w$])(?P<f>" + chamadores + r")(?:<[^>()]*>)?\(\s*(?P<q>['\"])(?P<s>(?:(?!(?P=q)).)+)(?P=q)\s*\)\s*!?\s*(?:\?\.|\.)\s*"
                                 r"(?:on(?P<e1>" + EVENTOS + r")\s*=(?!=)|addEventListener\(\s*['\"](?P<e2>" + EVENTOS + r")['\"]\s*,)", txt):
                sel = m.group("s")
                if (m.group("f") == "getElementById" or m.group("f") in apelidos) and not sel.startswith("#"):
                    sel = "#" + sel
                self.ligacoes.append({"evento": m.group("e1") or m.group("e2"), "seletor": sel, "arquivo": arq,
                                      "linha": linha_de(txt, m.start()), "handler_pos": m.end()})
            # var b = getElementById('voltar'); ... b.addEventListener('click', ...) / b.onclick = ...
            for m in re.finditer(r"(?:\b(?:const|let|var)\s+|,\s*)([A-Za-z_$][\w$]*)\s*=\s*(?:document\.)?"
                                 r"(?:(?:getElementById|" + "|".join([re.escape(a) for a in apelidos] or ["(?!x)x"]) +
                                 r")\(\s*['\"]([\w-]+)['\"]\s*\)|(?:querySelector|\$)\(\s*['\"]([^'\"]+)['\"]\s*\))", txt):
                sel = "#" + m.group(2) if m.group(2) else m.group(3)
                for u in re.finditer(r"(?<![\w.$])" + re.escape(m.group(1)) + r"\s*(?:\?\.|\.)\s*(?:addEventListener\(\s*['\"]("
                                     + EVENTOS + r")['\"]\s*,|on(" + EVENTOS + r")\s*=(?!=))", txt[m.end():]):
                    pos = m.end() + u.end()
                    self.ligacoes.append({"evento": u.group(1) or u.group(2), "seletor": sel, "arquivo": arq,
                                          "linha": linha_de(txt, m.end() + u.start()), "handler_pos": pos})
            # $$('.x').forEach(b => b.onclick = ...) / forEach(b => b.addEventListener('click', ...))
            # ... também forEach(function(sw){ sw.addEventListener('click', ...) })
            for m in re.finditer(r"(?:\$\$|querySelectorAll)(?:<[^>()]*>)?\(\s*['\"]([^'\"]+)['\"]\s*\)\.forEach\(\s*"
                                 r"(?:function\s*\(\s*(\w+)[^)]*\)\s*\{|\(?\s*(\w+)[^=]*=>)\s*\{?\s*(?(2)\2|\3)\s*\.\s*"
                                 r"(?:on(" + EVENTOS + r")\s*=|addEventListener\(\s*['\"](" + EVENTOS + r")['\"]\s*,)", txt):
                self.ligacoes.append({"evento": m.group(4) or m.group(5), "seletor": m.group(1), "arquivo": arq,
                                      "linha": linha_de(txt, m.start()), "handler_pos": m.end()})

            # const toggles = querySelectorAll('.faq-toggle'); toggles.forEach(t => { t.addEventListener('click', ...
            for m in re.finditer(r"\b(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:document\.|[\w$]+\.)?(?:querySelectorAll|\$\$)"
                                 r"(?:<[^>()]*>)?\(\s*['\"]([^'\"]+)['\"]\s*\)", txt):
                for u in re.finditer(r"(?<![\w$.])" + re.escape(m.group(1)) + r"\.forEach\(\s*(?:function\s*\(\s*(\w+)[^)]*\)\s*\{|\(?\s*(\w+)[^=]*=>)"
                                     r"\s*\{?\s*(?(1)\1|\2)\s*\.\s*(?:on(" + EVENTOS + r")\s*=|addEventListener\(\s*['\"](" + EVENTOS + r")['\"]\s*,)",
                                     txt[m.end():]):
                    self.ligacoes.append({"evento": u.group(3) or u.group(4), "seletor": m.group(2), "arquivo": arq,
                                          "linha": linha_de(txt, m.end() + u.start()), "handler_pos": m.end() + u.end()})

            # escutador único no documento que decide pelo alvo: if(t.dataset.v){...} / if(t.id==='salvar') ...
            for m in re.finditer(r"(?:document(?:\.body)?|window)\s*\.\s*(?:addEventListener\(\s*['\"](" + EVENTOS + r")['\"]\s*,|on(" + EVENTOS + r")\s*=(?!=))", txt):
                corpo = bloco(txt, m.end())
                base = txt.find(corpo, m.end()) if corpo else -1
                if base < 0:
                    continue
                for ramo in self.ramos(corpo):
                    for sel in ramo["seletores"]:
                        self.ligacoes.append({"evento": m.group(1) or m.group(2), "seletor": sel, "arquivo": arq,
                                              "linha": linha_de(txt, base + ramo["pos"]), "corpo": ramo["corpo"],
                                              "corpo_linha": linha_de(txt, base + ramo["pos"])})

    @staticmethod
    def ramos(corpo):
        """Cada if(...) do escutador único vira (seletores que ele testa, código que roda)."""
        out = []
        for m in re.finditer(r"\bif\s*\(", corpo):
            cond = balanceado(corpo, m.end() - 1)
            seletores = []
            for d in re.finditer(r"(?<!!)\b\w+\.dataset\.(\w+)(\s*===?\s*['\"]([^'\"]*)['\"])?", cond):
                nome = "data-" + re.sub(r"([A-Z])", lambda x: "-" + x.group(1).lower(), d.group(1))
                seletores.append(f'[{nome}="{d.group(3)}"]' if d.group(3) is not None else f"[{nome}]")
            for d in re.finditer(r"(?<!!)\b\w+(?:\.target)?\.id\s*===?\s*['\"]([\w-]+)['\"]", cond):
                seletores.append("#" + d.group(1))
            for d in re.finditer(r"(?<!!)\b\w+(?:\.target)?\.(?:closest|matches)\(\s*['\"]([^'\"]+)['\"]", cond):
                seletores.append(d.group(1))
            for d in re.finditer(r"(?<!!)\bclassList\.contains\(\s*['\"]([\w-]+)['\"]", cond):
                seletores.append("." + d.group(1))
            if not seletores:
                continue
            i = m.end() - 1 + len(cond)
            while i < len(corpo) and corpo[i] in " \t":
                i += 1
            acao = balanceado(corpo, i) if i < len(corpo) and corpo[i] == "{" else corpo[i:corpo.find("\n", i) if "\n" in corpo[i:] else len(corpo)]
            out.append({"seletores": seletores, "pos": m.start(), "corpo": acao})
        return out

    # ---------- função e efeitos ----------
    def achar_funcao(self, nome, arq_pref=None):
        chave = (nome, arq_pref)  # handleSubmit de cada arquivo é outro: a memória não pode ser só pelo nome
        if chave in self.funcs:
            return self.funcs[chave]
        ordem = ([arq_pref] if arq_pref in self.js else []) + [a for a in self.js if a != arq_pref]
        rx = re.compile(RE_FUNC_DEF.format(n=re.escape(nome)), re.M)
        for a in ordem:
            if nome not in self.js[a]:
                continue  # filtro barato antes do regex: 600 arquivos x cada nome chamado
            m = rx.search(self.js[a])
            if m:
                txt, s = self.js[a], m.group(0)
                if s.rstrip().endswith("{"):
                    corpo = balanceado(txt, m.start() + s.rstrip().rfind("{"))
                elif "=>" in s:
                    corpo = bloco(txt, m.end())
                else:
                    corpo = bloco(txt, m.start() + s.find("async" if s.lstrip().startswith("async") else "function"))
                self.funcs[chave] = (a, linha_de(txt, m.start()), corpo)
                return self.funcs[chave]
        self.funcs[chave] = None
        return None

    def comp_tipo(self, tag):
        """Componente usado sem handler: 'interno' (trata o clique sozinho), 'biblioteca' (não é do app ou embrulha
        um primitivo de pacote, como Radix) ou None (só repassa props: sem handler do pai, é SEM AÇÃO de verdade)."""
        if tag in self.comps:
            return self.comps[tag]
        tipo = "biblioteca"
        for arq, txt in self.js.items():
            m = re.search(r"(?:function\s+" + re.escape(tag) + r"\b|(?:const|let)\s+" + re.escape(tag) + r"\s*(?::(?:[^=]|=>)+?)?=(?!>))", txt)
            if not m:
                continue
            fim = re.search(r"^(?:export\s+)?(?:function|const|class)\s+[A-Z]", txt[m.end():], re.M)
            corpo = txt[m.start():m.end() + fim.start()] if fim else txt[m.start():]  # sem vizinho: até o fim do arquivo
            props = self.props_de(txt, m.end() + 1) | {"props"}
            proprios = [v for v in re.findall(r"\bon[A-Z]\w*=\{\s*([^}]*)\}", corpo)
                        if v.strip().split(".")[0] not in props and not v.strip().startswith("...")]
            if proprios:
                tipo = "interno"
            elif re.search(r"<[A-Z]\w*\.[A-Z]\w*", corpo):
                tipo = "biblioteca"  # <SelectPrimitive.ScrollUpButton {...props}>
            elif not re.search(r"\bon[A-Z]\w*|\{\s*\.\.\.\s*(?:props|rest)\b", corpo):
                tipo = "componente"  # MenteeROITab: painel de conteúdo, nada nele recebe clique de quem usa
            else:
                tipo = None
            break
        self.comps[tag] = tipo
        return tipo

    def ninguem_le(self, var, arq):
        """Estado local que só é gravado: nenhuma leitura no arquivo além da declaração e do próprio toggle."""
        t = self.js.get(arq, "")
        t = re.sub(r"const\s*\[\s*" + re.escape(var) + r"\s*,", "", t)
        t = re.sub(r"\bset\w+\(\s*(?:!\s*)?" + re.escape(var) + r"\s*\)", "", t)       # setAberto(!aberto)
        t = re.sub(r"\(\s*" + re.escape(var) + r"\s*\)\s*=>\s*!\s*" + re.escape(var), "", t)  # setAberto(a => !a)
        return not re.search(r"(?<![\w.$])" + re.escape(var) + r"\b", t)

    def global_morto(self, nome):
        """Variável global (JS puro) gravada e nunca lida em nenhum arquivo."""
        t = re.sub(r"^(?:let|var)\s+[^;\n]*", "", self.todo_js, flags=re.M)
        t = re.sub(r"(?<![\w.$])" + re.escape(nome) + r"\s*(?:=(?![=>])|\+=|-=)", "", t)
        return not re.search(r"(?<![\w.$])" + re.escape(nome) + r"\b", t)

    def vem_de_hook(self, nome, arq):
        """Linha onde a ação vem de um hook ou store: const x = useStore(s => s.x) / const { x } = useY()."""
        txt = self.js.get(arq, "")
        m = re.search(r"(?:const|let)\s+(?:" + re.escape(nome) + r"|\{[^}]*\b" + re.escape(nome) + r"\b[^}]*\})\s*=\s*use\w*\(", txt)
        return linha_de(txt, m.start()) if m else 0

    def ancestrais_ok(self, sel, c):
        """'#obAv button' só casa botão que mora dentro de #obAv: confere cada #id ancestral do seletor
        no texto do arquivo do controle (o id aparece antes dele e o bloco ainda não fechou)."""
        txt = self.arquivos.get(c["arquivo"], "")
        pos = c.get("_pos", 0)
        for alt in sel.split(","):
            partes = re.split(r"[\s>+~]+", alt.strip())
            ok = True
            for anc in partes[:-1]:
                for i in re.findall(r"#([\w-]+)", anc):
                    if re.search(r"['\"`]#" + re.escape(i) + r"['\"`]\s*\)\s*\.innerHTML|getElementById\(\s*['\"`]"
                                 + re.escape(i) + r"['\"`]\s*\)\s*\.innerHTML", txt[max(0, pos - 600):pos]):
                        continue  # o controle é desenhado dentro de #i por innerHTML
                    ini = max(txt.rfind(f'id="{i}"', 0, pos), txt.rfind(f"id='{i}'", 0, pos))
                    if ini < 0 or c.get("id") == i:
                        ok = False
                        continue
                    tag = re.search(r"<([A-Za-z][\w-]*)[^<]*$", txt[:ini])
                    if tag and fechou(txt, tag.start(), pos, tag.group(1)):
                        ok = False  # o bloco do id fechou antes do controle
                for k in re.findall(r"\.([\w-]+)", anc):  # '.keypad button': o botão mora dentro de class="keypad"
                    ms = list(re.finditer(r"\bclass(?:Name)?=[\"'`][^\"'`]*(?<![\w-])" + re.escape(k) + r"(?![\w-])", txt[:pos]))
                    if not ms:
                        ok = False
                        continue
                    ini = ms[-1].start()
                    tag = re.search(r"<([A-Za-z][\w-]*)[^<]*$", txt[:ini])
                    if not tag or fechou(txt, tag.start(), pos, tag.group(1)):
                        ok = False
            if ok:
                return True
        return False

    def despacho(self, corpo, c):
        """ACT[el.dataset.act](el): o controle com data-act="salvar" roda ACT.salvar. Troca a busca pelo nome."""
        def troca(m):
            v = c["attrs"].get("data-" + re.sub(r"([A-Z])", lambda x: "-" + x.group(1).lower(), m.group(2)))
            return v if v and re.fullmatch(r"[A-Za-z_$][\w$]*", v) else m.group(0)
        return re.sub(r"\b([A-Za-z_$][\w$]*)\[\s*[\w$]+\.dataset\.(\w+)\s*\]", troca, corpo or "")

    def handler_de(self, arq, txt, pos):
        """(arquivo, linha, corpo) do que roda no clique, a partir do ponto depois do seletor/evento."""
        resto = txt[pos:pos + 200].lstrip()
        ref = re.match(r"([A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)*)\s*[),;\n]", resto)  # fn ou ACT.toggleSb
        if ref and ref.group(1) not in ("async", "function"):
            f = self.achar_funcao(ref.group(1).split(".")[-1], arq)
            if f:
                return f
            return (arq, linha_de(txt, pos), ref.group(1))
        corpo = bloco(txt, pos)
        return (arq, linha_de(txt, pos), corpo)

    def efeitos(self, corpo, arq, linha, prof=0, vistos=None, herda=False):
        """Efeitos do corpo e das funções do app que ele chama (até 2 níveis). Cada efeito com arquivo:linha."""
        vistos = vistos if vistos is not None else set()
        out = []
        if corpo_vazio(corpo):
            return [{"tipo": "vazio", "arquivo": arq, "linha": linha, "trecho": corpo.strip()[:60]}]
        for i, ln in enumerate(corpo.splitlines()):
            ref = {"arquivo": arq, "linha": linha + i, "trecho": ln.strip()[:90]}
            if i == 0:  # cabeçalho `function irPara(nome){` não é chamada de irPara
                ln = re.sub(r"^\s*(?:export\s+)?(?:async\s+)?function\s+[\w$]+\s*\([^)]*\)\s*", "", ln)
            decide = prof == 0 or (herda and prof == 1)  # estado escrito no próprio clique, ou numa função que recebeu a escolha
            for tipo, rx in (("navega", NAV), ("abre", ABRE), ("fecha", FECHA), ("servidor", SERVIDOR), ("sistema", AVISA)):
                if rx.search(ln):
                    out.append(dict(ref, tipo=tipo))
            for m in re.finditer(r"\b(set[A-Z]\w*)\(", ln):
                if m.group(1) in self.setters and not NAV.search(ln):  # só setter de estado (useState/store), nunca setProperty
                    var = self.setters[m.group(1)]
                    local = m.group(1) in self.locais.get(arq, ())
                    fixo = re.fullmatch(r"\(\s*(?:'[^']*'|\"[^\"]*\"|true|false|null|-?\d+)\s*\)", balanceado(ln, m.end() - 1).strip())
                    out.append(dict(ref, tipo="estado", alvo=f"{arq}#{var}" if local else var, decide=decide and not fixo,  # setGaveta('x'): atalho, não escolha
                                    morto=local and self.ninguem_le(var, arq)))
            for m in re.finditer(r"\blocalStorage\.setItem\(\s*['\"]?([\w.-]+)", ln):
                out.append(dict(ref, tipo="estado", alvo="storage:" + m.group(1), decide=decide))
            for m in re.finditer(r"(?<![\w.$])([A-Za-z_]\w*)((?:\.\w+)*)\s*(?:=(?![=>])|\+=|-=)", ln):
                if m.group(1) in self.globais or (m.group(2) and m.group(1) in self.objetos):  # `cliSel = ...`, `DB.aba = ...`
                    rhs = ln[m.end():].split(";")[0]
                    vem_da_escolha = decide and not RE_LITERAL.match(rhs) and not re.search(r"\b(await|api|fetch|getItem)\b", rhs)
                    out.append(dict(ref, tipo="estado", alvo=m.group(1) + m.group(2), decide=vem_da_escolha, morto=not m.group(2) and self.global_morto(m.group(1))))
            for m in re.finditer(r"(?<![\w.$])(?:delete\s+)?([A-Za-z_]\w*)((?:\.\w+)*)(?:\.(?:push|splice|pop|shift|unshift|sort|reverse|set|add|clear)\(|\s*\[)", ln):
                eh_delete = ln[m.start():m.start() + 6] == "delete"
                if m.group(1) in self.globais and (eh_delete or not ln[m.end() - 1] == "["):
                    out.append(dict(ref, tipo="estado", alvo=m.group(1) + m.group(2), decide=False))  # `lista.splice(i,1)`, `delete kEd.telas[x]`
            if re.search(r"\.value\s*=(?![=>])", ln) and not any(e["linha"] == ref["linha"] for e in out):
                out.append(dict(ref, tipo="estado", alvo="campo", decide=False))  # preenche o formulário (modelo, limpar)
            if re.search(r"classList\.toggle\(\s*['\"](?:recolhid|collaps|expand|abert|fechad|hidden|ocult|open|show|visible|mini)|"
                         r"setAttribute\(\s*['\"]aria-expanded|\.hidden\s*=\s*!|\.open\s*=\s*!|"
                         r"style\.(?:display|maxHeight|gridTemplateRows)\s*=", ln) \
                    and not any(e["linha"] == ref["linha"] for e in out):
                out.append(dict(ref, tipo="abre"))  # recolhe ou expande um painel: muda o que a pessoa vê
            if re.search(r"\.innerHTML\s*=\s*(?!['\"`]\s*['\"`]|['\"`][^'\"`$]*['\"`]\s*[;,)]|$)", ln) \
                    and not any(e["linha"] == ref["linha"] for e in out):
                out.append(dict(ref, tipo="tela"))  # redesenha conteúdo calculado (rever animação, lista nova)
            if re.search(r"document(?:Element|\.body)|setProperty\(\s*['\"]--|requestAnimationFrame", ln) \
                    and not any(e["linha"] == ref["linha"] for e in out):
                out.append(dict(ref, tipo="tela"))  # tema da página, animação: muda a tela inteira, não só o botão
            if VISUAL.search(ln) and not any(e["linha"] == ref["linha"] for e in out):
                out.append(dict(ref, tipo="visual"))
            if prof == 0:
                for m in re.finditer(r"(?<![\w.$])(\w+\.\w+)\s*\(", ln):
                    if m.group(1) in self.props_atual:  # p.onAbrir(...): entrega ao pai
                        out.append(dict(ref, tipo="repassa", alvo=m.group(1)))
                for m in re.finditer(r"(?<![\w.$])(on[A-Z]\w*)\s*\??\.?\(", ln):
                    if m.group(1) in self.props_atual:  # ({ onChange }) => ... onChange(v): entrega ao pai
                        out.append(dict(ref, tipo="repassa", alvo=m.group(1)))
            if prof < 2:
                chamadas = [(m.group(1), m) for m in re.finditer(r"(?<![\w.$])([a-zA-Z_]\w*)\s*\(", ln)]
                # ACT.salvar(...): método de um objeto do próprio app (const ACT = { salvar(){...} })
                chamadas += [(m.group(2), m) for m in re.finditer(r"(?<![\w.$])([A-Za-z_$][\w$]*)\.([a-zA-Z_]\w*)\s*\(", ln)
                             if m.group(1) in self.objetos]
                for n, m in chamadas:
                    if n in vistos or n in PALAVRAS_JS or len(n) < 2:  # go("#/x") é navegação de verdade
                        continue
                    vistos.add(n)
                    f = None if (prof == 0 and n in self.props_atual) else self.achar_funcao(n, arq)
                    if not f and prof == 0 and n in self.props_atual:
                        out.append(dict(ref, tipo="repassa", alvo=n))  # entrega a escolha ao componente pai
                    if f:
                        args = balanceado(ln, m.end() - 1)
                        # a função recebe a escolha do controle: valor do controle no clique, ou repasse de algo não literal
                        passa = bool(RE_VALOR.search(args)) if prof == 0 else (herda and bool(re.search(r"[A-Za-z_]\w*", re.sub(r"(['\"`]).*?\1", "", args[1:-1]))))
                        sub = self.efeitos(f[2], f[0], f[1], prof + 1, vistos, herda=passa)
                        for e in sub:
                            e.setdefault("prof", prof + 1)
                            e["via"] = [f"{ref['arquivo']}:{ref['linha']}"] + e.get("via", [])  # onde a função foi chamada
                        out += [e for e in sub if e["tipo"] != "vazio"]
                        if not sub or all(e["tipo"] == "vazio" for e in sub):
                            out.append(dict(ref, tipo="chama-vazia", alvo=n))
        if not out:
            out.append({"tipo": "outro", "arquivo": arq, "linha": linha, "trecho": corpo.strip()[:60]})
        return out

    # ---------- montar ----------
    def enviado_por_nome(self, c):
        """Campo com name= que um envio leva: o app lê pelo nome (formData.get('email')) ou o arquivo entrega um
        formulário por prop de ação (<EntradaComAceite acao={pedirLink}>). Name solto, que ninguém lê, não vale."""
        n = c.get("nome_campo")
        if not n or "{" in n:
            return bool(n) and bool(re.search(r"\bFormData\b", self.todo_js))
        if re.search(r"\.get(?:All)?\(\s*['\"`]" + re.escape(n) + r"['\"`]", self.todo_js):
            return True
        return bool(re.search(r"\b(?:acao|action|onSubmit|formAction)=\{", self.arquivos.get(c["arquivo"], "")))

    def nunca_usados(self):
        """Componente que tem controle e nunca é montado (<X ou X como valor) em nenhum outro arquivo: tela pronta
        que a pessoa não alcança. Página de rota (Next app/ e pages/) e entrada do app ficam de fora."""
        out = []
        donos = {(c["arquivo"], c["regiao"]) for c in self.controles if c["jsx"] and c["regiao"]}
        for arq, nome in sorted(donos):
            if re.search(r"(^|/)(page|layout|route|not-found|error|loading|template|_app|_document|main|index|App)\.[jt]sx?$", arq) or "pages/" in arq:
                continue
            txt = self.js.get(arq, "")
            m = re.search(r"(?:function|const|class)\s+" + re.escape(nome) + r"\b", txt)
            if not m or not re.search(r"\bexport\b", txt):
                continue
            usado = any(re.search(r"(?<![\w$])" + re.escape(nome) + r"(?![\w$])", t) for a, t in self.js.items() if a != arq) \
                or len(re.findall(r"(?<![\w$])" + re.escape(nome) + r"(?![\w$])", txt)) > 1 + txt.count("export default " + nome)
            if not usado:
                out.append((nome, arq, linha_de(txt, m.start())))
        return out

    def ler_rotas(self):
        """Roteador por hash de JS puro: `const fn = PAGES[p] || PAGES.inicio` num arquivo que lê location.hash.
        Cada `PAGES.trilha = ...` é uma tela 'trilha'; controle desenhado dentro dela ganha a tela como região."""
        self.rotas = {}
        objs = set()
        for t in self.js.values():
            if "location.hash" in t or "hashchange" in t:
                objs |= set(re.findall(r"=\s*([A-Za-z_$][\w$]*)\[\s*[\w$]+\s*\]\s*\|\|", t))
        for o in objs:
            for arq, t in self.js.items():
                # só função vira tela: PAGES.trilha = () => ...; dado (obj.id = 3) não
                for m in re.finditer(r"(?<![\w$.])" + re.escape(o) + r"\.([A-Za-z_]\w*)\s*=\s*(?:async\s*)?(?:\([^)]*\)\s*=>|[A-Za-z_$]\w*\s*=>|function\b)", t):
                    self.rotas.setdefault(m.group(1), {"arquivo": arq, "linha": linha_de(t, m.start()), "pos": m.start()})
        for c in self.controles:
            if c["regiao"]:
                continue
            dentro = [(k, r) for k, r in self.rotas.items() if r["arquivo"] == c["arquivo"] and r["pos"] <= c.get("_pos", -1)]
            if dentro:
                c["regiao"] = max(dentro, key=lambda kr: kr[1]["pos"])[0]

    def analisar(self):
        self.ler_regioes()
        self.ler_controles()
        self.ler_rotas()
        self.ler_ligacoes()
        for c in self.controles:
            c["ligacoes"], c["efeitos"] = [], []
            self.props_atual = set(c["props"])
            for k, v in c["handlers"].items():
                ini = sum(len(x) + 1 for x in self.arquivos[c["arquivo"]].splitlines()[:c["linha"] - 1])
                lin_k = linha_de(self.arquivos[c["arquivo"]], max(ini, self.arquivos[c["arquivo"]].find(k + "=", ini)))  # linha do atributo
                v2 = v.strip()
                if v2.startswith("{") and v2.endswith("}"):
                    v2 = v2[1:-1].strip()  # JSX: onClick={fn}
                if re.fullmatch(r"[A-Za-z_$][\w$.]*", v2):
                    f = None if v2 in self.props_atual else self.achar_funcao(v2.split(".")[-1], c["arquivo"])  # prop do pai nunca vira função homônima de outro arquivo
                    a, ln, corpo = f if f else (c["arquivo"], lin_k, "")
                    if not f and v2 in ("noop", "undefined"):
                        corpo = ""
                    elif not f and v2 not in self.props_atual and self.vem_de_hook(v2, c["arquivo"]):
                        c["ligacoes"].append({"evento": k, "arquivo": c["arquivo"], "linha": lin_k, "via": v2})
                        c["efeitos"].append({"tipo": "estado", "arquivo": c["arquivo"], "linha": self.vem_de_hook(v2, c["arquivo"]),
                                             "trecho": v2, "alvo": "store:" + v2, "decide": False})
                        continue
                    elif not f and v2 in self.props_atual:
                        c["ligacoes"].append({"evento": k, "arquivo": c["arquivo"], "linha": lin_k, "via": v2})
                        c["efeitos"].append({"tipo": "repassa", "arquivo": c["arquivo"], "linha": lin_k, "trecho": v2, "alvo": v2})
                        continue
                    elif not f:
                        c["ligacoes"].append({"evento": k, "arquivo": c["arquivo"], "linha": lin_k, "via": v2})
                        c["efeitos"].append({"tipo": "nao-resolvido", "arquivo": c["arquivo"], "linha": lin_k, "trecho": v2})
                        continue
                elif re.fullmatch(r"([A-Za-z_$][\w$]*)\s*\([^()]*\)\s*;?", v2) and \
                        self.achar_funcao(re.match(r"[\w$]+", v2).group(0), c["arquivo"]):
                    a, ln, corpo = self.achar_funcao(re.match(r"[\w$]+", v2).group(0), c["arquivo"])  # onclick="avaliar()"
                else:
                    a, ln, corpo = c["arquivo"], lin_k, re.sub(r"^\s*\w+\s*\(", "", v2) if v2.endswith(")") and "=>" not in v2 else v2
                c["ligacoes"].append({"evento": k, "arquivo": c["arquivo"], "linha": lin_k, "via": k})
                c["efeitos"] += [dict(e, lig=len(c["ligacoes"]) - 1) for e in self.efeitos(corpo, a, ln)]
            for lg in self.ligacoes:
                if seletor_casa(lg["seletor"], c) and self.ancestrais_ok(lg["seletor"], c):
                    txt = self.arquivos[lg["arquivo"]]
                    a, ln, corpo = ((lg["arquivo"], lg["corpo_linha"], lg["corpo"]) if "corpo" in lg
                                    else self.handler_de(lg["arquivo"], txt, lg["handler_pos"]))
                    c["ligacoes"].append({"evento": lg["evento"], "arquivo": lg["arquivo"], "linha": lg["linha"], "via": lg["seletor"]})
                    corpo = self.despacho(corpo, c)
                    if re.fullmatch(r"\s*[A-Za-z_$][\w$.]*\s*", corpo or ""):
                        # referência que não virou função do app (ACT.x de objeto não lido): não sabemos, não é defeito
                        c["efeitos"].append({"tipo": "nao-resolvido", "arquivo": a, "linha": ln, "trecho": corpo.strip(),
                                             "lig": len(c["ligacoes"]) - 1})
                        continue
                    c["efeitos"] += [dict(e, lig=len(c["ligacoes"]) - 1) for e in self.efeitos(corpo, a, ln)]
            c["classe"] = self.classificar(c)

    def lido_em_outro_lugar(self, c):
        """Campo sem listener ainda vale se o código lê o valor dele (formulário lido no salvar)."""
        if c.get("id") and re.search(r"['\"#]" + re.escape(c["id"]) + r"\b", self.todo_js):
            return True
        if any(d in self.todo_js for d in c["attrs"]):
            return True
        return any(re.search(r"['\"][^'\"]*\." + re.escape(k) + r"\b", self.todo_js) for k in c["classes"]
                   if k not in CLASSE_CONTROLE and len(k) > 3 and "$" not in k)

    def classificar(self, c):
        tipos = {e["tipo"] for e in c["efeitos"]}
        campo = c["tag"].lower() in ("input", "textarea", "select") and c["tipo_input"] not in ("button", "submit")
        if not c["ligacoes"]:
            if c["tag"].lower() == "a" and ((c.get("href") and c["href"] not in ("#", "") and not c["href"].startswith("javascript"))
                                            or self.lido_em_outro_lugar(c)):
                return "navega"  # link com destino fixo, ou que o código preenche
            if c.get("gatilho"):
                return "gatilho"
            if c.get("em_link"):
                return "navega"  # o link em volta leva o clique
            if c.get("biblioteca_attr"):
                return "biblioteca"  # data-swapy-handle: a biblioteca de arraste escuta pelo atributo
            if campo and c.get("em_form"):
                return "campo"  # o formulário envia o valor
            if c["tag"].lower() == "button" and c.get("em_form") and c["tipo_input"] in ("", "submit"):
                return "envia"  # botão sem type dentro de <form> é submit: quem age é o envio do formulário
            if c["tag"][:1].isupper() and COMP_CONTROLE.search(c["tag"]):
                tipo = self.comp_tipo(c["tag"])
                if tipo:
                    return tipo  # "interno": o componente tem clique próprio; "biblioteca": o pacote cuida
            if c.get("desligado"):
                return "desligado"  # disabled fixo: aparece só para informar (ex.: "seu plano")
            if c["tag"][:1].isupper() and c.get("destino"):
                return "navega"
            if c["tag"][:1].isupper() and c["tag"].endswith("Chip"):
                return "rótulo"  # chip sem handler é etiqueta, não controle
            if c.get("espalha"):
                return "repassa"  # <button {...props}>: o clique é de quem usa o componente
            if c["tag"].lower() == "summary" or (c["em_rotulo"] and not campo):
                return "nativo"  # abre e fecha sozinho, ou é a face de um campo dentro do <label>
            if c["tag"].lower() in ("input", "textarea", "select") and c["tipo_input"] not in ("checkbox", "radio", "button"):
                if self.enviado_por_nome(c):
                    return "campo"  # name="email": vai no envio do formulário (FormData, action do servidor)
                if c["tag"].lower() == "textarea" and c.get("conteudo") and not self.lido_em_outro_lugar(c):
                    return "mostra"  # caixa que já vem com o texto (para ler ou copiar), não pede nada
                return "campo" if self.lido_em_outro_lugar(c) else "SEM AÇÃO"
            if c["tipo_input"] == "submit" or (c["tag"].lower() == "button" and c.get("tipo_input") == "submit"):
                return "envia"
            if c["tipo_input"] in ("checkbox", "radio") and (self.enviado_por_nome(c) or self.lido_em_outro_lugar(c)):
                return "campo"
            if c["tag"][:1].isupper() and not COMP_CONTROLE.search(c["tag"]):
                return "componente"
            if any("${" in k for k in c["attrs"]):
                return "não resolvido"  # data-${attr}: o nome do atributo é calculado
            return "SEM AÇÃO"
        vazios = [e for e in c["efeitos"] if e["tipo"] == "vazio"]
        if tipos <= {"vazio", "chama-vazia"} and vazios and all(re.search(r"stopPropagation|preventDefault", e["trecho"]) for e in vazios):
            return "barreira"  # só impede o clique de vazar para o fundo: intencional
        if tipos <= {"vazio", "chama-vazia"}:
            return "VAZIO"
        if "nao-resolvido" in tipos and tipos <= {"visual", "outro", "nao-resolvido", "vazio", "chama-vazia"}:
            return "não resolvido"  # parte do clique não foi lida: não acusar SÓ VISUAL nem VAZIO
        if tipos <= {"visual", "outro"} and "visual" in tipos:
            if campo and self.lido_em_outro_lugar(c):
                return "campo"  # prévia ao vivo; o valor é lido quando a pessoa salva
            ids = {i for lg in c["ligacoes"] for i in re.findall(r"#([\w-]+)", str(lg.get("via", "")))}
            marcas = {k for e in c["efeitos"] for k in re.findall(r"classList\.(?:toggle|add)\(\s*['\"]([\w-]+)", e["trecho"])}
            if any(re.search(r"['\"`][^'\"`]*#" + re.escape(i) + r"\b[^'\"`]*\." + re.escape(k) + r"\b", self.todo_js)
                   for i in ids for k in marcas):
                return "campo"  # a escolha fica na classe e é lida depois: $("#fAv button.on") no salvar
            return "SÓ VISUAL"
        reais = [e for e in c["efeitos"] if e["tipo"] not in ("visual", "outro")]
        if reais and all(e["tipo"] == "estado" and e.get("morto") for e in reais):
            return "NINGUÉM LÊ"  # grava um estado que nenhuma parte do app lê: o interruptor que liga nada
        perto = min((e.get("prof", 0) for e in c["efeitos"] if e["tipo"] not in ("visual", "outro")), default=0)
        diretos = {e["tipo"] for e in c["efeitos"] if e.get("prof", 0) == perto}  # o efeito mais perto do clique decide
        for t in ("navega", "abre", "servidor", "estado", "fecha", "sistema", "repassa", "tela"):
            if t in diretos:
                return t
        for t in ("navega", "abre", "servidor", "estado", "fecha", "sistema", "repassa", "tela"):
            if t in tipos:
                return t
        return "não resolvido" if "nao-resolvido" in tipos else "outro"

    @staticmethod
    def seletor(c):
        """Controle que oferece uma escolha entre opções: select, radio, aba, opção, ou item de lista gerada."""
        return (c["tag"].lower() == "select" or c["tipo_input"] == "radio" or c["papel"] in ("tab", "radio", "option")
                or bool({"opt", "chip", "tab"} & set(c["classes"])) or bool(c.get("fonte"))
                or bool(COMP_CONTROLE.search(c["tag"]) and re.search(r"Select|Tab|Radio", c["tag"])))

    def repetidas(self):
        """A mesma decisão em dois lugares: mesmo estado escrito, ou a mesma lista de opções, em regiões diferentes."""
        por_alvo, por_fonte = defaultdict(list), defaultdict(list)
        for c in self.controles:
            if c["classe"] == "navega" or any(e["tipo"] == "abre" and not e.get("prof") for e in c["efeitos"]):
                continue  # atalho que leva à tela (ou abre a gaveta) já no item não é escolha repetida
            for e in c["efeitos"]:
                if e["tipo"] == "estado" and e.get("decide"):
                    por_alvo[e["alvo"]].append(c)
            if c.get("fonte") and c["classe"] == "estado" and c["fonte"].split(".")[0] in self.globais:
                # lista de escolha vinda do mesmo dado compartilhado; variável local de mesmo nome não conta
                por_fonte[c["fonte"]].append(c)
        achados = []
        for chave, grupo, motivo in [(k, g, "estado") for k, g in por_alvo.items()] + [(k, g, "lista") for k, g in por_fonte.items()]:
            regs = {}
            for c in grupo:
                if motivo == "estado" and not self.seletor(c):
                    continue  # só conta quem OFERECE a escolha (lista, select, opção), não quem age sobre ela
                regs.setdefault(c["regiao"] or c["arquivo"], c)
            if len(regs) < 2 and motivo == "estado":
                # o valor vem do próprio controle (data-unidade, e.target.value): cada um é uma opção da escolha
                regs = {}
                for c in grupo:
                    if any(e.get("alvo") == chave and re.search(r"\.dataset\.\w+|\.target\.value", e["trecho"]) for e in c["efeitos"]):
                        regs.setdefault(c["regiao"] or c["arquivo"], c)
            if len(regs) >= 2:
                achados.append({"motivo": motivo, "chave": chave,
                                "lugares": [{"regiao": r, "arquivo": c["arquivo"], "linha": c["linha"], "rotulo": c["rotulo"]}
                                            for r, c in sorted(regs.items(), key=lambda kv: str(kv[0]))]})
        # grupo de botões que grava o mesmo estado com textos fixos diferentes (Claro / Escuro) é uma escolha;
        # o mesmo grupo em duas regiões é a escolha repetida (setTema('claro') no menu e nos Ajustes)
        vistos = {a["chave"] for a in achados}
        fixos = defaultdict(lambda: defaultdict(dict))
        for c in self.controles:
            if c["classe"] == "navega":
                continue
            for e in c["efeitos"]:
                m = re.search(r"\b(set[A-Z]\w*)\(\s*['\"]([^'\"\s]{1,24})['\"]\s*\)", e["trecho"])  # opção é palavra curta; frase é mensagem (setError('Informe o nome'))
                if e["tipo"] == "estado" and m and self.setters.get(m.group(1)) == e["alvo"].split("#")[-1]:
                    fixos[e["alvo"].split("#")[-1]][c["regiao"] or c["arquivo"]].setdefault(m.group(2), c)
        for var, regs in fixos.items():
            grupos = {r: v for r, v in regs.items() if len(v) >= 2}
            if len(grupos) >= 2 and var not in vistos:
                achados.append({"motivo": "estado", "chave": var, "lugares": [
                    {"regiao": r, "arquivo": c["arquivo"], "linha": c["linha"], "rotulo": c["rotulo"]}
                    for r, v in sorted(grupos.items(), key=lambda kv: str(kv[0])) for c in list(v.values())[:1]]})
        return achados

    def telas(self):
        """Telas e diálogos de app sem React (regiões do HTML) no formato do mapa.json, para o portão."""
        out = {}
        for r in self.regioes:
            if r["tipo"] in ("tela", "dialogo"):
                out[r["id"]] = {"id": r["id"], "tipo": r["tipo"], "arquivo": r["arquivo"], "linha": r["linha"],
                                "componente": r["id"], "gatilhos": [], "inicial": False, "entradas": [], "saidas": [], "estados": []}
        for k, r in getattr(self, "rotas", {}).items():
            out.setdefault(k, {"id": k, "tipo": "tela", "arquivo": r["arquivo"], "linha": r["linha"], "componente": k,
                               "gatilhos": [], "inicial": False, "entradas": [], "saidas": [], "estados": []})
        for c in self.controles:
            dest = set()
            for e in c["efeitos"]:
                if e["tipo"] in ("navega", "abre"):
                    for tid in out:
                        nome = tid.split("-", 1)[-1]
                        if re.search(r"['\"#]" + re.escape(tid) + r"\b|['\"]" + re.escape(nome) + r"['\"]|#/" + re.escape(tid) + r"\b", e["trecho"]):
                            dest.add(tid)
            for tid in getattr(self, "rotas", {}):
                if re.search(r"#/" + re.escape(tid) + r"\b", (c.get("href") or "") + " " + " ".join(c["attrs"].values())):
                    dest.add(tid)
            for v in c["attrs"].values():
                for tid in out:
                    if v and (v == tid or tid.endswith("-" + v)):
                        dest.add(tid)
            for d in dest:
                orig = c["regiao"] or "?"
                out[d]["entradas"] = sorted(set(out[d]["entradas"]) | {orig})
                if orig in out and d != orig:
                    out[orig]["saidas"] = sorted(set(out[orig]["saidas"]) | {d})
        return out


def evidencia(c):
    """Cadeia do controle até o efeito que decide a classe: controle → quem escuta → chamadas → efeito.
    Um caminho só (nunca efeitos irmãos em fila), para o portão conferir elo a elo."""
    alvo = {"VAZIO": "vazio", "SÓ VISUAL": "visual", "NINGUÉM LÊ": "estado", "não resolvido": "nao-resolvido"}.get(c["classe"], c["classe"])
    cands = [e for e in c["efeitos"] if e["tipo"] == alvo] or [e for e in c["efeitos"] if e["tipo"] not in ("outro",)]
    elos = [f"{c['arquivo']}:{c['linha']}"]
    if cands:
        e = min(cands, key=lambda x: x.get("prof", 0))
        lg = c["ligacoes"][e.get("lig", 0)] if c["ligacoes"] else None
        if lg:
            elos.append(f"{lg['arquivo']}:{lg['linha']}")
        elos += e.get("via", []) + [f"{e['arquivo']}:{e['linha']}"]
    elif c["ligacoes"]:
        elos.append(f"{c['ligacoes'][0]['arquivo']}:{c['ligacoes'][0]['linha']}")
    limpo = [x for i, x in enumerate(elos) if i == 0 or x != elos[i - 1]]
    return " → ".join(limpo)


def nome_ctl(c):
    ident = f"#{c['id']}" if c.get("id") else ("[" + ",".join(f"{k}={v}" for k, v in list(c["attrs"].items())[:1]) + "]" if c["attrs"] else "")
    return f"<{c['tag']}{ident}> \"{c['rotulo'][:30]}\""


def resumo(lt, rep, max_linhas):
    cs = lt.controles
    cont = defaultdict(int)
    for c in cs:
        cont[c["classe"]] += 1
    out = [f"CONTROLES [TRAÇADO, heurística] {len(cs)} controles em {len(lt.arquivos)} arquivos: " +
           ", ".join(f"{k} {v}" for k, v in sorted(cont.items(), key=lambda kv: -kv[1]))]
    if IGNORADOS:
        out.append(f"Fora: {len(IGNORADOS)} arquivos de demonstração (vitrine, laboratório, protótipo), ex.: {IGNORADOS[0]}")
    for classe, explica in (("SEM AÇÃO", "ninguém escuta o clique"), ("VAZIO", "a função do clique não faz nada"),
                            ("SÓ VISUAL", "o clique só muda a aparência; nada lê"),
                            ("NINGUÉM LÊ", "grava um estado que o app nunca lê")):
        grupo = [c for c in cs if c["classe"] == classe]
        if grupo:
            out.append(f"{classe} ({len(grupo)}, {explica}):")
            for c in grupo[:6]:
                out.append(f"  {nome_ctl(c)} em {c['regiao'] or '?'}: {evidencia(c)}")
            if len(grupo) > 6:
                out.append(f"  (+{len(grupo) - 6} no controles.json)")
    if rep:
        out.append(f"REPETIDA ({len(rep)}, a mesma escolha em mais de um lugar):")
        for r in rep[:5]:
            lug = "; ".join(f"{l['regiao']} {l['arquivo']}:{l['linha']}" for l in r["lugares"][:4])
            out.append(f"  {r['motivo']} '{r['chave']}': {lug}")
    st = [c for c in cs if c.get("sem_teclado") and c["classe"] not in ACUSA | {"barreira", "fecha"}]  # fundo que fecha o diálogo: Esc cobre
    if st:
        out.append(f"SEM TECLADO ({len(st)}, abre com o mouse; teclado e leitor de tela não chegam):")
        out += [f"  <{c['tag']}> \"{c['rotulo'][:30]}\" em {c['regiao'] or '?'}: {c['arquivo']}:{c['linha']}" for c in st[:4]]
    nu = lt.nunca_usados()
    if nu:
        out.append(f"NUNCA USADO ({len(nu)}, componente com controle que nenhuma tela monta): " +
                   ", ".join(f"{n} {a}:{l}" for n, a, l in nu[:5]))
    nr = [c for c in cs if c["classe"] == "não resolvido"]
    if nr:
        out.append(f"NÃO RESOLVIDO ({len(nr)}): " + ", ".join(f"{c['arquivo']}:{c['linha']}" for c in nr[:6]))
    out.append("Legenda: cada linha é uma cadeia arquivo:linha (controle → quem escuta → efeito) que o portão "
               "confere como TRAÇADO. Defeito aqui é suspeita forte; o especialista decide se o controle devia existir.")
    return out[:max_linhas]


def tracar(lt, alvo):
    achados = []
    for c in lt.controles:
        chave = f"{c['arquivo']}:{c['linha']}"
        if alvo in (chave, c.get("id"), f"#{c.get('id')}") or (alvo.lower() in c["rotulo"].lower() and len(alvo) >= 3) \
                or any(alvo == f"{k}={v}" or alvo == v for k, v in c["attrs"].items()):
            achados.append(c)
    if not achados:
        return [f"nenhum controle casa com '{alvo}'"]
    out = []
    for c in achados[:3]:
        out.append(f"CONTROLE {nome_ctl(c)} em {c['regiao'] or '?'}  [{c['classe']}]")
        out.append(f"  1. controle   {c['arquivo']}:{c['linha']}")
        for i, lg in enumerate(c["ligacoes"][:2], 2):
            out.append(f"  {i}. escuta     {lg['arquivo']}:{lg['linha']}  ({lg['evento']} em {lg['via']})")
        for e in c["efeitos"][:8]:
            alvo_e = f" {e['alvo']}" if e.get("alvo") else ""
            out.append(f"     efeito {e['tipo']}{alvo_e}  {e['arquivo']}:{e['linha']}  {e['trecho'][:60]}")
        if not c["ligacoes"]:
            out.append("     (ninguém escuta este controle)")
        out.append(f"  EVIDÊNCIA: {evidencia(c)}")
    return out


EXTS_NATIVO = {".kt": "Kotlin", ".java": "Java", ".swift": "Swift", ".rs": "Rust", ".dart": "Dart", ".cs": "C#"}


RE_TELA_NATIVA = [
    re.compile(r"\bclass\s+(\w+)\s*(?:\([^)]*\))?\s*(?::|extends)\s*[\w.]*(?:Activity|Fragment|BottomSheet\w*)\b"),
    re.compile(r"@Composable\s+(?:\w+\s+)*fun\s+(\w+(?:Screen|Tela|Dialog|Sheet|Page))\s*\("),
    re.compile(r"\bstruct\s+(\w+)\s*:\s*(?:some\s+)?View\b"),
    re.compile(r"\bid=[\"']([\w-]*(?:tela|screen|modal|overlay|dialog|page|menu)[\w-]*)[\"']", re.I),
    # variável solta, nunca propriedade (ac.state === 'suspended' é o áudio, não tela)
    re.compile(r"(?<![\w.$])(?:estado|state|fase|modo|screen|tela|cena|scene)\s*(?:===?|=(?![=>]))\s*['\"](\w+)['\"]"),
]


def telas_candidatas(raiz):
    """Telas prováveis onde o leitor é cego (revisão 6: o inventário à mão não tinha contra o que ser cobrado).
    Activity, Fragment, @Composable ...Screen, View do SwiftUI, id de tela/overlay no HTML, estado de jogo."""
    achadas, textos = {}, {}
    for dp, dn, fs in os.walk(raiz):
        dn[:] = [d for d in dn if d not in IGNORAR_DIR and d != "target" and not d.startswith((".", "_"))]
        for f in fs:
            if not f.endswith((".kt", ".java", ".swift", ".rs", ".dart", ".html", ".htm", ".js", ".xml", ".json")) or IGNORAR_ARQ.search(f) \
                    or re.search(r"(?i)prot[oó]tipo|demo|test", f):
                continue
            with open(os.path.join(dp, f), encoding="utf-8", errors="replace") as fh:
                textos[os.path.join(dp, f)] = fh.read()
    for p, txt in textos.items():
        f = os.path.basename(p)
        # HTML que nenhum outro arquivo abre (variante de tema, rascunho) não é tela do app (revisão 7)
        if f.endswith((".html", ".htm")) and not f.lower().startswith("index") and \
                not any(f in t for q, t in textos.items() if q != p):
            continue
        if f.endswith((".xml", ".json")):
            continue
        # Rust/Kotlin/Swift: enum de telas (enum Aba { Contas, Personagem }) dá uma tela por variante (revisão 8)
        for m in re.finditer(r"\benum\s+(?:class\s+)?(?:Aba|Tab|Tela|Screen|View|Page|Pagina|Página|Rota|Route)\w*\s*\{([^}]*)\}", txt):
            for v in re.finditer(r"(?m)^\s*(?:case\s+)?([A-Z]\w*)\b", m.group(1)):
                achadas.setdefault(v.group(1), f"{os.path.relpath(p, raiz).replace(os.sep, '/')}:"
                                               f"{linha_de(txt, m.start(1) + v.start(1))}")
        for rx in RE_TELA_NATIVA:
            for m in rx.finditer(txt):
                achadas.setdefault(m.group(1), f"{os.path.relpath(p, raiz).replace(os.sep, '/')}:{linha_de(txt, m.start())}")
    return achadas


def pontos_cegos(raiz, lt):
    """O que o leitor NÃO vê, dito em voz alta (revisão 5: app nativo e jogo em canvas saíam com 'nenhum
    controle' calado, e o agente tomava o vazio por app sem botão)."""
    conta = {}
    for dp, dn, fs in os.walk(raiz):
        dn[:] = [d for d in dn if d not in IGNORAR_DIR and d != "target" and not d.startswith((".", "_"))]
        for f in fs:
            lang = EXTS_NATIVO.get(os.path.splitext(f)[1].lower())
            if lang:
                conta[lang] = conta.get(lang, 0) + 1
    out = []
    if conta:
        langs = ", ".join(f"{k} {v}" for k, v in sorted(conta.items(), key=lambda x: -x[1]))
        out.append(f"PONTO CEGO, APP NATIVO ({langs} arquivos): o leitor só lê telas e botões web (HTML, JSX, Vue, "
                   "Svelte). As telas nativas não entram no mapa nem nas acusações; inventarie à mão com arquivo:linha.")
    web = lt.todo_js + "".join(t for a, t in lt.arquivos.items() if a.endswith(EXTS_MARCA))
    if re.search(r"getContext\(\s*['\"](?:2d|webgl2?)['\"]", web):
        toques = len(re.findall(r"addEventListener\(\s*['\"](?:pointer\w+|touch\w+|mouse\w+|click|key\w+)['\"]|"
                                r"\.on(?:pointer\w+|touch\w+|mouse\w+|click|key\w+)\s*=(?!=)", web))
        out.append(f"PONTO CEGO, CANVAS ({toques} escutas de toque/tecla): o que é desenhado no canvas (botão, "
                   "menu, tela de fim) não tem tag; o leitor não vê. Inventarie essas telas à mão com arquivo:linha.")
    if out:
        cand = telas_candidatas(raiz)
        if cand:
            out.append(f"TELAS PROVÁVEIS ({len(cand)}; o portão cobra cada uma no inventário ou em Fora do escopo): "
                       + ", ".join(f"{k} ({v})" for k, v in sorted(cand.items())[:25]) + (" ..." if len(cand) > 25 else ""))
    return out


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("raiz")
    ap.add_argument("--saida", default="")
    ap.add_argument("--tracar", default="")
    ap.add_argument("--max-linhas", type=int, default=40)
    a = ap.parse_args(argv)
    if not os.path.isdir(a.raiz):
        print(f"ERRO: pasta não existe: {a.raiz}", file=sys.stderr)
        return 2
    lt = Leitor(a.raiz)
    lt.analisar()
    pai = os.path.dirname(os.path.abspath(a.raiz))
    if not lt.controles and os.path.isfile(os.path.join(pai, "package.json")):
        print(f"Nenhum controle em {a.raiz}; o app mora na raiz do projeto: lendo {pai}")
        a.raiz, lt = pai, Leitor(pai)
        lt.analisar()
    cegos = pontos_cegos(a.raiz, lt)
    for c in cegos:
        print(c)
    if not lt.controles:
        print("NENHUM CONTROLE ACHADO: não há HTML, JSX nem template com botão, campo ou link nesta pasta."
              + (" Faça o inventário à mão (modelos/relatorio.md, 'Inventário lido à mão')." if cegos else ""))
        return 3
    if a.tracar:
        print("\n".join(tracar(lt, a.tracar)))
        return 0
    rep = lt.repetidas()
    print("\n".join(resumo(lt, rep, a.max_linhas)))
    if a.saida:
        os.makedirs(a.saida, exist_ok=True)
        dados = {"raiz": os.path.abspath(a.raiz), "controles": [{k: v for k, v in c.items() if k != "_pos"} for c in lt.controles], "repetidas": rep, "telas": lt.telas(),
                 "componentes": sorted({r["id"] for r in lt.regioes} | {c["regiao"] for c in lt.controles if c["regiao"]})}
        with open(os.path.join(a.saida, "controles.json"), "w", encoding="utf-8") as fh:
            json.dump(dados, fh, ensure_ascii=False, indent=1)
    # app de verdade não tem um terço dos controles quebrados: acusação em massa é leitura errada
    # suspeita é código de clique que existe e o leitor não entendeu, nunca só "muitos acusados": template com botões
    # mortos é o próprio achado. Conta escutas cruas no JS contra as que viraram ligação.
    # HTML que um framework gerou (export do Next, build do Vite): o clique mora no bundle, não no HTML
    marcas = "".join(t for arq, t in lt.arquivos.items() if arq.endswith(EXTS_MARCA))
    if re.search(r"/_next/static/|self\.__next_f|__NEXT_DATA__|data-reactroot|<script[^>]+src=[\"'][^\"']*/assets/index-[\w-]+\.js|/_nuxt/|webpackChunk", marcas):
        print("APP COMPILADO: este HTML foi gerado por um framework e os cliques moram no bundle. As acusações não "
              "valem; rode no código-fonte (a pasta com src/ ou app/), não na saída do build.")
        return 4
    mortos = sum(c["classe"] in ACUSA for c in lt.controles)
    cruas = len(re.findall(r"addEventListener\(\s*['\"](?:" + EVENTOS + r")['\"]|\.on(?:" + EVENTOS + r")\s*=(?!=)|"
                           r"\bon[A-Z]\w*=\{|@click|v-on:", lt.todo_js + "".join(
                               t for a, t in lt.arquivos.items() if a.endswith(EXTS_MARCA))))
    lidas = len({(l["arquivo"], l["linha"]) for c in lt.controles for l in c["ligacoes"]})
    if len(lt.controles) >= 10 and mortos * 3 > len(lt.controles) and (cruas == 0 or cruas > lidas * 1.5 + 2):
        print(f"LEITURA SUSPEITA: {mortos} de {len(lt.controles)} controles acusados (SEM AÇÃO, VAZIO, SÓ VISUAL...). "
              "Quase certo que o script não achou o código que liga os cliques (pasta errada, JS fora dela, ou "
              "padrão não lido). Não use estas acusações como achado; confira o caminho ou leia o arquivo de eventos à mão.")
        return 4
    return 0


if __name__ == "__main__":
    sys.exit(main())
