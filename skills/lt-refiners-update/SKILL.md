---
name: lt-refiners-update
description: "Atualiza os standards existentes do Lattice depois de uma mudança significativa: é a contraparte em modo de atualização do lt-lattice-init. Varre clients/<id>/squad/knowledge/lattice/standards/, pergunta o que mudou e encaminha cada standard afetado ao modo de revisão do seu refiner, registrando uma nota de mudança nativa do git. Use quando a arquitetura, a linguagem ou as regras de um Client com codePath mudarem e os standards ficarem desatualizados."
trigger: "atualizar refiners, refiners update, nossos standards mudaram, atualizar os standards, a arquitetura mudou atualiza os standards, trocamos de linguagem atualiza os standards, revisar standards depois de uma mudança grande, rodar os refiners de novo"
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: molecule
---

# Refiners Update

A contraparte em modo de atualização do `lt-lattice-init`. Onde o `lt-lattice-init` detecta standards *ausentes* e encaminha você aos refiners para **criá-los**, esta molécula detecta standards *existentes* e encaminha você ao modo de **revisão** de cada refiner para atualizá-los depois de uma mudança significativa, e então registra o que mudou e por quê.

Ela orquestra os refiners; nunca reimplementa as entrevistas deles. O versionamento é nativo do git: o histórico mora nos commits e cada documento revisado recebe uma nota de mudança de uma linha. Nenhum número de versão é introduzido.

## Skills necessárias

Leia e aplique:

1. `framework:knowledge-priming` -- Carregar o contexto do projeto. Entender o que o projeto é e como o código se afastou dos standards atuais (sempre).

## O que isto faz (e não faz)

- **Faz**: coordena a revisão de um ou mais documentos de standards *existentes* depois de uma mudança e acrescenta uma nota de mudança a cada um.
- **Não faz**: criar standards que ainda não existem (isso é `lt-lattice-init` + o refiner correspondente), reimplementar a entrevista de qualquer refiner ou introduzir números de versão.

Se a mudança exigir um standard que ainda não existe (ex.: o time acabou de adotar DDD mas não há `ddd-principles.md`), isso é **criação**: direcione o usuário para `lt-lattice-init` ou para o refiner correspondente e registre no resumo.

## Mapa refiner → documento de standards

| Documento de standards (em `clients/<id>/squad/knowledge/lattice/standards/`) | Refiner que o revisa | Chave de config |
|---|---|---|
| `knowledge-base.md` | `lt-knowledge-priming-refiner` | `paths.knowledge_base` |
| `language-idioms.md` | `lt-language-idioms-refiner` | `paths.language_idioms` |
| `architecture.md` | `lt-architecture-refiner` | `paths.architecture` |
| `ddd-principles.md` | `lt-ddd-refiner` | `paths.ddd_principles` |
| `clean-code.md` | `lt-clean-code-refiner` | `paths.clean_code` |
| `review-standards.md` | `lt-review-refiner` | `paths.review_standards` |
| `requirement-standards.md` | `lt-requirement-forge-refiner` | `paths.requirement_standards` |

> **Nota para quem mantém:** esta tabela espelha o inventário de refiners. Quando um refiner for adicionado ou removido, atualize esta tabela (e a lista de refiners do `lt-lattice-init`). A skill `lt-skill-align` sinaliza desvio de inventário entre documentos.

## Fluxo

### Passo 1: Varrer os standards existentes

Leia `clients/<id>/squad/knowledge/lattice/config.yaml`. Para cada linha do mapa acima, resolva o caminho (use o valor da chave de config se estiver definido; senão o default `clients/<id>/squad/knowledge/lattice/standards/{arquivo}`) e verifique se o documento existe. Para cada documento existente, leia o rodapé para anotar o `mode` atual (overlay/override) e qualquer linha "Last updated" anterior.

Apresente o resultado:

```
## Standards atuais
- knowledge-base.md:      [existe (overlay, última atualização 2026-05-02) / não encontrado]
- language-idioms.md:     [existe / não encontrado]
- architecture.md:        [existe / não encontrado]
- ddd-principles.md:      [existe / não encontrado]
- clean-code.md:          [existe / não encontrado]
- review-standards.md:    [existe / não encontrado]
- requirement-standards.md: [existe / não encontrado]
```

**PARE: se não existe `clients/<id>/squad/knowledge/lattice/config.yaml`, ou nenhum documento de standards foi encontrado:** não há nada para atualizar. Diga ao usuário: "Nenhum standard existente encontrado. Acione `lt-lattice-init` para criá-los primeiro." Não prossiga.

### Passo 2: Capturar o que mudou

Pergunte ao usuário o que mudou e por quê, em uma ou duas frases. Esse é o gatilho. Ele vira a nota de mudança registrada em cada documento revisado e define quais standards são afetados.

Se a resposta descrever mais de uma mudança distinta (ex.: uma mudança de arquitetura *e* uma troca de linguagem juntas), capture cada uma como um motivo curto próprio, em vez de uma frase fundida. A nota de mudança de cada standard afetado (Passo 4) deve carregar só o(s) motivo(s) que realmente se aplicam a ele: um documento nunca deve ser carimbado com o motivo de uma mudança que não o tocou.

Ofereça os tipos comuns de mudança se o usuário estiver em dúvida:
- Mudança de arquitetura (nova camada, migração para CQRS, abandono de um padrão)
- Mudança de linguagem ou framework
- Regras de domínio novas ou revisadas (aggregates, invariantes)
- Nova ou revisada política de review ou de qualidade
- Mudança de identidade do projeto / stack / layout de diretórios
- Um aprendizado que deve virar regra permanente

### Passo 3: Mapear a mudança aos standards afetados

A partir do gatilho, proponha quais standards existentes provavelmente são afetados e por quê. Apresente o conjunto proposto com o raciocínio; não decida o escopo em silêncio.

| Tipo de mudança | Standards provavelmente afetados |
|---|---|
| Mudança de arquitetura | `architecture.md`; `review-standards.md` se ele faz gate em regras de arquitetura |
| Mudança de linguagem / framework | `language-idioms.md`; `clean-code.md` se os limites são específicos da linguagem |
| Regras de domínio | `ddd-principles.md`; `architecture.md` se a posição da camada de domínio mudou |
| Política de review / qualidade | `review-standards.md`; `clean-code.md` |
| Identidade do projeto / stack / layout | `knowledge-base.md` |
| Política de requisitos / specs | `requirement-standards.md` |
| Um aprendizado promovido a regra permanente | o standard a que a regra pertence: `clean-code.md`, `review-standards.md` ou `architecture.md` |

Peça ao usuário para confirmar ou ajustar o conjunto antes de prosseguir. Só documentos que realmente existem (do Passo 1) são elegíveis: para qualquer coisa que deveria mudar mas ainda não existe, siga a nota de criação acima.

Se o Passo 2 capturou mais de uma mudança distinta, marque cada standard afetado com qual(is) mudança(s) justifica(m) a sua inclusão: um documento pode ser justificado por mais de uma. Leve essa marcação documento-motivo para o Passo 4; ela determina o que a nota de mudança de cada documento diz.

### Passo 4: Revisar cada standard afetado

**Modelo de execução:** você, a IA que roda esta molécula, conduz cada revisão: carregue e aplique o fluxo de revisão da skill do refiner como parte da execução desta molécula, e então volte aqui para acrescentar a nota de mudança antes de passar ao próximo standard. Não devolva o controle ao usuário nem encerre o seu turno entre revisar e anotar: a nota de mudança é responsabilidade desta molécula e deve ser escrita enquanto você ainda tem o controle. (Se um refiner rodar em sessão separada, a nota será perdida: acione `lt-refiners-update` de novo depois; a releitura idempotente re-detecta o documento revisado e a nota ainda é registrada.)

Para cada standard confirmado, na ordem em que aparece no mapa:

1. Ofereça a escolha: **Revisar agora**, **Pular** ou **Pular todos os restantes**.
2. Em **Revisar agora**: aplique o caminho de **revisão** do refiner correspondente, o seu próprio fluxo "Check for existing documents → Revise", que carrega o documento existente e atualiza só as seções que a mudança tocou. Referencie e aplique a skill do refiner; não copie a entrevista dele aqui. Diga ao usuário: "Aplicando `{refiner}` em modo de revisão para atualizar `{doc}`."
3. Quando a revisão do refiner terminar e o controle voltar para cá, acrescente (ou atualize) a nota de mudança como a última linha do rodapé já existente do documento, no mesmo estilo de itálico simples do rodapé (`*...*`), não em bloco de citação:

   ```
   *Last updated: {AAAA-MM-DD} - {motivo(s) marcado(s) para este documento no Passo 3}*
   ```

   Use a data atual e só o(s) motivo(s) marcado(s) para este documento específico: não o texto completo de várias mudanças do Passo 2 quando outras mudanças capturadas não o tocaram. Se já existe uma linha "Last updated" anterior, substitua-a pela nova.
4. Em **Pular**: vá ao próximo standard. Em **Pular todos os restantes**: salte para o Passo 5.

### Passo 5: Resumo

Relate:

```
## Standards atualizados
- [doc]: revisado -- [motivo em uma linha]
- [doc]: pulado
- [doc]: precisa ser criado -- acione {refiner} (não existia)
```

Lembre o usuário:
- O histórico é nativo do git: não há números de versão. A nota de mudança carrega o "porquê"; o `git log` carrega o "quando".
- Faça o commit dos standards revisados juntos, com uma mensagem que nomeie a mudança (ex.: `chore(standards): revise architecture + review after move to CQRS`).

## Comportamento de sessão

Esta molécula é idempotente e pode ser repetida. Ela não possui documento vivo próprio: toda invocação re-varre o estado atual no Passo 1, então rodá-la de novo depois de uma passada parcial simplesmente re-detecta o que existe e o que mudou. Não há documento de sessão parcial para retomar.

## Na Alia

- **Onde entra**: no passo REGISTRA/DELEGA do protocolo (engine/orchestration.md), quando um Client com `codePath` muda de arquitetura, linguagem ou política e os standards do Lattice precisam acompanhar. Também no FECHA, se o Quality Gate apontar standards desatualizados.
- **Quem usa**: a Alia coordenando a mudança, ou o Specialist técnico `{client}-{papel}` quando a Alia o delegar a revisão dos standards.
- **Onde grava**: `clients/<id>/squad/knowledge/lattice/standards/` (a nota "Last updated" no rodapé de cada documento revisado). Quem faz não é quem aprova: o Quality Gate confere a revisão.
- **Limite**: criar standards que não existem continua sendo da `lt-lattice-init`; esta skill só revisa o que já existe.
