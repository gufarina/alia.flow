#!/usr/bin/env python3
"""checar_blueprint.py - portão do blueprint da jornada (JORNADA.md). Exit 0 aprova, exit 1 reprova.

Reprova um JORNADA.md quando:
  - falta a frase de trabalho (Quando..., quero..., para...) ou o momento de valor com N passos;
  - alguma tela do inventário não tem as 6 situações (normal, vazio, carregando, pela metade, erro,
    primeiro uso);
  - falta o Pico (uma etapa da jornada) ou o Fim de cada fluxo;
  - alguma etapa da jornada não tem linha de bastidor (ou o bastidor cita etapa que não existe);
  - alguma tela é solta: sem "chega de" ou "vai para", ou aponta para tela que não existe;
  - R04: ação principal com duas ações (" e ", "+", " / ");
  - R07: estado erro sem saída (tenta, guarda, mantém, explica...); R08: carregando que diz sucesso;
  - R09, R13, R14: tela sem linha na seção "Regras por tela" ou com resposta que não cumpre a regra;
  - pico tardio: o Pico é a última etapa ou vem depois da etapa do valor ("valor" no nome);
  - Teia: nós e fios (produto, negócio, software num grafo só) com VÃO não declarado: promessa sem tela,
    tela sem serviço ou dado, dado gravado que ninguém lê, regra de negócio sem tela, papel sem passagem,
    nó sem fio, fio para nó que não existe (vão aceito só com o nome do nó em Achados ou Melhorias);
  - uma promessa de venda não aponta para tela do inventário;
  - a seção Melhorias está vazia sem a justificativa "nenhuma: <motivo>";
  - sobrou placeholder do modelo.
O design da tela só começa com este portão aprovado.

Uso: python checar_blueprint.py JORNADA.md
"""
from __future__ import annotations

import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from checar_jornada import secoes, tabela  # noqa: E402

SITUACOES = ["normal", "vazio", "carregando", "pela metade", "erro", "primeiro uso"]
TIPOS = {"atalho", "objeto", "bastidor", "pico", "fim", "passagem"}
ESPECIAIS = {"inicial", "fim", "voltar", "global"}
RE_SAIDA = re.compile(r"tent|guard|mant|explic|volt|refaz|corrig|ofere|salva|avisa|preserv|sem perder|reenvi|edit", re.I)
RE_FALSO_OK = re.compile(r"sucesso|conclu[ií]d|salvo|pronto|enviado|feito", re.I)
RE_R09 = re.compile(r"abre|avisa|redireciona|leva", re.I)
RE_R13 = re.compile(r"confirm|desfaz|undo|lixeira", re.I)
RE_R14 = re.compile(r"mant|restaur|devolv|volta ao|nada a devolver", re.I)
RE_PLACEHOLDER = re.compile(r"<[a-zà-ú][^>\n]{0,60}>|AAAA-MM-DD|\bTODO\b")
VAZIO = {"", "-", "nenhum", "nenhuma", "n/a"}


def estados_de(texto):
    """'normal: a; vazio: b' vira {'normal': 'a', 'vazio': 'b'}."""
    d = {}
    for parte in texto.split(";"):
        k, _, v = parte.partition(":")
        if v:
            d[norm(k)] = v.strip()
    return d


def norm(s):
    return re.sub(r"\s+", " ", s.strip().strip("`").lower())


def alvos(celula):
    return [norm(x).lstrip("←").strip() for x in re.split(r"[,;]", celula) if norm(x)]


def melhorias_falhas(linhas):
    """Seção Melhorias: tabela completa ou 'nenhuma: <motivo>' (usada também pelo portão do relatório)."""
    falhas = []
    corpo = "\n".join(linhas).strip()
    cab, rows = tabela(linhas)
    if not corpo:
        return ["Melhorias vazia: liste as melhorias ou escreva 'nenhuma: <motivo de 20+ letras>'"]
    if cab is None or not rows:
        m = re.search(r"nenhuma:\s*(.+)", corpo, re.I)
        if not m or len(m.group(1).strip()) < 20:
            falhas.append("Melhorias sem tabela e sem justificativa ('nenhuma: <motivo de 20+ letras>')")
        return falhas
    for c in ("tipo", "ganho", "custo", "onde mexe"):
        if c not in cab:
            falhas.append(f"tabela de Melhorias sem a coluna '{c}'")
    if falhas:
        return falhas
    for r in rows:
        n = r.get("#", "?")
        if norm(r.get("tipo", "")) not in TIPOS:
            falhas.append(f"melhoria {n}: tipo '{r.get('tipo')}' (use {', '.join(sorted(TIPOS))})")
        for c in ("ganho", "custo", "onde mexe"):
            if norm(r.get(c, "")) in VAZIO:
                falhas.append(f"melhoria {n}: sem '{c}'")
    return falhas


TIPOS_NO = ("tela", "objeto", "papel", "promessa", "regra", "serv", "bast", "dado")
LADOS = {"produto", "negócio", "software"}
FIOS = {"leva a", "usa", "grava", "lê", "cobra", "avisa"}


def blocos(linhas):
    """Separa as tabelas de uma seção (separadas por linha em branco)."""
    out, atual = [], []
    for ln in linhas:
        if ln.strip().startswith("|"):
            atual.append(ln)
        elif atual:
            out.append(atual)
            atual = []
    if atual:
        out.append(atual)
    return out


def tipo_de(t):
    t = norm(t)
    return "servico" if t.startswith(("serv", "bast")) else "regra" if t.startswith("regra") else t


def teia_falhas(linhas, papeis, perdoa):
    """Teia: nós e fios num grafo só. Reprova VÃO; vão só passa se o nome do nó está em Achados ou Melhorias."""
    falhas = []
    tabs = blocos(linhas)
    if len(tabs) < 2:
        return ["Teia sem as duas tabelas (nós: nó, tipo, lado; fios: de, fio, para)"]
    cab_n, nos = tabela(tabs[0])
    cab_f, fios = tabela(tabs[1])
    if not cab_n or any(c not in cab_n for c in ("nó", "tipo", "lado")) or not nos:
        return ["Teia: tabela de nós sem as colunas nó, tipo, lado (ou sem linhas)"]
    if not cab_f or any(c not in cab_f for c in ("de", "fio", "para")) or not fios:
        return ["Teia: tabela de fios sem as colunas de, fio, para (ou sem linhas)"]
    tipo, nome = {}, {}
    for n in nos:
        k = norm(n["nó"])
        nome[k] = n["nó"]
        tipo[k] = tipo_de(n["tipo"])
        if not norm(n["tipo"]).startswith(TIPOS_NO):
            falhas.append(f"Teia: nó '{n['nó']}' com tipo '{n['tipo']}' (use tela, objeto, papel, promessa, regra de negócio, serviço, dado)")
        if norm(n["lado"]) not in LADOS:
            falhas.append(f"Teia: nó '{n['nó']}' com lado '{n['lado']}' (use produto, negócio, software)")

    def vao(k, msg):
        if norm(nome.get(k, k)) not in perdoa:  # perdoa: texto de Achados e Melhorias
            falhas.append(f"vão: {msg} (corrija ou liste '{nome.get(k, k)}' em Achados ou Melhorias)")

    saem, entram = {}, {}
    for f in fios:
        de, fio, para = norm(f["de"]), norm(f["fio"]), norm(f["para"])
        if fio not in FIOS:
            falhas.append(f"Teia: fio '{f['fio']}' não existe (use {', '.join(sorted(FIOS))})")
        for x in (de, para):
            if x not in tipo:
                falhas.append(f"vão: fio liga '{f['de']}' a '{f['para']}', mas '{x}' não é nó da Teia")
        saem.setdefault(de, []).append((fio, para))
        entram.setdefault(para, []).append((fio, de))
    for k, tp in tipo.items():
        s, e = saem.get(k, []), entram.get(k, [])
        if not s and not e:
            vao(k, f"nó '{nome[k]}' sem fio")
        if tp == "promessa" and not any(tipo.get(p) == "tela" for _, p in s):
            vao(k, f"promessa '{nome[k]}' sem tela que a entregue")
        if tp == "tela" and not any(tipo.get(p) in ("servico", "dado") for _, p in s):
            vao(k, f"tela '{nome[k]}' sem serviço ou dado por trás")
        if tp == "dado" and any(fio == "grava" for fio, _ in e) and not any(fio == "lê" for fio, _ in e):
            vao(k, f"dado '{nome[k]}' é gravado e ninguém lê")
        if tp == "regra" and not any(tipo.get(p) == "tela" for _, p in s) and not any(tipo.get(d) == "tela" for _, d in e):
            vao(k, f"regra de negócio '{nome[k]}' sem tela que a mostre")
        if tp == "papel" and not s and "sem passagem" not in papeis.get(k, ""):
            vao(k, f"papel '{nome[k]}' sem passagem (fio que sai dele, ou 'sem passagem' na tabela de papéis)")
    return falhas


def checar(caminho):
    falhas = []
    with open(caminho, encoding="utf-8") as fh:
        texto = fh.read()
    sec = secoes(texto)
    for nome in ("trabalho", "objetos", "papéis e passagens", "jornada", "inventário", "bastidor",
                 "regras por tela", "teia", "promessas de venda", "melhorias", "achados"):
        if nome not in sec:
            falhas.append(f"falta a seção '## {nome.capitalize()}'")
    for m in RE_PLACEHOLDER.finditer(re.sub(r"`[^`]*`", "", texto)):
        falhas.append(f"placeholder do modelo esquecido: {m.group(0)}")

    # Trabalho
    tr = "\n".join(sec.get("trabalho", []))
    if not re.search(r"Frase:\s*Quando\s.+?,\s*quero\s.+?,\s*para\s.+", tr, re.I):
        falhas.append("Trabalho sem a frase 'Quando <situação>, quero <motivação>, para <resultado>'")
    mv = re.search(r"Momento de valor:\s*(.+)", tr)
    if not mv or not re.search(r"passos até ele:\s*\d+", mv.group(1)):
        falhas.append("Trabalho sem 'Momento de valor: <instante> · passos até ele: N'")
    elif len(re.sub(r"passos até ele:.*", "", mv.group(1)).strip(" ·")) < 8:
        falhas.append("o momento de valor não descreve o instante")

    # Objetos e papéis
    cab, objs = tabela(sec.get("objetos", []))
    if cab is None or not objs or any(not o.get("nome único") for o in objs):
        falhas.append("Objetos: tabela com ao menos um objeto, cada um com 'nome único'")
    cab, papeis = tabela(sec.get("papéis e passagens", []))
    if cab is None or not papeis:
        falhas.append("Papéis e passagens sem linha (produto de papel único: diga 'sem passagem' na última coluna)")
    elif any(norm(list(p.values())[-1]) in VAZIO for p in papeis):
        falhas.append("Papéis e passagens: toda linha diz para quem passa e onde (ou 'sem passagem')")

    # Jornada: etapas, pico e fim
    cab, etapas = tabela(sec.get("jornada", []))
    nomes_etapas = [norm(e.get("etapa", "")) for e in etapas] if cab and "etapa" in cab else []
    if not nomes_etapas:
        falhas.append("Jornada sem tabela de etapas (coluna 'etapa')")
    jt = "\n".join(sec.get("jornada", []))
    pico = re.search(r"^\s*Pico:\s*(.+)$", jt, re.M)
    if not pico or not any(norm(pico.group(1)) and (n in norm(pico.group(1)) or norm(pico.group(1)) in n) for n in nomes_etapas):
        falhas.append("Jornada sem 'Pico: <etapa>' que seja uma das etapas da tabela")
    if pico and nomes_etapas:
        pn = norm(pico.group(1))
        idx = [i for i, n in enumerate(nomes_etapas) if n in pn or pn in n]
        if idx:
            valor = [i for i, n in enumerate(nomes_etapas) if "valor" in n]
            if idx[0] == len(nomes_etapas) - 1:
                falhas.append("pico tardio: o Pico é a última etapa; a jornada acaba no ponto alto sem fechar")
            elif valor and idx[0] > valor[0]:
                falhas.append("pico tardio: o Pico vem depois da etapa do valor; traga o melhor momento para antes")
    fim = re.search(r"^\s*Fim de cada fluxo:\s*(.+)$", jt, re.M)
    if not fim or len(fim.group(1).strip()) < 15:
        falhas.append("Jornada sem 'Fim de cada fluxo: <confirmação e próximo passo>'")

    # Bastidor: uma linha por etapa, nenhuma sobra
    cab, bast = tabela(sec.get("bastidor", []))
    if cab is None or "etapa" not in cab or "o sistema faz" not in cab:
        falhas.append("Bastidor sem as colunas 'etapa' e 'o sistema faz'")
    else:
        feitas = {norm(b.get("etapa", "")): b for b in bast if norm(b.get("o sistema faz", "")) not in VAZIO}
        for n in nomes_etapas:
            if n not in feitas:
                falhas.append(f"etapa '{n}' sem linha de bastidor (o que o sistema faz)")
        for b in bast:
            if norm(b.get("etapa", "")) not in nomes_etapas:
                falhas.append(f"bastidor de etapa que não existe na jornada (sobra): '{b.get('etapa')}'")

    # Inventário: 6 situações e nenhuma tela solta
    cab, telas = tabela(sec.get("inventário", []))
    falta = [c for c in ("tela", "chega de", "vai para", "ação principal", "estados") if cab is None or c not in cab]
    if falta or not telas:
        falhas.append(f"Inventário sem tabela completa (colunas ausentes: {falta or 'linhas'})")
        telas = []
    nomes = {norm(t["tela"]) for t in telas}
    for t in telas:
        nome = t["tela"]
        est = norm(t.get("estados", ""))
        for s in SITUACOES:
            if s not in est:
                falhas.append(f"tela '{nome}' sem a situação '{s}'")
        for col in ("chega de", "vai para"):
            if norm(t.get(col, "")) in VAZIO:
                falhas.append(f"tela solta: '{nome}' sem '{col}'")
            for a in alvos(t.get(col, "")):
                if a not in nomes and a not in ESPECIAIS:
                    falhas.append(f"tela '{nome}': '{col}' aponta para '{a}', que não está no inventário")
        acao = t.get("ação principal", "")
        if norm(acao) in VAZIO:
            falhas.append(f"tela '{nome}' sem ação principal")
        elif re.search(r"\se\s|\+|\s/\s", " " + acao + " "):
            falhas.append(f"R04 tela '{nome}': ação principal com duas ações ('{acao}'): deixe uma só")
        st = estados_de(t.get("estados", ""))
        if "erro" in st and not RE_SAIDA.search(st["erro"]):
            falhas.append(f"R07 tela '{nome}': o erro não diz a saída (tenta de novo, guarda o que digitou...)")
        if "carregando" in st and RE_FALSO_OK.search(st["carregando"]):
            falhas.append(f"R08 tela '{nome}': carregando promete sucesso antes da resposta")

    # R09, R13, R14: cada tela declara como cumpre
    cab, regs = tabela(sec.get("regras por tela", []))
    cols = {"r09": "entrada direta (r09)", "r13": "destrutivo (r13)", "r14": "voltar (r14)"}
    if cab is None or any(c not in cab for c in ["tela", *cols.values()]):
        falhas.append("Regras por tela sem tabela com as colunas tela, entrada direta (R09), destrutivo (R13), voltar (R14)")
    else:
        por_tela = {norm(r["tela"]): r for r in regs}
        for t in telas:
            r = por_tela.get(norm(t["tela"]))
            if r is None:
                falhas.append(f"Regras por tela sem a tela '{t['tela']}'")
                continue
            if not RE_R09.search(r[cols["r09"]]):
                falhas.append(f"R09 tela '{t['tela']}': diga se abre direto ou avisa quando o item não existe")
            v = norm(r[cols["r13"]])
            if v not in {"nenhum", "nenhuma"} and not RE_R13.search(v):
                falhas.append(f"R13 tela '{t['tela']}': ação destrutiva sem confirmar nem desfazer (ou 'nenhum')")
            if not RE_R14.search(r[cols["r14"]]):
                falhas.append(f"R14 tela '{t['tela']}': diga o que o voltar devolve (filtro, rolagem, aba) ou 'nada a devolver'")

    # Promessas de venda ligadas a tela
    cab, prom = tabela(sec.get("promessas de venda", []))
    txt = "\n".join(sec.get("promessas de venda", []))
    if cab is None or not prom:
        if not re.search(r"nenhuma:\s*\S.{15,}", txt, re.I):
            falhas.append("Promessas de venda sem tabela e sem 'nenhuma: <motivo>'")
    else:
        for p in prom:
            tela = norm(p.get("tela que entrega", ""))
            if tela not in nomes:
                falhas.append(f"promessa '{p.get('promessa', '?')}': tela '{tela}' não está no inventário")

    cabp, pp = tabela(sec.get("papéis e passagens", []))
    papeis = {norm(p.get("papel", "")): norm(list(p.values())[-1]) for p in pp} if cabp else {}
    perdoa = norm("\n".join(sec.get("achados", []) + sec.get("melhorias", [])))
    if "teia" in sec:
        falhas += teia_falhas(sec["teia"], papeis, perdoa)
    falhas += melhorias_falhas(sec.get("melhorias", []))
    if "achados" in sec and not "\n".join(sec["achados"]).strip():
        falhas.append("Achados vazio: escreva 'nenhum' se não há defeito")
    return falhas


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:] if argv is None else argv
    if len(a) != 1:
        print(__doc__)
        return 2
    falhas = checar(a[0])
    if falhas:
        print("BLUEPRINT REPROVADO:")
        for f in falhas:
            print(f"  - {f}")
        return 1
    print("BLUEPRINT APROVADO: o design da tela pode começar.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
