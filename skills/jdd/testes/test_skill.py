#!/usr/bin/env python3
"""Testes da skill jdd, todos pelo negativo: cada trava é vista falhando.

Rode: python testes/test_skill.py      (só biblioteca padrão; sai 1 se algo falhar)
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
SCRIPTS = os.path.join(RAIZ, "scripts")
FIX = os.path.join(AQUI, "fixtures")
APP = os.path.join(FIX, "app", "src")


def rodar(script, *args, cwd=None):
    p = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, script), *args],
                       capture_output=True, text=True, encoding="utf-8", cwd=cwd)
    return p.returncode, p.stdout + p.stderr


def mapa_de(src):
    pasta = tempfile.mkdtemp()
    cod, _ = rodar("mapa_telas.py", src, "--saida", pasta)
    with open(os.path.join(pasta, "mapa.json"), encoding="utf-8") as fh:
        return cod, json.load(fh), pasta


def copia_app():
    d = tempfile.mkdtemp()
    shutil.copytree(APP, os.path.join(d, "src"))
    return os.path.join(d, "src")


def trocar(caminho, velho, novo):
    with open(caminho, encoding="utf-8") as fh:
        t = fh.read()
    assert velho in t, f"mutante não aplicável: {velho!r} em {caminho}"
    with open(caminho, "w", encoding="utf-8") as fh:
        fh.write(t.replace(velho, novo))


class MapaTelas(unittest.TestCase):
    def test_app_de_teste_bate_com_o_esperado(self):
        cod, m, _ = mapa_de(APP)
        self.assertEqual(cod, 0)
        t = m["telas"]
        self.assertEqual(set(t), {"ListaView", "BuscaView", "DetalheView", "PerdidaView", "App/ajuda"})
        self.assertTrue(t["ListaView"]["inicial"])
        self.assertIn("DetalheView", t["BuscaView"]["saidas"])
        self.assertIn("←voltar", t["DetalheView"]["saidas"])
        self.assertIn("fechar", t["App/ajuda"]["saidas"])
        self.assertEqual(t["PerdidaView"]["entradas"], [])
        self.assertIn("vazio", t["ListaView"]["estados"])
        self.assertIn("carregando", t["BuscaView"]["estados"])

    def test_mutante_tira_clique_some_a_saida(self):
        src = copia_app()
        trocar(os.path.join(src, "busca-view.tsx"), "setView('detalhe')", "console.log('x')")
        _, m, _ = mapa_de(src)
        self.assertNotIn("DetalheView", m["telas"]["BuscaView"]["saidas"])

    def test_mutante_liga_orfa_deixa_de_ser_orfa(self):
        src = copia_app()
        trocar(os.path.join(src, "lista-view.tsx"), "if (itens.length === 0)",
               "const ir = () => setView('perdida')\n  if (itens.length === 0)")
        _, m, _ = mapa_de(src)
        self.assertNotEqual(m["telas"]["PerdidaView"]["entradas"], [])

    def test_mutante_tira_voltar_vira_beco(self):
        src = copia_app()
        trocar(os.path.join(src, "detalhe-view.tsx"), "navigateBack()", "noop()")
        _, m, _ = mapa_de(src)
        self.assertNotIn("←voltar", m["telas"]["DetalheView"]["saidas"])

    def test_saida_cabe_no_teto(self):
        _, out = rodar("mapa_telas.py", APP, "--max-linhas", "12")
        self.assertLessEqual(len(out.strip().splitlines()), 12)

    def test_pasta_sem_tela_avisa_e_nao_inventa(self):
        vazio = tempfile.mkdtemp()
        with open(os.path.join(vazio, "util.ts"), "w", encoding="utf-8") as fh:
            fh.write("export const soma = (a, b) => a + b\n")
        cod, out = rodar("mapa_telas.py", vazio)
        self.assertEqual(cod, 3)
        self.assertIn("NENHUMA TELA", out)


class MapaSemEndereco(unittest.TestCase):
    """Revisão 2, rodada 2: tela trocada só por estado deixa o voltar do navegador sair do app; o mapa não dizia."""

    def test_avisa_e_mutante_cala(self):
        _, m, _ = mapa_de(APP)
        self.assertGreaterEqual(len(m["sem_endereco"]), 2)
        d = os.path.join(tempfile.mkdtemp(), "src")
        shutil.copytree(APP, d)
        trocar(os.path.join(d, "app.tsx"), "const [view, setView] = useState('lista')",
               "const [view, setView] = useState('lista'); history.pushState({}, '', '#' + view)")
        _, m2, _ = mapa_de(d)
        self.assertEqual(m2["sem_endereco"], [])


class MapaAppsReais(unittest.TestCase):
    """Padrões tirados de apps reais (lazy + Suspense, rotas com guarda, Next), cada um com o esperado."""

    def test_lazy_suspense_e_abas(self):
        cod, m, _ = mapa_de(os.path.join(FIX, "app-lazy", "src"))
        self.assertEqual(cod, 0)
        t = m["telas"]
        # nada de ViewLoader, Play, Icon nem Header (moldura); a tela escrita ali mesmo vira AppShell:inicio
        self.assertEqual(set(t), {"OperacoesView", "EquipeView", "AgendaView", "AppShell:inicio"})
        self.assertTrue(t["OperacoesView"]["inicial"])
        for tid in t:
            self.assertIn("AppShell", t[tid]["entradas"], tid)  # setView(tab.id) resolvido pelos ids da lista
        self.assertTrue(t["EquipeView"]["arquivo"].endswith("views/equipe-view.tsx"))  # lazy aponta o arquivo real
        self.assertIn("vazio", t["EquipeView"]["estados"])

    def test_mutante_tela_some_icone_nao_vira_tela(self):
        d = tempfile.mkdtemp()
        shutil.copytree(os.path.join(FIX, "app-lazy"), os.path.join(d, "a"))
        trocar(os.path.join(d, "a", "src", "app-shell.tsx"), "<AgendaView />", "")
        _, m, _ = mapa_de(os.path.join(d, "a", "src"))
        self.assertNotIn("Play", m["telas"])
        self.assertNotIn("AgendaView", m["telas"])

    def test_rotas_com_guarda_e_app_na_raiz(self):
        cod, out = rodar("mapa_telas.py", os.path.join(FIX, "app-rotas", "src"))
        self.assertEqual(cod, 0, out)
        self.assertIn("AVISO: nada em", out)
        _, m, _ = mapa_de(os.path.join(FIX, "app-rotas", "src"))
        t = m["telas"]
        self.assertEqual(set(t), {"Login", "Painel", "Tarefas", "Ranking"})  # nada de Protected, Navigate, Suspense
        self.assertIn("AppLayout", t["Tarefas"]["entradas"])  # menu em objeto {path: '/gestao/tarefas'}
        self.assertIn("Painel", t["Login"]["saidas"])  # navigate(`/${slug}/painel`)

    def test_mutante_sem_menu_vira_mapa_suspeito(self):
        d = tempfile.mkdtemp()
        shutil.copytree(os.path.join(FIX, "app-rotas"), os.path.join(d, "r"))
        trocar(os.path.join(d, "r", "layout", "app-layout.tsx"), "path: '/gestao/tarefas'", "nome: 'x'")
        trocar(os.path.join(d, "r", "layout", "app-layout.tsx"), "path: '/ranking'", "nome: 'y'")
        cod, out = rodar("mapa_telas.py", os.path.join(d, "r"))
        self.assertEqual(cod, 4, out)
        self.assertIn("MAPA SUSPEITO", out)

    def test_rota_normalizada(self):
        # pasta de grupo do Next '(site)' some; parâmetro vira ':p' (sem pasta com parênteses aqui:
        # a catraca de nomes da oficina recusa, então a regra é testada direto)
        sys.path.insert(0, SCRIPTS)
        import mapa_telas
        self.assertEqual(mapa_telas.norm_rota("(site)/precos/"), "/precos")
        self.assertEqual(mapa_telas.norm_rota("/t/:id/painel"), "/t/:p/painel")
        self.assertEqual(mapa_telas.norm_rota("mapa/[id]"), "/mapa/:p")

    def test_next_app_router(self):
        cod, m, _ = mapa_de(os.path.join(FIX, "app-next"))
        self.assertEqual(cod, 0)
        t = m["telas"]
        self.assertEqual(set(t), {"Inicio", "Precos", "Conta", "/sobre"})  # `function Page` vale pela rota
        self.assertNotIn("env", " ".join(t["Inicio"]["entradas"]))  # `path: '/'` de cookie não é ligação
        self.assertTrue(t["Inicio"]["inicial"])
        self.assertIn("rota=/precos", t["Precos"]["gatilhos"])
        self.assertIn("Conta", t["Precos"]["saidas"])


def png(caminho, tamanho=4096):
    with open(caminho, "wb") as fh:
        fh.write(b"\x89PNG\r\n\x1a\n" + bytes(tamanho))


class Skill(unittest.TestCase):
    def test_skill_aprova(self):
        cod, out = rodar("checar_skill.py")
        self.assertEqual(cod, 0, out)

    def test_mutante_especialista_manda_rodar_script(self):
        d = os.path.join(tempfile.mkdtemp(), "skill")
        shutil.copytree(RAIZ, d, ignore=shutil.ignore_patterns("testes", "__pycache__", "kit"))
        trocar(os.path.join(d, "SKILL.md"), "Você INTERPRETA o pacote; não varre o código.",
               "Você INTERPRETA o pacote. Rode python scripts/mapa_telas.py antes.")
        p = subprocess.run([sys.executable, "-I", os.path.join(d, "scripts", "checar_skill.py")],
                           capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(p.returncode, 1, p.stdout)
        self.assertIn("manda rodar comando", p.stdout)

    def test_mutante_link_morto(self):
        d = os.path.join(tempfile.mkdtemp(), "skill")
        shutil.copytree(RAIZ, d, ignore=shutil.ignore_patterns("testes", "__pycache__", "kit"))
        trocar(os.path.join(d, "SKILL.md"), "`referencias/regras.md`", "`referencias/regras-sumiu.md`")
        p = subprocess.run([sys.executable, "-I", os.path.join(d, "scripts", "checar_skill.py")],
                           capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(p.returncode, 1, p.stdout)
        self.assertIn("link morto", p.stdout)


VANILLA = os.path.join(FIX, "app-vanilla")
REACT_CTL = os.path.join(FIX, "app-controles", "src")


def controles_de(pasta):
    d = tempfile.mkdtemp()
    cod, out = rodar("controles.py", pasta, "--saida", d)
    with open(os.path.join(d, "controles.json"), encoding="utf-8") as fh:
        return cod, json.load(fh), out


def classe(dados, arquivo, linha):
    return next(c["classe"] for c in dados["controles"] if c["arquivo"] == arquivo and c["linha"] == linha)


HASH = os.path.join(FIX, "app-hash")


class ControlesJsPuro(unittest.TestCase):
    """Revisão 2: num app de JS puro com rota por hash, 36 de 36 acusações eram falsas; em TypeScript, 29 de 29.
    Cada teste é um padrão real que o leitor não via; o mutante tira o padrão e a acusação falsa tem que voltar."""

    def setUp(self):
        self.dir = os.path.join(tempfile.mkdtemp(), "a")
        shutil.copytree(HASH, self.dir)

    def ler(self):
        return controles_de(self.dir)

    def test_padroes_reais_nao_viram_acusacao(self):
        cod, d, out = self.ler()
        esperado = {("app.js", 5): "estado",      # data-act -> ACT.limpar (despacho por nome)
                    ("app.js", 7): "campo",       # #obAv button: escolha guardada na classe, lida no salvar
                    ("app.js", 8): "estado",      # .keypad button, nunca o escutador de #obAv
                    ("app.js", 9): "mostra",      # textarea que já vem com texto
                    ("index.html", 2): "estado",  # onclick = ACT.toggleSb (referência com ponto)
                    ("index.html", 3): "navega",  # go('#/perfil'): função de 2 letras
                    ("index.html", 4): "abre",    # TypeScript: getElementById(x)!.querySelector<T>("[data-x='1']")?.addEventListener
                    ("index.html", 5): "SEM AÇÃO"}  # o defeito de verdade continua
        for (arq, ln), cls in esperado.items():
            self.assertEqual(classe(d, arq, ln), cls, f"{arq}:{ln}\n{out}")
        self.assertEqual(sorted(d["telas"]), ["inicio", "perfil"])  # rota por hash vira tela
        self.assertIn("inicio", d["telas"]["perfil"]["entradas"])

    def test_mutante_sem_ancestral_casa_errado(self):
        trocar(os.path.join(self.dir, "app.js"), "<div class=\"keypad\">", "<div class=\"teclas\">")
        _, d, _ = self.ler()
        self.assertEqual(classe(d, "app.js", 8), "SEM AÇÃO")  # sem .keypad, #obAv button não pode valer para ele

    def test_mutante_despacho_sem_metodo(self):
        trocar(os.path.join(self.dir, "app.js"), "limpar(){ $('#nome').value = ''; }", "outro(){ }")
        _, d, _ = self.ler()
        self.assertNotIn(classe(d, "app.js", 5), ("estado",))

    def test_mutante_classe_nunca_lida(self):
        trocar(os.path.join(self.dir, "app.js"), "$('#obAv button.on')", "$('#outro')")
        _, d, _ = self.ler()
        self.assertEqual(classe(d, "app.js", 7), "SÓ VISUAL")

    def test_mutante_ts_sem_escuta(self):
        trocar(os.path.join(self.dir, "dev.ts"), "?.addEventListener(\"click\"", "?.dispatchEvent(\"click\"")
        _, d, _ = self.ler()
        self.assertEqual(classe(d, "index.html", 4), "SEM AÇÃO")

    def test_acusacao_em_massa_e_leitura_suspeita(self):
        d = tempfile.mkdtemp()
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as fh:
            fh.write("<main>\n" + "".join(f'<button id="b{i}">B{i}</button>\n' for i in range(12)) + "</main>\n"
                     "<script>\n" + "".join(f"document.getElementById('b{i}').onclick = () => {{ this.classList.toggle('x'); }};\n"
                                            for i in range(6)) + "</script>\n")
        cod, out = rodar("controles.py", d)
        self.assertEqual(cod, 4, out)  # 6 SÓ VISUAL + 6 SEM AÇÃO de 12: não é app real, é leitura errada


REACT2 = os.path.join(FIX, "app-react2", "src")


class ControlesReact2(unittest.TestCase):
    """Revisão 2, rodada 2: falsos em app Next (campo de formulário por prop, <li> que embrulha botão) e
    defeitos que passavam (div clicável sem teclado, componente pronto que nenhuma tela monta)."""

    def setUp(self):
        self.dir = os.path.join(tempfile.mkdtemp(), "s")
        shutil.copytree(REACT2, self.dir)

    def test_le_certo(self):
        _, d, out = controles_de(self.dir)
        self.assertEqual(classe(d, "entrar.tsx", 7), "campo", out)  # name="email" num formulário por prop acao=
        self.assertNotIn(8, [c["linha"] for c in d["controles"] if c["arquivo"] == "entrar.tsx"])  # moldura <li>
        self.assertTrue(next(c for c in d["controles"] if c["linha"] == 11)["sem_teclado"])
        self.assertIn("SEM TECLADO (1", out)
        self.assertIn("NUNCA USADO (1", out)

    def test_mutantes(self):
        trocar(os.path.join(self.dir, "entrar.tsx"), "<Formulario acao={enviar}>", "<Formulario>")
        trocar(os.path.join(self.dir, "entrar.tsx"), "<form action={acao}>", "<form>")
        trocar(os.path.join(self.dir, "entrar.tsx"), "onClick={() => setAberto(!aberto)}>", "tabIndex={0} onKeyDown={() => setAberto(!aberto)} onClick={() => setAberto(!aberto)}>")
        trocar(os.path.join(self.dir, "app.tsx"), "return <Entrar />", "return <><Entrar /><Aviso /></>")
        _, d, out = controles_de(self.dir)
        self.assertEqual(classe(d, "entrar.tsx", 7), "SEM AÇÃO", out)  # sem quem envie, o name não salva nada
        self.assertNotIn("SEM TECLADO", out)
        self.assertNotIn("NUNCA USADO", out)


class Controles(unittest.TestCase):
    """O que cada clique faz, lido no código: reproduz o interruptor morto e a escolha de cliente repetida."""

    def test_vanilla_acha_interruptor_morto_e_escolha_repetida(self):
        cod, d, out = controles_de(VANILLA)
        self.assertEqual(cod, 0, out)
        self.assertEqual(classe(d, "index.html", 10), "SEM AÇÃO")  # <div class="tgl"> sem ninguém escutando
        self.assertEqual(classe(d, "index.html", 6), "navega")     # menu troca de tela pelo escutador único
        self.assertEqual(classe(d, "index.html", 21), "servidor")  # if (t.id === 'gerar') await gerar()
        rep = [r for r in d["repetidas"] if r["chave"] == "kitSel"]
        self.assertEqual(len(rep), 1, d["repetidas"])
        self.assertEqual({l["regiao"].split("@")[0] for l in rep[0]["lugares"]}, {"menu", "v-motion"})

    def test_falsos_positivos_medidos_em_app_real_nao_voltam(self):
        """Cada caso veio de um app real lido às cegas: nenhum é defeito; o mutante prova que a regra morde."""
        falsos = os.path.join(AQUI, "fixtures", "app-falsos")
        cod, d, out = controles_de(falsos)
        esperado = {("index.html", 6): "tela", ("index.html", 7): "tela", ("index.html", 8): "campo",
                    ("index.html", 9): "estado", ("src/painel.tsx", 8): "repassa", ("src/painel.tsx", 17): "gatilho",
                    ("src/painel.tsx", 23): "biblioteca", ("src/painel.tsx", 24): "componente"}
        for (arq, lin), cl in esperado.items():
            self.assertEqual(classe(d, arq, lin), cl, (arq, lin))
        self.assertNotIn(5, [c["linha"] for c in d["controles"] if c["arquivo"] == "index.html"])  # botão no comentário
        tmp = os.path.join(tempfile.mkdtemp(), "f")
        shutil.copytree(falsos, tmp)
        trocar(os.path.join(tmp, "index.html"), "<form><input id=\"nome\" name=\"nome\"></form>", "<input id=\"nome\" name=\"nome\">")
        trocar(os.path.join(tmp, "src", "painel.tsx"), "<a href=\"/perfil\"><button aria-label=\"Abrir perfil\">ir</button></a>",
               "<button aria-label=\"Abrir perfil\">ir</button>")
        _, m, _ = controles_de(tmp)
        self.assertEqual(classe(m, "index.html", 8), "SEM AÇÃO")
        self.assertEqual(classe(m, "src/painel.tsx", 22), "SEM AÇÃO")

    def test_mutante_liga_o_interruptor(self):
        d = os.path.join(tempfile.mkdtemp(), "v")
        shutil.copytree(VANILLA, d)
        trocar(os.path.join(d, "js", "core.js"), "let cliSel = '*',", "let auto = true, cliSel = '*',")
        trocar(os.path.join(d, "js", "eventos.js"), "  if (t.id === 'gerar')",
               "  if (t.classList.contains('tgl')) auto = !auto;\n  if (t.id === 'gerar')")
        _, dados, _ = controles_de(d)
        self.assertEqual(classe(dados, "index.html", 10), "estado")

    def test_mutante_tira_a_lista_do_motion_some_a_repetida(self):
        d = os.path.join(tempfile.mkdtemp(), "v")
        shutil.copytree(VANILLA, d)
        trocar(os.path.join(d, "js", "motion.js"),
               "marcas.map(k => `<button class=\"opt\" data-kit=\"${k.id}\">${k.nome}</button>`).join('')", "'para ' + kitSel")
        _, dados, _ = controles_de(d)
        self.assertEqual([r for r in dados["repetidas"] if r["chave"] == "kitSel"], [])

    def test_tracar_da_a_cadeia_ate_o_efeito(self):
        cod, out = rodar("controles.py", VANILLA, "--tracar", "#gerar")
        self.assertEqual(cod, 0, out)
        self.assertIn("EVIDÊNCIA: index.html:21 → js/eventos.js:7 → js/motion.js:6", out)

    def test_react_separa_defeito_de_repasse(self):
        _, d, out = controles_de(REACT_CTL)
        esperado = {13: "estado", 14: "estado", 15: "repassa", 16: "estado", 17: "SEM AÇÃO",
                    18: "desligado", 19: "VAZIO", 20: "barreira"}
        for linha, cls in esperado.items():
            self.assertEqual(classe(d, "ajustes.tsx", linha), cls, f"ajustes.tsx:{linha}\n{out}")
        self.assertEqual(classe(d, "button.tsx", 5), "repassa")  # <button {...props}> é do pai, não defeito
        self.assertEqual(classe(d, "medidor.tsx", 4), "repassa")

    def test_mutante_vazio_ganha_acao(self):
        d = os.path.join(tempfile.mkdtemp(), "r")
        shutil.copytree(os.path.dirname(REACT_CTL), d)
        trocar(os.path.join(d, "src", "ajustes.tsx"), "onClick={() => {}}", "onClick={() => setModo('medidor')}")
        _, dados, _ = controles_de(os.path.join(d, "src"))
        self.assertEqual(classe(dados, "ajustes.tsx", 19), "estado")

    def test_sem_o_codigo_dos_cliques_avisa_leitura_suspeita(self):
        d = tempfile.mkdtemp()
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as fh:
            fh.write("<main>\n" + "".join(f'<button id="b{i}">B{i}</button>\n' for i in range(12)) + "</main>\n")
        cod, out = rodar("controles.py", d)
        self.assertEqual(cod, 4, out)
        self.assertIn("LEITURA SUSPEITA", out)


class Rodada4(unittest.TestCase):
    """Ataques da revisão 4 que não cabem nos relatórios-modelo."""

    def setUp(self):
        self.d = tempfile.mkdtemp()

    def escrever(self, rel, txt):
        p = os.path.join(self.d, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(txt)


    def test_html_compilado_sai_com_alarme(self):
        # relay-site: export do Next virou 102 SEM AÇÃO calados
        self.escrever("index.html", "<html><script src=\"/_next/static/chunks/a.js\"></script>"
                      + "".join(f"<button id='b{i}'>x</button>" for i in range(12)) + "</html>")
        cod, out = rodar("controles.py", self.d)
        self.assertEqual(cod, 4, out)
        self.assertIn("APP COMPILADO", out)

    def teclado(self, corpo):
        self.escrever("src/A.tsx", "export function A({ fechar }) {\n" + corpo + "\n}\n")
        sys.path.insert(0, SCRIPTS)
        import controles
        lt = controles.Leitor(self.d)
        lt.analisar()
        return [c for c in lt.controles if c.get("sem_teclado")]

    def test_div_com_tres_niveis_de_chave_e_lido(self):
        # portfolio: onClick={() => abrir({ alt: `${t}` })} fazia o div sumir e o SEM TECLADO passar
        st = self.teclado("  return <div className=\"x\" onClick={() => abrir({ alt: `${t.a}` })}>oi</div>")
        self.assertEqual(len(st), 1)

    def test_fundo_que_o_esc_fecha_nao_e_sem_teclado(self):
        st = self.teclado("  useEffect(() => { const h = e => { if (e.key === 'Escape') fechar(); };\n"
                          "    window.addEventListener('keydown', h) }, []);\n"
                          "  return <div className=\"fundo\" onClick={fechar}>oi</div>")
        self.assertEqual(st, [])

    def test_crase_em_comentario_nao_desloca_template(self):
        sys.path.insert(0, SCRIPTS)
        import controles
        txt = "// use `x`\nconst a = 1; // `\nel.innerHTML = `<button>${f(`y`)}</button>`;\n"
        self.assertTrue(controles.Leitor.dentro_de_template(txt, txt.index("<button>")))
        self.assertFalse(controles.Leitor.dentro_de_template(txt, txt.index("const a")))


class Rodada5(unittest.TestCase):
    """Ponto cego dito em voz alta (revisão 5)."""

    def nativo(self):
        d = tempfile.mkdtemp()
        os.makedirs(os.path.join(d, "app", "src"))
        os.makedirs(os.path.join(d, "app", "assets"))
        with open(os.path.join(d, "app", "src", "Main.kt"), "w", encoding="utf-8") as fh:
            fh.write("class Main\n")
        with open(os.path.join(d, "app", "assets", "widget.html"), "w", encoding="utf-8") as fh:
            fh.write("<html><body id=\"tela-captura\">\n<button id=\"fechar\">x</button>\n<button id=\"salvar\">Salvar</button>\n"
                     "<canvas id=\"c\"></canvas>\n<script>\nconst $ = id => document.getElementById(id)\n"
                     "const g = $('c').getContext('2d')\n$('fechar').onclick = () => fechar()\n"
                     "$('salvar').onclick = () => {\n  localStorage.setItem('n', '1')\n}\n"
                     "function fechar() { window.close() }\n</script></body></html>\n")
        return d


    def test_ponto_cego_nativo_e_canvas_avisa(self):
        cod, out = rodar("controles.py", self.nativo())
        self.assertIn("APP NATIVO (Kotlin 1", out)
        self.assertIn("PONTO CEGO, CANVAS", out)


BATERIA = os.path.join(AQUI, "bateria")
TESTE_TGL = ("(async () => { const t = document.querySelector('.tgl'); const antes = document.body.innerHTML;"
             " t.click(); await new Promise(r => setTimeout(r, 100));"
             " return document.body.innerHTML === antes ? 'FALHOU: o interruptor de Notificações não muda nada'"
             " : 'PASSOU'; })()")


def auditar_em(pasta):
    sys.path.insert(0, SCRIPTS)
    import auditar
    return auditar.auditar(pasta)


def copia_bateria(app):
    d = tempfile.mkdtemp()
    shutil.copytree(os.path.join(BATERIA, app), os.path.join(d, app))
    return os.path.join(d, app)


class Bateria4(unittest.TestCase):
    """4.0: a nota sai da bateria com gabarito; só acusa o certo; o portão roda o teste de jornada."""

    def test_meta_da_bateria(self):
        cod, out = rodar("medir.py")
        self.assertEqual(cod, 0, out)
        self.assertIn("0 acusações falsas", out)

    def test_conserto_some_a_acusacao(self):   # mutante: ligar o interruptor tira o SEM AÇÃO
        app = copia_bateria("h1-biblioteca")
        self.assertTrue(any(a["classe"] == "SEM AÇÃO" for a in auditar_em(app)["acusa"]))
        trocar(os.path.join(app, "js", "app.js"), "$('#exportar')", "$('.tgl').onclick = () => fetch('/api/aviso');\n$('#exportar')")
        self.assertFalse(any(a["classe"] == "SEM AÇÃO" for a in auditar_em(app)["acusa"]))

    def test_voltar_que_guarda_o_filtro_nao_e_acusado(self):
        app = copia_bateria("r2-loja")
        self.assertTrue(any(a["classe"] == "VOLTAR PERDE" for a in auditar_em(app)["acusa"]))
        trocar(os.path.join(app, "src", "produto.tsx"), "setFiltro(''); ", "")
        self.assertFalse(any(a["classe"] == "VOLTAR PERDE" for a in auditar_em(app)["acusa"]))

    def test_orfa_ganha_entrada(self):
        app = copia_bateria("h1-biblioteca")
        self.assertTrue(any(a["classe"] == "ÓRFÃ" for a in auditar_em(app)["acusa"]))
        trocar(os.path.join(app, "index.html"), 'data-v="emprestimos">Empréstimos</button>',
               'data-v="emprestimos">Empréstimos</button><button class="nav" data-v="historico">Histórico</button>')
        self.assertFalse(any(a["classe"] == "ÓRFÃ" for a in auditar_em(app)["acusa"]))

    def test_suspeita_vai_para_conferir_nunca_acusa(self):
        r = auditar_em(os.path.join(BATERIA, "r2-loja"))
        self.assertTrue(any(c["classe"] == "CAMPO NINGUÉM LÊ" for c in r["conferir"]))
        self.assertFalse(any(a["classe"] == "CAMPO NINGUÉM LÊ" for a in r["acusa"]))

    def portao(self, teste_js, onde="index.html:8", extra=""):
        d = tempfile.mkdtemp()
        with open(os.path.join(d, "t.js"), "w", encoding="utf-8") as fh:
            fh.write(teste_js)
        rel = os.path.join(d, "r.md")
        with open(rel, "w", encoding="utf-8") as fh:
            fh.write("\n".join([
                "# Auditoria", "Código: h1-biblioteca", "", "## Inventário", "| tela | chega de | vai para | ação principal |",
                "|---|---|---|---|", "| v-acervo | INICIAL | v-emprestimos | escolher livro |", "", "## Achados",
                "| # | tela | classe | gravidade | onde | teste | correção |", "|---|---|---|---|---|---|---|",
                f"| 1 | menu | SEM AÇÃO | atrapalha | {onde} | t.js | ligar o interruptor |", extra, "## Melhorias",
                "nenhuma: o fluxo de teste já é o mais curto possível", "", "## A conferir", "- nenhum", ""]))
        return rodar("checar_jornada.py", rel, "--codigo", os.path.join(BATERIA, "h1-biblioteca"))

    def test_portao_aprova_teste_que_falha_no_app(self):
        cod, out = self.portao(TESTE_TGL)
        self.assertEqual(cod, 0, out)

    def test_portao_reprova_teste_que_passa(self):   # o defeito não está no app: sem falha, sem prova
        cod, out = self.portao(TESTE_TGL.replace("=== antes", "!== antes"))
        self.assertEqual(cod, 1, out)
        self.assertIn("não falha no app", out)

    def test_portao_reprova_teste_que_quebra(self):
        cod, out = self.portao("(() => { throw new Error('x') })()")
        self.assertEqual(cod, 1, out)
        self.assertIn("não rodou", out)

    def test_portao_reprova_linha_alem_do_fim_e_seis_achados(self):
        linhas = "\n".join(f"| {i} | menu | SEM AÇÃO | atrapalha | index.html:8 | t.js | x |" for i in range(2, 7))
        cod, out = self.portao(TESTE_TGL, onde="index.html:999", extra=linhas)
        self.assertIn("não tem a linha 999", out)
        self.assertIn("6 achados", out)


class Blueprint(unittest.TestCase):
    EXEMPLO = os.path.join(RAIZ, "modelos", "JORNADA.exemplo.md")

    def mutante(self, velho, novo):
        d = tempfile.mkdtemp()
        dest = os.path.join(d, "JORNADA.md")
        shutil.copy(self.EXEMPLO, dest)
        trocar(dest, velho, novo)
        return rodar("checar_blueprint.py", dest)

    def test_exemplo_aprova(self):
        cod, out = rodar("checar_blueprint.py", self.EXEMPLO)
        self.assertEqual(cod, 0, out)

    def test_modelo_vazio_reprova(self):
        cod, out = rodar("checar_blueprint.py", os.path.join(RAIZ, "modelos", "JORNADA.md"))
        self.assertEqual(cod, 1, out)

    def test_mutante_sem_frase_de_trabalho(self):
        cod, out = self.mutante("Frase: Quando comprei sementes e não sei o que plantar agora, quero um calendário do meu clima, para colher sem perder a safra.", "Frase: ajudar a plantar.")
        self.assertEqual(cod, 1, out)
        self.assertIn("frase", out)

    def test_mutante_sem_passos_do_momento_de_valor(self):
        cod, out = self.mutante(" · passos até ele: 2", "")
        self.assertEqual(cod, 1, out)
        self.assertIn("Momento de valor", out)

    def test_mutante_tela_sem_estado_de_erro(self):
        cod, out = self.mutante("pela metade: só alguns meses, avisa; erro: explica e guarda o bairro;", "pela metade: só alguns meses, avisa;")
        self.assertEqual(cod, 1, out)
        self.assertIn("sem a situação 'erro'", out)

    def test_mutante_sem_pico(self):
        cod, out = self.mutante("Pico: primeiro valor", "Pico: ")
        self.assertEqual(cod, 1, out)
        self.assertIn("Pico", out)

    def test_mutante_sem_fim_de_fluxo(self):
        cod, out = self.mutante("Fim de cada fluxo: confirma o que foi feito e sugere a próxima planta do calendário.", "Fim de cada fluxo: ")
        self.assertEqual(cod, 1, out)
        self.assertIn("Fim de cada fluxo", out)

    def test_mutante_etapa_sem_bastidor(self):
        cod, out = self.mutante("| sai | resumo da colheita | arquiva o canteiro e guarda o histórico |" + chr(10), "")
        self.assertEqual(cod, 1, out)
        self.assertIn("sem linha de bastidor", out)

    def test_mutante_tela_solta(self):
        cod, out = self.mutante("| Lembretes | Canteiro | Canteiro |", "| Lembretes |  | Canteiro |")
        self.assertEqual(cod, 1, out)
        self.assertIn("tela solta", out)

    def test_mutante_promessa_sem_tela(self):
        cod, out = self.mutante('| "Lembretes na hora certa" | Lembretes |', '| "Lembretes na hora certa" | Alarmes |')
        self.assertEqual(cod, 1, out)
        self.assertIn("não está no inventário", out)

    def test_mutante_melhorias_vazia(self):
        d = tempfile.mkdtemp()
        dest = os.path.join(d, "JORNADA.md")
        with open(self.EXEMPLO, encoding="utf-8") as fh:
            t = fh.read()
        i, j = t.index("## Melhorias"), t.index("## Achados")
        with open(dest, "w", encoding="utf-8") as fh:
            fh.write(t[:i] + "## Melhorias" + chr(10)*2 + t[j:])
        cod, out = rodar("checar_blueprint.py", dest)
        self.assertEqual(cod, 1, out)
        self.assertIn("Melhorias", out)
        with open(dest, "w", encoding="utf-8") as fh:
            fh.write(t[:i] + "## Melhorias" + chr(10) + "nenhuma: fluxo já mínimo, sem objeto duplicado" + chr(10)*2 + t[j:])
        self.assertEqual(rodar("checar_blueprint.py", dest)[0], 0)

    def test_relatorio_sem_melhorias_reprova_no_portao(self):
        d = tempfile.mkdtemp()
        rel = os.path.join(d, "r.md")
        with open(rel, "w", encoding="utf-8") as fh:
            fh.write(chr(10).join(["# R", "Código: x", "", "## Inventário", "| tela | chega de | vai para | ação principal |",
                                   "|---|---|---|---|", "| a | INICIAL | b | c |", "", "## Achados", "nenhum", "",
                                   "## A conferir", "- nenhum", ""]))
        cod, out = rodar("checar_jornada.py", rel, "--codigo", d)
        self.assertEqual(cod, 1, out)
        self.assertIn("Melhorias", out)


class RegrasNovas(unittest.TestCase):
    """R04, R07, R08, R09, R13, R14 e pico tardio: cada uma com mutante (FAIL) e caso que passa."""
    EXEMPLO = os.path.join(RAIZ, "modelos", "JORNADA.exemplo.md")

    def audita(self, codigo):
        d = tempfile.mkdtemp()
        with open(os.path.join(d, "lista.tsx"), "w", encoding="utf-8") as fh:
            fh.write(codigo)
        sys.path.insert(0, SCRIPTS)
        import auditar
        r = auditar.auditar(d)
        return ({x["classe"] for x in r["acusa"]}, {x["classe"] for x in r["conferir"]})

    def bp(self, velho, novo):
        d = tempfile.mkdtemp()
        dest = os.path.join(d, "JORNADA.md")
        shutil.copy(self.EXEMPLO, dest)
        trocar(dest, velho, novo)
        return rodar("checar_blueprint.py", dest)

    # R18: caminho infeliz (cada classe: mutante acusa em A CONFERIR, versão corrigida passa)
    def test_r18_data_sem_error_vai_para_conferir(self):
        _, conf = self.audita("export async function f(sbClient){ const { data } = await sbClient.from('profiles').select('*'); return data }")
        self.assertIn("ERRO DESCARTADO", conf)

    def test_r18_error_tratado_passa(self):
        _, conf = self.audita("export async function f(sbClient){ const { data, error } = await sbClient.from('profiles').select('*'); if (error) throw error; return data }")
        self.assertNotIn("ERRO DESCARTADO", conf)

    def test_r18_gate_sem_is_error_vai_para_conferir(self):
        _, conf = self.audita("export function useGate(){ const q = useQuery({}); if (q.isLoading) return { loading: true }; return { blocked: !q.data } }")
        self.assertIn("GATE SEM ESTADO DE ERRO", conf)

    def test_r18_gate_com_is_error_passa(self):
        _, conf = self.audita("export function useGate(){ const q = useQuery({}); if (q.isLoading) return { loading: true }; if (q.isError) return { failed: true }; return { blocked: !q.data } }")
        self.assertNotIn("GATE SEM ESTADO DE ERRO", conf)

    def test_r18_trava_que_so_zera_uma_vez_vai_para_conferir(self):
        _, conf = self.audita("export function A(){ const semPerfilRef = useRef(false); useEffect(() => { semPerfilRef.current = false }, [slug]); function on(){ if (semPerfilRef.current) return; semPerfilRef.current = true } return null }")
        self.assertIn("TRAVA PRESA", conf)

    def test_r18_atalho_de_teste_sem_dev_vai_para_conferir(self):
        _, conf = self.audita("export function L(){ const login = email === 'quicktest' ? 'quicktest@acme.demo' : email; return null }")
        self.assertIn("ATALHO DE TESTE", conf)

    def test_r18_atalho_de_teste_com_dev_passa(self):
        _, conf = self.audita("export function L(){ const login = import.meta.env.DEV && email === 'quicktest' ? 'quicktest@acme.demo' : email; return null }")
        self.assertNotIn("ATALHO DE TESTE", conf)

    # R07: código
    def test_r07_catch_vazio_acusa(self):
        acusa, _ = self.audita("export function A(){ async function s(){ try { await api() } catch (e) {} } return <button onClick={s}>Salvar</button> }")
        self.assertIn("ERRO ENGOLIDO", acusa)

    def test_r07_catch_que_avisa_passa(self):
        acusa, conf = self.audita("export function A(){ async function s(){ try { await api() } catch (e) { setErro('Não salvou, tente de novo') } } return <button onClick={s}>Salvar</button> }")
        self.assertNotIn("ERRO ENGOLIDO", acusa)
        self.assertNotIn("ERRO SÓ NO CONSOLE", conf)

    def test_r07_so_console_vai_para_conferir(self):
        acusa, conf = self.audita("export function A(){ async function s(){ try { await api() } catch (e) { console.error(e) } } return <button onClick={s}>Salvar</button> }")
        self.assertIn("ERRO SÓ NO CONSOLE", conf)
        self.assertNotIn("ERRO SÓ NO CONSOLE", acusa)

    # R08: código
    def test_r08_sucesso_antes_do_await_confere(self):
        nl = chr(10)
        _, conf = self.audita(nl.join(["async function s(){", "  toast('Salvo com sucesso')", "  await api()", "}",
                                       "export const A = () => <button onClick={s}>Salvar</button>"]))
        self.assertIn("SUCESSO ANTES DA RESPOSTA", conf)

    def test_r08_sucesso_depois_do_await_passa(self):
        nl = chr(10)
        _, conf = self.audita(nl.join(["async function s(){", "  await api()", "  toast('Salvo com sucesso')", "}",
                                       "export const A = () => <button onClick={s}>Salvar</button>"]))
        self.assertNotIn("SUCESSO ANTES DA RESPOSTA", conf)

    # R04: código
    def test_r04_dois_primarios_confere(self):
        _, conf = self.audita('export const A = () => <div><button className="btn-primary" onClick={a}>Um</button><button className="btn-primary" onClick={b}>Dois</button></div>')
        self.assertIn("AÇÃO PRINCIPAL DUPLA", conf)

    def test_r04_um_primario_passa(self):
        _, conf = self.audita('export const A = () => <div><button className="btn-primary" onClick={a}>Um</button><button onClick={b}>Dois</button></div>')
        self.assertNotIn("AÇÃO PRINCIPAL DUPLA", conf)

    # R09: código
    def test_r09_rotas_sem_curinga_confere(self):
        _, conf = self.audita('export const A = () => <Routes><Route path="/a" element={<X/>}/></Routes>')
        self.assertIn("ENTRADA DIRETA", conf)

    def test_r09_rota_curinga_passa(self):
        _, conf = self.audita('export const A = () => <Routes><Route path="/a" element={<X/>}/><Route path="*" element={<Y/>}/></Routes>')
        self.assertNotIn("ENTRADA DIRETA", conf)

    # R13: código
    def test_r13_remover_sem_confirmar_confere(self):
        _, conf = self.audita("export const A = () => <button onClick={() => setItens([])}>Remover tudo</button>")
        self.assertIn("DESTRUTIVO SEM VOLTA", conf)

    def test_r13_com_desfazer_passa(self):
        _, conf = self.audita("export const A = () => <div><button onClick={() => setItens([])}>Remover tudo</button><button onClick={desfazer}>Desfazer</button></div>")
        self.assertNotIn("DESTRUTIVO SEM VOLTA", conf)

    # blueprint
    def test_r04_blueprint_duas_acoes(self):
        cod, out = self.bp("| Plantar |", "| Plantar e regar |")
        self.assertEqual(cod, 1, out)
        self.assertIn("R04", out)

    def test_r07_blueprint_erro_sem_saida(self):
        cod, out = self.bp("erro: sem rede, tenta de novo;", "erro: deu problema;")
        self.assertEqual(cod, 1, out)
        self.assertIn("R07", out)

    def test_r08_blueprint_carregando_mente(self):
        cod, out = self.bp("carregando: esqueleto; pela metade: sem bairro", "carregando: salvo com sucesso; pela metade: sem bairro")
        self.assertEqual(cod, 1, out)
        self.assertIn("R08", out)

    def test_r09_blueprint_entrada_direta_sem_resposta(self):
        cod, out = self.bp("| Planta | abre direto; se foi removida, avisa e leva ao Canteiro |", "| Planta | tanto faz |")
        self.assertEqual(cod, 1, out)
        self.assertIn("R09", out)

    def test_r13_blueprint_destrutivo_sem_volta(self):
        cod, out = self.bp("remover pede confirmar e oferece desfazer |", "remover direto |")
        self.assertEqual(cod, 1, out)
        self.assertIn("R13", out)

    def test_r14_blueprint_voltar_sem_resposta(self):
        cod, out = self.bp("| devolve a aba e a posição da lista |", "| volta |")
        self.assertEqual(cod, 1, out)
        self.assertIn("R14", out)

    def test_regras_por_tela_ausente_reprova(self):
        d = tempfile.mkdtemp()
        dest = os.path.join(d, "JORNADA.md")
        with open(self.EXEMPLO, encoding="utf-8") as fh:
            t = fh.read()
        i, j = t.index("## Regras por tela"), t.index("## Bastidor")
        with open(dest, "w", encoding="utf-8") as fh:
            fh.write(t[:i] + t[j:])
        cod, out = rodar("checar_blueprint.py", dest)
        self.assertEqual(cod, 1, out)
        self.assertIn("Regras por tela", out)

    def test_pico_na_ultima_etapa_reprova(self):
        cod, out = self.bp("Pico: primeiro valor", "Pico: sai")
        self.assertEqual(cod, 1, out)
        self.assertIn("pico tardio", out)

    def test_pico_depois_do_valor_reprova(self):
        cod, out = self.bp("Pico: primeiro valor", "Pico: hábito")
        self.assertEqual(cod, 1, out)
        self.assertIn("pico tardio", out)

    def test_pico_no_valor_passa(self):
        cod, out = rodar("checar_blueprint.py", self.EXEMPLO)
        self.assertEqual(cod, 0, out)


class Teia(unittest.TestCase):
    """Teia: um mutante por tipo de vão, mais o vão declarado que passa."""
    EXEMPLO = os.path.join(RAIZ, "modelos", "JORNADA.exemplo.md")

    def bp(self, *pares):
        d = tempfile.mkdtemp()
        dest = os.path.join(d, "JORNADA.md")
        shutil.copy(self.EXEMPLO, dest)
        for velho, novo in pares:
            trocar(dest, velho, novo)
        return rodar("checar_blueprint.py", dest)

    def tira(self, linha):
        return (linha + chr(10), "")

    def test_vao_promessa_sem_tela(self):
        cod, out = self.bp(("| Lembretes na hora certa | leva a | Lembretes |", "| Lembretes na hora certa | leva a | Serviço de lembretes |"))
        self.assertEqual(cod, 1, out)
        self.assertIn("promessa 'Lembretes na hora certa' sem tela", out)

    def test_vao_tela_sem_servico(self):
        cod, out = self.bp(self.tira("| Lembretes | usa | Serviço de lembretes |"))
        self.assertEqual(cod, 1, out)
        self.assertIn("tela 'Lembretes' sem serviço", out)

    def test_vao_dado_gravado_que_ninguem_le(self):
        cod, out = self.bp(self.tira("| Calendário | lê | Registro de colheita |"))
        self.assertEqual(cod, 1, out)
        self.assertIn("é gravado e ninguém lê", out)

    def test_vao_regra_sem_tela(self):
        cod, out = self.bp(self.tira("| Calendário | avisa | Plantio só na janela do clima |"))
        self.assertEqual(cod, 1, out)
        self.assertIn("regra de negócio 'Plantio só na janela do clima'", out)

    def test_vao_papel_sem_passagem(self):
        cod, out = self.bp(self.tira("| Jardineiro | leva a | Convidado |"))
        self.assertEqual(cod, 1, out)
        self.assertIn("papel 'Jardineiro' sem passagem", out)

    def test_vao_no_sem_fio(self):
        cod, out = self.bp(("| Registro de colheita | dado | software |", "| Registro de colheita | dado | software |" + chr(10) + "| Órfão | dado | software |"))
        self.assertEqual(cod, 1, out)
        self.assertIn("nó 'Órfão' sem fio", out)

    def test_vao_fio_para_no_inexistente(self):
        cod, out = self.bp(("| Início | leva a | Calendário |", "| Início | leva a | Calendário |" + chr(10) + "| Início | leva a | Fantasma |"))
        self.assertEqual(cod, 1, out)
        self.assertIn("'fantasma' não é nó da Teia", out)

    def test_vao_declarado_em_achados_passa(self):
        cod, out = self.bp(self.tira("| Calendário | lê | Registro de colheita |"),
                           ("## Achados" + chr(10) + "nenhum", "## Achados" + chr(10) + "Registro de colheita: ninguém lê ainda, entra na próxima versão"))
        self.assertEqual(cod, 0, out)

    def test_sem_teia_reprova(self):
        d = tempfile.mkdtemp()
        dest = os.path.join(d, "JORNADA.md")
        with open(self.EXEMPLO, encoding="utf-8") as fh:
            t = fh.read()
        i, j = t.index("## Teia"), t.index("## Promessas de venda")
        with open(dest, "w", encoding="utf-8") as fh:
            fh.write(t[:i] + t[j:])
        cod, out = rodar("checar_blueprint.py", dest)
        self.assertEqual(cod, 1, out)
        self.assertIn("Teia", out)

    def test_mapa_teia_emite_fios_do_codigo(self):
        cod, out = rodar("mapa_telas.py", APP, "--teia")
        self.assertEqual(cod, 0, out)
        self.assertIn("| de | fio | para |", out)
        self.assertIn("| BuscaView | leva a | DetalheView |", out)

    def test_mapa_teia_ve_tabela_e_servico(self):
        d = tempfile.mkdtemp()
        with open(os.path.join(d, "app.tsx"), "w", encoding="utf-8") as fh:
            fh.write(chr(10).join(["export function App(){ const [view,setView]=useState('a'); return <div>{view === 'a' && <ListaView/>}{view === 'b' && <FimView/>}</div> }",
                                   "function ListaView(){ supabase.from('tarefas').select(); return <button onClick={()=>setView('b')}>ir</button> }",
                                   "function FimView(){ return <p>fim</p> }"]))
        cod, out = rodar("mapa_telas.py", d, "--teia")
        self.assertEqual(cod, 0, out)
        self.assertIn("| ListaView | usa | tarefas |", out)


class CodigoCompilado(unittest.TestCase):
    """Bundle minificado, pasta assets, nome com hash e linha longa não são código do app: zero acusação."""

    def acusa(self, arquivos):
        d = tempfile.mkdtemp()
        for rel, txt in arquivos.items():
            os.makedirs(os.path.dirname(os.path.join(d, rel)), exist_ok=True)
            with open(os.path.join(d, rel), "w", encoding="utf-8") as fh:
                fh.write(txt)
        sys.path.insert(0, SCRIPTS)
        import auditar
        return auditar.auditar(d)["acusa"]

    RUIM = "try{a()}catch(e){}"

    TELA = "export const A=()=> <button onClick={()=>{try{a()}catch(e){}}}>salvar</button>" + chr(10)

    def test_app_proprio_com_catch_vazio_acusa(self):
        self.assertTrue([x for x in self.acusa({"src/a.jsx": self.TELA}) if x["classe"] == "ERRO ENGOLIDO"])

    def test_catch_sem_tela_vai_para_conferir(self):  # caso real: hooks/useEsteira.ts
        self.assertEqual(self.acusa({"src/hooks/use.js": self.RUIM + chr(10)}), [])

    def tudo(self, arquivos):
        d = tempfile.mkdtemp()
        for rel, txt in arquivos.items():
            os.makedirs(os.path.dirname(os.path.join(d, rel)), exist_ok=True)
            with open(os.path.join(d, rel), "w", encoding="utf-8") as fh:
                fh.write(txt)
        sys.path.insert(0, SCRIPTS)
        import auditar
        r = auditar.auditar(d)
        return [x["classe"] for x in r["acusa"] + r["conferir"]]

    def test_catch_no_servidor_e_script_some(self):  # caso real: supabase/functions, scripts/*.mjs
        for rel in ("supabase/functions/x/index.ts", "scripts/v.mjs", "server/a.js"):
            self.assertNotIn("ERRO ENGOLIDO", self.tudo({rel: self.RUIM + chr(10)}), rel)
        self.assertIn("ERRO ENGOLIDO", self.tudo({"src/hooks/v.js": self.RUIM + chr(10)}))  # controle: fora do servidor aparece

    def test_catch_comentado_nao_acusa(self):  # caso real: OnboardingWizard.tsx:89
        t = "export const A=()=> <button onClick={()=>{try{a()}catch{ // best-effort\n}}}>ir</button>" + chr(10)
        self.assertEqual([x for x in self.acusa({"src/a.jsx": t}) if x["classe"] == "ERRO ENGOLIDO"], [])

    def test_catch_de_limpeza_some(self):  # try{a.cancel()}catch{} de animação
        self.assertNotIn("ERRO ENGOLIDO", self.tudo({"src/a.js": "try{ anim.cancel(); }catch(e){}" + chr(10)}))
        self.assertIn("ERRO ENGOLIDO", self.tudo({"src/a.js": "try{ anim.salvar(); }catch(e){}" + chr(10)}))  # controle

    def test_botao_de_amostra_nao_acusa(self):  # prévia de tema com botão marcado como mock
        t = 'export const P=()=> <div><button data-raw-button="theme preview mock">Comprar</button></div>' + chr(10)
        self.assertEqual([x for x in self.acusa({"src/p.jsx": t}) if x["classe"] == "SEM AÇÃO"], [])

    def test_mesmo_nome_de_funcao_em_dois_arquivos_acha_a_de_cada_um(self):  # caso real: handleSubmit
        d = tempfile.mkdtemp()
        for n in ("a", "b"):
            with open(os.path.join(d, n + ".js"), "w", encoding="utf-8") as fh:
                fh.write("function enviar(){ ir('%s') }\n" % n)
        sys.path.insert(0, SCRIPTS)
        import controles
        lt = controles.Leitor(d)
        lt.analisar()
        self.assertEqual(lt.achar_funcao("enviar", "a.js")[0], "a.js")
        self.assertEqual(lt.achar_funcao("enviar", "b.js")[0], "b.js")

    def test_mensagem_de_erro_nao_e_opcao(self):  # caso real: setError('Informe o nome')
        def app(a, b):
            return {"src/app.tsx": "import { useState } from 'react'\nimport { Ajustes } from './ajustes'\nexport function App() {\n"
                                   "  const [view, setView] = useState('a')\n  const [tema, setTema] = useState(null)\n  return (<div>\n"
                                   f"        <button onClick={{() => setTema('{a}')}}>A</button>\n        <button onClick={{() => setTema('{b}')}}>B</button>\n"
                                   "        <button onClick={() => setView('ajustes')}>Ajustes</button>\n"
                                   "      {view === 'ajustes' && <Ajustes tema={tema} setTema={setTema} />}\n  </div>)\n}\n",
                    "src/ajustes.tsx": "export function Ajustes({ tema, setTema }) {\n  return (<div>\n"
                                       f"      <button onClick={{() => setTema('{a}')}}>A</button>\n      <button onClick={{() => setTema('{b}')}}>B</button>\n  </div>)\n}}\n"}
        self.assertIn("REPETIDA", self.tudo(app("claro", "escuro")))  # controle: opção curta repetida acusa
        self.assertNotIn("REPETIDA", self.tudo(app("Informe o nome", "Senha curta")))

    def test_bundle_em_assets_nao_acusa(self):
        self.assertEqual(self.acusa({"public/assets/app.js": self.RUIM + chr(10)}), [])

    def test_nome_com_hash_nao_acusa(self):
        self.assertEqual(self.acusa({"public/whiteboard/index-C1VmVu5y.js": self.RUIM + chr(10)}), [])

    def test_linha_minificada_nao_acusa(self):
        self.assertEqual(self.acusa({"src/b.js": self.RUIM + ";var x=1;" * 80 + chr(10)}), [])


class OrfaIncerta(unittest.TestCase):
    """ÓRFÃ só ACUSA o certo: rota citada fora, rota de dev e estado de dado vão para A CONFERIR."""

    def audita(self, arquivos):
        d = tempfile.mkdtemp()
        for rel, txt in arquivos.items():
            os.makedirs(os.path.dirname(os.path.join(d, rel)), exist_ok=True)
            with open(os.path.join(d, rel), "w", encoding="utf-8") as fh:
                fh.write(txt)
        sys.path.insert(0, SCRIPTS)
        import auditar
        r = auditar.auditar(d)
        return ({x["texto"].split(":")[0] for x in r["acusa"] if x["classe"] == "ÓRFÃ"},
                {x["texto"].split(":")[0] for x in r["conferir"] if x["classe"] == "ÓRFÃ"})

    def rotas(self, extra=None, dev=False):
        nl = chr(10)
        app = nl.join(["import { Routes, Route } from 'react-router-dom'",
                       "const Sala = lazyWithReload(() => import('./views/Sala'))",
                       "export const App = () => (<Routes>",
                       "  <Route path='/' element={<Home />} />",
                       ("  {import.meta.env.DEV && " if dev else "  ") + "<Route path='encontro/:id' element={<Protected><Layout><Sala /></Layout></Protected>} />" + ("}" if dev else ""),
                       "</Routes>)"])
        arq = {"src/App.tsx": app, "src/views/Sala.tsx": "export default function Sala(){ return <h1>Sala</h1> }",
               "src/Home.tsx": "export function Home(){ return <p>oi</p> }"}
        arq.update(extra or {})
        return self.audita(arq)

    def test_rota_sem_link_nenhum_acusa(self):
        acusa, _ = self.rotas()
        self.assertIn("Sala", acusa)

    def test_rota_com_link_de_notificacao_vai_para_conferir(self):
        acusa, conf = self.rotas({"server/notify.ts": "export const link = (s, id) => `/${s}/encontro/${id}`"})
        self.assertNotIn("Sala", acusa)
        self.assertIn("Sala", conf)

    def test_rota_so_de_desenvolvimento_vai_para_conferir(self):
        acusa, conf = self.rotas(dev=True)
        self.assertNotIn("Sala", acusa)
        self.assertIn("Sala", conf)

    def test_tela_por_status_de_dado_vai_para_conferir(self):
        nl = chr(10)
        app = nl.join(["import { Entrar } from './Entrar'", "export function App({ ev }){",
                       "  return <div>{ev.status === 'agendada' && <Entrar />}</div>", "}"])
        acusa, _ = self.audita({"src/App.tsx": app, "src/Entrar.tsx": "export function Entrar(){ return <p>x</p> }"})
        self.assertNotIn("Entrar", acusa)


class FocoVariasPalavras(unittest.TestCase):
    def test_foco_aceita_varias_palavras_e_virgula(self):
        for foco in (["ListaView", "BuscaView"], ["ListaView,BuscaView"]):
            cod, out = rodar("mapa_telas.py", APP, "--foco", *foco)
            self.assertEqual(cod, 0, out)
            self.assertIn("BuscaView", out)


if __name__ == "__main__":
    r = unittest.main(verbosity=1, exit=False).result
    total = r.testsRun
    print(f"\n{total - len(r.failures) - len(r.errors)}/{total} verdes")
    sys.exit(0 if r.wasSuccessful() else 1)
