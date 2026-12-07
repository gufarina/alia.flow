# jdd (ex jornada-primeiro): histórico

## 6.0.0 (2026-12-07)
Esta é a fonte única da skill JDD; as distribuições consomem daqui.
- Acabamento REMOVIDO (decisão do CEO): a skill faz só jornada. Descrição reescrita no padrão do skill-creator
  (o que faz + quando usar, sem gatilhos de estética).
- Medida em código real pela primeira vez (app real de produção, 809 controles): eram 41 acusações com 28 falsas; agora 13, todas
  conferidas à mão, 0 falsas. Causas corrigidas:
  - `controles.achar_funcao`: a memória era só pelo nome; o handleSubmit do 1º arquivo respondia por todos.
  - ERRO ENGOLIDO: servidor e script (supabase/functions, server, api, scripts, .mjs) não têm pessoa na tela;
    catch comentado e catch fora da tela vão para A CONFERIR; try em volta de limpeza (cancel, abort...) some.
  - REPETIDA por valor fixo: opção é palavra curta; frase (mensagem de validação) não é opção.
  - SEM AÇÃO em botão marcado como amostra (mock, preview) vai para A CONFERIR.
  - NADA LIDO aponta a pasta do projeto acima quando as telas moram lá.
- 7 testes novos, cada um provado pelo negativo (desfazer a correção derruba o teste). 113/113 verdes;
  bateria 36/36, 0 falsos; com o caso real (`--extra`, gabarito privado no studio) 49/49, 0 falsos.

## 5.1.0 (2026-12-07)
TASK-1270: R04, R07, R08, R09, R13, R14 e "pico tardio" ganham conferência por script.
- `auditar.py` (só ACUSA o certo): ERRO ENGOLIDO (catch vazio, R07) acusa. A CONFERIR: ERRO SÓ NO CONSOLE (R07),
  SUCESSO ANTES DA RESPOSTA (R08), AÇÃO PRINCIPAL DUPLA (R04), ENTRADA DIRETA sem rota `*` (R09), DESTRUTIVO SEM
  VOLTA (R13, a bateria tem botões de remover que não são defeito, então não acusa). R14 já era VOLTAR PERDE.
  `medir.py`: META BATIDA, 36 de 36, 0 falsos.
- `checar_blueprint.py`: R04 (ação principal com " e ", "+" ou "/"), R07 (erro sem saída), R08 (carregando que
  diz sucesso), nova seção "Regras por tela" com R09, R13 e R14 por tela, pico tardio (Pico na última etapa ou
  depois da etapa do valor). `modelos/JORNADA.md` e `JORNADA.exemplo.md` atualizados.
- Teia (pedido do CEO: a skill pensa o produto como um só): seção `## Teia` no JORNADA.md (nós por tipo e lado,
  fios leva a/usa/grava/lê/cobra/avisa). `checar_blueprint.py` reprova VÃO não declarado (promessa sem tela, tela sem
  serviço ou dado, dado gravado que ninguém lê, regra de negócio sem tela, papel sem passagem, nó sem fio, fio para
  nó inexistente); vão passa só com o nome do nó em Achados ou Melhorias. `mapa_telas.py --teia` emite os fios do
  código (tela leva a tela, tela usa tabela/API/serviço). Revisão de arquitetura em `metodo.md`, `brief-especialista.md`
  e SKILL.md. 12 testes novos (`Teia`).
- Código compilado não é do app (`controles.ler`): JS em `assets/`, nome com hash de build, `.min` e arquivo JS com linha
  de mais de 500 caracteres saem da leitura, então não geram acusação de classe nenhuma. App real medido: 77 acusações viraram 46
  (ERRO ENGOLIDO 56 para 25); a bateria ganhou 4 testes (`CodigoCompilado`).
- ÓRFÃ só acusa o certo (teste num app real, 5 acusações falsas viraram 0 em ACUSA): rota cujo caminho é citado em outro
  arquivo (e-mail, notificação, função de servidor), rota só de desenvolvimento e tela por estado que é dado (`status`,
  não `view/aba`) vão para A CONFERIR. Teste mutante `OrfaIncerta` (4). `mapa_telas.py --foco` aceita várias palavras
  separadas por espaço ou vírgula (`FocoVariasPalavras`).
- 21 testes novos em `RegrasNovas` (mutante que falha e caso que passa por regra). `referencias/metodo.md` documenta.

## 5.0.0 (2026-12-07)
Decisão do CEO (07/12, TASK-1270): a skill de acabamento de frontend de terceiros (MIT, ver
`acabamento/CREDITS.md`) entra inteira no JDD como camada de ACABAMENTO. A jornada é o macro; o
acabamento dá a cara da página.

- Novo modo ACABAMENTO no SKILL.md, depois de DESENHAR/MEXER. Passo a passo completo em
  `acabamento/ACABAMENTO.md` (tradução e adaptação): tipo de negócio, texto antes do markup, plano por
  telas, sorteio de paleta, fonte e hero, kit, checador em várias larguras, gate PASS/OPEN.
- Importado: 12 scripts Node 22, 22 referências, biblioteca (paletas e fontes), kit (componentes,
  fotos, ícones; cerca de 39 MB, 1.631 arquivos), LICENSE MIT original e `CREDITS.md`.
- Renomeado para a marca: skill para `jdd`; `.jdd/` como pasta de trabalho; `JDD_TMP`, `JDD_RECENT`,
  `JDD_ICON_CACHE`; `assets` da skill para `kit`, `library` para `biblioteca`, `references` para
  `referencias`; `<skill>` para `<acabamento>`; caminhos dos scripts ajustados.
- O relatório do acabamento (linha GATE primeiro) entra no REPORT do COORDENAR (`modelos/report.md`).
- Hook Stop do gate NÃO instalado; documentado como opcional (ACABAMENTO.md, passo 6).
- `checar_skill.py` passa a conferir links `acabamento/...`. Novo teste em `testes/test_skill.py`:
  falha se sobrar o nome da origem fora de CREDITS e LICENSE, ou se `ACABAMENTO.md` sumir.
- SKILL.md enxugado para caber o modo novo no orçamento (7.000 caracteres).

Fase 2 (mesma versão): a JDD passa a trazer melhorias e a conferir o blueprint.
- Novo `referencias/melhorias.md`: seis tipos (atalho, objeto único, bastidor, pico tardio, fim sem
  próximo passo, passagem frágil), cada melhoria com ganho, custo e onde mexe na arquitetura, com
  exemplo. Seção `## Melhorias`, separada de Achados, em `modelos/relatorio.md`, `JORNADA.md` e
  `report.md`; DESENHAR, MEXER e AUDITAR entregam as duas.
- Novo `scripts/checar_blueprint.py`: reprova JORNADA.md sem frase de trabalho ou momento de valor
  com passos, tela sem as 6 situações, sem Pico ou Fim de fluxo, etapa sem bastidor (ou bastidor de
  etapa que não existe), tela solta, promessa de venda sem tela, Melhorias vazia sem justificativa.
  `modelos/JORNADA.exemplo.md` (produto fictício) passa; 12 testes novos com mutantes.
- `checar_jornada.py` exige a seção Melhorias no relatório (preenchida ou "nenhuma: motivo").
- O gate do acabamento só começa com JORNADA.md aprovado (SKILL.md e ACABAMENTO.md).
- Prioridade e nota da skill foram para `referencias/melhorias.md` (espaço no SKILL.md).

## 4.1.0 (2026-12-07)
Decisão do CEO (07/12): a skill passa a se chamar JDD, Journey-Driven Design (pasta e name `jdd`),
e ganha dois modos para reduzir atrito.

- Nome: título "JDD, Journey-Driven Design (design guiado pela jornada)"; gatilhos antigos mantidos,
  novos "JDD" e "journey-driven". Referências atualizadas (checar_skill.py, test_skill.py, brief).
- CONSULTIVO (padrão): indica a mudança, gera o blueprint da jornada e o plano. Alterar o código
  não é trabalho da skill.
- COORDENAR (quando pedido): delega as mudanças aos Specialists do Client, roda o processo ponta a
  ponta (teste de jornada antes e depois, portão `checar_jornada.py`) e entrega o REPORT.
  Novo `modelos/report.md`: Feito (arquivo, mudança, prova), Pendente, Conferência final.
- Passo 6 e Pronto quando do SKILL.md tratam os dois modos; a regra de só acusar o certo e o
  método não mudaram. Scripts de auditoria intocados.

## 4.0.0 (2026-12-07)
Troca de abordagem. Seis rodadas de revisão cega com um portão que caçava mentira no texto ficaram entre
notas 2 e 7 sem convergir. Agora a skill é medida como a Anthropic mede (tarefas fixas com gabarito,
com e sem a skill) e acusa como o axe-core (zero acusação falsa; o incerto vai para revisão).

- Bateria fixa (`testes/bateria/`): 10 apps pequenos (5 React, 5 HTML com JS puro), 36 defeitos
  plantados (SEM AÇÃO, VAZIO, REPETIDA, SEM TECLADO, ÓRFÃ, VOLTAR PERDE) e 15 armadilhas que parecem
  defeito (botão ligado por forEach e por map, fundo que o Esc fecha, ação que vem do pai por prop,
  botão dentro de link e de formulário). Um `<app>.gabarito.json` por app.
- `scripts/medir.py`: a nota. Acertos, falsos e A CONFERIR por app; meta 90% e no máximo 1 falso por
  app. `--extra` mede apps de fora (gabarito com `codigo`); `--respostas` mede outro auditor.
- `scripts/auditar.py`: ACUSA só o que o código decide; A CONFERIR o resto (campo que ninguém lê,
  NINGUÉM LÊ, SÓ VISUAL, NUNCA USADO, fundo que o Esc fecha, CONTEXTO PRESO, órfã de mapa suspeito).
  Classes novas: VOLTAR PERDE, ÓRFÃ em HTML, CONTEXTO PRESO.
- Leitor: botão dentro de `<Link>` e de `<form>` não é SEM AÇÃO; `onclick="fn()"` segue a função;
  REPETIDA pega grupo de botões com valor fixo (Claro/Escuro em dois lugares) e opções com `data-*`.
- Prova: teste de jornada executável (`provas/*.js`, roda por `rodar_no_navegador.py`) que devolve
  FALHOU enquanto o defeito existe e PASSOU depois do conserto.
- Portão reescrito (809 para 170 linhas): só formato, `onde` existente e teste que roda e falha no app.
  Saíram as heurísticas de caçar mentira em texto (degraus, cadeia, tema, trecho entre crases) e os 76
  testes delas; ficaram os do leitor e do mapa, e entraram 9 da bateria e do portão. 46 testes.
- Saiu o exemplo antigo (formato 3.x).

Medido: bateria 36 de 36 acusados, 0 falsos (na 3.8.0, primeira rodada antes das mudanças: 25 de 36, 5 falsos). Com os 3 defeitos reais do
App de conteúdo, 38 de 39: o Aprovar que envia o item errado fica em A CONFERIR e o teste de jornada o prova.

## 3.8.0 (2026-12-07)
Oitava rodada da revisão cega (notas 3 a 6). Corrigido na causa:

- Portão: TRAÇADO com "nunca aparece", "não mostra" e afins reprova (a cadeia prova o efeito, não a falta
  dele); tela fora de TELAS PROVÁVEIS só vale se a linha a DECLARA (`class/fun/fn NOME`, `id="NOME"`,
  `estado = 'NOME'`, `Tela::NOME`), nunca palavra solta numa linha com `state`; pista de teclado da R17
  reconhece tecla e foco nativos (`VK_TAB`, `KeyEvent`, `focus`); rede inclui WinHttp, ureq, hyper, curl.
- Leitor: `enum Aba { Contas, ... }` (Rust, Kotlin, Swift) dá uma tela provável por variante.

Medido: o relatório honesto do app Rust aprova (antes, impossível); os forjados F2 e F5 reprovam. 122 testes.

## 3.7.0 (2026-12-07)
Sétima rodada da revisão cega (notas 3 a 7). Corrigido na causa:

- Portão: cadeia TRAÇADO em Java, Kotlin, Rust e Swift (método e `fun`/`fn`/`func` são donos de função);
  Fora do escopo do inventário à mão exige motivo de 10+ letras; nome fora de TELAS PROVÁVEIS só é tela
  se a linha citada a declara (botão `CANCELAR` não vira tela); cabeçalho `Código: <pasta>` tem que bater
  com o `--codigo` (relatório de um app não aprova contra o código de outro); INFERIDO cita linha do tema
  ou do elemento suspeito.
- Leitor: HTML que nenhum outro arquivo abre (variante de tema, rascunho) sai de TELAS PROVÁVEIS.
- Passo 4 da SKILL.md usa `--codigo`; o modelo diz a saída `externo:` do app de tela única.

Limite declarado: INFERIDO é suspeita; o portão garante que ela fica marcada e pendente, não que é verdade.
Medido: os forjados F1, F2, F3, F5 reprovam; o honesto do app nativo com cadeia Java aprova. 119 testes.

## 3.6.0 (2026-12-07)
Sexta rodada da revisão cega (notas 2 a 5): o inventário à mão aceitava tela inventada. Corrigido na causa:

- Leitor: lista TELAS PROVÁVEIS onde é cego (Activity, Fragment, `@Composable ...Screen`, View do SwiftUI,
  id de tela/overlay/menu, estado de jogo como `estado = 'win'`; nunca propriedade como `ac.state`).
- Portão, inventário à mão: o nome inteiro da tela está escrito na linha citada (palavra do caminho não
  ancora; nome curto como `win` ancora); toda tela provável está no inventário ou em Fora do escopo;
  erro e carregando só onde o código fala com rede; achado INFERIDO (ausência, que não tem linha) não
  exige a palavra do tema, mas fica pendente em Não confirmado.
- Modelo: a regra do nome, do caminho relativo e do INFERIDO escrita onde o agente lê.

Medido: os 8 forjados da rodada reprovam; o honesto do jogo reprova só por não cobrir as telas prováveis
(correto). 113 testes.

## 3.5.0 (2026-12-07)
Quinta rodada da revisão cega (notas 2 a 4): fora de React nada aprovava, e 6 forjados passavam. Corrigido na causa:

- Portão: mapa sem telas (app nativo, canvas) aceita o inventário lido à mão, com `arquivo:linha` que tenha o
  nome da tela; só `--codigo` refaz o mapa em vez de reprovar; R15 com TRAÇADO é contradição (TRAÇADO prova
  ação), e a lista de negações cresceu (inerte, ignora, morto...); `chega de INICIAL` é cruzado com o mapa e
  órfã sem achado reprova; o tema da regra vem só da linha que tem o trecho entre crases; cadeia ligada só
  pelo nome da variável confere o valor (`setView('busca')` não abre `view === 'detalhe'`); seta do mapa
  (`←voltar`) não é tela de achado; `como provar:` tem que apontar algo do app.
- Leitor: apelido de `getElementById` (`const $ = id => ...`) lê o id, e os falsos SEM AÇÃO somem; aviso de
  PONTO CEGO para app nativo (Kotlin, Java, Rust, Swift, Dart, C#) e para canvas, em vez do vazio calado.

Medido: os 6 forjados da rodada reprovam; o relatório honesto do widget aprova com a tela ancorada; a cadeia
verdadeira `widget.html:71 → 137 → 142` liga. 108 testes.

## 3.4.0 (2026-12-07)
Quarta rodada da revisão cega (notas 2 a 6): os 5 relatórios forjados passaram. Corrigido na causa:

- Portão: RODA de novo o script do EXECUTADO (quebrou ou não cita a tela, reprova; saída escrita à
  mão não passa mais); toda tela do mapa está no inventário ou em `## Fora do escopo` com motivo;
  a linha citada tem que tocar o tema da regra (erro, vazio, carregando, voltar, teclado...);
  TRAÇADO não sustenta "não faz nada" (a cadeia prova que age); cadeia presa na mesma tag reprova;
  `←voltar` do modelo vale; mensagem do `n/a` diz o que falta.
- Leitor: HTML gerado por framework (export do Next, build do Vite) sai com APP COMPILADO, em vez
  de 102 SEM AÇÃO falsos; template literal lido por varredura (crase em comentário não desloca);
  chaves até 3 níveis (`onClick={() => f({ alt: `${x}` })}`); fundo que o Esc fecha não é SEM
  TECLADO; `graphify-out` fora da leitura.
- Novo `scripts/rodar_no_navegador.py`: roda a prova de tela num navegador sem tela, para o portão
  poder repetir o EXECUTADO.

Medido: os 5 forjados da rodada reprovam e o honesto aprova; o site compilado dá alarme; os 4 divs
sem teclado do portfólio aparecem e o falso do lightbox some; a prova do app de conteúdo roda de novo e
reproduz o defeito (menu em um item, Aprovar envia outro). 98 testes.

## 3.3.0 (2026-12-06)
Terceira rodada da revisão cega (notas 4 a 7). Corrigido na causa:

- Leitor: objetos `const X = {}` com métodos, escutas em TypeScript com genéricos, forEach sobre
  lista guardada, setter com valor fixo não decide; leitura suspeita mais justa.
- Portão: genérico de TypeScript (`<Pagina>`) e texto entre crases não são placeholder; LIDO com
  trecho genérico (`onClick={()`) reprova; `falta:` precisa do degrau e `como provar:` do passo;
  script do EXECUTADO que só chama funções que ele mesmo define reprova; `--mapa` inexistente dá
  mensagem, não erro.
- Regra R17 (teclado e endereço) para os sinais SEM TECLADO e SEM ENDEREÇO. 88 testes.

## 3.2.0 (2026-12-06)
Segunda rodada da revisão cega, em dois apps novos (React e Next): 8 de 9 acusações falsas, 11
relatórios forjados aprovados, 1 honesto reprovado. Notas de 2 a 7. Corrigido na causa:

- Portão: o mapa nunca é confiado (o portão refaz telas e regiões do código; código dentro da pasta
  do relatório reprova); classe de estilo (Tailwind) e atributo JSX não ligam elos; prop passada do
  pai liga ao componente que a usa; LIDO recusa import, comentário, pacote (node_modules) e trecho
  que não é código que decide; seção ou coluna repetida e achado fora da tabela reprovam; print
  precisa ser imagem de verdade; artefato fora da pasta reprova; nome do app dentro de texto não
  conta no script; INFERIDO exige arquivo:linha; `|` dentro de `código` não quebra a tabela.
- Leitor: campo com name= que um envio leva é campo; `<li role="option">` que embrulha botão não é
  controle. Novos sinais: SEM TECLADO (div clicável que teclado e leitor de tela não abrem),
  NUNCA USADO (componente pronto que nenhuma tela monta) e, no mapa, SEM ENDEREÇO (tela trocada só
  por estado: o voltar do navegador sai do app).
- O exemplo oficial passa no próprio portão.

Medido: os 17 ataques da rodada reprovam, menos um que cita uma linha real e relacionada; os
dois relatórios honestos aprovam; um app web de 3 falsos para 0 e acha o componente nunca usado;
outro app acha 4 componentes que nenhuma tela monta (conferidos: só o teste os usa). 82 testes.

## 3.1.0 (2026-12-06)
Revisão adversarial cega da 3.0.0 em dois apps novos: 65 acusações, 65 falsas; o portão deixou
passar 6 de 7 relatórios forjados e reprovou o único honesto. Notas de 1 a 5. Corrigido na causa:

- Leitor de controles: seletor com ancestral (`#obAv button`, `.keypad button`) só casa o que mora
  dentro dele; despacho por nome (`ACT[el.dataset.act]`) segue até o método; escuta em TypeScript
  (`getElementById(x)!`, `querySelector<T>("[data-x='v']")?.`); `go()` de 2 letras; `ov.remove()`
  fecha; conteúdo redesenhado, painel recolhido e formulário preenchido não são "só visual";
  escolha guardada na classe e lida depois é campo; referência não lida vira "não resolvido",
  nunca acusação; leitura suspeita conta toda acusação (um terço basta).
- Rota por hash (`PAGES[p] || PAGES.inicio`) vira tela no `controles.json`, com entradas e saídas.
- Portão: LIDO exige trecho da linha entre crases; arquivo só dentro do app (nada de `../`);
  duas linhas da mesma função não são cadeia; script do EXECUTADO mora junto do relatório, nunca é
  arquivo do app, e usa nomes do app; "bloqueia" só com TRAÇADO ou EXECUTADO; inventário vazio
  reprova; "chega de" e "vai para" com nomes do mapa; mapa sem tela reprova.

Medido: um app de 36 falsos para 0 (e 21 telas por hash, antes 0); outro de 29 falsos para
0; os 8 relatórios forjados da revisão reprovam e o honesto aprova; o app web, o app de conteúdo e o app de notas sem
mudança nas acusações reais. 69 testes, 14 novos, cada um mutante de uma falha medida.

## 3.0.0 (2026-12-06)
A skill passa a ler o código como fonte principal, não a tela. Revisão adversarial da 2.1.0 deu
nota 4: o relatório podia dizer "conferido" sem prova e o portão aceitava 4 de 4 achados forjados.

- `controles.py` (novo): cada botão, campo e aba do app, quem escuta o clique e o que ele faz,
  com a cadeia `arquivo:linha` até o efeito. Aponta SEM AÇÃO, VAZIO, SÓ VISUAL, NINGUÉM LÊ e
  REPETIDA. Lê HTML, JS puro (inclusive `<script>` embutido) e React.
- Escada de prova: EXECUTADO > TRAÇADO > LIDO > INFERIDO. "bloqueia" só com TRAÇADO ou
  EXECUTADO; EXECUTADO só com artefato que nomeia o script que rodou e a tela.
- Portão: confere cada elo da cadeia (mesmo dado, função chamada, fluxo de escrita e leitura);
  exige o mapa; tela casa pelo nome exato. Os relatórios forjados da revisão agora reprovam.

Medido em apps que a skill nunca viu (leitura às cegas, conferida linha a linha à mão):
- App grande (787 controles): de 45 acusações (cerca de 30 falsas) para 11, 9 reais (82%).
  Tempo de 2 min 13 s para 22 s.
- Outros três apps: 1 defeito real, 0 falsos.
- App de conteúdo 0.1.0: acha os dois defeitos que o CEO viu (interruptor morto, cliente escolhido em
  dois lugares). 0.2.1: zero. E um defeito novo, com prova executada: trocar o cliente no menu com
  o roteiro aberto faz Aprovar enviar o vídeo do cliente anterior.
- 55 testes, entre eles um mutante por regra de falso positivo (tirar a proteção faz o defeito
  voltar).

## 2.1.0 (2026-12-06)
Duas rodadas de revisão adversarial independente rodaram o mapa em apps que não eram o app de
origem. Na primeira, a nota de "funciona mesmo" foi 3 de 10: num app com telas carregadas sob
demanda, as 4 telas reais sumiam (o script pegava o carregador do `fallback`), e num app com
React Router as rotas viravam "Protected" e "Suspense", com exit 0. Na segunda, 6 de 10.
Corrigido na causa:

- Mapa: tela é só componente definido no próprio app (ícone e peça de pacote ficam fora);
  embrulho, guarda, carregador e moldura (Header, Sidebar) nunca são tela; `lazy(import)` aponta
  o arquivo real; a tela do bloco é o componente com nome de tela; tela escrita ali mesmo, sem
  componente, vira `Dono:valor`.
- Rotas: React Router v6 aninhado com guarda, `component=` (v5), rotas em objeto e Next (app/ e
  pages/, rotulado pela rota, sem rota de API). Caminho montado (`/${slug}/x`) e menu em objeto
  (`{path: '/x', label}`) viram ligação; `path:` que não é item de menu (opção de cookie) não.
- Abas: `setView(tab.id)` é resolvido pelos ids literais da lista de abas.
- Sinal de vazio, erro e carregando lido só no código da tela, não no arquivo todo.
- Confiança: exit 4 "MAPA SUSPEITO" quando mais da metade das telas não tem entrada lida;
  quando `src` não tem tela e o app mora na raiz do projeto, lê de lá e avisa. Telas antes dos
  diálogos na saída; dica de `--foco` em app com mais de 30 telas.
- Portão: abre cada `arquivo:linha` citado (arquivo inventado ou linha além do fim reprovam);
  confere a tela do achado no mapa; o print do MEDIDO tem que ser da tela; "bloqueia" sem MEDIDO
  só passa com a prova pendente em Não confirmado. Sem `--mapa` nem `--codigo`, reprova.
- Autoteste acha sozinho os especialistas de UX da instalação (sem lista fixa de nomes).
- 3 apps de teste novos (lazy + Suspense, rotas com guarda, Next): 34 testes no total.
- Medido em 5 apps reais: app com telas sob demanda de 0 de 4 telas certas para 5 de 5 com
  ligação; app com React Router de "Protected" para 38 rotas com o nome real; site de uma
  página passou a achar a home (antes "Header"); site Next com 7 rotas pelo nome da página.

## 2.0.0 (2026-12-06)
Refeita depois dos 5 porquês do teste da 1.0.0 (auditoria só de leitura parou no teto, ponta da
busca sem confirmar) e de um debate com 5 pontos de vista.

- Novo `scripts/mapa_telas.py`: mapa de telas e navegação de apps React lido do código,
  inclusive navegação por estado (abas, painéis, diálogos, apelidos de estado), com saída de até
  40 linhas, "arquivos que decidem" e pendências explícitas.
- Novo `scripts/checar_jornada.py`: portão que reprova relatório sem prova (LIDO sem
  arquivo:linha, MEDIDO sem artefato, tela inventada, mais de 5 achados, ponta em silêncio).
  Lê colunas pelo nome do cabeçalho.
- Novo `scripts/checar_skill.py`: orçamento, links e contrato com as ferramentas reais de cada
  especialista consumidor.
- Arquitetura invertida: a sessão principal produz a evidência; o especialista sem Bash só
  interpreta. Escada MEDIDO/LIDO/INFERIDO com plano B e orçamento medível.
- 14 regras de coesão, cada uma com detecção no código, prova no app e gravidade.
- `testes/test_skill.py` com mutantes; `exemplos/busca-app-notas/` auditoria real.

## 1.0.0 (2026-12-06)
Primeira versão, só prosa. O primeiro teste achou a falta de plano B quando o agente só lê código.
