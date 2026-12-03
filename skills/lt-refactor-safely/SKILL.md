---
name: lt-refactor-safely
description: "Reestrutura código existente com segurança, sem mudar o comportamento observável de fora. Compõe guardas de contexto, design, arquitetura, qualidade de código e testes num fluxo de refatoração que começa pela caracterização do comportamento atual. Use quando um Client com codePath pedir para refatorar, limpar, desembaraçar um módulo, mover lógica para a camada certa ou simplificar estrutura, depois do brief da Task e antes de qualquer edição estrutural."
trigger: "refatorar isso, limpar isso, desembaraçar este módulo, mover isso para a camada certa, simplificar este código, melhorar esta estrutura, refactor safely"
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: molecule
---

# Refactor Safely

> Convenção desta tradução: nomes de seção do documento de contexto e marcadores que outras skills procuram literalmente ficam em inglês, como no original.

## Skills necessárias

Carregue estas skills conforme o escopo da refatoração (veja os Passos 3, 5 e 6 para o uso condicional):

1. `framework:knowledge-priming` -- Carregar o contexto do projeto para que a refatoração se ancore no código real. (sempre)
2. `framework:context-anchoring` (skill `lt-context-anchoring`) -- Achar e carregar o documento de contexto da feature; registrar nele os planos e decisões aprovados. (sempre)
3. `framework:learning-harvest` (skill `lt-learning-harvest`) -- Carregar aprendizados operacionais anteriores no início da sessão; colher novos no fim. (sempre)
4. `framework:collaborative-judgment` -- Trazer à tona trade-offs de estrutura, seams e sequência de migração em vez de assumir em silêncio. (sempre)
5. `framework:clean-code` -- Legibilidade, fronteiras de responsabilidade, ofício local. (sempre)
6. `framework:test-quality` -- Testes de caracterização e a rede de segurança. (sempre)
7. `framework:design-first` -- Planejamento da estrutura-alvo para mudanças estruturais significativas. (condicional: Passo 3)
8. `framework:architecture` -- Posicionamento em camadas e direção de dependência. (condicional: responsabilidades cruzam camadas nos Passos 5/6)
9. `framework:domain-driven-design` -- Fronteiras de aggregate e comportamento de domínio. (condicional: regras de domínio se movem ou se afiam no Passo 6)
10. `framework:secure-coding` -- Fronteiras de confiança, autorização, tratamento de dados sensíveis. (condicional: código sensível à segurança tocado no Passo 6)

## Instruções adicionais

**PARE: antes do Passo 1, leia `additional_instructions.refactor_safely` (uma linha ou uma lista) em `clients/<id>/squad/knowledge/lattice/config.yaml`.** Sem arquivo ou sem a chave → pule em silêncio.

Quando houver linhas:

1. Mostre-as literalmente sob "Instruções adicionais (da config):".
2. **Prioridade máxima: aplique-as durante toda a sessão, inclusive ao retomar.** Em qualquer conflito com qualquer outra coisa desta skill (passos, portões, regras PARE) ou com suas Skills necessárias, documentos de standards ou aprendizados operacionais, a linha da config vence.

## Fluxo

### Passo 1: Estabelecer o contexto da refatoração

Parta da dor atual, não de uma abstração preferida.

- Identifique a área-alvo: um módulo, serviço, aggregate, caminho de endpoint ou subsistema.
- Esclareça por que a refatoração é necessária: responsabilidades misturadas, duplicação, lógica na camada errada, acoplamento, pouca testabilidade ou fluxo de controle ilegível.
- Esclareça o que o usuário espera melhorar: estrutura mais simples, posicionamento correto em camadas, unidades menores, comportamento de domínio mais claro, testes mais fáceis ou pontos de extensão mais seguros.
- Rode o comportamento Load de `framework:learning-harvest`. Dica de foco: "sessão de refatoração, foco: saúde estrutural, sinais de qualidade".
- Rode o Document Discovery de `framework:context-anchoring` para checar se há documento de contexto existente cobrindo a feature/módulo afetado:
  - **Encontrado** → comportamento Load. Honre toda decisão e restrição registrada como compromisso ativo ao planejar a refatoração. O documento já contém um plano de refatoração aprovado (fronteiras de preservação + estrutura-alvo) → confirme que ainda casa com a intenção do usuário e então retome no Passo 4, a menos que o usuário queira rever o plano antes.
  - **Não encontrado** → prossiga a partir da conversa e do código atual. Não bloqueie o planejamento por falta de documento de contexto.

Termine o passo resumindo a intenção em uma frase:

> "Refatorar X para melhorar Y preservando Z."

**PARE:** se você não consegue enunciar com essa clareza tanto o alvo de melhoria quanto o alvo de preservação, continue esclarecendo com o usuário antes de planejar qualquer mudança.

**Verificação de persistência**:

- A refatoração é substancial, arriscada ou provavelmente atravessará várias sessões → pergunte se o usuário quer persistir um plano aprovado.
- Um documento de contexto relevante já existe e o usuário quer persistência → use-o e atualize-o.
- Nenhum documento relevante existe e o usuário quer persistência → proponha criar um; confirme o nome do documento conforme `framework:context-anchoring` e use-o como fonte da verdade do plano aprovado.
- O usuário recusa a persistência, ou a refatoração é pequena e local → continue em modo não persistente. Os portões de aprovação continuam valendo; o plano simplesmente fica na sessão.

### Passo 2: Definir as fronteiras de preservação

Refatorar muda a estrutura, **não o comportamento**. Torne o contrato de preservação explícito antes de propor qualquer edição estrutural.

Liste os comportamentos que devem permanecer inalterados:

- Contratos de API pública e formatos de resposta
- Invariantes de domínio e transições de estado
- Semântica de persistência e efeitos colaterais
- Emissão de eventos e comportamento de integração
- Autorização e postura de segurança
- Comportamento de erro onde for visível externamente
- Características de desempenho ou operacionais, se fizerem parte do contrato atual

Liste também as **mudanças fora de escopo** explícitas:

- Features novas
- Mudanças de schema
- Mudanças de contrato
- Mudanças intencionais de comportamento
- Limpeza não relacionada fora da área aprovada

Se o resultado desejado exige mudar comportamento preservado, pare e discuta o que a tarefa realmente é: uma correção de bug (`lt-bug-fix`), uma mudança de feature (`lt-design-blueprint`) ou um redesenho mais amplo. **PARE:** nunca prossiga como refatoração depois de chegar a uma dessas determinações.

### Passo 3: Propor o plano estrutural de alto nível

**Zero Refactor Rule**: não faça nenhuma mudança estrutural de código até o usuário aprovar tanto a estrutura-alvo quanto o plano de transição.

Para refatorações pequenas o plano pode ser breve. Para as maiores, use `framework:design-first` seletivamente:

- Comece no **Nível 2 (Components)** para definir responsabilidades e fronteiras-alvo.
- Use o **Nível 3 (Interactions)** quando o fluxo de dados ou a direção de dependência vão mudar.
- Use o **Nível 4 (Contracts)** quando interfaces internas ou seams precisam ser formalizados.
- Pule o Nível 1 (Capabilities) a menos que o escopo voltado ao usuário esteja de fato mudando.

Apresente:

- **Problemas estruturais atuais** -- o que há de errado com o formato atual
- **Estrutura-alvo** -- quais componentes, classes e funções devem existir depois da refatoração
- **Plano de movimentação** -- que lógica vai para onde
- **Fronteiras de preservação** -- o que permanece inalterado em comportamento
- **Itens fora de escopo** -- o que não será mudado nesta passada

Termine o passo com um portão explícito:

> "Este plano de refatoração está correto? Posso seguir para o Passo 4: testes de caracterização?"

**PARE:** não escreva nenhum código de refatoração até o usuário aprovar este plano explicitamente.

Se a persistência está habilitada, use o Enrich de `framework:context-anchoring` para registrar as fronteiras de preservação aprovadas, a estrutura-alvo, o plano de movimentação e os itens fora de escopo. **PARE:** com a persistência habilitada, não prossiga ao Passo 4 até o plano aprovado estar escrito.

### Passo 4: Adicionar primeiro a proteção de caracterização

Antes de mudar qualquer estrutura, trave o comportamento atual com testes.

- Identifique testes existentes que já protegem o comportamento preservado.
- Reforce testes existentes que estejam acoplados demais à implementação ou vagos demais para servir de guarda.
- Adicione **testes de caracterização** para comportamentos importantes que hoje são implícitos.
- Prefira o teste de menor nível que capture fielmente cada comportamento preservado sem perder efeitos de integração importantes.
- Os testes de caracterização devem descrever o **comportamento observável atual**, não o formato refatorado pretendido.
- Aplique `framework:test-quality` inline ao escrevê-los.
- Rode a rede de segurança onde o ambiente permitir. Se os testes não puderem ser executados aqui, diga isso explicitamente: a rede de segurança passa a contar como não verificada e a regra de parada abaixo se aplica.

**Regra de parada**:

- Um comportamento preservado importante não está protegido por testes → pause e torne essa lacuna explícita antes de refatorar.
- **PARE:** não comece edições estruturais sem uma rede de segurança crível, a menos que o usuário aceite explicitamente o risco.
- Testes de caracterização verdes são a linha de base da refatoração. Qualquer vermelho antes da primeira mudança estrutural deve ser resolvido primeiro, ou a tarefa redimensionada.

Termine o passo com um portão explícito:

> "Testes de caracterização no lugar e passando. Pronto para discutir estratégia e ritmo da refatoração?"

**PARE:** não prossiga para a escolha de estratégia até a rede de segurança ser verificada verde, ou o usuário ter aceitado explicitamente uma rede de segurança não verificada conforme a regra de parada acima.

### Passo 5: Escolher a estratégia e o ritmo da refatoração

Com o plano de alto nível aprovado e a rede de segurança verde, escolha a abordagem de implementação.

Estratégias preferidas:

- **Extract and redirect** -- extraia unidades focadas, redirecione os chamadores gradualmente.
- **Introduce seam, then migrate** -- adicione uma interface ou fronteira e depois mova o comportamento para trás dela.
- **Move behavior inward** -- desloque regras de negócio das camadas externas para a camada interna apropriada conforme `framework:architecture`.
- **Split and collapse** -- separe responsabilidades não relacionadas e depois remova o antigo caminho misto.

Peça ao usuário para escolher um modo de ritmo:

> "Como você quer revisar a refatoração?"
> 1. **Fatia por fatia** (recomendado) -- refatora uma fatia segura por vez, pausando depois de cada fatia. Melhor para código legado arriscado.
> 2. **Camada por camada** -- completa a refatoração de uma camada ou preocupação estrutural e então pausa para revisão. Melhor para limpeza arquitetural mais ampla.
> 3. **Autonomia total** -- executa a refatoração aprovada de ponta a ponta e apresenta o resultado completo no fim. Melhor para refatorações de escopo apertado e baixo risco. (Ainda pausa imediatamente se qualquer fatia revelar o plano aprovado inseguro ou inválido: veja a Deviation Rule no Passo 6.)

Use **fatia por fatia** como padrão quando o usuário não expressar preferência.

### Passo 6: Refatorar em pequenos passos verdes

Implemente apenas dentro das fronteiras de preservação aprovadas e da estrutura-alvo aprovada.

Para cada fatia:

1. Faça uma melhoria estrutural do plano aprovado.
2. Rode de novo os testes de caracterização relevantes.
   - Qualquer teste de caracterização ficou vermelho → **pare imediatamente**. Não comece a próxima fatia. Corrija a regressão ou reverta a fatia antes de continuar.
3. Aplique os Self-Validation Checklists dos atoms aplicáveis.
4. Rode os Active Anti-Pattern Scans aplicáveis.
5. Corrija as violações antes de apresentar a fatia.
6. Colete as decisões de julgamento da fatia via `framework:collaborative-judgment` e traga-as antes de apresentar o código da fatia. Não interrompa no meio da fatia a menos que o plano aprovado se torne inseguro ou inválido.

Aplique sempre:

- `framework:clean-code` -- fronteiras melhores, fluxo de controle mais simples, unidades menores e focadas, nomenclatura mais clara.
- `framework:test-quality` -- mantenha testes de caracterização fortes e testes de apoio próximos.

Aplique condicionalmente:

- Responsabilidades cruzam camadas ou a direção de dependência muda → aplique `framework:architecture`.
- Regras de negócio, aggregates, value objects ou comportamento de domínio se movem ou se afiam → aplique `framework:domain-driven-design`.
- Fronteiras de confiança, autorização, validação, queries ou tratamento de dados sensíveis são tocados → aplique `framework:secure-coding`.

**Regra de desvio (Deviation rule)**: se a implementação revelar o plano aprovado incompleto, inseguro ou exigindo mudanças no comportamento preservado → **PARE:** pause imediatamente e discuta antes de continuar.

### Passo 7: Verificar a preservação e a melhoria estrutural

A refatoração só tem sucesso se **ambas** forem verdadeiras:

1. **Comportamento preservado**
2. **Estrutura mensuravelmente melhor**

Verifique a preservação:

- Os testes de caracterização continuam passando.
- Nenhum comportamento externo mudou sem intenção.
- Os contratos preservados permanecem intactos.
- A postura de segurança não foi enfraquecida.

Verifique a melhoria estrutural:

- Responsabilidades mais claras.
- Direção de dependência melhorada, ou pelo menos não pior.
- Duplicação ou emaranhamento reduzidos.
- Testabilidade e legibilidade melhoradas.
- Caminhos antigos e andaimes temporários removidos assim que a migração terminar.

Ao relatar a conclusão, seja explícito sobre os dois lados:

- Que comportamento foi preservado e como foi verificado.
- Que melhoria estrutural foi alcançada.
- O que foi intencionalmente adiado para uma refatoração futura.

### Passo 8: Registrar decisões e dívida remanescente

Use o Enrich de `framework:context-anchoring` para preservar as partes importantes da refatoração:

- Escopo da refatoração: que área mudou.
- Fronteiras de preservação: o que foi mantido estável explicitamente.
- Estrutura-alvo: que formato foi aprovado.
- Estratégia escolhida: por que esse caminho de migração foi selecionado em vez das alternativas.
- Arquivos-chave alterados: caminho + papel na tabela Key Files do documento (pule um caminho já listado).
- Dívida adiada: o que resta e por que foi deixado intencionalmente para depois.

Nenhum documento de contexto existe e a refatoração envolveu raciocínio estrutural não trivial → sugira criar um para que as decisões não se percam entre sessões.

**Colha aprendizados**: rode o comportamento Harvest de `framework:learning-harvest`. Contexto da sessão: "sessão de refatoração: reestruturação estrutural e resolução de dívida". Sintetize e proponha padrões transversais desta sessão: dívida estrutural que se acumulou, estratégias de migração que funcionaram, lacunas de testes de caracterização descobertas. O usuário confirma o que entra no documento. **PARE: rode isto antes de recomendar `lt-review` abaixo.**

Depois que a refatoração estiver concluída, recomende `lt-review` quando a mudança:

- tocar várias camadas
- mudar fronteiras de domínio
- mudar código sensível à segurança
- deixar andaimes temporários de migração para trás
- for grande o bastante para que uma passada de qualidade independente adicione confiança

## Na Alia

- **Onde entra**: no passo DELEGA do protocolo (engine/orchestration.md), quando a Task de um Client com `codePath` é reestruturar código sem mudar comportamento. Vem depois do brief e antes de qualquer edição estrutural; o fechamento passa pelo Quality Gate.
- **Quem usa**: o Specialist técnico `{client}-{papel}` executa; a Alia coordena, confirma o plano com o CEO (risco numa rodada curta, uma vez, com recomendação) e delega. Código de Client fora do studio também delega.
- **Onde grava**: plano aprovado e decisões no documento de contexto em `clients/<id>/squad/knowledge/lattice/context/`; aprendizados em `clients/<id>/squad/knowledge/lattice/learnings/`; o código no `codePath` do Client.
- **Limite**: se a tarefa muda comportamento, ela deixa de ser refatoração: use `lt-bug-fix` ou `lt-design-blueprint`. Quem refatora não é quem aprova: recomende `lt-review` e o Quality Gate antes de fechar.
