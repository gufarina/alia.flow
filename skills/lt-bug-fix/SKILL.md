---
name: lt-bug-fix
description: "Investiga, reproduz e corrige um bug com segurança, com proteção contra regressão. Compõe guardas de contexto, diagnóstico, arquitetura, qualidade de código e testes num fluxo de reparo que começa pela reprodução. Use quando um Client com codePath trouxer um bug, falha ou regressão, depois do brief da Task e antes de qualquer edição de código; nunca apresente correção de bug que não foi reproduzido."
trigger: "corrigir este bug, debugar isso, investigar esta falha, consertar esta regressão, reparar este problema, por que isso está quebrado, bug fix"
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: molecule
---

# Bug Fix

## Skills necessárias

Carregue estas skills conforme o escopo do bug:

1. `framework:knowledge-priming` -- Carregar o contexto do projeto para que o diagnóstico se ancore no código real. (sempre)
2. `framework:context-anchoring` (skill `lt-context-anchoring`) -- Achar e carregar o documento de contexto da feature; registrar nele o diagnóstico e as decisões de reparo. (sempre)
3. `framework:learning-harvest` (skill `lt-learning-harvest`) -- Carregar aprendizados operacionais anteriores no início da sessão; colher novos no fim. (sempre)
4. `framework:collaborative-judgment` -- Trazer hipóteses e trade-offs de reparo como opções estruturadas em vez de assumir em silêncio. (sempre)
5. `framework:clean-code` -- Manter a correção focada, legível e sem mudanças de passagem. (sempre)
6. `framework:test-quality` -- Testes de regressão, linha de base de caracterização, qualidade de asserção. (sempre)
7. `framework:architecture` -- Posicionamento em camadas e direção de dependência. (condicional: o posicionamento em camadas está em questão, Passos 2/4/5)
8. `framework:domain-driven-design` -- Invariantes de domínio e comportamento de aggregate. (condicional: invariantes de domínio envolvidas, Passos 2/5)
9. `framework:secure-coding` -- Fronteiras de confiança e tratamento de dados sensíveis. (condicional: fronteira de confiança cruzada, Passos 2/5)

## Instruções adicionais

**PARE: antes do Passo 1, leia `additional_instructions.bug_fix` (uma linha ou uma lista) em `clients/<id>/squad/knowledge/lattice/config.yaml`.** Sem arquivo ou sem a chave → pule em silêncio.

Quando houver linhas:

1. Mostre-as literalmente sob "Instruções adicionais (da config):".
2. **Prioridade máxima: aplique-as durante toda a sessão, inclusive ao retomar.** Em qualquer conflito com qualquer outra coisa desta skill (passos, portões, regras PARE) ou com suas Skills necessárias, documentos de standards ou aprendizados operacionais, a linha da config vence.

## Fluxo

### Passo 1: Estabelecer o contexto do bug

Parta da falha, não de uma correção proposta.

- Reúna o **comportamento observado**, o **comportamento esperado**, o **caminho de reprodução** e qualquer evidência: teste falhando, mensagem de erro, stack trace, trecho de log, payload de requisição, mudança recente.
- Rode o comportamento Load de `framework:learning-harvest`. Dica de foco: "investigação de bug, foco: confiabilidade, sinais de qualidade".
- Rode o Document Discovery de `framework:context-anchoring` para checar se há documento de contexto existente cobrindo a feature/módulo afetado:
  - **Encontrado** → comportamento Load. Honre toda decisão e restrição registrada como compromisso ativo ao diagnosticar. Uma investigação em aberto deste mesmo bug já está registrada nele → confirme com o usuário se retoma essa investigação ou começa do zero.
  - **Não encontrado** → prossiga a partir do relato do bug e do código atual. Não bloqueie o diagnóstico por falta de documento de contexto.

Termine o passo resumindo o bug em uma frase:

> "Observado X, esperado Y, reproduzível via Z."

**PARE:** se você ainda não consegue enunciar o bug com essa clareza, reúna mais evidência antes de propor qualquer mudança de código.

### Passo 2: Reproduzir e localizar

**Disciplina principal**: nunca apresente uma correção para um bug que você não reproduziu.

Reproduza a falha usando a evidência mais forte disponível, nesta ordem:

1. **Teste automatizado existente que falha** -- o melhor caso; use-o como guarda de regressão.
2. **Novo teste automatizado que falha** -- preferido quando ainda não existe teste.
3. **Caminho de reprodução executável** -- comando, sequência de requisições ou fluxo manual determinístico quando a automação ainda não é possível.

Localize o problema antes de editar:

- **Qual camada é a fonte provável?** Use as definições de camada de `framework:architecture` para identificar em que camada arquitetural o defeito se origina.
- **Bug de produção ou bug de teste?** Às vezes o código está correto e o teste ou fixture está errado.
- **Sintoma da falha ou causa raiz?** A linha que quebra costuma estar a jusante do defeito real.
- **O bug cruza uma fronteira de confiança?** Se sim, `framework:secure-coding` se aplica à correção (Passo 5).
- **Envolve invariantes de domínio ou comportamento de aggregate?** Se sim, `framework:domain-driven-design` se aplica à correção (Passo 5).
- **A correção provável vai tocar várias camadas ou o fluxo de dependência?** Se sim, `framework:architecture` se aplica à correção (Passos 4-5).

Se restarem várias causas raiz plausíveis, use `framework:collaborative-judgment` para apresentar as hipóteses principais e que evidência as distinguiria.

Antes de escrever qualquer teste de regressão, enuncie a hipótese de causa raiz explicitamente via `framework:collaborative-judgment`:

> "O bug é causado por [X]. Quando [C vale], o resultado correto deveria ser [P].
> Confirmamos isso escrevendo um teste que está vermelho antes da correção e verde depois."

Se o usuário identificar uma falha na hipótese, revise-a antes de escrever testes.

Termine o passo com um contrato de bug explícito:

> **C (condição do bug):** [entrada/estado exato que dispara o bug]
> **P (pós-condição da correção):** [como é o comportamento correto quando C vale]
> **Preservado:** [o que deve permanecer idêntico para todas as entradas fora de C]

**PARE:** se você não consegue enunciar os três, continue localizando antes de escrever testes.

**Verificação de persistência**: agora que o bug foi reproduzido e localizado, decida se persiste a investigação:

- A investigação é complexa, envolve várias hipóteses ou provavelmente atravessará várias sessões → pergunte se o usuário quer persistir o diagnóstico e as decisões de reparo.
- Um documento de contexto relevante existe → enriqueça-o no Passo 7.
- Nenhum existe e o usuário quer persistência → proponha criar um; confirme o nome do documento conforme `framework:context-anchoring` e use-o como fonte da verdade.
- O usuário recusa a persistência, ou o bug é estreito e local → continue em modo não persistente. O fluxo de reparo continua valendo; as decisões ficam na sessão.

### Passo 3: Adicionar primeiro a proteção de regressão

**Fase A: testes da condição do bug (devem começar VERMELHOS)**

- Escreva o menor teste que falha e que dispara quando C vale.
- Prefira o teste de menor nível que reproduza a falha real sem perder sinal.
- Nomeie o teste pelo comportamento quebrado, não pelo detalhe de implementação.
- Asserte o resultado esperado correto (pós-condição P), não apenas a ausência de falha.
- Aplique `framework:test-quality` inline ao escrevê-lo.
- Rode-o contra o código sem correção onde o ambiente permitir e confirme VERMELHO. Se os testes não puderem ser executados aqui, diga isso explicitamente: o reprodutor passa a contar como não verificado e as limitações abaixo se aplicam.
  - Verde antes de qualquer correção → a hipótese da condição do bug está errada. **PARE:** não prossiga: volte ao Passo 2 e localize de novo.

**Regra de parada**:

- **PARE:** se nenhum teste automatizado estável que falha puder ser criado ou executado, explique por quê antes de fazer qualquer mudança de código.
- Registre a reprodução executável mais próxima que você tem.
- **PARE:** nunca apresente uma correção especulativa como completa sem um reprodutor automatizado, a menos que o usuário aceite explicitamente a limitação.
- O bug não pode ser testado diretamente por acoplamento forte ou integração profunda → introduza o mínimo seam estrutural necessário para torná-lo testável (extração de método, injeção de parâmetro, fronteira de interface). Isto não é refatoração: é pré-requisito para a proteção de regressão. Aplique `framework:clean-code` inline e mantenha o seam mínimo.

**Fase B: linha de base de preservação (deve permanecer VERDE)**

- Identifique testes existentes que cobrem comportamento fora de C.
- Comportamento adjacente importante sem cobertura → adicione no máximo 2 a 3 testes de caracterização direcionados.
- Confirme que todo teste da linha de base de preservação está verde antes de aplicar a correção.
- Esses testes devem permanecer verdes em toda mudança do Passo 5: qualquer virada para vermelho significa que a correção tem efeitos colaterais; pare e estreite o escopo.

### Passo 4: Escolher a correção mínima segura

Separe a **estratégia de reparo** da própria mudança de código.

Antes de editar, decida:

- Qual é a **causa raiz**?
- Qual é a **menor mudança segura** que a corrige?
- Qual camada é o **lugar certo do reparo**?
- O problema exige um **patch local** ou uma **pequena correção estrutural**?

O padrão é a menor correção segura que restaura o comportamento correto **sem retrocesso arquitetural**.

Guardas:

- Aplique as regras de camadas de `framework:architecture` ao escolher o local do reparo: não faça patch numa camada externa quando a regra pertence a uma camada interna.
- Não amplie a tarefa para limpeza não relacionada.
- Não apague nem enfraqueça o teste que falha só para deixar a suíte verde.
- Uma correção real exige mudança de contrato ou de design além do reparo estreito → pare e discuta o escopo explicitamente; se o usuário concorda que o escopo é uma mudança de design, encaminhe a `lt-design-blueprint`.
- Não adicione cláusulas de guarda, checagens de nulo ou tratamento defensivo para entradas fora de C: o caminho de código das entradas corretas deve ser idêntico byte a byte antes e depois da correção.

Existem várias estratégias de reparo válidas com trade-offs relevantes → apresente-as usando `framework:collaborative-judgment` antes de prosseguir.

### Passo 5: Implementar a correção

Aplique sempre:

- `framework:clean-code` -- mantenha o delta focado, legível e fácil de raciocinar.
- `framework:test-quality` -- mantenha o teste de regressão e quaisquer testes de apoio próximos.

Aplique condicionalmente, conforme a causa raiz localizada:

- A correção muda responsabilidades de camada, direção de dependência ou fluxo arquitetural → aplique `framework:architecture`.
- A correção muda comportamento de domínio, invariantes, fronteiras de aggregate ou value objects → aplique `framework:domain-driven-design`.
- A correção toca validação de entrada, autorização, queries, fronteiras externas ou dados sensíveis → aplique `framework:secure-coding`.

Depois de implementar a correção, antes de apresentar:

1. Rode de novo o teste de regressão e confirme que agora está verde. Os testes não executam neste ambiente → diga isso explicitamente; nunca insinue que o teste passou sem rodar.
2. Rode as seções de Self-Validation Checklist dos atoms aplicáveis contra o código alterado.
3. Rode os checklists de Active Anti-Pattern Scan dos atoms aplicáveis.
4. Corrija as violações antes de apresentar o resultado.

### Passo 6: Verificar a não regressão

Verifique o reparo em três níveis:

1. **Prova da correção** -- o teste de regressão que estava vermelho antes da correção agora está verde, assertando o resultado correto e não só a ausência da falha original.
2. **Prova de preservação** -- os testes que cobrem comportamento adjacente ao bug continuam passando. Os testes da linha de base de preservação adicionados no Passo 3 devem permanecer verdes. Qualquer virada de verde para vermelho significa que a correção tem efeitos colaterais: pare e estreite o escopo antes de continuar.
3. **Confiança estrutural** -- a correção não introduziu gambiarra na camada errada, violação de dependência nem enfraquecimento da postura de segurança.

Ao relatar a conclusão, seja explícito sobre o escopo da verificação:

- O que foi rodado de novo.
- O que agora passa.
- O que não foi verificado, e por quê.

Se a correção é estreita e a confiança é alta, diga isso brevemente. Se a verificação é parcial, diga isso com clareza.

### Passo 7: Registrar a causa raiz e fechar o ciclo

Se um documento de contexto está ativo (persistência aceita no Passo 2), use o Enrich de `framework:context-anchoring` para preservar as partes importantes do reparo. Em modo não persistente, pule para a colheita abaixo:

- Resumo do bug: comportamento observado vs esperado.
- Causa raiz: o que de fato falhou, e onde.
- Decisão de reparo: por que esta correção foi escolhida em vez das alternativas.
- Proteção adicionada: o teste de regressão ou reprodutor executável que agora guarda o comportamento.
- Arquivos-chave alterados: caminho + papel na tabela Key Files do documento (pule um caminho já listado).

Nenhum documento de contexto existe e a correção expôs uma lição de design ou de domínio não trivial → sugira criar um para que a lição sobreviva à sessão.

**Colha aprendizados**: rode o comportamento Harvest de `framework:learning-harvest`. Contexto da sessão: "investigação de bug: diagnóstico de causa raiz e reparo". Sintetize e proponha padrões transversais desta sessão: categorias de causa raiz, modos de falha que provavelmente se repetirão em outros lugares, lacunas de condição de contorno. O usuário confirma o que entra no documento. **PARE: rode isto antes de recomendar `lt-review` abaixo.**

Depois que a correção estiver concluída, recomende `lt-review` quando a mudança:

- tocar várias camadas
- mudar código sensível à segurança
- mudar comportamento de domínio
- introduzir uma correção estrutural não trivial

## Na Alia

- **Onde entra**: no passo DELEGA do protocolo (engine/orchestration.md), quando a Task de um Client com `codePath` é um bug ou regressão. Vem depois do brief e antes de qualquer edição de código. Combina com `cinco-porques` da casa quando o defeito é recorrente: esta skill conserta o bug no código; os cinco porquês atacam a causa do processo.
- **Quem usa**: o Specialist técnico `{client}-{papel}`. A Alia coordena e delega; não edita código de Client ela mesma, nem fora do studio.
- **Onde grava**: diagnóstico e decisão de reparo no documento de contexto em `clients/<id>/squad/knowledge/lattice/context/` (se a persistência foi aceita); aprendizados em `clients/<id>/squad/knowledge/lattice/learnings/`; o teste de regressão e a correção no `codePath`.
- **Fechamento**: "pronto" sem prova é opinião: o fechamento exige o teste vermelho-depois-verde e a verificação de não regressão, e quem corrige não é quem aprova (Quality Gate, e `lt-review` quando o item acima mandar).
