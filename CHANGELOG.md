# Changelog - Alia Flow

Todas as mudancas relevantes do motor (engine) sao registradas aqui.
Formato baseado em Keep a Changelog. Versionamento semantico adaptado ao produto.
Portugues correto, com acentos. Arquivo salvo em UTF-8 sem BOM; o unico erro e caractere corrompido. Emoji continua fora de peca publica.

## Esquema de versao (o contrato de update)

`MAJOR.MINOR.PATCH`

- PATCH (0.1.x): correcao de doc, adicao modular pequena, scaffolding. NAO muda contrato de
  orquestracao nem a constituicao. Smoke verde obrigatorio.
- MINOR (0.x.0): nova feature/cluster de OPP, retrocompativel. Smoke verde + teste na instancia aplicada.
- MAJOR (x.0.0): mudanca que quebra contrato (constitution, glossario, schema de loops/squads).

Regra de ouro (modularidade): cada OPP do backlog vira UM incremento de versao auto-contido,
testado na instancia viva (a instancia aplicada) antes de fechar. Um update = uma mudanca isolavel e
reversivel. Fluxo: alterar engine -> bump VERSION -> entrada no CHANGELOG -> smoke-test-studio
ALL GREEN -> tag.

## [2.6.9] - 2026-12-10

- Corrige o update que ainda revertia numa instalação real: a varredura de identidade tratava a instalação (que tem `MANIFEST.sha256`) como produto inteiro e acusava o `state.json` e os Clients do operador dentro de `studio/`. Agora `identity_guard` exclui da varredura a pasta de dados do operador (`studio_dir` do `alia.config.json`, padrão `studio`) e as pastas de topo que o `.gitignore` já exclui. Id real em `engine/` ou no `README.md` continua reprovando (provas positiva e negativa em `check.py`)
- `update-online.ps1`: no ROLLBACK por prova vermelha, imprime as linhas `[FAIL]` do `check.py` (antes a saída era descartada e o motivo ficava escondido). O `update-engine.ps1` já mostrava a saída da prova

## [2.6.8] - 2026-12-10

- Sai o orçamento de tokens por sessão (ordem do CEO: a trava parava a roda autônoma). Ficou só o disjuntor de 100 subagentes, cuja mensagem agora só diz que bateu o disjuntor contra laço. Saíram `ORCAMENTO_SESSAO_TOKENS`, reservas, `_troca_reserva_pelo_real` e `ALIA_ORCAMENTO_SESSAO`; as provas de orçamento, reserva e passagem de recusa saíram junto (L85 e `orchestration.md` ajustados)
- A 4ª negação deixa de barrar a sessão principal em `clients/<id>/docs/decisoes/` (plano, página e retomar de Client são coordenação, não domínio). Trava nova: Write em `<raiz>/docs/decisoes/` com nome que começa com id de Client ativo (pasta em `clients/`, sem ler o state.json) é negado, com a mensagem "vai em `clients/<id>/docs/decisoes/<assunto>-<AAAA-MM-DD>`". Provas positiva e negativa em `run_proofs.py`
- Corrige a instalação com padrões: a prova de identidade do operador tomava os nomes de fábrica do estúdio ("Alia Flow", pasta `studio`) como nome vazado e reprovava o update (um cliente voltou para a 2.2.4). `identity_guard` agora ignora nome de fábrica; nome real vazado continua reprovando (casos novos em `check.py`)

## [2.6.7] - 2026-12-07

- Skill jdd 6.0.0: o Acabamento saiu (a skill faz só jornada) e a bateria fechou em 36 de 36 defeitos acusados e 0 acusações falsas. A skill agora vem de uma fonte única e toda cópia é conferida por hash
- `import-project.ps1` volta a rodar: a variável do estado do studio colidia com o parâmetro `-State` (PowerShell ignora caixa) e o ValidateSet derrubava o script. Os textos citam `clients/` em vez de `studio/clients/`. Nova prova em `test_release.py` roda o DryRun e falha se sair diferente de 0
- Fechar Task deixa de ser descoberta recusa por recusa: a recusa lista tudo o que falta, com exemplo; `open` devolve os próximos passos; o revisor independente ganha caminho (`gate.py --modelo`); e `macro-*` deixa de contar como "de outro Client". Prova em `test_fechar_facil.py`

## [2.6.6] - 2026-12-07

- Fechamento de Task não se reprova mais pelo MAP.md que ele mesmo recria (frescor ignora o índice gerado na conferência da base de documentos)

## [2.6.5] - 2026-12-07

- Skill jornada-primeiro renomeada para jdd (Journey-Driven Design), 4.1.0: consultiva por padrão (indica a mudança, blueprint da jornada e plano); modo COORDENAR, quando pedido, delega as correções, prova no app e entrega report do que foi feito e alterado (modelos/report.md).
- Trava de layout: conteúdo dentro de artifacts/<projeto-AAAA-MM-DD>/ de Client fica livre; só o nome da pasta de projeto é regido. Material de Client não trava mais a publicação do motor.

## [2.6.4] - 2026-12-07

- jornada-primeiro 4.0.0: nota medida em bateria com gabarito (36 de 36 defeitos, 0 acusações falsas), acusa só o certo e o resto vai para A conferir, prova por teste de jornada executável, portão reduzido a formato e teste que falha no app.

## [2.6.3] - 2026-12-06

A 2.6.3 troca a skill `jornada-primeiro` 1.0.0 (só texto) pela 2.1.0 (TASK-1264):

- `skills/jornada-primeiro/scripts/mapa_telas.py`: mapa de telas e ligações lido do código React (navegação por estado, abas, diálogos, React Router com guarda e lazy, Next). Saída de até 40 linhas; avisa "MAPA SUSPEITO" (exit 4) quando não entendeu o app.
- `scripts/checar_jornada.py`: portão do relatório. Abre cada arquivo:linha citado, confere a tela no mapa, exige print da tela certa para MEDIDO e prova pendente para "bloqueia" sem MEDIDO.
- `scripts/checar_skill.py`: orçamento, links e contrato com as ferramentas de cada especialista que consome a skill.
- Por quê: no teste da TASK-1263 o especialista só lia código, parou em 14 de 15 chamadas e não confirmou o fim do fluxo. Com a 2.1.0, o mesmo fluxo fechou em 7 de 8 chamadas com o fim confirmado.
- Prova: `python -I skills/jornada-primeiro/testes/test_skill.py` (34 testes, cada trava vista falhando por mutante).

## [2.6.2] - 2026-12-06

A 2.6.2 deixa o medidor de frescor honesto (TASK-1254):

- Mapa de código: quando o projeto tem o mapa que se refaz sozinho (`{codePath}/.trail/hook.cjs`), o medidor dá em dia com `fonte="graft"`. O mapa do graphify passa a ficar velho com 10 ou mais arquivos de código mais novos que ele, ou quando passa do limite de idade (`DIAS_VELHO`) com pelo menos 1 arquivo novo. Antes, um mapa velho com exatamente 10 arquivos novos saía em dia.
- Base de documentos: quando a instância alimenta uma base externa de documentos (marca `studio/base-docs/<id>.json`, tocada a cada rodada), o medidor compara a marca com os `.md` mais novos do Client e responde `SEM_BASE`, `OK` ou `VELHO`. Com a base, o mapa de documentos do graphify deixa de contar como motivo. `avaliar_client` devolve a chave nova `base_externa`.
- Ficha do produto atrasada passa a deixar o Client velho.
- Prova: `v2/proof/test_frescor_estados.py` cobre 10 arquivos novos = velho, 9 = em dia, 30 dias = velho, mapa que se refaz = em dia, base em dia e base velha, ficha atrasada = velha, ficha que cita a versão = em dia. O mutante `novos >` no lugar de `novos >=` faz a prova falhar.

## [2.6.1] - 2026-12-05

A 2.6.1 corrige um defeito da fonte de notas (TASK-1248):

- O `~/.claude.json` real pode ter duas chaves para o mesmo studio (uma com barra invertida, outra com barra normal). O motor parava na primeira e avisava "configurada mas não conectada" mesmo com a fonte conectada. Agora vale o servidor em qualquer chave que aponte para o studio.
- Prova: `v2/proof/run_proofs.py` tem a prova das duas chaves (a primeira sem servidor) e o mutante que devolve o `break` e faz a prova falhar.

## [2.6.0] - 2026-12-05

A 2.6.0 faz a fonte de notas conectada virar obrigatória (TASK-1248, mandato do CEO):

- Quem tem um app de notas conectado por ponte MCP passa a usá-lo como fonte de conhecimento: buscar nele primeiro, começando pela nota "LEIA PRIMEIRO" do assunto; nota de histórico conta o passado, não a regra de hoje; só depois ir ao disco. Mudou fonte em disco, a nota é atualizada na mesma entrega, só pela ponte. Ponte fora do ar: uma linha e disco, sem inventar nota.
- Quem não tem a fonte não usa a feature: sem o arquivo `studio/fonte-de-notas.json` na instância, nada muda e a abertura da sessão sai igual à de antes.
- Com o arquivo e o servidor conectado (no `.mcp.json` do studio ou no `~/.claude.json`), a abertura da sessão traz o aviso `[FONTE DE NOTAS]` com a regra, em até 400 caracteres. Com o arquivo e sem o servidor, vem uma linha só dizendo que está configurada mas não conectada. O motor só lê o nome do servidor, nunca copia comando, variável de ambiente nem segredo, e nunca cria o arquivo.
- Correção: o comando de passagem de sub-sessão agora grava em `studio/coordination`, pasta que o layout do studio aceita; antes apontava para `artifacts/coordination`, que o layout reprovava (R2).
- Lei L103 e o documento `knowledge-source.md` na pasta de governança do motor.
- Prova: `v2/proof/run_proofs.py` ganhou as provas "fonte de notas:" (HOME falso, arquivo ausente, servidor no `.mcp.json`, global e do projeto, nome parecido, JSON quebrado, teto de 400 caracteres e mutante que remove a injeção e faz a prova falhar). As provas de abertura que dependiam do HOME real agora usam HOME falso.

## [2.5.0] - 2026-12-03

A 2.5.0 troca o limite de ajudantes por orçamento de gasto (TASK-1229):

- Acabou o limite de 20 ajudantes por sessão. Ele parou trabalho em 26 sessões e não segurava custo: uma sessão gastou 38,5 milhões de tokens com 19 ajudantes sem o limite disparar. Agora a sessão tem orçamento de 10 milhões de tokens, medido pelo gasto real de cada ajudante (`ALIA_ORCAMENTO_SESSAO` ajusta o valor).
- Ajudante que ainda está rodando já conta com uma reserva de 700 mil tokens, a média medida. Se o gasto real não chegar, a reserva continua contando, e o gasto nunca é contado como zero.
- Um disjuntor de 100 ajudantes por sessão fica só contra laço descontrolado.
- Quando o orçamento acaba, a resposta deixa de ser uma parada seca: vem o comando pronto da passagem (`passagem.py`) para o trabalho seguir numa sessão nova. Toda negação grava `orcamento_esgotado` ou `disjuntor_subagentes` no registro.
- Lei L102: a Alia abre sub-sessão sozinha quando a frente é independente, quando a sessão chega perto de um limite ou quando o CEO pede trabalho em paralelo. A sub-sessão nasce com brief, Task, teto e um aviso de uma linha. Ela nunca herda autorização para publicar, enviar mensagem a terceiros ou mexer em dinheiro ou credencial.
- Prova: `v2/proof/run_proofs.py` tem provas positivas, negativas e mutantes de orçamento, reserva, disjuntor e da cláusula de autorização.

## [2.4.0] - 2026-12-01

A 2.4.0 traz 15 mudanças:

- A Alia agora procura a skill certa antes de cada tarefa e registra qual escolheria e por quê. A escolha começa em modo sombra (só observa e mede, sem mostrar nada na tarefa), e a chave de ligar a oferta continua DESLIGADA: só liga quando acerto e segurança passam das metas medidas.
- Toda skill nova passa por uma varredura de segurança antes de entrar, e o que muda numa skill já instalada é detectado por trava de conteúdo.
- Quando o mesmo tipo de tarefa aparece 3 vezes no dia sem skill, a Alia rascunha uma. Ativar a skill nova exige outra mão (prova e dono), nunca a própria autora.
- Cada erro vira lição com destino certo (regra, skill ou ficha do Client), em vez de ficar solta no registro. Lição que se repete passa a ser contada, com corte ajustável.
- A ficha de cada Client ganhou um primeiro nível que entra em toda tarefa, e o especialista nasce com piso de contexto do Client.
- Rotinas agendadas com custo medido por rotina, e a ficha é reescrita toda sexta com aprovação só da diferença.
- Todos os especialistas gerados passam a carregar as mesmas regras comuns, e a geração reprova quando alguma falta.
- O custo de especialista rodando em segundo plano agora é medido e gravado no registro.
- O mapa do projeto passa a ser exigido também quando a varredura é feita por Bash ou PowerShell, não só pelas ferramentas de busca.
- A rotina da chave de escolha automática ganhou uma amostra medida, para decidir com dado e não com palpite.
- A detecção de qual agente está rodando (incluindo o OpenCode) ficou mais firme.
- A skill principal ganhou um arquivo de gatilhos próprio, mantido em sincronia.
- O produto leva só o registro das skills que ele mesmo entrega, gerado por script; a atualização nunca sobrescreve o registro de skills da instância.
- A prova ficou maior e passou a montar o próprio cenário, sem depender do que já existe na máquina; cada trava foi vista falhando ao quebrar a regra de propósito. Limite declarado: a prova de tempo total oscila no limite quando a máquina está carregada, e a 2.4.0 não foi testada no Codex.
- O tempo total da prova deixou de reprovar e passou a ser só anotado (linha [MEDIDO], com [ATENCAO] acima do limite); as travas de latência do hook, do Stop e do relógio isolado continuam reprovando.

## [2.3.0] - 2026-11-29

Prontidão do produto medida pelo motor (TASK-1144, TASK-1148). Medido: o nível de maturidade de um Client de software era digitado à mão num `.md`, e nada barrava um deploy de Production nem uma resposta "pode lançar" sem medição. Nesta versão o motor mede o produto, não só a Task. Tudo aditivo (MINOR): nenhum termo do glossário foi redefinido ou removido.

- Lei: Princípio 7, subitem 7.7 (prontidão se mede no produto: nível 0 a 4 por parte, calculado de provas em ambiente real, protótipo é nível 0, LANÇADA exige nível 4 nas partes que bloqueiam mais aceite escrito do CEO). L98 a L101 no `law-ledger.md`; 5 termos novos no glossário; remissão na constituição (Princípio III).
- Medidor: `v2/bin/prontidao.py` (casca) sobre `v2/lib/maturidade.py`. Lê `docs/maturidade.json` do Client, executa provas por tipo aceito, calcula o nível, grava a medida e a base da catraca. Saída `[PRODUTO COM BLOQUEIO]` com exit 0 (em dia), 1 (bloqueio), 2 (registro ausente), 3 (prova inexecutável, nunca passa calado). Blocos padrão (banco, isolamento, credencial) atrás de um adaptador de banco; `apoio` como campo opcional.
- Portão de deploy de Production: hook PreToolUse (`v2/lib/portao_deploy.py`, ligado no despachante) nega `vercel --prod` e `promote` de Client com bloqueio ou LANÇADA sem mapa. Reconhece prefixos de ambiente, `env`, `npx`/`pnpm dlx`/`bunx` e `vercel@versão`; o valor de `-t`, `--token` e de qualquer variável `*TOKEN*` é mascarado no ledger. Preview passa. Aprovação vale para uma implantação, numa janela de 30 min.
- Verificação pós-deploy: PostToolUse (`prontidao.py --pos-deploy`) confere, com credencial somente leitura, se a produção subiu sem portão; sem credencial, exit 3. Furo declarado: deploy por push com integração git só é pego depois, e avisado.
- Aceites fora do alcance do autor: `docs/aceites-ceo.json` só se escreve pela porta única (`--registrar-aceite`); o despachante nega escrita direta nele e nos transcripts de sessão. Citação do CEO só vale se estiver no transcript; sem transcript, só vale com o evento `aceite_registrado` de mesmo sha no ledger. O número de partes do mapa não cai sem aceite.
- Response-guard de prontidão (REGRA 5, `prontidao_mode: bloqueio`): "pode lançar" e "como estamos" sem medição citada e datada são bloqueados uma vez por turno. Calibrado pelo warden em 28/11/2026 sobre as respostas finais de turno de sessões reais do operador (cerca de 3,8 mil; pegou cerca de 0,2%, nenhum falso positivo claro); o corpus não vem no produto, então o número não é reproduzível por quem baixa. Falha aberta se o yaml sumir (declarado).
- LANÇADA lida do mapa: `client-truth.md` (LEI 2) e `quality-gate.md:52` derivam LANÇADA de `v2/lib/claims_prontidao.py`, nunca do texto do autor.
- Dono e abertura: a ponte (`v2/squad/bridge.ps1`) não gera Client com `docs/maturidade.json` sem `dono_prontidao` ou com dono inexistente; o IDENTIFICA declara o dono; a abertura da sessão mostra o aviso `[PRODUTO COM BLOQUEIO]`; o fechamento de Task de Client recusa PASS com exit 2 ou 3 do medidor.
- Piloto: um Client de software real ganhou o registro de 22 partes; o medidor o reprova com os bloqueios reais (nível 0 de 4). Nada foi implantado nem publicado.
- Challenge Round (executa, revisa e desafia por mãos diferentes): 6 correções numa volta única (aceite verificado por evento no ledger, transcripts protegidos, parser do portão e máscara de token, CLI renomeado de `maturidade.py` para `prontidao.py` sem remendo de `sys.modules`, import tardio no portão, redação das leis L98 a L101).
- Catraca de pastas: `pulso.json` entrou em `perfis.estudio.raiz_arquivos` do `v2/lib/layout-manifesto.json`. O motor grava esse arquivo ao lado do `state.json` por desenho (`v2/lib/paths.py`), e a catraca o acusava como item novo na raiz do estúdio.
- Prova: `python v2/proof/check.py` com os testes novos de medidor, portão, aceite, claims, guard e ponte; cada trava vista falhando ao quebrar a regra de propósito. Furos declarados: driver real de banco não exercitado contra banco vivo; paráfrase fora da lista do guard passa; a promessa da página pública só é pega pelo bloco de jornada.

## [2.2.4] - 2026-11-25

Uma regra só para o id de Client (TASK-1108). Medido pelo courier: `scripts/check-public-surface.ps1` tinha regex própria de palavra inteira para todo id do registro, e não usava a regra de contexto da 2.2.3; o `-RequireIdentityRegistry` do empacotamento reprovava 14 arquivos pela palavra comum "integridade" e nada publicava. Causa: duas medidas da mesma regra, escritas duas vezes.

- `v2/lib/identity_guard.py`: a regra do id fica em `_client_id_match` (palavra inteira para todo id; só contexto de Client para os de `_ID_PALAVRA_DO_PRODUTO`), usada por `find_identity_leak_with` e por um modo de linha de comando, `--scan-ids <spec.json>`, que varre uma lista de arquivos de uma vez.
- `scripts/check-public-surface.ps1`: perde a regex de id e a de autorreferência ao nome do studio; monta a lista de arquivos e delega ao `identity_guard.py` (um processo python para todos). Sem python ou sem o módulo, reprova (nunca passa calado).
- Nenhum id foi trocado e nenhum outro id foi afrouxado: todo id fora do conjunto continua reprovando como palavra inteira.
- Prova: `v2/proof/check.py` roda o script real numa fixture com os ids `integridade` e `cliente-exemplo`. A palavra solta passa; `clients/<id>/`, `<id>-agente`, `Client <id>` e o outro id reprovam. Negativo: com o conjunto esvaziado no módulo, a palavra solta passa a reprovar, o que prova que o script delega. Visto falhando antes do conserto: o script antigo reprovava a palavra solta e deixava passar `<id>-agente`.
- Tempo da prova (teto de 30 s mantido): `v2/proof/check.py` reprovava só em "tempo total ate 30 s x fator" (46,2 a 47,3 s com a máquina livre). Os 16 disparos do hook (E01, E03, E21) em fila passaram a um pool, com a cadeia E01 em série numa thread (o marcador de arquivo exige ordem) e um ledger por disparo; o mutante do relógio (dispatch que dorme 1 s) sobe junto das baterias em vez de rodar no fim; `identity_guard.py` reaproveita a regex do studio (cache). Nenhum caso removido, nenhum negativo enfraquecido. Medido depois, em 6 rodadas (3 do warden, 3 do courier): de 31,8 s a 33,8 s, com fator de x1,42 a x1,53, sempre abaixo do limite efetivo de 43 a 44 s.

## [2.2.3] - 2026-11-25

Correção de furo da trava de identidade (TASK-1106). Medido: `python v2/proof/check.py --repo <produto>` reprovava só na varredura de identidade real, porque o operador cadastrou um Client cujo id é também uma palavra de uso legítimo do produto (`docs/INTEGRIDADE.md`, agentes, governança). O guard acusava toda ocorrência da palavra. Nesta versão:

- `v2/lib/identity_guard.py`: id de Client que é palavra do próprio produto só reprova em contexto que identifica o Client: `clients/<id>` (barra normal ou invertida), `<id>-<agente>` e o id como valor de campo do `state.json`. A palavra solta passa. Todo outro id continua reprovando como palavra inteira, como antes. Nenhum id foi trocado, nenhum nome de operador entrou no código.
- `v2/lib/client-onde-esta.tmpl`: a linha do código real diz que o `codePath` é o código publicado, e uma linha própria diz que trabalho em andamento fora dele fica em `artifacts/` (o bloco segue com 10 linhas).
- `v2/lib/identity_guard.py`: o contexto também pega a prosa (`o Client <id> pediu`, `client: <id>`, `"client_id": "<id>"`), e as regexes por conjunto de ids passam a vir do cache (`_id_regexes`), compiladas uma vez em vez de remontadas a cada linha da varredura.
- Prova: `v2/proof/check.py` cobre a palavra solta (passa), `clients/<id>/`, `<id>-agente` e o campo do `state.json` (reprovam) e outro id (reprova como antes), cada negativo visto falhando antes do conserto.

## [2.2.2] - 2026-11-24

Um medidor só para o conhecimento do Client (TASK-1097). Medido: `v2/lib/frescor.py` olhava só o mapa de documentos e contava mapa ausente como em dia; `scripts/graph-check.ps1` olhava também o mapa de código mas não conhecia `clients/_arquivo`. Um mesmo Client aparecia OK num e com 94 arquivos de código mais novos que o mapa no outro. Nesta versão:

- `v2/lib/frescor.py` é o único medidor. `avaliar_client` devolve também `mapa_codigo`, `motivos` (texto humano) e `como`. Client ativo: mapa de documentos ausente, índice ausente, mapa falso (`graph.json` ilegível, sem nodes ou sem `GRAPH_REPORT.md` ao lado), `codePath` quebrado, mapa de código ausente ou com mais de 10 arquivos de código mais novos deixam de estar em dia (veredito VELHO). Sem `codePath` declarado não há cobrança de código. Arquivado fica fora.
- O fechamento da Task de Client (`recibo_de_fechamento`) atualiza o mapa de código velho com `python -m graphify update <codePath>` (falha com motivo, nunca derruba), reavalia e tem uma trava única: se o Client não ficou em dia, recusa listando os motivos e o como (`/graphify clients/<id>/squad/knowledge`, `/graphify <codePath>`, "corrigir codePath no client.md").
- `scripts/graph-check.ps1` aposentado e removido do conjunto de release e do `identity_guard.py`; as referências vivas passam a `python v2/bin/frescor.py --check`.
- Princípio 4, subitem 4.5: a linguagem (ativo, arquivado, em dia, entrega) declarada uma vez, com a trava em `v2/lib/frescor.py`.
- Prova: `v2/proof/test_frescor_estados.py` cobre cada estado pelo negativo (docs ausente, falso, `codePath` quebrado, 11 arquivos novos contra 10, código ausente, arquivado fora, recibo que recusa e que aceita com o `graphify update` simulado). Fixtures de `check.py`, `test_grafo.py` e `test_task.py` passaram a usar mapa autêntico.

## [2.2.1] - 2026-11-24

Correção de furo da 2.2.0 achado na propagação ao estúdio (TASK-1096). A 2.2.0 criou o estado "arquivado" com o Client em `clients/_arquivo/<id>/`, mas o manifesto de layout não conhecia `clients/_arquivo`, e o `layout --check` do estúdio acusava "NOVO fora do manifesto: clients/_arquivo/<id>" para cada arquivado. Nesta versão:

- `v2/lib/layout-manifesto.json` declara `clients_opacos: ["_arquivo"]`; `v2/lib/layout.py` trata `clients/_arquivo` como pasta opaca (portão e varredura), conteúdo interno não é varrido. Nenhuma outra regra foi relaxada.
- Prova: `v2/proof/test_layout.py` ganhou positivo (`clients/_arquivo/x` passa no portão e no sweep) e negativo (sem a declaração no manifesto, reprova). `python v2/proof/check.py` verde.

## [2.2.0] - 2026-11-24

Mudança de governança (TASK-1096, aprovada pelo CEO em 24/11). Os 7 princípios viram a fonte viva (`engine/governance/principios.md`) e o ledger de leis vira histórico. Nesta versão:

- **Estados do Client (B1).** Só `ativo` e `arquivado`. Compatibilidade no código (`v2/lib/frescor.py`): `active` = ativo; `retired` e `pontual` = arquivado. Client arquivado mora em `clients/_arquivo/<id>/` e fica fora de medidor (`clientes_ativos`) e de geração de agente (o gerador ignora pastas começadas em `_`).
- **Fechamento refaz, não cobra (B2).** `task.py close` (done, Task de Client) roda o índice (`kb-index`), marca o mapa semântico para refazer só dos arquivos mudados (`squad/knowledge/graphify-out/refazer.json`), regrava o topo da ficha e confere `DESIGN.md` fora de `squad/knowledge/` (aviso no recibo). Recusa só se índice ou mapa não puderam ser refeitos. `ficha ATRASADA` não reprova mais. Lista de dívidas morreu: `studio/conhecimento-dividas.txt` não é lida, `_checar_divida` saiu de `frescor`. Lei nova L97; L87 revogada.
- **Topo da ficha (B3).** Bloco fixo "onde está cada coisa" (até 10 linhas) no topo de cada `client.md`, gerado do template `v2/lib/client-onde-esta.tmpl`. Saíram `engine/governance/client-anatomy.md`, `v2/bin/anatomia.py`, `test_anatomia.py` e a leitura de `studio/anatomia-baseline.txt`.
- **Testes citados e inexistentes (C).** `smoke-test.ps1`, `smoke-test-studio.ps1`, `response-guard.ps1`, `read-shunt-guard.ps1` e `budget-gate.ps1` não existem na oficina e não foram recriados (a trava, quando existe, vive no v2). Cada lei que os cita foi anotada na coluna de teste do ledger; lei cuja única máquina era um deles foi rebaixada a SEM TESTE; o `LAW-MAP.md` leva a mesma nota nas leis dos três guards.
- Prova: `python v2/proof/check.py` verde; `test_frescor_estados.py` (novo, com negativo) substitui `test_frescor_divida.py`.

## [2.1.16] - 2026-11-24

A 2.1.16 saiu em 24/11 e trouxe a anatomia do Client (TASK-1095):

- Doc `engine/governance/client-anatomy.md`: tabela única de caminho canônico (o que mora onde, quem lê, quem atualiza) e a ordem de leitura em 6 passos. Ligado no `engine/MAP.md`.
- Decisão do DESIGN.md: caminho único em `squad/knowledge/DESIGN.md`. É conhecimento, lido antes de produzir, e entra no MAP/edges via `kb-index`. A pasta `brand/` é para ativos, não para o DESIGN.md.
- Trava `v2/bin/anatomia.py`: reprova FALTA de `client.md`, `squad/squad.yaml`, `squad/knowledge/MAP.md` e `squad/knowledge/edges.json`; reprova FORA quando o DESIGN.md está na raiz, em `docs/` ou em `brand/`. Ligada em `v2/proof/check.py`.
- Teste `test_anatomia.py` com prova pelo negativo (11 PASS).
- 10 problemas reais em 6 Clients, calados por `studio/anatomia-baseline.txt` com prazo 2026-12-08.

## [2.1.15] - 2026-11-24

A 2.1.15 saiu em 24/11 e trouxe 1 correção de causa (TASK-1092/1093, conhecimento-vivo):

- Dívida de mapa não cala mais ficha nem índice. Em `v2/lib/frescor.py`, `avaliar_client` deixava uma linha de `studio/conhecimento-dividas.txt` calar TUDO (mapa semântico, índice e ficha). Caso real medido: um Client ficou com a ficha (`client.md`) 3 versões atrás do CHANGELOG do produto por 11 dias, e dezenas de entregas fecharam com recibo "em dia", porque CALADO não reprova o recibo. Agora a dívida só cala o mapa semântico (o único que custa modelo); índice e ficha custam zero e nunca calam. O `como_resolver` do recibo em `v2/bin/task.py` diz o mesmo. Prova pelo negativo em `test_frescor_divida.py`: sem `and not barato_velho` a prova reprova (2 FAIL); com ele, passa.

## [2.1.14] - 2026-11-23

A 2.1.14 saiu em 23/11 e trouxe 3 mudanças:

- Provas de tempo com fator de máquina (L96, TASK-1069). A prova falhava por carga alheia (outros programas abertos disputavam a CPU; a 2.1.13 falhava igual). Agora `check.py` e `relogio.py` medem o piso da máquina (mediana de partidas de `python -c pass`, `v2/proof/piso.py`) e os limites de 150 ms, 300 ms, 300 ms e 30 s valem vezes `max(1, piso / 45 ms)`, com teto x3 (acima disso a prova falha com "máquina carregada demais para medir"). Toda linha imprime piso, fator e limite efetivo. A referência de 45 ms é valor de partida, ainda não medido com a máquina ociosa. Prova pelo negativo: um dispatch com sleep de 1 s reprova mesmo com o fator.

- Ponta mais barata (L94, mandato do CEO, TASK-1067). Antes de escolher a rota, o IDENTIFICA responde resultado, vida e menor ponto a mexer; resultado descartável mexe na superfície, nunca no sistema. Já estava gravada em `engine/orchestration.md` e no `law-ledger.md` (SEM TESTE, é julgamento).
- Faixa curta (L95, TASK-1068): `alia task curta` para mudança pequena de texto, sem passar pela rota completa de agentes. O comando abre a Task em modo curta, aplica, confere de forma mecânica (texto novo entra 1 vez, resto do arquivo byte a byte igual), grava o veredito no ledger com ator `script:curta` e hashes, e fecha com a lição. Recusa, sem tocar no arquivo, tudo que não for .md ou .txt, kernel, âncora que não aparece 1 vez, texto novo ou trecho trocado com mais de 20 linhas e client ou project inválidos. Conferência que falha restaura o original. A sessão nunca aprova o próprio trabalho: não há `--veredito`, e o close só aceita esse evento de Task com `faixa: curta` e se o arquivo ainda tem o hash gravado; close que falha grava `curta_desfeito`. Prova em `test_curta.py`, com mutante na conferência e na regra do close. Código em `v2/lib/curta.py`.

## [2.1.13] - 2026-11-15

A 2.1.13 saiu em 15/11 e trouxe 2 mudanças:

- A trava do kernel deixa de negar `engine/` de qualquer projeto (TASK-1020). `engine/` só é kernel quando a pasta ao lado é raiz de motor (existem `AGENTS.md` e `CONTRACTS.md`, na raiz ou em `v2/`); a pasta `engine/` de um app de cliente (por exemplo `houses.py` de um app de cliente) volta a ser escrita livre. Caminho relativo resolve pelo cwd antes de decidir, e o que não resolve (relativo sem cwd, `~`, `$VAR`) continua negado. A fonte do motor (`clients/alia-flow-lab/`) segue isenta, como antes. Prova em `test_ciclo.py` (T1020), com mutante em cada trava. L92 no law-ledger.
- Furo de Bash fechado: `python`, `node`, `pwsh` com script inline (`-c`, `-e`, `-Command` ou heredoc) que cita caminho de kernel agora é negado pelo mesmo `_is_kernel_path`; citando caminho fora do kernel, passa. Continuam escapando, de propósito e registrados como SEM TESTE (L93): script em arquivo e caminho montado em runtime dentro do script.

## [2.1.12] - 2026-11-12

A 2.1.12 saiu em 12/11 e trouxe 1 mudança:

- Os arquivos auxiliares do ledger (`activity.jsonl.<nome>.json`: `idx`, `grafo`, `subagentes`, `custo`, `recibos`, `tarefas`, `licoes`) agora são declarados num lugar só, a constante `SIDECARS` em `v2/lib/ledger.py`, e o portão de layout (`layout.py`, inclusive `--check`) aceita todo arquivo que segue esse padrão. Antes, cada arquivo novo do ledger aparecia como "novo fora do manifesto" até alguém listá-lo por nome. Um `activity.jsonl.lixo.json` não declarado continua reprovando. Os pontos que montavam o caminho na mão (`dispatch.py`, `grafo_gate.py`, `pacote.py`, `ledger.py`) passam a usar `ledger.sidecar_path`, que recusa nome não declarado. Prova em `test_layout.py`, com mutante.

## [2.1.11] - 2026-11-11

A 2.1.11 saiu em 11/11 e trouxe 5 mudanças:

- A Task agora carrega a fase do loop (`analyze`, `plan`, `assemble`, `delegate`, `execute`, `validate`, `report`) e uma lista de recibos, e o comando novo `alia task phase` avança a fase. O recibo é gravado pelo motor a partir do evento `phase_transition` no ledger, nunca por texto do agente, e a ordem é imposta em código, sem modelo. Nesta etapa o modo é sombra: nada bloqueia, e a transição fora de ordem só grava `phase_shadow` no ledger com o que teria sido recusado; com `--estrito` ela é recusada. Risco R1 pode usar `--atalho` (plan e assemble viram recibo de uma linha gerado em código). Task antiga, sem fase, abre e fecha como antes. Os 5 nomes do protocolo não mudam; o mapeamento 5 -> 7 está em `v2/CONTRACTS.md`.

- Cada trava agora sabe quem age (F2, TASK-956). O ator vem só do payload do gancho (`agent_id` e `agent_type`; sem eles é a sessão principal) e a chave das travas passa a ser sessão mais ator: mapa lido pelo grafo, teto de sub-agentes, delegação e espinha. Um especialista não herda a leitura do mapa de outro nem da sessão principal, e cada ator tem o próprio contador. Os eventos do ledger ganham o campo `ator`, então o ledger passa a dizer quem foi barrado. Host que não informa identidade (matriz `identidade: false`) recebe aviso e o evento `furo_identidade`, nunca bloqueio às cegas. Nenhuma trava lê transcript de sub-agente. `alia task phase` e a opção global `--ator` entram na CLI `alia`. O gancho passa a rodar com `python -s` (tira o site-packages do usuário do caminho; o despachante só usa a biblioteca padrão), no settings do motor, da release e no `migrate.py`, que regrava o settings a cada `update-engine`.

- O pacote do especialista (F3, TASK-956). `brief.py open` de um Client com mapa agora monta um pacote: o brief mais o trecho do mapa (Summary, God Nodes e o hub da área, no teto de 120 linhas e de tokens), com hash gravado em disco; sem o campo `mapa` o pacote é recusado. O prompt do Agent leva `[pacote:<hash>]`, o gancho confere e grava o recibo (fase `delegate`, por `agent_type`, porque o `agent_id` só nasce depois do spawn) e a trava libera a busca do especialista com recibo. Sem pacote só registra `delegacao_sem_pacote` (modo sombra). Volta também o teto global de 40 sub-agentes por sessão, somando todos os atores.

- VALIDATE vira passo próprio e o custo por tarefa passa a ser gravado (F4, TASK-956). O PLAN (`alia task phase --para plan --criterios JSON --teto-tokens N`) grava `criterios` verificáveis (cada um com "como provar") e `teto_tokens` no recibo; risco R1 usa o atalho com um critério gerado do objetivo; os critérios entram no pacote. O comando novo `alia task validate` grava o veredito critério a critério (PASS ou FAIL, sempre com evidência; critério sem evidência não passa) e compara o ator da F2: validador igual ao executor registra `validador_igual_executor` (recusa com `--estrito`). O `close` sem veredito registra `fechou_sem_veredito` (modo sombra). No `SubagentStop`, o custo do sub-agente é somado à Task do pacote ou do recibo e, acima do `teto_tokens`, grava `teto_estourado`. Edit ou Write da sessão principal no codePath do Client durante o `execute` de uma tarefa delegada grava `orquestradora_no_dominio` (sombra) e o VALIDATE reprova. Prova: `v2/proof/test_validate.py`.

- O REPORT fecha o loop (F5, TASK-956). Quando a tarefa teve FAIL no validate, `teto_estourado`, `orquestradora_no_dominio` ou recusa de trava, a passagem para `report` (e o `close`) grava uma lição estruturada no registro do Client (`<ledger>.licoes.json`, fora do `state.json`, que o gancho não lê): o que falhou, a causa, a trava instalada (ou "nenhuma") e o status. Tarefa nova do mesmo Client recebe as lições abertas (id, título e causa) no pacote e no recibo de analyze; o `plan` que não cita nenhuma delas (`--plano` ou critérios, pelo id `LIC-001`) registra `licao_ignorada`, em modo sombra. Fechar uma lição (`alia task licao-fechar`) exige o nome da prova ou trava que a cobre. `rsi_reincidencia.py --licoes` lê o registro e aponta o motivo que voltou. Prova: `v2/proof/test_licoes.py`.

## [2.1.10] - 2026-11-11

A 2.1.10 saiu em 11/11 e trouxe 1 mudança:

- Nova skill `pagina-para-o-operador`: todo relato que pede leitura ou aprovação do operador (plano, revisão, relatório, comparação) vira página HTML animada e em linguagem leiga, vestida com o `DESIGN.md` do Client (ou do studio, ou da base), com números separados em garantido e meta, movimento parado sob reduced-motion e conferência em três larguras antes de entregar. Vem com uma base genérica (`base/referencia-generica.html`) e uma linha de ligação no FECHA de `engine/orchestration.md`; os 5 passos não mudam de nome.

## [2.1.9] - 2026-10-02

A 2.1.9 saiu em 02/10 e trouxe 1 mudança:

- Volta a regra de delegação removida por engano na 2.1.8: a sessão principal não escreve trabalho de Client (`clients/<id>/`) sem acionar o especialista do squad. A muralha e a liberação por frase continuam fora.

## [2.1.8] - 2026-10-02

A 2.1.8 saiu em 02/10 e trouxe 2 mudanças:

- Saiu por inteiro o bloqueio que impedia a Alia de executar o que o CEO pede: sem muralha de delegação, sem frase mágica de liberação, sem prazo de 60 minutos, sem o gancho de prompt (L80 revogada).
- Saiu também a negação que barrava escrita em `clients/<id>/` sem sub-agente visto na sessão; as outras proteções (kernel, segredo, identidade, publicação, pastas) continuam.

## [2.1.7] - 2026-10-01

A 2.1.7 saiu em 01/10 e trouxe 3 mudanças:

- Toda Task passa a fechar com a lição aprendida: `alia task close` exige `--licao` (15 a 400 caracteres), `register-task -Licao` repassa, e a lição cai na caixa do RSI para virar insumo.
- O padrão do RSI passa a ser decidido pela Alia em até 3 dias (`v2/bin/rsi_decisao.py`, com `test_rsi_decisao.py`): relatório parado além do prazo reprova, e o texto do RSI (`rsi.md`, `rsi.yaml`) diz quando promover e quando arquivar.
- O filtro de ruído da reflexão de sessão deixa de transformar aviso de manutenção em aprendizado pendente.

## [2.1.6] - 2026-10-01

A 2.1.6 saiu em 01/10 e trouxe 4 mudanças:

- O portão de pastas ganhou `--perfil auto`: a conferência da instância passa a usar o perfil da instância, e não o da oficina.
- O gancho deixou de barrar por engano `cd x; mv` e comando com aspas contendo espaço, e também `mv` cujo destino é uma pasta.
- Nova `alia task retire`; `register-task -Status retired` agora falha alto, e `task-sweep` retira as Tasks de fato.
- A prova oficial (`check.py`) ficou mais rápida, em torno de 24 s.

## [2.1.5] - 2026-10-01

A 2.1.5 saiu em 01/10 e trouxe o portão de pastas e o fechamento das pendências da 2.1.4:

- Novo portão de pastas (`v2/lib/layout.py`, `layout-manifesto.json`, `test_layout.py`), ligado ao despachante: pasta fora do desenho do manifesto é barrada, a lista de exceções só encolhe e `--sweep` apenas lista, sem mexer em nada.
- A trava do mapa passou a tratar `/scratchpad/` como infraestrutura e a ignorar linha do registro que não seja um objeto.
- A prova oficial ganhou trava de execução no `check.py`, e a mensagem da cópia verificada agora indica o uso com `--repo`.
- As medidas de latência da prova oficial passaram a rodar isoladas, depois do pool de provas (`v2/proof/relogio.py`), sem mudar as metas, para a disputa de CPU não reprovar a prova.

## [2.1.4] - 2026-10-01

A 2.1.4 saiu em 01/10 às 18:20 e trouxe 6 mudanças:

- A trava do mapa só conta como lido quando o relatório foi aberto de verdade ou o mapa foi consultado; ler o mapa de um Client não libera outro, e `ls` ou citar o relatório não valem.
- Busca sem pasta a partir da raiz do estúdio não libera mais tudo, e busca por caminho absoluto passa a ser conferida.
- As pastas de infraestrutura só ficam isentas na raiz do estúdio.
- `2>/dev/null` deixou de ser tratado como escrita.
- Despachar uma Task com a sessão informada agora liga a Task à sessão.
- O adaptador Codex registra a leitura do mapa do jeito que a trava nova aceita, e a prova oficial deixou de reprovar por disputa de CPU.

## [2.1.3] - 2026-10-01

A 2.1.3 saiu em 01/10 e fechou os furos achados na revisão dos ganchos, da espinha e do empacotamento:

- Os guardas deixaram de ser contornados por comando em várias linhas, caminho com `..`, caminho relativo, nome curto do Windows e comando codificado; publicar só é reconhecido como comando, e ler ou editar o script de publicar não é mais barrado.
- A liberação do CEO agora vale também para escrever dentro de uma pasta de cliente, e ninguém consegue forjar a liberação nem o marcador de check verde.
- Segredo em minúscula e `Bearer` passam a ser barrados; `task-...` deixa de ser confundido com segredo; edição em lote tem o mesmo guarda; queixa do CEO não libera mais a sessão principal.
- Dois ganchos ao mesmo tempo não se atropelam mais (contador de subagentes, liberação, mapa do grafo), e a prova de empacotamento passou a ser obrigatória antes de empacotar.
- A prova nunca mais pula calada: identidade e reincidência rodam sempre, e prova pulada reprova na cópia de empacotamento.

## [2.1.2] - 2026-10-01

A 2.1.2 saiu em 01/10 e trouxe quatro mudanças:

- A sessão principal agora consegue publicar: um comando único (`scripts/publish-release.ps1`) empacota, copia, commita e envia, e o check verde passa a valer para o repositório do produto (`python v2/proof/check.py --repo <caminho>`). A mensagem de recusa ensina o comando.
- A muralha deixa passar só os comandos de publicar e de atualizar o motor; o resto continua barrado.
- Uma notificação de tarefa em segundo plano, ou uma frase entre aspas, não libera mais a sessão principal por engano.
- Uma prova nova percorre o ciclo inteiro (abrir, delegar, entregar, fechar, memória, publicar, atualizar) e reprova se alguma etapa ficar sem ninguém autorizado.

## [2.1.1] - 2026-10-01

A 2.1.1 saiu em 01/10 e trouxe uma mudança:

- Procurar dentro de um arquivo só já não exige ler o mapa antes: só varrer pasta exige. Isso deixava perguntas simples bem mais caras.

## [2.1.0] - 2026-10-01

A 2.1.0 saiu em 01/10 e trouxe sete mudanças:

- Toda Task passa por um só caminho: só abre em projeto cadastrado, só fecha com veredito e com a prova existindo no disco.
- O especialista só recebe trabalho depois que o líder do time aceitou a Task, em qualquer agente que tenha o gancho.
- Uma sessão chama no máximo 20 subagentes; o 21º é recusado com aviso.
- Antes de varrer o código, a Alia lê o mapa ou o wiki do cliente.
- Aprendizado que se repete sem diminuir agora reprova, e o aviso de mapa velho só pode ser adiado uma vez.
- Os especialistas são gerados de uma fonte só para Claude Code, OpenCode e Pi, sem a parte de personagem.
- A verificação antes de publicar acusa e-mail pessoal, caminho da máquina, arquivo não rastreado e autor que não é anônimo.

## [2.0.8] - 2026-09-30

A 2.0.8 saiu em 30/09 às 22:30 e trouxe uma mudança:

- O PULSO, vetado pela segurança, fica desligado salvo opt-in: sem a opção explícita, nada dele
  entra na abertura da sessão nem no pedido ao especialista, e o estado dele deixa de ser regravado
  a cada fim de resposta.

## [2.0.7] - 2026-09-30

A 2.0.7 saiu em 30/09 às 22:10 e trouxe duas mudanças:

- A Alia, na conversa principal, agora só delega: se tentar escrever arquivo de trabalho ou rodar
  script que escreve, o motor nega e diz a quem passar a tarefa. Memória, notas de operação e
  estado da tarefa continuam livres.
- Ela só executa sozinha quando o próprio CEO pede isso na mensagem dele; a liberação vale por uma
  sessão, no máximo 60 minutos, e ela não consegue se liberar por conta própria.

## [2.0.6] - 2026-09-29

A 2.0.6 saiu em 29/09 às 15:46 e trouxe uma mudança:

- Rodar o gerador de especialistas para um alvo só (`-Only`) agora gera só aquele alvo e nunca
  apaga o resto; antes, esse comando apagava os especialistas de todos os outros clientes sem
  perguntar. A poda do roster passou para `-Prune`, explícita e sempre junto de `-Only`, e um alvo
  que não existe avisa e falha em vez de calar.

## [2.0.5] - 2026-09-28

A 2.0.5 saiu em 28/09 às 20:28 e trouxe sete mudanças:

- O motor agora confere se o conhecimento curado de cada cliente está desatualizado (mapa velho,
  índice velho, ficha de produto atrasada) e avisa isso logo na abertura da sessão, sem esperar
  alguém notar.
- Uma entrega de cliente só fecha com recibo de conhecimento: se o mapa, o índice ou a ficha do
  cliente estiverem velhos, o fechamento é recusado e diz o que refazer. O recibo fica gravado na
  tarefa.
- Quando o mapa ou a ficha de um cliente está velho, o aviso aparece também no resumo de tarefa
  entregue a quem vai trabalhar nele.
- Uma dívida registrada com prazo de até 14 dias silencia o aviso até a data combinada; sem prazo,
  com prazo vencido ou com prazo mais longo que isso, o aviso volta sozinho.
- A versão do produto é lida como a maior do CHANGELOG, mesmo quando ele está fora de ordem, e
  refazer o índice de um cliente não faz mais o mapa parecer velho.
- Sessões novas e retomadas passam a acionar o mesmo mecanismo de aviso que antes só rodava depois
  de uma compactação de conversa.
- A conferência automática do motor ganhou mais provas, incluindo a checagem pelo negativo
  (quebrar, ver falhar, desfazer, ver passar de novo).

## [2.0.4] - 2026-09-27

A 2.0.4 saiu em 27/09 às 12:25 e trouxe quatro mudanças:

- O motor recusa, na hora de escrever, arquivo que vai para o público com o nome de um cliente
  seu, do seu estúdio ou do usuário do seu computador.
- A conferência automática varre todos os arquivos públicos atrás desses nomes e aponta onde cada
  um aparece.
- Scripts e provas do motor deixaram de citar dados da máquina de quem o desenvolve.
- O aviso que aparece quando a conversa é resumida agora sai com acento.

## [2.0.3] - 2026-09-26

A 2.0.3 saiu em 26/09 às 23:08 e trouxe três mudanças:

- A conferência final recusa aprovação sem prova que outra pessoa consiga repetir: dizer que
  funciona ou que cumpriu o objetivo agora exige apontar o comando rodado ou um arquivo que existe.
- Quando a conversa é resumida para liberar espaço, a Alia recebe o endereço da conversa inteira e
  confere ali antes de afirmar um detalhe da parte resumida.
- Cada conversa registra só a própria tarefa: uma conversa sem tarefa aberta não herda mais a de
  outra, e o custo não vai parar na conta errada.

## [2.0.2] - 2026-09-25

A 2.0.2 saiu em 25/09 às 00:15 e trouxe seis mudanças:

- Histórico de versões obrigatório: a conferência automática reprova versão nova sem entrada neste
  histórico, e nenhuma versão é publicada sem revisão aprovada.
- Tarefa conferida agora fecha: a conferência grava a prova, e a tarefa só fecha com essa prova e
  com o mesmo veredito. Critério reprovado na conferência não deixa a tarefa sair aprovada.
- A divisão de tarefas não parte mais um pedido pequeno: o jeito como o pedido pode falhar não vira
  tarefa separada, e o título de cada parte vem sempre do que foi pedido.
- A migração do estúdio passa a levar o histórico de versões junto.
- As proteções do motor passam a vigiar também os comandos do PowerShell, não só os do Bash, e
  reconhecem mais formas de escrever, copiar, mover e apagar arquivo.
- A Alia passa a falar com você só quando precisa de uma decisão sua ou para entregar o resultado,
  com um resumo no fim.

## [2.0.1] - 2026-09-24

A 2.0.1 saiu em 24/09 às 20:49 e trouxe cinco mudanças:

- Aviso de conferência pendente: quando um especialista entrega e a entrega ainda não passou pela
  conferência, a Alia é avisada antes de encerrar a resposta. Antes isso travava a conversa; agora
  só avisa, e ficou mais rápido.
- Checagem de idioma: resposta em inglês é barrada antes de chegar a você.
- Proteção dos arquivos centrais do motor: olha só o arquivo que o comando vai alterar de verdade.
  Comando que só lê passa.
- Tarefa grande é dividida em partes, cada uma com seu critério de aceite. A parte seguinte só abre
  depois que a anterior passa na conferência.
- A linha de status mostra a versão certa depois de migrar o estúdio (antes ficava presa na versão
  antiga).

## [2.0.0] - 2026-09-23 (publicada)

Reescrita enxuta do motor, instalada numa copia de teste (`Projetos\studio-farina-v2-teste`), sem
tocar o estudio real. Texto do motor ao abrir cai de 18.873 para 7.343 bytes (61% menos); a espera
por acao da Alia cai de 426-1.050 ms para 60 ms; a conferencia completa cai de 279 s (611
checagens) para 4,1 a 4,6 s. Tarefa fechada com conferencia registrada deixa de ser 36,5% (a
1.84 media a coisa errada) e passa a obrigatoria: sem veredito, a Task nao fecha. Agentes
carregados por sessao caem de 97 para 82. Das 78 regras do motor, 70 ganharam peca nova e 8 foram
aposentadas com motivo escrito.

Nos dois pedidos reais medidos as cegas pelo Nexus: um prototipo real de cliente (TASK-548) foi de
reprovado (190 mil tokens) para aprovado de primeira (125 mil, 34% menos, com a dieta de token);
o texto publico da pagina (TASK-568) foi de com ressalva (310 mil tokens) para aprovado de
primeira (227 mil, 27% menos, com a dieta). A Laya perdeu nos 5 testes com dado real e fica
opcional, so observando. O gasto desta fase chegou a 27,4 milhoes de tokens no total (a maior
parte, 8 milhoes, da propria coordenacao relendo a conversa inteira a cada volta); o teto era ate
12 milhoes, com parada combinada em 10, e a fase parou em 12,2 no orcamento proprio dela.

- Brief por 6 campos com criterio de aceite. Todo pedido diz o que e falhar antes de comecar.
- Especialista recebe fatia exata (`caminho#Lx-Ly`), nunca leitura fixa de abertura.
- Squad ativo por Client. So o squad do Client escolhido fica visivel ao host.
- Registro que nasce sozinho. Quem executou, quanto gastou e quanto tempo levou, gravado pela
  propria maquina.
- Regra de risco (R1/R2) decide quando debater: peca publica, irreversivel, seguranca ou ordem
  direta do Operator.
- Migracao com backup datado e undo que devolve o hash original.
- Porta opcional para a Laya, sem ela decidir nada.
- Pendente: Gateway (modo gerente de time) nao provado ao vivo; Codex e OpenCode seguem so
  contrato; conferencia final e teste do CEO na copia antes de aplicar no estudio real.

## [1.84.0] - 2026-09-22

Correção da 1.83.0. A nota da versão anterior publicou números errados sobre a medição retroativa: 95 Tasks reprovadas, 159 com ressalva, 69 limpas e 66 provas inexistentes. A contagem tratava "o texto não é um caminho" como "a prova não existe", e são coisas diferentes. A remedição separa as duas perguntas. De 481 Tasks aprovadas com prova declarada, 287 têm prova em formato que a máquina confere e que resolve, 185 têm prova em texto livre e 9 apontam para uma prova que não resolve. Das 287 verificáveis, 255 estão limpas e 32 tinham defeito de conteúdo: travessão em 24, marca em 10, emoji em 2 e codificação em 1 (uma Task pode ter mais de um). A base também não é a mesma da nota anterior, então as proporções das duas notas não se comparam. Os números foram medidos por um comando e reproduzidos por outro especialista, com resultado idêntico em todos os campos. A nota da 1.83.0 fica como foi publicada; a correção mora aqui.

Esta versão ataca a causa, não o efeito. O número errado nasceu porque a prova de uma Task era texto livre e ninguém conferia se ela apontava para algo real. E chegou ao público porque nenhum número precisava ser reproduzido por outra mão antes de sair. As duas portas agora existem na máquina.

- Prova nasce válida. Fechar uma Task como feita exige prova que resolve para arquivo, pasta ou link, no formato canônico de itens separados por ponto e vírgula. Abrir uma Task nunca é bloqueado, e os registros antigos continuam como histórico, sem reescrita. É isso que impede as 185 provas em texto livre de voltarem a nascer.
- Correção exige causa. Task de correção só fecha como feita com a causa-raiz declarada. Consertar o sintoma sem dizer por que ele apareceu deixa de ser possível.
- Número público se escreve sozinho. A contagem de verificações que vai para o registro público é gravada pela própria bateria, nunca mais digitada à mão.
- Empacotamento mais exigente. O pacote reprova se um script empacotado chama outro que ficou de fora, e reprova se a revisão de release não traz a tabela de números com o comando que os reproduz e com quem reproduziu, que tem de ser diferente de quem mediu.
- Falha rápida. A bateria abre checando a sintaxe de todos os scripts e para em segundos se houver erro, em vez de acusar só no fim.
- Portão de saída mais honesto. Uma regra única decide se a prova resolve, a mesma no registro e no portão, e o motivo de falha diz "não resolve", nunca "não existe", porque o portão só sabe o primeiro. Checagem que não se aplica aparece como NA, separada de SKIP; emoji é reconhecido por lista explícita; arquivo binário é reconhecido por byte zero; erro interno por caractere inválido vira SKIP em vez de derrubar a checagem.
- Veredito de gate registrado por volta. Toda volta de gate sobre uma peça fica registrada ao lado dela, e uma reescrita aprovada só cai numa volta seguinte citando a regra que mudou.
- Manutenção. O registro de leis aponta os testes pelo nome, não pelo número da linha, e para de quebrar a cada edição da bateria. Script com acento passou a exigir marca de codificação, para o PowerShell não trocar o caractere na leitura.

Atenção ao atualizar: o registro de Task passa a recusar dois fechamentos que antes aceitava, prova que não resolve e Task de correção sem causa-raiz. Quem fecha Task por automação com texto livre na prova precisa passar para o formato canônico.

## [1.83.0] - 2026-09-21

O Quality Gate ganhou uma porta de saída em máquina. Antes do julgamento em prosa, seis checagens
determinísticas passam sobre o arquivo que a Task declara como prova: se ele existe mesmo em disco e
tem conteúdo, se tem travessão, se tem emoji, se uma peça interna está vestida com a marca do
produto, se não é um esqueleto vazio e se o texto está íntegro. O operador ganha o óbvio: defeito que
a máquina pega de graça para de chegar até ele, e o veredito sai tipado, aprovado, reprovado ou com
ressalva. Nada disso bloqueia nada. Ao fechar uma Task com veredito e prova, o registro chama a
checagem, avisa se reprovou e guarda o resultado junto da Task; quem decide continua sendo o humano.

A mudança mais importante é a ressalva. Prova que ninguém consegue abrir, uma URL ou uma frase
descrevendo o que foi feito, nunca mais vira aprovação automática: vira ressalva, porque ausência de
prova não é prova de qualidade. Medido sobre as 323 Tasks que o Gate em prosa já tinha aprovado: 95
(29,4%) seriam reprovadas pela máquina, 159 (49,2%) ficariam com ressalva por prova não verificável e
só 69 (21,4%) passariam limpas. Os motivos das reprovações foram conferidos um a um à mão: 66
apontavam para um arquivo de prova que não existe, 23 tinham travessão, 9 citavam marca do produto em
peça interna e 3 tinham emoji. A regra de marca é dirigida por dado: sem o arquivo de regras da casa,
essa checagem não opina.

Honestidade sobre o caminho até aqui: a porta só foi ligada depois de cinco rodadas de conserto de
alarme falso, todas sobre casos reais que ela acusava errado, caminho relativo resolvido contra a
pasta errada, marca deduzida por tonalidade parecida, peça grande tratada como esqueleto vazio,
arquivo íntegro acusado de corrompido e um visto simples confundido com emoji. Alarme falso em portão
de qualidade custa mais caro que buraco, porque ensina a ignorar o portão. Por isso a bateria ganhou
também checks de NÃO alarme, e não só a prova pelo negativo.

## [1.82.1] - 2026-09-18

Conserto pequeno na versao anterior: o aviso de estouro de orcamento (teto cumulativo por
especialista e teto de Budget por delegacao) passou a AVISAR em vez de TRAVAR o fechamento da
resposta. O numero que ele acusa ja aconteceu quando o aviso dispara - nao existia acao que
baixasse esse numero no mesmo turno, entao travar so tirava do operador a resposta que ja estava
pronta e travava de novo no proximo fechamento, em loop. A medida continua identica: os dois
ledgers de orcamento seguem recebendo a mesma linha, e o aviso continua aparecendo no console de
quem coordena. Nenhuma outra regra de disciplina (delegacao obrigatoria, citar a fonte, ritual de
apresentacao) mudou - essas continuam travando normalmente.

## [1.82.0] - 2026-09-18

Versao de disciplina: cinco mecanismos que a casa tinha no papel passam a existir na maquina - e um
deles so foi descoberto quebrado porque alguem foi medir se ele algum dia tinha disparado.

- Pedido ambiguo passa a ser alinhado ANTES do trabalho comecar. A regua de quando parar e perguntar
  ja existia; faltava alguem puxar essa regua na hora certa. Agora o proprio texto do pedido e
  pontuado por sinais de superficie (voltar atras, refazer, volume de leitura, distancia do assunto)
  e a obrigacao de alinhar aparece so acima do limiar - abaixo dele, silencio total, nem uma linha a
  mais no caminho. Calibrado contra o historico real de uso: dispara em cerca de 11 de cada 100
  pedidos. Limite honesto: ele le o TEXTO do pedido, nunca a intencao - pedido ambiguo escrito com
  cara de trivial passa batido. E desligavel.
- O teto de chamadas por especialista virou medida de verdade. Ele existia desde setembro e NUNCA
  tinha disparado uma unica vez: a condicao que o ligava nunca e verdadeira neste tipo de host, e o
  registro que ele deveria alimentar estava vazio desde o dia em que nasceu. Agora a contagem e
  cumulativa por especialista - reabrir o mesmo especialista soma no mesmo saldo em vez de zerar,
  que era exatamente o buraco por onde oito reaberturas de vinte e cinco chamadas viraram quase
  duzentas sem ninguem reclamar. Limite honesto, e e o motivo desta versao existir: neste host nao
  da para travar em tempo real; o aviso sai no FIM da rodada, quando o gasto ja aconteceu. Mecanismo
  que interrompe no meio ainda nao existe, e dizer o contrario seria mentira.
- Briefing de delegacao passa a ter contrato: sete campos obrigatorios, entre eles a lista de
  desfechos previsiveis com a regra de decisao de cada um (minimo tres, sempre incluindo "achei algo
  fora do escopo" e "a premissa do brief caiu"). E a duvida sem dono que faz a rodada reabrir -
  medidas 547 reaberturas em 30 dias, um quarto do trafego. Todo especialista gerado daqui em diante
  nasce com um gabarito de briefing ao lado, ja preenchido com o que o gerador sabe. Limite honesto:
  a bateria confere o contrato e o gabarito; ela nao le o briefing que voce escreve na hora.
- Painel de desperdicio que roda sem chamar IA: quantas perguntas a Alia faz antes de executar,
  quantas vezes o mesmo especialista e reaberto, e quanto do que o operador digita e retrabalho. A
  primeira coisa que ele fez foi derrubar um numero que a propria casa vinha usando: os 16,9% de
  retrabalho saiam de denominador sujo, porque metade das "mensagens do operador" contadas era texto
  que o sistema injeta sozinho. Sobre a populacao limpa o medido e 6,3% (bruto 14,1%). O painel
  mostra bruto e limpo lado a lado, sempre - numero de retrabalho sozinho nao volta a existir.
- O guarda de disciplina parou de confundir recado automatico do sistema com fala do operador. Aviso
  de tarefa concluida chega pelo mesmo canal de quem digita, e o guarda ancorava a rodada nesses
  avisos: 11 rodadas medidas foram reprovadas por engano, com a ordem do operador devidamente
  registrada. Agora esse texto e filtrado nos dois lugares que decidem "o que o operador disse". O
  efeito e nos dois sentidos, e o mais importante e o segundo: recado automatico tambem deixa de
  valer como licenca para a coordenadora escrever direto.

---

## [1.81.1] - 2026-09-18

Versao de seguranca, nascida de um incidente real desta madrugada.

- A bateria passa a reprovar quando a protecao que mora FORA dela desaparece. Duas protecoes do
  produto vivem em lugares que nao sobrevivem a recriacao do repositorio: o gancho que impede
  publicar sem o portao verde, e a identidade de quem assina os commits. Quando o repositorio foi
  recriado, as duas sumiram em silencio e o e-mail pessoal do operador voltou a assinar commit.
  Agora a bateria acusa a ausencia das duas.
- O portao de identidade passa a julgar o que VAI ser publicado, e nao o que o servidor ja tem.
  Antes ele varria tambem o retrato local do servidor, entao travava exatamente o conserto que ele
  existe para exigir: enquanto o passado estivesse sujo, ninguem conseguia publicar a limpeza.
  Commit local com identidade fora da lista continua reprovando igual.
- O numero de verificacoes anunciado no README deixa de reprovar quando conferido fora do contexto
  em que foi escrito. Ele e um retrato tirado no pacote recem-montado; conferido dentro de um
  repositorio git, o total conta diferente por natureza. Onde o numero e escrito, errar continua
  reprovando; nos outros lugares vira aviso que mostra os dois numeros, em vez de travar
  atualizacao legitima.

---

## [1.81.0] - 2026-09-18

- Comando de publicar rodado por um especialista passa a ser bloqueado no terminal. Ate agora o
  motor vigiava quem EDITAVA arquivo e deixava passar quem rodava comando - e foi por ai que, em
  16/09, um especialista publicou no repositorio publico no meio da propria rodada, sem passar por
  ninguem. Quem conduz a sessao segue publicando normalmente, e ha interruptor de emergencia.
  Limite honesto: a cerca reconhece o especialista pelo sinal que o proprio host da; se um dia esse
  sinal faltar, ela deixa passar em vez de travar o operador, e ela cobre o terminal, nao todo
  caminho possivel ate o git.
- O mapa de navegacao da documentacao passa a enxergar tambem a ligacao que um documento faz a
  outro no formato [[assim]], que antes era invisivel para ele. Vale entre documentos da mesma
  pasta.
- Memoria sob medida: a ficha de um especialista pode declarar de quais documentos ele precisa, e
  recebe so aquilo em vez da pasta inteira. O campo e opcional, e ficha que nao declara nada nao
  muda de caminho - continua sendo gerada exatamente como antes.
- Duas travas novas na bateria de testes: ligacao de memoria apontando para nota que nao existe
  nao pode aumentar, e o indice da memoria nao pode passar do tamanho que o modelo consegue ler de
  uma vez. O indice da propria casa tinha estourado esse tamanho e parte dele nao carregava.

---

## [1.80.2] - 2026-09-16

Higiene interna: ajustes de consistencia no registro de eventos da instancia e nos documentos de
governanca do motor. Sem mudanca de comportamento para quem usa.

---

## [1.80.1] - 2026-09-16

- Empacotador: um arquivo derivado que nao deveria viajar no pacote passava a entrar de novo por
  efeito colateral da propria validacao interna. Corrigido - pacotes publicados a partir de agora
  nao carregam mais esse arquivo.
- Todo projeto novo passa a ganhar, por padrao e sem custo extra de IA, um indice de navegacao da
  propria documentacao. Um mapa mais profundo (cruzando varios documentos) continua disponivel sob
  demanda para projetos grandes ou muito ativos.
- Registro de planos de trabalho passa a exigir evidencia real do artefato entregue antes de marcar
  uma etapa como concluida - reduz o risco de plano dizer "feito" sem provar.

---

## [1.80.0] - 2026-09-15

- O motor passa a registrar um diario de eventos por tarefa (criacao, mudanca de status, veredito,
  fechamento), para quem quiser consultar o historico de uma tarefa sem abrir o estado inteiro.
- O contexto injetado automaticamente para os especialistas do motor passa a ser selecionado por
  relevancia, em vez de cortado por tamanho fixo - mais cobertura util sem aumentar o custo.
- Todo projeto novo passa a ganhar, por padrao e sem custo extra de IA, um indice de navegacao da
  propria documentacao (a mesma mudanca descrita em 1.80.1, aqui na origem).

## [1.79.0] - 2026-09-14

Especialistas do motor (sub-agentes gerados) passam a poder usar um leitor de arquivos mais barato
para leituras grandes, dentro de limites fixos de seguranca (escopo restrito, quantidade maxima por
sessao, sem repasse para outro agente). Reduz custo sem abrir brecha de escopo.


Historico anterior a 1.79.0 nao e publicado neste repositorio.
