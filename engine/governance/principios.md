# Os 7 princípios do Alia Flow (fonte viva, aprovada pelo CEO em 24/11/2026, TASK-1096)

Esta é a fonte viva das regras do motor. `engine/governance/law-ledger.md` é histórico: cada lei dele aponta para o subitem daqui na seção "Destino por subitem". "Era o mais simples" não é justificativa aceita.

Convenções: TRAVA = lei com script que a reprova, medido no ledger e em disco. REGRA = lei sem trava viva (ou trava só de formato). Entre parênteses no fim de cada subitem: as leis de origem.

## 1. Ler a fonte antes de fazer
Porquê: peça bonita feita de palpite ou de mapa velho sai errada, e a fonte curada vence sempre.

1.1 Carregar a fonte curada do Client (hierarquia de 4 fontes) e a Especificação de Entrega antes de produzir. TRAVA de formato: scripts/law-ledger-check.ps1. (L05, L19)
1.2 O mapa do conhecimento tem que existir, ser autêntico e estar fresco. O índice estrutural (edges.json por kb-index.ps1) é o requisito do Client, e o grafo semântico só entra sob critério. Mapa forjado ou podre não vale. Mapa velho é atualizado na própria entrega, sem adiar e sem dívida datada. TRAVA: v2/lib/frescor.py com v2/proof/test_frescor_estados.py. (L67, L26, L97)
1.3 Ler o mapa ou o wiki antes de varrer o código com Grep ou Glob, e medir se isso acontece. TRAVA: v2/proof/test_espinha.py e test_grafo.py. (L88, L27)
1.4 Ler por fatia: arquivo com mais de 350 linhas não se lê inteiro, vai por offset/limit ou por leitor em massa barato. (L60)
1.5 Abrir toda janela com o núcleo essencial e abrir a sessão declarando host e modo de delegação. (L51, L46)

## 2. Nada vai a público sem conferência (segredo só pelo cofre)
Porquê: o que sai não volta, então tudo passa por um portão que olha caminho, segredo, identidade e fato antes de sair.

2.1 Git é vitrine, não gaveta: só o produto público entra no repositório. TRAVA: scripts/check-public-surface.ps1. (L10)
2.2 Separar produto e instância: raiz só convencional (arquivo e pasta), studio.example limpa, marca e go-to-market fora do produto. TRAVA em L25: check-public-surface.ps1. (L23, L24, L25, L32)
2.3 Segredo tem uma porta só (o cofre, com ledger de auditoria que nunca guarda o valor), e pacote publicado nunca carrega credencial real. TRAVA: scripts/secret.ps1 e check-public-surface.ps1 (caçada de credencial). (L47, L42)
2.4 Antes de publicar: revisão de release aprovada, release-gate verde contra o repositório real e identidade de commit na allowlist, com hook de pre-push. TRAVA: scripts/package-release.ps1, scripts/release-gate.ps1, scripts/install-release-hooks.ps1. (L34, L62, L69)
2.5 Fato público só com fonte aprovada e claim com prova datada: veto derrubado nunca ressuscita, bastidor não vaza, capacidade só afirmada com selo de até 14 dias. TRAVA: scripts/semantic-lint.ps1 (parcial), law-ledger-check.ps1 (formato em L07), scripts/capability-check.ps1. (L06, L07, L57)
2.6 Peça pública em português correto com acento, em UTF-8 sem BOM, sem emoji. (L59)

## 3. Quem faz não é quem aprova
Porquê: ninguém é bom juiz do próprio trabalho, então executar, aprovar e mexer na regra ficam em mãos diferentes.

3.1 A Alia delega trabalho de domínio ao Especialista que existe (o Squad do Client vence a lente genérica), não escreve domínio direto, e o relatório de coordenação é a exceção estreita. O Squad Owner é dono ativo e o Gateway é Camada A. (L33, L39, L45, L18, L38)
3.2 O Especialista recebe contrato completo (orçamento, tags de evidência, autoridade e a quem escala) e briefing de 7 campos com ramos previsíveis. (L48, L52, L74)
3.3 O Artifact só sai de "produz" depois do Quality Gate, com seus 6 critérios; todo veredito de gate de peça é registrado por volta no .gate.md, e a sessão nunca aprova o próprio trabalho (na faixa curta o veredito é de script). TRAVA: v2/proof/test_curta.py. (L01, L11, L79, L95)
3.4 Número publicado só sai com comando que o reproduz, e quem reproduziu é outra mão, não quem mediu. TRAVA: scripts/package-release.ps1. (L78)
3.5 Hierarquia do sub-agente: só recebe trabalho depois do gateway_ack do líder, só aciona o leitor barato e nunca publica nem reescreve histórico. TRAVA: v2/proof/test_espinha.py (L84) e scripts/publish-gate.ps1 (L70); sub-sessão nunca herda autorização de publicar, enviar a terceiros ou mexer em dinheiro e credencial: v2/proof/run_proofs.py (L102). (L84, L66, L70, L102)
3.6 Núcleo e kernel não são reescritos por quem executa: 10 princípios invioláveis, RSI nunca toca o núcleo, engine/ do motor é protegido. TRAVA: law-ledger-check.ps1 (formato), scripts/guard-core.ps1, v2/proof/test_ciclo.py. (L02, L04, L92)

## 4. Toda entrega atualiza a documentação sozinha
Porquê: documentação que depende de lembrete apodrece, então índice, mapa do que mudou e ficha são atualizados pelo próprio fluxo (ficha sem cópia de versão, a versão mora no CHANGELOG); a trava de fechamento é a rede de segurança.

4.1 Docs fecham a entrega: a ficha aponta para a versão publicada no CHANGELOG sem copiá-la, README e PRD são tocados depois do último release MINOR, e a atualização acontece em toda entrega, sem dívida datada. TRAVA: scripts/docs-check.ps1. (L43)
4.2 Toda demanda vira Task com linhagem, nos 5 passos (IDENTIFICA, REGISTRA, DELEGA, MONITORA, FECHA). Task só abre em projeto cadastrado, Task parada tem alguém olhando e ponta solta é varrida sem apagar registro. Plano de várias etapas tem diário em disco. TRAVA: scripts/register-task.ps1 e v2/proof/test_espinha.py. (L13, L12, L17, L56, L81, L68)
4.3 Ficha de Project magra, herdando por referência, e todo loop declara o contrato de 6 campos. (L53, L09)
4.4 Memória viva e índice sob controle: fato morto é marcado e nunca apagado, link quebrado novo é regressão, e o índice-mãe fica abaixo de 200 linhas. (L28, L71, L72)
4.5 A linguagem do conhecimento do Client, declarada uma vez. Ativo: Client em `state.json` que não está arquivado. Arquivado: Client em `clients/_arquivo/<id>/`, fora de medidor e de geração. Em dia: o mapa de documentos, o mapa de código (só se o `client.md` declara `codePath`) e o índice existem, são autênticos (`graph.json` legível, com nodes e `GRAPH_REPORT.md` ao lado), não estão velhos (mais de 10 arquivos mais novos que o mapa, ou mais de 21 dias com alguma mudança) e o `codePath` existe. Entrega: o fechamento da Task de Client, que refaz o índice, atualiza o mapa de código (`python -m graphify update`) e só fecha com o Client em dia; se o mapa de documentos não está em dia, a recusa diz o como (`/graphify clients/<id>/squad/knowledge`). TRAVA: v2/lib/frescor.py (único medidor, `python v2/bin/frescor.py --check`) e v2/proof/test_frescor_estados.py.

## 5. Tarefa só fecha com prova
Porquê: "pronto" sem evidência é opinião, então o fechamento recusa o que não tem prova em disco, custo e lição.

5.1 Task só fecha como feita com artifact que resolve para arquivo, pasta ou link, e o motivo diz "não resolve". TRAVA: scripts/register-task.ps1, scripts/gate-check.ps1, v2/proof/test_espinha.py. (L76, L83)
5.2 Task só fecha com veredito de gate (PASS, FAIL ou CONCERN) e com lição de 15 a 400 caracteres. TRAVA: v2/proof/test_espinha.py. (L82, L90)
5.3 Task delegada fecha com custo medido (tokens e chamadas), comparado ao orçamento, nunca em branco. TRAVA: scripts/register-task.ps1 (L65). (L49, L54, L65)
5.4 Catraca: dívida só encolhe (baseline do harness, linhagem órfã), nunca cresce. (L50, L55)

## 6. Só perguntar ao CEO o que tem risco, uma vez, com recomendação
Porquê: o CEO não pode ser gargalo, então a Alia investiga fato e decide o que não tem risco, e só pergunta o que exige o dono.

6.1 Fato a Alia investiga; decisão com risco acima do piso ela pergunta em rodada curta (máximo 4 perguntas e 2 rodadas), com recomendação, e a régua de alinhamento é disparada por gatilho. (L29, L73)
6.2 Perguntar ao operador é último recurso: antes sobe a escada Memory, local, web. Rodada de alinhamento não é escalação. TRAVA de formato: law-ledger-check.ps1. (L03)
6.3 A resposta é decisão tomada mais o porquê, nunca relato da cadeia de especialistas. Plano, diagnóstico e status internos são página HTML pronta, com TLDR no topo, e a Alia termina e mostra antes de perguntar. TRAVA de formato em L31: law-ledger-check.ps1. (L31, L30)
6.4 O CEO nunca é gargalo: memória e padrão do RSI são decididos pela Alia em até 3 dias, e só lei constitucional ou núcleo sobe ao humano. TRAVA: v2/proof/test_rsi_decisao.py (L91). (L58, L91)

## 7. Fazer o certo, de forma eficiente
Porquê: custo e rapidez importam, mas nunca à custa da causa nem da verdade.

7.1 Corrigir a causa, nunca a consequência (5 porquês até a origem): Task de correção só fecha com causa-raiz de 40+ caracteres, aprendizado que se repete sem cair reprova, e guard que mede a unidade errada (Turno, Sessão ou Task) é a causa a atacar. TRAVA: scripts/register-task.ps1, v2/proof/test_rsi_reincidencia.py, law-ledger-check.ps1 (formato em L40). (L77, L86, L40)
7.2 Instalar trava e provar quebrando de propósito: teto de chamadas é máquina e não texto de brief (acusação a posteriori quando o host não permite bloquear), orçamento de tokens por sessão (gasto real mais reservas, com disjuntor de 100 subagentes), e limite de tempo da prova proporcional ao piso da máquina. TRAVA: v2/proof/run_proofs.py (L85), v2/proof/check.py com piso.py e relogio.py (L96). (L64, L85, L96)
7.3 Procurar o que já existe antes de criar: inventariar ativo de marca (reuse-first), consultar examples/ antes de criar, e o olho oficial tem fonte única. TRAVA de formato em L08: law-ledger-check.ps1. (L08, L37, L61)
7.4 Afirmar só o que foi medido ou lido; estimativa é dita como estimativa. Fato exige "li" ou rótulo [INFERIDO], retrabalho se mostra bruto e limpo lado a lado, e lacuna conhecida é declarada, nunca escondida. (L14, L75, L93)
7.5 Menor esforço que resolve de verdade: economia de tempo ou token nunca justifica pular a causa. Loops frugais, medida antes de screenshot, economia de token, pesquisa sem multiplicar agente, persona sem fantasia e ponta mais barata antes da rota. TRAVA: v2/proof/check.py (L89) e law-ledger-check.ps1 (formato em L44). (L21, L35, L41, L44, L89, L94)
7.6 "Era o mais simples" não é justificativa aceita: só vale simplificação deliberada declarada com `frugal-debito:`, com teto da escolha e caminho de upgrade. (L36)
7.7 Prontidão se mede no produto, não na Task: o nível (0 a 4) de cada parte é calculado de provas em ambiente real por comando de tipo aceito, protótipo é nível 0, 'pode lançar' só se responde com a medição citada e datada, e LANÇADA exige nível 4 nas partes que bloqueiam mais aceite escrito do CEO. TRAVA: SEM TESTE até a prova existir (L98 a L101).

## Onde foi parar cada lei

Tipo: T = trava (script), TF = trava só de formato, R = regra sem trava viva, A = absorvida ou revogada.

| Lei | Destino | Tipo |
|---|---|---|
| L01 | Princípio 3, subitem 3.3 | R |
| L02 | Princípio 3, subitem 3.6 / TRAVA law-ledger-check.ps1 | TF |
| L03 | Princípio 6, subitem 6.2 / TRAVA law-ledger-check.ps1 | TF |
| L04 | Princípio 3, subitem 3.6 / TRAVA guard-core.ps1 | T |
| L05 | Princípio 1, subitem 1.1 / TRAVA law-ledger-check.ps1 | TF |
| L06 | Princípio 2, subitem 2.5 / TRAVA semantic-lint.ps1 (parcial) | T |
| L07 | Princípio 2, subitem 2.5 / TRAVA law-ledger-check.ps1 | TF |
| L08 | Princípio 7, subitem 7.3 / TRAVA law-ledger-check.ps1 | TF |
| L09 | Princípio 4, subitem 4.3 | R |
| L10 | Princípio 2, subitem 2.1 / TRAVA check-public-surface.ps1 | T |
| L11 | Princípio 3, subitem 3.3 | R |
| L12 | Princípio 4, subitem 4.2 / TRAVA register-task.ps1 | T |
| L13 | Princípio 4, subitem 4.2 | R |
| L14 | Princípio 7, subitem 7.4 | R |
| L15 | absorvida por L05 | A |
| L16 | absorvida por L03 | A |
| L17 | Princípio 4, subitem 4.2 | R |
| L18 | Princípio 3, subitem 3.1 | R |
| L19 | Princípio 1, subitem 1.1 | R |
| L20 | absorvida por L67 | A |
| L21 | Princípio 7, subitem 7.5 | R |
| L22 | absorvida por L23 | A |
| L23 | Princípio 2, subitem 2.2 | R |
| L24 | Princípio 2, subitem 2.2 | R |
| L25 | Princípio 2, subitem 2.2 / TRAVA check-public-surface.ps1 | T |
| L26 | Princípio 1, subitem 1.2 | R |
| L27 | Princípio 1, subitem 1.3 | R |
| L28 | Princípio 4, subitem 4.4 | R |
| L29 | Princípio 6, subitem 6.1 | R |
| L30 | Princípio 6, subitem 6.3 | R |
| L31 | Princípio 6, subitem 6.3 / TRAVA law-ledger-check.ps1 | TF |
| L32 | Princípio 2, subitem 2.2 | R |
| L33 | Princípio 3, subitem 3.1 | R |
| L34 | Princípio 2, subitem 2.4 / TRAVA package-release.ps1 | T |
| L35 | Princípio 7, subitem 7.5 | R |
| L36 | Princípio 7, subitem 7.6 | R |
| L37 | Princípio 7, subitem 7.3 | R |
| L38 | Princípio 3, subitem 3.1 | R |
| L39 | Princípio 3, subitem 3.1 | R |
| L40 | Princípio 7, subitem 7.1 / TRAVA law-ledger-check.ps1 | TF |
| L41 | Princípio 7, subitem 7.5 | R |
| L42 | Princípio 2, subitem 2.3 / TRAVA check-public-surface.ps1 | T |
| L43 | Princípio 4, subitem 4.1 / TRAVA docs-check.ps1 | T |
| L44 | Princípio 7, subitem 7.5 / TRAVA law-ledger-check.ps1 | TF |
| L45 | Princípio 3, subitem 3.1 | R |
| L46 | Princípio 1, subitem 1.5 | R |
| L47 | Princípio 2, subitem 2.3 / TRAVA secret.ps1 | T |
| L48 | Princípio 3, subitem 3.2 | R |
| L49 | Princípio 5, subitem 5.3 | R |
| L50 | Princípio 5, subitem 5.4 | R |
| L51 | Princípio 1, subitem 1.5 | R |
| L52 | Princípio 3, subitem 3.2 | R |
| L53 | Princípio 4, subitem 4.3 | R |
| L54 | Princípio 5, subitem 5.3 | R |
| L55 | Princípio 5, subitem 5.4 | R |
| L56 | Princípio 4, subitem 4.2 | R |
| L57 | Princípio 2, subitem 2.5 / TRAVA capability-check.ps1 | T |
| L58 | Princípio 6, subitem 6.4 | R |
| L59 | Princípio 2, subitem 2.6 | R |
| L60 | Princípio 1, subitem 1.4 | R |
| L61 | Princípio 7, subitem 7.3 | R |
| L62 | Princípio 2, subitem 2.4 / TRAVA release-gate.ps1 | T |
| L63 | NÃO EXISTE (número nunca registrado no ledger) | - |
| L64 | Princípio 7, subitem 7.2 | R |
| L65 | Princípio 5, subitem 5.3 / TRAVA register-task.ps1 | T |
| L66 | Princípio 3, subitem 3.5 | R |
| L67 | Princípio 1, subitem 1.2 | R |
| L68 | Princípio 4, subitem 4.2 | R |
| L69 | Princípio 2, subitem 2.4 / TRAVA release-gate.ps1 | T |
| L70 | Princípio 3, subitem 3.5 / TRAVA publish-gate.ps1 | T |
| L71 | Princípio 4, subitem 4.4 | R |
| L72 | Princípio 4, subitem 4.4 | R |
| L73 | Princípio 6, subitem 6.1 | R |
| L74 | Princípio 3, subitem 3.2 | R |
| L75 | Princípio 7, subitem 7.4 | R |
| L76 | Princípio 5, subitem 5.1 / TRAVA register-task.ps1 | T |
| L77 | Princípio 7, subitem 7.1 / TRAVA register-task.ps1 | T |
| L78 | Princípio 3, subitem 3.4 / TRAVA package-release.ps1 | T |
| L79 | Princípio 3, subitem 3.3 | R |
| L80 | REVOGADA (muralha, 2.1.8); a 4a negação continua em 3.1 via L33 | A |
| L81 | Princípio 4, subitem 4.2 / TRAVA test_espinha.py | T |
| L82 | Princípio 5, subitem 5.2 / TRAVA test_espinha.py | T |
| L83 | Princípio 5, subitem 5.1 / TRAVA test_espinha.py | T |
| L84 | Princípio 3, subitem 3.5 / TRAVA test_espinha.py | T |
| L85 | Princípio 7, subitem 7.2 / TRAVA run_proofs.py | T |
| L86 | Princípio 7, subitem 7.1 / TRAVA test_rsi_reincidencia.py | T |
| L87 | Princípio 1, subitem 1.2 / TRAVA test_frescor_estados.py (L87 revogada em 2.2.0, ver L97) | T |
| L88 | Princípio 1, subitem 1.3 / TRAVA test_espinha.py e test_grafo.py | T |
| L89 | Princípio 7, subitem 7.5 / TRAVA check.py | T |
| L90 | Princípio 5, subitem 5.2 / TRAVA test_espinha.py | T |
| L91 | Princípio 6, subitem 6.4 / TRAVA test_rsi_decisao.py | T |
| L92 | Princípio 3, subitem 3.6 / TRAVA test_ciclo.py | T |
| L93 | Princípio 7, subitem 7.4 | R |
| L94 | Princípio 7, subitem 7.5 | R |
| L95 | Princípio 3, subitem 3.3 / TRAVA test_curta.py | T |
| L96 | Princípio 7, subitem 7.2 / TRAVA check.py com piso.py e relogio.py | T |
| L102 | Princípio 3, subitem 3.5 / TRAVA run_proofs.py | T |

## Observações de fusão

L16 só tinha de único "rodada de alinhamento não é escalação", que está em 6.2. L15 era cópia de L05 mais L06 (hierarquia de fontes em 1.1, fato público só com fonte em 2.5). L22 era o guarda-chuva de L23 a L25 (2.2). L20 foi superada por L67 (1.2). L80 (a muralha) foi revogada na 2.1.8; a 4a negação, que vale para trabalho de Client, voltou na 2.1.9 e continua em 3.1 via L33.

## Pendências abertas (WARDEN)

Cinco ganchos citados no ledger como teste (smoke-test.ps1, smoke-test-studio.ps1, response-guard.ps1, read-shunt-guard.ps1, budget-gate.ps1) não existem na oficina; por isso L36, L79, L45 e L46 ficaram como REGRA apesar de COBERTA no ledger.
## Contagens

35 subitens (P1 5, P2 6, P3 6, P4 4, P5 4, P6 4, P7 6). Leis por princípio: P1 10, P2 14, P3 19, P4 12, P5 9, P6 7, P7 19 = 90 ativas citadas neste arquivo. Ids existentes no ledger: 96 (L01 a L97, com a lacuna L63, número nunca registrado). Inativas 6: revogadas 2 (L80, L87) e absorvidas ou supersedidas 4 (L15, L16, L20, L22). Ativas no ledger 90 (96 menos 6), e todas as 90 aparecem citadas aqui. Travas 39 (8 só de formato, 31 de comportamento); regras sem trava viva 51.

## Estados do Client e topo da ficha (2.2.0)

- Só existem dois estados de Client: `ativo` e `arquivado`. Compatibilidade com `state.json` antigo, em `v2/lib/frescor.py`: `active` = ativo; `retired` e `pontual` = arquivado. Client arquivado mora em `clients/_arquivo/<id>/` e fica fora de medidor e de geração de agente.
- Fechar Task de Client não cobra dívida: refaz o índice, marca o mapa semântico para refazer só dos arquivos mudados e só fecha com o Client em dia (princípio 4, subitem 4.5). Não existe lista de dívidas de conhecimento.
- Onde mora cada coisa de um Client: bloco fixo no topo do `client.md` (template `v2/lib/client-onde-esta.tmpl`, gerado no fechamento). `DESIGN.md` só em `squad/knowledge/DESIGN.md`.
