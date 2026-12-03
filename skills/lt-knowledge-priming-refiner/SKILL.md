---
name: lt-knowledge-priming-refiner
description: "Conduz uma conversa estruturada para criar o documento de base de conhecimento do projeto, o knowledge-base.md, que prepara a IA com a stack, a arquitetura, as fontes confiáveis e a estrutura do projeto. Use na abertura de um Client com codePath, antes de os Specialists técnicos escreverem código, ou quando a base de conhecimento estiver ausente ou velha."
trigger: configurar base de conhecimento, preparar o projeto, orientar a IA no projeto, criar knowledge base, configurar contexto do projeto, primar o projeto
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: refiner
---

# Refinador de Knowledge Priming

## Propósito

Este refinador conduz uma conversa estruturada para criar um documento de base de conhecimento específico do projeto. O documento captura a identidade do projeto: sua stack tecnológica, arquitetura, layout de diretórios e as fontes confiáveis que moldaram o jeito de trabalhar do time. Pense nele como a resposta a uma única pergunta: "O que a IA precisa saber sobre *este projeto* para não cair nos padrões genéricos da internet?"

Isto não trata de como escrever bom código. Isso é coberto pelo átomo `lt-clean-code` (princípios de código), pelo átomo `lt-architecture` (regras estruturais) e pelo átomo `lt-domain-driven-design` (modelagem de domínio). O knowledge priming cobre o que essas skills não têm como saber: qual framework, qual versão, em quais docs confiar e como o repositório está organizado.

## O que isto produz

- **Saída**: `clients/<id>/squad/knowledge/lattice/standards/knowledge-base.md` (ou um caminho customizado em `clients/<id>/squad/knowledge/lattice/config.yaml` -> `paths.knowledge_base`)
- **Modo**: Override é a abordagem padrão. Como a base de conhecimento de cada projeto é única, não há padrões genéricos para sobrepor. O modo overlay existe para revisões seletivas de um documento já existente.
- **Chave de configuração**: `paths.knowledge_base` em `clients/<id>/squad/knowledge/lattice/config.yaml`
- **Template**: Leia `./assets/template.md` para a estrutura completa do documento e os comentários de orientação da entrevista
- **Consumido por**: O átomo `lt-knowledge-priming` carrega este documento por resolução de configuração e o fornece como contexto ambiente do projeto a todas as skills e moléculas

## Limite de escopo

O knowledge priming captura a **identidade do projeto e o contexto técnico**. Ele exclui de propósito assuntos cobertos por outras skills:

| Assunto | Onde pertence | Não entra no Knowledge Priming |
|---------|---------------|--------------------------------|
| Idiomas da linguagem (tratamento de erro, sistema de tipos, nomes, padrões de teste, DI) | documento `language-idioms` | Nenhum padrão ou idioma de linguagem |
| Estilo de código, princípios de nomes, desenho de funções | átomo `lt-clean-code` | Nenhum exemplo de código, nenhuma regra de nomes |
| Camadas arquiteturais, direção de dependência | átomo `lt-architecture` | Nenhuma regra estrutural |
| Modelagem de domínio, desenho de agregados | átomo `lt-domain-driven-design` | Nenhum padrão de DDD |
| Antipadrões em nível de código (funções deus, aninhamento profundo) | átomo `lt-clean-code` | Nenhum antipadrão de código |

Se você se pegar escrevendo conteúdo que ensina *como escrever código*, ele pertence a um dos átomos acima, não aqui. O knowledge priming responde "com o que estamos trabalhando?", e não "como devemos escrever?".

## Antes de começar

### Verifique se há documentos existentes

Antes de iniciar a entrevista:

1. Leia `clients/<id>/squad/knowledge/lattice/config.yaml`. O `paths.knowledge_base` aponta para um arquivo?
2. Se sim, leia esse arquivo. Pergunte ao usuário:
   - "Você já tem um documento de base de conhecimento. Quer **revisá-lo** (atualizar seções específicas), **começar do zero** (nova entrevista) ou **acrescentar a ele**?"
   - Revisar: carregue o documento existente e percorra apenas as seções que o usuário quer mudar.
   - Começar do zero: siga o fluxo completo de entrevista abaixo.
3. Se não houver config nem documento existente, siga o fluxo completo de entrevista.

### Varra o repositório

Procure sinais que alimentem a conversa:

- **package.json / Cargo.toml / go.mod / pyproject.toml**: Quais linguagens, frameworks e versões estão em uso?
- **Estrutura de diretórios**: Como o projeto está organizado? Monorepo, app único, módulos?
- **Docs existentes**: README, ADRs, guias de contribuição, docs de arquitetura?
- **Arquivos de configuração**: Configs de linter, de formatter, arquivos de pipeline de CI. Eles revelam convenções.

Compartilhe os achados relevantes com o usuário no começo: "Percebi que seu projeto usa [framework X] com [estrutura Y]. Vou usar isso como contexto da nossa conversa."

## Abordagem de facilitação

- **Uma seção por vez.** Percorra as 5 seções em sequência.
- **Mostre exemplos primeiro.** Em cada seção, explique o que ela captura, mostre um exemplo concreto e só então pergunte ao usuário.
- **Registre o conteúdo do usuário, não a discussão.** O documento de saída se lê como uma referência.
- **Incentive a especificidade.** "Fastify 4.x" é útil; "framework moderno" não é. Números de versão importam porque as APIs mudam entre versões.
- **Mantenha enxuto.** Mire em menos de 3 páginas / ~50 linhas de conteúdo focado. Cada token disputa espaço na janela de contexto.

## Guia de entrevista seção a seção

Leia `./assets/template.md` e siga os comentários `<!-- INTERVIEW GUIDANCE: -->` de cada seção.

### As 5 seções

| # | Seção | O que captura |
|---|-------|---------------|
| 1 | **Visão geral da arquitetura** | Panorama: que tipo de aplicação, componentes principais, como interagem |
| 2 | **Stack tecnológica e versões** | Tecnologias específicas com números de versão, incluindo esclarecimentos do tipo "não X" |
| 3 | **Fontes de conhecimento curadas** | Docs oficiais, blogs confiáveis, referências internas em que o time se apoia (5 a 10, no máximo) |
| 4 | **Estrutura do projeto** | Layout de diretórios mostrando onde cada coisa mora |
| 5 | **Convenções do projeto** | Convenções breves, específicas do projeto, que outras skills não conseguem inferir (opcional, enxuta) |

### Consciência entre seções

| Descrito em | Informa | Como |
|-------------|---------|------|
| §1 Arquitetura | §4 Estrutura do projeto | O estilo de arquitetura molda o layout de diretórios |
| §2 Stack | §5 Convenções do projeto | Escolhas de stack podem implicar convenções específicas do projeto |
| §2 Stack | §3 Fontes curadas | Cada tecnologia tem docs de referência que valem a curadoria |

## Montagem da saída

1. Frontmatter YAML: `mode: override` (ou `overlay`, para o seletivo)
2. Texto de preâmbulo (do template)
3. Todas as seções com o conteúdo do usuário
4. As seções que o usuário pulou recebem um comentário `<!-- TODO: Fill in during next revision -->`
5. Remova da saída todos os comentários `<!-- INTERVIEW GUIDANCE: -->`

**Determine o caminho de saída:**
1. Se `clients/<id>/squad/knowledge/lattice/config.yaml` existir e tiver `paths.knowledge_base`, use esse caminho.
2. Caso contrário, use por padrão `clients/<id>/squad/knowledge/lattice/standards/knowledge-base.md`.

**Atualize a configuração:**
1. Se `clients/<id>/squad/knowledge/lattice/config.yaml` não existir, crie-o com `paths.knowledge_base` apontando para o arquivo de saída.
2. Se existir mas não tiver a chave, adicione-a. Preserve o conteúdo existente.

## Verificações de qualidade do documento

Antes de escrever o documento final, confira:

- [ ] O conteúdo é específico, não genérico ("Fastify 4.x", não "framework moderno")
- [ ] As entradas da stack incluem números de versão quando aplicável
- [ ] Os esclarecimentos "não X" afastam a IA de padrões comuns que não se aplicam
- [ ] As fontes curadas se limitam a 5 a 10 entradas de alto valor
- [ ] Nenhuma diretriz de código (regras de nomes, exemplos de código, antipadrões). Elas pertencem a outras skills
- [ ] O documento fica abaixo de ~50 linhas de conteúdo focado (excluindo títulos e formatação)
- [ ] Um desenvolvedor novo acharia útil para entender *o que é este projeto*?
- [ ] **Não é um stub de redirecionamento**: se menos de 3 das 5 seções estiverem preenchidas, ou o corpo apenas apontar para outro arquivo, PARE antes de escrever. Diga: "Esta base de conhecimento é quase só um ponteiro e não vai preparar bem as sessões. Devemos trazer o conteúdo-chave de [arquivo referenciado] para dentro dela?" Não escreva um documento que só redireciona.

## Na Alia

- **Passo do protocolo**: entra no passo 3 (DELEGA), antes de o Specialist técnico carregar o segundo cérebro de um Client com `codePath`, e sempre que o brief da Task mostrar que a base de conhecimento do projeto está ausente ou desatualizada.
- **Quem usa**: a Alia coordenando a abertura do Client, ou o Specialist técnico (`{client}-{papel}`) quando precisar da base antes de escrever código. Ela descobre o `codePath` em `clients/<id>/client.md`.
- **Onde grava**: `clients/<id>/squad/knowledge/lattice/standards/knowledge-base.md` e a chave `paths.knowledge_base` em `clients/<id>/squad/knowledge/lattice/config.yaml`.
- **Conferência**: o documento pronto é um Artifact que resolve em disco e passa pelo Quality Gate (`engine/governance/quality-gate.md`) no passo 5 (FECHA).
