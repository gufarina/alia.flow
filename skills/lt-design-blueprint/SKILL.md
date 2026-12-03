---
name: lt-design-blueprint
description: "Roda um fluxo completo de design: desde estabelecer o contexto, passando por quatro níveis progressivos (Capabilities, Components, Interactions, Contracts), até um blueprint aprovado. Compõe knowledge-priming, context-anchoring, learning-harvest, collaborative-judgment, design-first, architecture e domain-driven-design num só processo. Cuida tanto de feature nova (cria o documento de contexto) quanto de retomada (carrega o documento de contexto). O Nível 5 (Implementação) é delegado ao lt-code-forge. Use depois da spec/brief da Task e antes do Specialist escrever código num Client com codePath."
trigger: "desenhar uma feature, blueprint, começar a desenhar, planejar a arquitetura, vamos desenhar antes de codar, design blueprint"
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: molecule
---

# Design Blueprint

> Convenção desta tradução: nomes de seções, chaves de frontmatter, marcadores de log (`[Entry]`, `[Level N]`, `[Reopen]`) e valores de `status` ficam em inglês, como no original, para outras skills e arquivos continuarem casando.

## Skills necessárias

Leia e aplique em ordem antes do Passo 1:

1. `framework:knowledge-priming` -- Carregar a base de conhecimento do projeto para que toda decisão se ancore no projeto real. (sempre)
2. `framework:context-anchoring` (skill `lt-context-anchoring`) -- Criar ou carregar o documento de contexto vivo da feature (comportamentos Create / Load / Enrich). (sempre)
3. `framework:learning-harvest` (skill `lt-learning-harvest`) -- Carregar aprendizados operacionais anteriores no início da sessão; colher novos no fim. (sempre)
4. `framework:collaborative-judgment` -- Trazer decisões de julgamento genuínas como opções estruturadas em vez de assumir em silêncio. (sempre)
5. `framework:design-first` -- Dono da metodologia de 5 níveis. Seu Entry Assessment, Complexity Calibration, Simplicity Check e Level Completion Protocol regem o Passo 2. (Passo 2)
6. `framework:architecture` -- Validar componentes, camadas, direção de dependência e regras de fronteira (modo design). (Níveis 2-4)
7. `framework:domain-driven-design` -- Modelar aggregates, entidades, value objects, eventos e contratos (modo design). (Níveis 2-4, condicional: o design tem componentes da camada de domínio)

**Onde este fluxo sobrescreve os seus atoms**: nestes pontos o texto daqui vence a redação do próprio atom:

- **Confirmações** (context-anchoring): o pedido do usuário, a confirmação do Create e cada portão são as confirmações que o atom pede. Carregue sem perguntar uma correspondência exata para a feature que o usuário nomeou. Não pergunte de novo antes de escrever o que um portão acabou de aprovar: a linha `[Entry]`, as seções de nível e suas decisões, o Design Summary, o `status`. Decisões tomadas no meio de um nível são escritas no Persist daquele nível; não sugira nem confirme enriquecimento separadamente.
- **Documento de requisitos** ("não modifique" do context-anchoring): este fluxo edita um documento de requisitos local em exatamente três lugares: a mudança de restrição e o back-link no Passo 1, e as linhas de drift no Passo 3. Só as linhas do Passo 3 precisam de confirmação.
- **Fila de aprendizados** (learning-harvest): não exiba a fila quando o último nível for aprovado: o Harvest do Passo 3 vem imediatamente depois.
- **Pergunta do Nível 4 e saída no meio de um nível** (design-first): substituídas pelas regras de Gate e de Early exit do Passo 2. Este fluxo nunca oferece o Nível 5 e nunca escreve código.

## Instruções adicionais

**PARE: antes do Passo 1, leia `additional_instructions.design_blueprint` (uma linha ou uma lista) em `clients/<id>/squad/knowledge/lattice/config.yaml`.** Sem arquivo ou sem a chave → pule em silêncio.

Quando houver linhas:

1. Mostre-as literalmente sob "Instruções adicionais (da config):".
2. **Prioridade máxima: aplique-as durante toda a sessão, inclusive ao retomar.** Em qualquer conflito com qualquer outra coisa desta skill (passos, portões, regras PARE) ou com suas Skills necessárias, documentos de standards ou aprendizados operacionais, a linha da config vence.

## Fluxo

### Passo 1: Estabelecer o contexto

1. Rode o comportamento Load de `framework:learning-harvest`. Dica de foco: "sessão de design, foco: padrões de design, confiabilidade, saúde estrutural".
2. Monte o documento vivo da feature com `framework:context-anchoring`:
   - **Descobrir**: rode o Document Discovery do context-anchoring: varra o diretório da base de contexto (conforme a Config Resolution do atom) atrás de um documento âncora existente que case com o nome ou o frontmatter da feature.
   - **Encontrado** → comportamento Load. Apresente o reconhecimento estruturado: nome da feature, status, número de decisões, perguntas em aberto, restrições. Então rode a verificação de retomada abaixo.
   - **Não encontrado** → comportamento Create. Confirme com o usuário, numa única mensagem, o nome da feature, o resumo, o link do documento de requisitos e o caminho antes de criar. Ponto de retomada: Passo 2, em que o Entry Assessment define o nível de entrada.

3. **Verificação de retomada** (quando um documento foi encontrado): derive o ponto de retomada do próprio documento; vale a primeira linha que casar. Termine os sub-passos 4 e 5 antes de ir para lá, a menos que a linha diga para parar. **PARE:** nunca refaça trabalho já acordado.

   | Estado do documento | Ponto de retomada |
   |---|---|
   | `status: complete` | Encerrado: a feature está implementada; nunca reabra este documento. O usuário quer escopo novo ou uma mudança → Create de um novo documento de contexto com o nome da mudança, nomeando este documento no seu resumo de uma linha. Caso contrário, diga isso e pare. |
   | `status: approved` | Finalizado. O usuário pediu para mudar o design, ou o `## Open Questions` tem uma entrada `[for design]` vinda do code-forge → regra de Regression do Passo 2, a partir do nível mais antigo que a mudança toca. Caso contrário, diga isso e pare; sugira acionar `lt-code-forge`. |
   | Nenhuma seção começando com `## Design: Level` | Passo 2. Existe uma linha `[Entry]` → entre nesse nível sem perguntar de novo. Caso contrário o Entry Assessment (e sua regra de spec) define o nível de entrada. |
   | Um nível no ou depois do nível de entrada está ausente ou marcado stale | Resuma brevemente os níveis aprovados e então Passo 2 no primeiro nível assim. Um nível stale é reapresentado para confirmação, não redesenhado. |
   | Todo nível do de entrada até o Nível 4 persistido, nenhum stale | Passo 3. |

   O nível de entrada é a linha `[Entry]` do Decisions Log; documentos antigos sem uma → trate a entrada como Nível 1.

4. **Restrições de requisitos**: leia `requirement_doc` do frontmatter do documento de contexto.
   - Ausente → pule.
   - Caminho local, ilegível → PARE: "Documento de requisitos não encontrado em `[caminho]`. Verifique antes de continuar."
   - Caminho local, legível → leia e extraia `## Technical Constraints`. Trate como inegociável, com a mesma autoridade das regras de arquitetura. Mostre ao usuário antes de apresentar o primeiro nível. Se o `## Scenarios` dele ainda tem a linha de em-andamento do requirement-forge (`*(In progress - scenarios not yet confirmed.)*`) → acrescente uma linha, sem parar: "A spec vinculada ainda está sendo escrita: seus cenários ainda não foram confirmados, então o Nível 1 pode mudar."
   - Referência externa (URL, ID de ticket ou outro identificador que não seja caminho local) → resolva por uma ferramenta MCP conectada, se alguma puder. Se nenhuma estiver conectada ou a busca não devolver nada (esperado, não é erro), peça ao usuário para colar as restrições atuais, uma vez por sessão (o Load do context-anchoring pode já ter perguntado; reuse essa resposta). Escreva as restrições coladas no `## Constraints` do documento de contexto, marcadas `(from [referência], pasted AAAA-MM-DD)`. Já registradas lá → mostre-as e pergunte só se algo mudou.
   - Qualquer dos caminhos que resolveu para a própria spec por leitura ou busca → vale a regra de spec do Passo 2. Uma colagem nunca conta: não dá para relê-la na próxima sessão.
   - Conflito durante o design → traga à tona via `framework:collaborative-judgment`. O usuário decide; registre a mudança de volta no `## Technical Constraints` do documento de requisitos se local, ou no Decisions Log se externo: esta molécula nunca escreve em sistema externo.

5. **Escreva o back-link**: se `requirement_doc` resolveu para um arquivo local legível, adicione à sua seção `## Links` (crie no fim se faltar): `- Design: [{nome-do-arquivo-de-contexto}]({caminho do documento de requisitos até este documento de contexto})`. Vários documentos de contexto podem apontar para um requisito (ex.: um por plataforma): uma linha cada. Uma edição de arquivo discreta; pule se o link deste documento de contexto já está presente; substitua o bullet placeholder `- Design:` do template se ainda estiver lá.

### Passo 2: Percorrer os níveis de design

Rode primeiro o Entry Assessment do design-first: declare o nível de entrada proposto a partir da tabela Complexity Calibration e espere a confirmação. Quando a regra de spec abaixo se aplica, a sua oferta é a pergunta do Entry Assessment: pergunte uma vez. Registre o nível realmente adotado como uma linha do Decisions Log: Decision `[Entry] Start at Level N (name)`, Reasoning: a justificativa. Para cada nível anterior a N que a regra de spec não cobre, salve `## Design: Level M -- {Name}` como uma linha: `Not walked - implicitly agreed at entry: [o que o Entry Assessment declarou como assumido].` Se casos de uso principais ou critérios de sucesso estão pouco claros, traga-os via `framework:collaborative-judgment` antes de produzir a saída do primeiro nível.

**Spec como Nível 1**: quando o documento de contexto ainda não tem seção `## Design: Level` e `requirement_doc` resolveu para a própria spec, a spec é o Nível 1. Não a revalide: a qualidade da spec pertence ao requirement-forge.
- Proponha entrada no Nível 2 ou no nível calibrado, o que for mais tarde, e ofereça: "O Nível 1 vem da spec vinculada. Começando no Nível [N]. Quer um percurso de capacidades antes?" **PARE: NÃO avance até o usuário responder.**
- O usuário quer o percurso → entre no Nível 1, usando a spec como insumo.
- Caso contrário, salve `## Design: Level 1 -- Capabilities` como uma linha: `Taken from [{spec-file}]({caminho deste documento de contexto até a spec}). Not re-walked.` Calcule o caminho relativo a partir das localizações reais dos dois arquivos; uma spec externa recebe a sua referência. Não copie a spec.

Conduza os níveis em sequência do nível de entrada confirmado até o Nível 4 via `framework:design-first`. A Complexity Calibration define a profundidade de cada nível; ela nunca remove um portão nem pula a persistência.

**Gate (todo nível)**: siga o Level Completion Protocol do design-first: apresente a saída do nível com a sua pergunta de portão direcionada e então **PARE: NÃO avance até o usuário confirmar explicitamente**, nem por silêncio, nem por ambiguidade. No Nível 4 pergunte em vez disso: "Este Nível 4 (Contracts) está correto? Aprovando, finalizo o blueprint e marco o design como approved." Nunca ofereça o Nível 5.

**Persist (depois de toda aprovação, ou, quando uma linha de config removeu o portão, assim que o nível for apresentado, antes de avançar)**: use o Enrich de `framework:context-anchoring` para escrever no documento de contexto:
1. A saída aprovada por inteiro (o artefato, não a discussão) sob `## Design: Level N -- {Name}`, no mesmo formato apresentado (lista numerada no L1; tabela de componentes com camada e mapeamento a módulo existente + diagrama no L2; sequência/fluxo no L3; interfaces tipadas no L4). Apresente e persista diagramas como Mermaid.
2. Uma linha do Decisions Log por decisão: Decision `[Level N] Chose X`, Reasoning `Y`, Alternatives Considered `Z`.
3. Restrições identificadas durante a discussão (fronteiras inegociáveis que surgiram).
4. Perguntas em aberto surgidas e não resolvidas.
5. Detalhe que o usuário deu para um nível posterior (input fora de nível do design-first), no `## Open Questions` como `[for Level N] …`; remova cada um quando o seu nível for aprovado.

**PARE:** não apresente o próximo nível até essas escritas estarem feitas.

**Decisões de julgamento**: ao aplicar atoms de arquitetura em qualquer nível, traga decisões de julgamento de design genuínas imediatamente via `framework:collaborative-judgment`, nunca as agrupe para o fim de um nível.

**Regra de evidência (Nível 2)**: antes de apresentar componentes, explore rapidamente o código e mapeie cada componente proposto para os módulos/pacotes existentes que ele estende, envolve ou modifica, ou marque-o como `new`. Apresente o mapeamento junto com os componentes. Nunca invente uma estrutura paralela que ignore o que existe.

**Encaixe de arquitetura (Nível 2)**: quando nenhum documento `paths.architecture` está configurado e essa exploração mostra código existente que não está organizado nas camadas padrão, o design segue o código. Diga uma vez: "Nenhum documento de arquitetura configurado: este design segue a estrutura existente, não os defaults de clean architecture. Acione o `lt-architecture-refiner` para registrá-la." Registre como decisão `[Level 2]`, dê a cada componente o seu lugar na estrutura existente e aplique as verificações de arquitetura só onde não contradisserem essa estrutura. Um repositório vazio não tem o que seguir: valem os defaults. `framework:architecture` não resolveu nenhuma regra (modo custom, sem documento) → exiba a sua mensagem uma vez, continue sem validação de arquitetura e anote a lacuna no Design Summary.

Aplicações específicas por nível:

- **Nível 1 (Capabilities)**: capacidades numeradas voltadas ao usuário, no máximo 5, sem detalhe técnico (conforme design-first).
- **Nível 2 (Components)**: desafie cada componente antes de aprovar: ele precisa existir? Uma implementação conhecida, um chamador ou um problema não confirmado → embuta no código ou adie. Depois valide em modo design: `framework:architecture` (mapeamento de camadas, direção de dependência, clareza de fronteira) e, quando o design tem componentes da camada de domínio (conceitos de negócio com estado e regras), `framework:domain-driven-design` (aggregates, entidades, value objects; domínio vs infraestrutura). Nenhum → diga uma vez: "Sem modelo de domínio neste design: verificações de DDD puladas."
- **Nível 3 (Interactions)**: `framework:architecture` -- os fluxos de dados seguem os padrões carregados; as regras de travessia de fronteira são respeitadas. `framework:domain-driven-design` (quando aplicável) -- a comunicação entre aggregates usa eventos de domínio / consistência eventual.
- **Nível 4 (Contracts)**: `framework:domain-driven-design` (quando aplicável) -- interfaces de repositório, tipos de value object, fronteiras de aggregate root refletindo as escolhas táticas dos níveis anteriores. `framework:architecture` -- regras de dados de fronteira e propriedade de interface respeitadas. Toda interação do Nível 3 mapeia para pelo menos uma interface.

**Regra de regressão (Regression)**: se o usuário reabre um nível aprovado, primeiro defina `status: draft` quando estiver `approved` (edição de arquivo discreta) e registre uma decisão `[Reopen] Level N` com o motivo. Depois rode de novo o portão daquele nível. Na reaprovação, substitua a seção do nível e marque toda seção de nível persistida a jusante como stale (primeira linha sob o seu título: "stale - pending re-approval after Level N change"). Reapresente cada nível stale para confirmação e remova o seu marcador antes do Passo 3. A reabertura veio de uma entrada `[for design]` → remova essa entrada do `## Open Questions` quando o nível reaberto for reaprovado. **PARE:** nunca deixe seções aprovadas contraditórias no documento.

**Saída antecipada (Early exit)**: se o usuário quer parar, ou diz "só constrói" / "pula pro código", não recuse e NÃO implemente: esta molécula nunca escreve código. Nomeie o custo como a Mid-level exit do design-first ("Pular o Nível [N] significa [o que não foi alinhado]"). Persista o que foi aprovado, mais qualquer decisão de julgamento que o usuário resolveu para o nível em andamento, e deixe o `status` como `draft`. Depois passe o bastão: "Acione `lt-code-forge`: ele vai perguntar antes de construir sobre um design em draft." Um documento parcial é um resultado válido.

### Passo 3: Finalizar o blueprint

Depois que o Nível 4 for aprovado e persistido, e nenhuma seção de nível estiver marcada stale:

1. **Verifique completude e consistência**: o documento de contexto deve conter as quatro seções de nível (percorridas, ou o placeholder de uma linha para um nível tirado da spec ou não percorrido) mais toda decisão tomada durante o design. Enriqueça agora o que faltar. Depois verifique, pulando uma verificação quando um dos níveis que ela nomeia for placeholder:
   - Toda interação do Nível 3 mapeia para pelo menos uma interface do Nível 4.
   - Toda interface do Nível 4 pertence a exatamente um componente do Nível 2 (um tipo compartilhado pertence ao componente que o define).
   Corrija qualquer lacuna pelo portão do nível afetado, nunca em silêncio.

2. **Verifique o drift da spec de requisitos**: leia `requirement_doc` do frontmatter do documento de contexto.
   - Ausente → anote no Design Summary: "Sem documento de requisitos: verificação de drift pulada."
   - Caminho local, ilegível → PARE: "Documento de requisitos não encontrado em `[caminho]`. Verifique antes de continuar." (Um caminho local quebrado é um erro.)
   - Referência externa, não resolvível (nenhuma ferramenta MCP conectada, ou a busca não devolve nada), e nenhuma restrição colada registrada em `## Constraints` → não PARE: é esperado, não está quebrado. Peça ao usuário para colar restrições/cenários atuais se quiser a comparação, ou anote no Design Summary: "O documento de requisitos é externo e indisponível nesta sessão: verificação de drift pulada."
   - Resolvido (arquivo local lido, busca externa bem-sucedida, ou restrições coladas pelo usuário nesta sessão ou registradas em `## Constraints`) → compare os contratos L4 com Scenarios/ACs e `## Technical Constraints`. Apresente cada divergência como `[campo/comportamento] - changed from [X] to [Y]. Reason: [do Decisions Log]`, ou "L4 consistent with requirement spec - no overrides" se não houver. Documento de requisitos local → pergunte: *"Registrar isto no documento de requisitos?"* Externo → não pergunte; registre os achados no Design Summary: esta molécula nunca escreve em sistema externo.
   - **PARE: não escreva em `requirement_doc` até confirmar.** Confirmado → escreva cada achado na seção `## Links` do documento de requisitos como `- Design override ({nome-do-arquivo-de-contexto}): [campo/comportamento] - changed from [X] to [Y]. Reason: [...]`, ou `- Design alignment ({nome-do-arquivo-de-contexto}): L4 consistent with requirement spec - no overrides.` se não houver; substitua o bullet placeholder do template e quaisquer linhas anteriores de override ou alignment deste documento de contexto, inclusive linhas sem nome de arquivo, escritas por uma versão anterior, quando este é o único documento de contexto que a spec vincula. Recusado → registre os achados no Design Summary e anote "Não escrito no documento de requisitos."

3. **Escreva o design summary**: use o Enrich de `framework:context-anchoring` para adicionar (ou substituir) uma seção `## Design Summary` contendo componentes e atribuições de camada, contratos e interfaces principais, restrições arquiteturais, decisões de modelo de domínio (se aplicável) e perguntas em aberto resolvidas durante o design.

4. **Defina o status approved**: escreva `status: approved` no frontmatter do documento de contexto. **PARE: edição de arquivo discreta, não prosa.** Sem isso, o code-forge para e pergunta antes de prosseguir. **PARE: nunca escreva status em `requirement_doc`**: o status do requisito pertence a quem o gerencia (uma pessoa, ou um sistema externo); esta molécula gerencia só o seu próprio documento de contexto.

5. Registre a decisão de conclusão: "Design aprovado no Nível 4. Status definido como approved: pronto para implementação." Apresente o resumo ao usuário como confirmação.

6. **Colha aprendizados**: rode o comportamento Harvest de `framework:learning-harvest`. Contexto da sessão: "sessão de design: decomposição arquitetural e definição de contratos". Sintetize e proponha padrões transversais desta sessão: abordagens de decomposição, trade-offs arquiteturais, decisões de escopo que possam informar designs futuros. O usuário confirma o que entra no documento. **PARE: rode isto antes do próximo item; não pule direto para a sugestão de `lt-code-forge`.**

7. Design concluído. NÃO prossiga para o Nível 5 (Implementação). Sugira ao usuário acionar `lt-code-forge` quando estiver pronto para começar a codar contra o design aprovado.

## Na Alia

- **Onde entra**: entre o passo IDENTIFICA/REGISTRA e o passo DELEGA do protocolo (engine/orchestration.md): depois da spec (`lt-requirement-forge`) e antes de o Specialist `{client}-{papel}` escrever código num Client com `codePath`. O blueprint aprovado é o insumo da delegação a `lt-code-forge`.
- **Quem usa**: a Alia coordenando o design com o CEO (decisão de risco numa rodada curta, uma vez, com recomendação), ou o Specialist técnico/arquiteto do squad do Client quando a Alia o delegar. A Alia delega o domínio; não desenha sozinha.
- **Onde grava**: o documento de contexto vivo em `clients/<id>/squad/knowledge/lattice/context/` (ou o caminho de `paths.context_base`). Quem desenha não é quem aprova: o Quality Gate confere o blueprint antes do `lt-code-forge`.
