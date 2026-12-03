---
name: lt-code-forge
description: "Gera código de implementação a partir de um blueprint de design aprovado ou de requisitos verbais. Compõe context anchoring, arquitetura, clean code, DDD, segurança e qualidade de testes num fluxo de implementação de dentro para fora. Use depois do blueprint aprovado (lt-design-blueprint) e antes do review, quando o Specialist técnico for escrever código num Client com codePath."
trigger: "implementar, codar isso, construir, forjar o código, gerar o código, implementar o blueprint aprovado, code forge"
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: molecule
---

# Code Forge

> Convenção desta tradução: valores de `status`, marcadores de log (`[Reopen]`, `[Level 4]`, `[for design]`) e nomes de seção como `## Design: Level 4` ficam em inglês, como no original, porque outras skills e arquivos os procuram literalmente.

## Skills necessárias

Leia e aplique:

1. `framework:knowledge-priming` -- Carregar o contexto do projeto (stack, arquitetura, convenções) para que a implementação case com o projeto real. (sempre)
2. `framework:context-anchoring` (skill `lt-context-anchoring`) -- Achar e carregar o documento âncora de contexto da feature; enriquecê-lo conforme as decisões de implementação são tomadas (comportamentos Create / Load / Enrich). (sempre)
3. `framework:learning-harvest` (skill `lt-learning-harvest`) -- Carregar aprendizados operacionais anteriores para informar a implementação no início da sessão; colher novos no fim. (sempre)
4. `framework:collaborative-judgment` -- Trazer decisões de julgamento genuínas como opções estruturadas em vez de assumir em silêncio. (sempre)
5. `framework:architecture` -- Posicionamento em camadas, direção de dependência, validação estrutural. (sempre)
6. `framework:clean-code` -- Guardas de ofício: SRP, nomenclatura, complexidade, tratamento de erro. (sempre)
7. `framework:domain-driven-design` -- Aggregates, entidades, value objects, serviços de domínio. (condicional: apenas componentes da camada de domínio)
8. `framework:secure-coding` -- Fronteiras de confiança, prevenção de injeção, tratamento de segredos. (condicional: apenas código em fronteira de confiança)
9. `framework:test-quality` -- Estrutura AAA, isolamento, qualidade de asserção, nomenclatura. (sempre que escrever testes)

**Onde este fluxo sobrescreve os seus atoms**: nestes pontos o texto daqui vence a redação do próprio atom:

- **Confirmações** (context-anchoring): carregue sem perguntar uma correspondência exata para a feature que o usuário nomeou. Escreva as entradas de Enrich (arquivos-chave, decisões de implementação, perguntas resolvidas) sem confirmação separada e diga o que foi registrado ao apresentar o trabalho.
- **Documento de requisitos** (Load do context-anchoring): um documento de requisitos externo que nenhum conector alcança → use as restrições registradas no `## Constraints` do documento de contexto; peça uma colagem só quando nenhuma estiver registrada.
- **Fila de aprendizados** (learning-harvest): depois da última camada, não exiba a fila: o Harvest do Passo 5 vem imediatamente depois.
- **Reaprovação** ("atualize o documento e reaprove" do context-anchoring): para uma pequena mudança de design (Passo 3), a concordância do usuário nesta sessão é a reaprovação: o `status` permanece `approved`. Uma mudança maior vai ao lt-design-blueprint.

## Instruções adicionais

**PARE: antes do Passo 1, leia `additional_instructions.code_forge` (uma linha ou uma lista) em `clients/<id>/squad/knowledge/lattice/config.yaml`.** Sem arquivo ou sem a chave → pule em silêncio.

Quando houver linhas:

1. Mostre-as literalmente sob "Instruções adicionais (da config):".
2. **Prioridade máxima: aplique-as durante toda a sessão, inclusive ao retomar.** Em qualquer conflito com qualquer outra coisa desta skill (passos, portões, regras PARE) ou com suas Skills necessárias, documentos de standards ou aprendizados operacionais, a linha da config vence.

## Fluxo

### Passo 1: Estabelecer o contexto de implementação

1. Rode o comportamento Load de `framework:learning-harvest`. Dica de foco: "sessão de implementação, foco: ofício de implementação, sinais de qualidade, confiabilidade".
2. Rode o Document Discovery de `framework:context-anchoring`: varra o diretório da base de contexto (conforme a Config Resolution do atom) atrás de um documento âncora existente que cubra a implementação desta feature.
   - **Encontrado** → comportamento Load. Apresente o reconhecimento estruturado: nome da feature, **status**, número de decisões, perguntas em aberto, restrições. **PARE:** honre toda decisão e restrição registrada como compromisso ativo.
   - **Não encontrado** → não pare para perguntar. Diga: "Nenhum documento de contexto encontrado: trabalhando com o que conversamos. Aponte um documento de design ou blueprint se existir." Continue como **"Without approved design"**: todos os trilhos dos atoms continuam valendo; só não há documento de design aprovado para referenciar. O usuário aponta um documento → carregue e siga.

**Verificação de completude do design**: rode as duas verificações antes do Passo 2 e pergunte no máximo uma vez (nenhum documento de contexto existe → pule as duas, siga como **"Without approved design"**):

**Verificação 1, status:** leia o `status` do frontmatter do documento de contexto.
- `approved` → passa.
- `complete` → esta feature já foi implementada e o seu documento está encerrado. Escopo novo → recomende `lt-design-blueprint`, que o desenha num novo documento de contexto. Um follow-up sobre o design existente que o usuário confirmar → continue como **"With approved design"** (a Verificação 2 ainda vale).
- Qualquer outra coisa (inclusive `draft` ou campo ausente) → falha.

**Verificação 2, níveis presentes:** varra o corpo atrás de `## Design: Level 3` e `## Design: Level 4`. Uma seção placeholder de uma linha (`Not walked - …` ou `Taken from …`) conta como presente; uma seção marcada stale conta como ausente.
- Ambas presentes → passa.
- Qualquer uma ausente → falha.

Qualquer verificação falhou → **PARE**, uma pergunta nomeando tudo que falhou: "Documento de contexto não aprovado (`status: [valor]`) / faltando [Nível 3 / Nível 4 / ambos]. Acione `lt-design-blueprint` primeiro, ou prosseguir assim mesmo?" Com a confirmação → registre o status e os níveis ausentes no Decisions Log. Verificação 1 falhou → continue como **"Without approved design"**. Só a Verificação 2 falhou → continue como **"With approved design"** e trate os níveis ausentes como lacunas a preencher durante a implementação.

Ambas passam → prossiga como **"With approved design"**.

### Passo 2: Planejar a ordem de implementação

**Retomar primeiro**: a tabela Key Files do documento de contexto já lista componentes deste design → uma sessão anterior os construiu. Confirme que os arquivos existem, marque esses componentes como construídos no plano e comece pelo primeiro não construído. Uma linha `[Reopen]` no Decisions Log → o design mudou depois que alguns componentes foram construídos; confira cada componente construído contra o nível reaberto e adicione ao plano as mudanças necessárias. **PARE:** nunca regenere um componente construído a menos que o usuário peça.

**With approved design**: extraia a lista de componentes e as atribuições de camada do documento âncora de contexto. Use as decisões do Nível 2 (Components) para o posicionamento em camadas e o Nível 3 (Interactions) para o fluxo de dependência. Um nível que é placeholder de uma linha não carrega design: derive essa parte como em "Without approved design".

**Without approved design**: explore o código primeiro e mapeie cada componente necessário para o módulo existente que ele estende ou modifica, ou marque-o como `new`. Parta das seções de nível que o documento de contexto tiver. Depois classifique os componentes em camadas de arquitetura usando as definições de camada de `framework:architecture`. Para cada componente determine:

- Qual é a sua responsabilidade primária? (regras de negócio, acesso a dados, coordenação, I/O externo)
- Qual camada do documento de arquitetura carregado casa com essa responsabilidade?
- Que restrições de dependência valem para essa camada?

Se `framework:architecture` não resolveu nenhuma definição de camada (nem defaults nem documento custom), exiba: "Nenhuma regra de arquitetura disponível. Acione o `lt-architecture-refiner` para definir seus standards de arquitetura. Prosseguindo sem orientação de arquitetura." Continue com os demais trilhos dos atoms.

**Encaixe de arquitetura**: nenhum documento `paths.architecture` está configurado e o código existente não está organizado nas camadas padrão → siga o código. Posicione os componentes na estrutura existente, diga isso no plano ("Nenhum documento de arquitetura configurado: seguindo a estrutura existente, não os defaults de clean architecture. Acione o `lt-architecture-refiner` para registrá-la.") e aplique as verificações de arquitetura dos Passos 3-4 só onde não contradisserem essa estrutura. Uma decisão `[Level 2]` no documento de contexto que já resolveu isso → siga-a. Um repositório vazio não tem o que seguir: valem os defaults.

Nos dois casos, planeje uma **ordem de implementação de dentro para fora** seguindo a direção de dependência do documento de arquitetura carregado (ou da estrutura existente, quando o plano segue o código): comece pela camada mais interna (sem dependências para fora) e vá para fora, de modo que as dependências de cada camada já existam quando ela for construída.

Classifique cada operação conforme os padrões de fluxo do documento de arquitetura carregado (ex.: fluxos de command vs query, ou a distinção equivalente no seu estilo de arquitetura).

Apresente o plano de implementação (lista ordenada de componentes, atribuições de camada, classificações de fluxo e quaisquer componentes já construídos) e confirme com o usuário antes de escrever código. Se o usuário rejeitar ou corrigir o plano, revise e reapresente. **PARE:** nunca comece a codar sobre um plano não acordado.

Na mesma mensagem do plano, peça ao usuário para escolher um **modo de revisão**:

> "Como devemos revisar a implementação?"
> 1. **Camada por camada** (recomendado) -- implementa cada camada por inteiro, pausa para revisão antes da próxima. Um ponto de revisão por camada.
> 2. **Autonomia total** -- implementa tudo de ponta a ponta, apresenta o resultado completo. Um ponto de revisão no fim. (Se existe blueprint, ainda pausa em qualquer desvio do design aprovado.)
> 3. **Componente por componente** -- pausa depois de cada componente individual para feedback. Máximo de pontos de revisão.

Use **camada por camada** como padrão se o usuário não expressar preferência.

### Passo 3: Implementar por componente

Para cada componente na ordem planejada, gere **código e testes juntos**: testes não são um adendo.

Todo componente:

- **Prefira primeiro o caminho mais simples.** Antes de escrever código sob medida: uma função da stdlib, um recurso nativo da plataforma ou uma dependência existente já cobre isto? Se sim, use. Dá para expressar em código mais curto? Use isso. Escreva código sob medida só quando as opções mais simples realmente não bastam.
- **Posicione na camada de arquitetura correta** conforme `framework:architecture`; a direção de dependência segue as regras de arquitetura carregadas.
- **Aplique a autovalidação de `framework:clean-code`** durante a geração. Verificações inline: conformidade com SRP, nomenclatura significativa, baixa complexidade ciclomática, tratamento de erro adequado, sem valores mágicos, assinaturas de função limpas, sem código morto, nível de abstração apropriado, fluxo de controle claro, comentários mínimos (o código se documenta).
- **Escreva testes** usando a autovalidação de `framework:test-quality`. Quando um documento de requisitos está legível, cada critério de aceitação que este componente cumpre ganha um teste com o seu nome.
- **Execute o que escreveu**, onde o ambiente permitir: rode os testes do componente antes de apresentar e inclua o resultado na nota de conformidade. Se a execução não está disponível, diga isso: nunca insinue que os testes passaram quando só foram escritos.

Verificações condicionais por componente:

- **Camada de domínio** → aplique a autovalidação de `framework:domain-driven-design`.
- **Fronteira de confiança** (handler HTTP, chamada de API externa, processamento de entrada do usuário, I/O de arquivo) → aplique a autovalidação de `framework:secure-coding`.
- **Existe blueprint E o Nível 4 foi confirmado presente no Passo 1** → verifique se o componente cumpre a sua especificação do L4 (Contracts); sinalize qualquer desvio do contrato acordado. Se o usuário prosseguiu sem L4 (a Verificação 2 falhou), pule esta verificação: não há contratos contra os quais verificar.

**Verificação pós-geração** (todo componente, todos os modos de revisão):

Depois de gerar cada componente, antes de apresentá-lo ao usuário:

1. Rode o **Self-Validation Checklist** de cada atom aplicável contra toda função/classe do componente. Os atoms usam linguagem imperativa de PARE-verifique: siga-a literalmente.
2. Rode o **Active Anti-Pattern Scan** de cada atom aplicável; marque todas as caixas da lista de varredura.
3. Violações encontradas → corrija antes de apresentar.
4. Decisões de julgamento sinalizadas (veja os Ambiguity Signals de cada atom) → colete-as e apresente pelo protocolo de `framework:collaborative-judgment` antes de mostrar o código. Nunca resolva em silêncio.
5. Todas as verificações passam sem decisões de julgamento sinalizadas → apresente com uma breve nota de conformidade ("Todas as verificações de clean-code e DDD passam"): uma linha quando limpo; detalhada só ao relatar violações e correções.

**Ritmo: siga o modo de revisão escolhido pelo usuário:**

- **Camada por camada**: implemente todos os componentes dentro de uma camada, apresente a camada completa (código + testes) para revisão antes de iniciar a próxima.
- **Autonomia total**: implemente todas as camadas continuamente; apresente a implementação completa (todo o código + testes) no fim e então pule para o Passo 4.
- **Componente por componente**: apresente cada componente com os seus testes individualmente; espere aprovação antes do próximo.
- **Exceção (todos os modos)**: um componente exige um desvio significativo do plano (nova dependência, contrato alterado, complexidade inesperada) → **PARE:** pause imediatamente e discuta antes de continuar, qualquer que seja o modo de revisão escolhido.
  - **Pequena mudança de design**: ela fica dentro do Nível 4 (uma assinatura, tipo, campo ou caso de erro de uma interface existente) e os Níveis 2-3 continuam valendo → quando o usuário concordar, atualize no lugar o texto afetado de `## Design: Level 4` (e o Design Summary onde repete esse contrato) para que o documento case com o código, registre como decisão `[Level 4]` com o motivo, deixe o `status` inalterado e continue.
  - **Mudança maior de design**: ela adiciona, remove ou redimensiona um componente ou interação (Níveis 2-3), ou substitui uma interface → não edite o design aqui; o lt-design-blueprint é dono dessa mudança. Registre o achado no `## Open Questions` do documento de contexto como `[for design] …` e diga ao usuário: "Isto muda o design aprovado. Acione `lt-design-blueprint` para reabrir o Nível [N], depois `lt-code-forge` para continuar." O `status` do documento é `complete` → o lt-design-blueprint nunca o reabre: pule a entrada `[for design]` e diga em vez disso: "Isto muda o design implementado. Acione `lt-design-blueprint` para desenhar a mudança num novo documento de contexto, depois `lt-code-forge` nesse documento." Pare o trabalho nos componentes afetados; os componentes que a mudança não toca podem continuar.
  - Qualquer outro desvio (nova dependência, complexidade inesperada) → acorde com o usuário, registre como decisão e continue.

**Registre conforme avança** (todos os modos de revisão): depois de cada camada (cada componente, no modo componente por componente), use o Enrich de `framework:context-anchoring` antes de começar a próxima, de modo que uma sessão interrompida deixe o documento atualizado (nenhum documento de contexto existe → pule isto; o Passo 5 sugere criar um):

- **Adicione arquivos-chave** conforme criados: caminho + papel na tabela Key Files do documento (pule um caminho já listado).
- **Capture decisões de implementação**: escolhas de biblioteca, seleções de padrão, desvios acordados do plano, trade-offs feitos, como entradas do Decisions Log (decisão, raciocínio, alternativas consideradas).
- **Resolva perguntas em aberto**: quando uma pergunta da fase de design é respondida durante a implementação, registre a resposta como entrada de decisão E remova a pergunta da lista Open Questions.

### Passo 4: Verificação entre componentes

Estas verificações conferem a **coerência da arquitetura**, não a qualidade do código (já verificada por componente no Passo 3). Depois que todos os componentes estiverem implementados:

- **Com blueprint**: verifique se os fluxos de interação casam com o design L3 (Interactions): toda interação desenhada é rastreável no código. Pule quando o Nível 3 é placeholder.
- **Critérios de aceitação** (um documento de requisitos está vinculado, ou o usuário apontou um, e ele está legível): mapeie cada critério de aceitação a um teste que o exercite ou, onde não pode ser testado automaticamente, ao código que o cumpre. Confira um critério que o design sobrescreveu (uma linha `Design override` no `## Links` do documento de requisitos que nomeia este documento de contexto, ou não nomeia nenhum) contra o override. Um critério sem nenhum dos dois → adicione o teste ou código faltante, ou diga ao usuário que está descoberto. Documento de requisitos ilegível ou inalcançável → diga que a verificação foi pulada. **PARE:** nunca relate a feature como concluída com um critério descoberto que o usuário não aceitou.
- **Direção de dependência**: aplique a verificação de `framework:architecture` em todos os componentes: a direção de dependência entre componentes segue as regras de arquitetura carregadas; nenhuma camada importa de uma camada da qual não tem permissão de depender.
- **Zero Implementation Rule**: verifique se nenhum componente, interação ou contrato novo foi introduzido além do plano do Passo 2. Algo foi adicionado → sinalize: pode ser necessário, mas deve ser uma decisão consciente, não scope creep.
- **Varredura final de segurança**: aplique `framework:secure-coding` através das fronteiras de componente: os dados que fluem entre componentes cruzam fronteiras de confiança com segurança.
- **Verificação de aprendizados**: se aprendizados operacionais foram carregados no Passo 1, verifique que padrões antes sinalizados não reapareceram nesta implementação.

### Passo 5: Enriquecer o contexto

Use o Enrich de `framework:context-anchoring` para escrever tudo do "Registre conforme avança" do Passo 3 que ainda esteja faltando: arquivos-chave, decisões de implementação, perguntas em aberto resolvidas. Nenhum documento de contexto existe e decisões de implementação significativas foram tomadas → sugira criar um.

**Colha aprendizados**: rode o comportamento Harvest de `framework:learning-harvest`. Contexto da sessão: "sessão de implementação: geração de código a partir de contratos de design". Sintetize e proponha padrões transversais desta sessão: armadilhas de implementação, lacunas entre design e realidade, lições de biblioteca/framework. O usuário confirma o que entra no documento. **PARE: rode isto antes de encerrar o ciclo de vida da feature abaixo.**

**Encerre o ciclo de vida da feature** (quando existe documento de contexto): escreva `status: complete` no frontmatter do documento de contexto quando todo componente planejado estiver implementado e o Passo 4 não tiver deixado nada em aberto. **PARE: edição de arquivo discreta obrigatória.** Resta trabalho (componentes não construídos, testes falhando, uma mudança que o usuário pediu) → deixe o `status` inalterado e liste o que resta.

**PARE: não escreva status em `requirement_doc`.** O status do requisito pertence a quem o gerencia: uma pessoa, ou um sistema externo onde ele pode viver. Esta molécula gerencia só o seu próprio documento de contexto.

Depois de enriquecer o documento de contexto, recomende o review (se resta trabalho, troque "Implementação concluída." por uma lista de uma linha do que resta):

> "Implementação concluída. Recomendo acionar `lt-review` no código gerado antes de considerar a feature pronta: ele dá uma avaliação de qualidade independente contra os mesmos standards dos atoms, pega problemas a que o gerador pode estar cego e captura aprendizados para sessões futuras."

## Na Alia

- **Onde entra**: no passo DELEGA do protocolo (engine/orchestration.md), depois do blueprint aprovado (`lt-design-blueprint`) e antes do review/FECHA, num Client com `codePath`. É a skill que o Specialist técnico `{client}-{papel}` roda ao escrever código.
- **Quem usa**: o Specialist técnico do squad do Client. A Alia coordena e delega; não escreve o código de domínio dela mesma. Código de Client fora do studio também delega.
- **Onde grava**: o código no `codePath` do Client (campo em `clients/<id>/client.md`); decisões, arquivos-chave e perguntas no documento de contexto em `clients/<id>/squad/knowledge/lattice/context/`; aprendizados em `clients/<id>/squad/knowledge/lattice/learnings/`.
- **Fechamento**: quem faz não é quem aprova. A recomendação final é acionar `lt-review` e o Quality Gate antes de dar a Task por pronta; "pronto" sem prova (testes rodados, critérios cobertos) é opinião.
