# Template do Refinador de Knowledge Priming

Este template define a estrutura do documento de saída `clients/<id>/squad/knowledge/lattice/standards/knowledge-base.md`. Ele contém a anatomia de 5 seções com comentários de orientação da entrevista para cada uma.

Ao produzir a saída, remova todos os comentários `<!-- INTERVIEW GUIDANCE: -->`. O documento final é uma referência, não um registro de conversa.

---

## Frontmatter

<!-- INTERVIEW GUIDANCE:
Use override por padrão, já que a base de conhecimento de cada projeto é única.
-->

```yaml
---
feature: "<Nome do Projeto> Knowledge Base"
mode: override
created: "<data>"
---
```

---

## Preâmbulo

<!-- INTERVIEW GUIDANCE:
Inclua o preâmbulo correspondente ao modo escolhido. Apenas um preâmbulo aparece na saída.
-->

**Preâmbulo override:**

> Esta é a base de conhecimento de [NOME DO PROJETO]. Ela prepara a IA com o contexto específico do projeto (stack tecnológica, arquitetura, fontes confiáveis e estrutura do projeto) para que o código gerado se encaixe neste codebase, em vez de cair em padrões genéricos.

**Preâmbulo overlay:**

> Este documento contém seções selecionadas da base de conhecimento de [NOME DO PROJETO]. As seções incluídas aqui foram definidas explicitamente; outras seções podem ser acrescentadas em revisões futuras.

---

## 1. Architecture Overview

<!-- INTERVIEW GUIDANCE:
Propósito: dar à IA o panorama: que tipo de aplicação é, quais são os componentes principais e como interagem. Sem isso, a IA precisa adivinhar a arquitetura só pelos nomes de arquivo.

Pergunte: "Que tipo de aplicação é esta? Quais são os componentes principais e como eles interagem?"

Perguntas de aprofundamento:
- É um monólito, microsserviços, serverless ou outra coisa?
- Quais são os módulos ou serviços principais?
- Como os componentes se comunicam (HTTP, filas de mensagens, eventos, chamadas diretas)?
- Há um banco por serviço ou um banco compartilhado?
- Há integrações externas que moldam a arquitetura?

Exemplo de bom conteúdo:

  Esta é uma plataforma de e-commerce baseada em microsserviços.
  - **API Gateway**: cuida de roteamento, autenticação, limite de requisições
  - **User Service**: autenticação, perfis, preferências
  - **Order Service**: carrinho, checkout, histórico de pedidos
  - **Notification Service**: e-mail, SMS, notificações push

  Os serviços se comunicam por filas de mensagens assíncronas (RabbitMQ).
  Cada serviço é dono do seu banco (PostgreSQL).

Mantenha em 5 a 10 linhas. Este é o discurso de elevador, não o documento de arquitetura.
-->

[O conteúdo da visão geral da arquitetura entra aqui]

---

## 2. Tech Stack and Versions

<!-- INTERVIEW GUIDANCE:
Propósito: dizer à IA exatamente quais tecnologias e versões estão em uso. Números de versão importam porque as APIs mudam entre versões: "Prisma 5.x" diz à IA qual API de consulta usar, enquanto "Prisma" sozinho pode gerar código para qualquer versão.

Inclua esclarecimentos do tipo "não X": eles afastam a IA de padrões comuns que não se aplicam. Por exemplo, "Fastify 4.x (não Express)" impede a IA de cair em padrões do Express.

Esta seção captura a IDENTIDADE da ferramenta (qual framework, qual versão). Os IDIOMAS em nível de linguagem (como escrever tratamento de erro, como estruturar testes, como funciona a DI) pertencem ao documento de language-idioms produzido pelo `lt-language-idioms-refiner`.

Pergunte: "Quais tecnologias seu projeto usa? Inclua números de versão sempre que possível. Há alternativas comuns que vocês explicitamente NÃO usam?"

Perguntas de aprofundamento:
- Versão do runtime e da linguagem? (Node.js 20.x, Python 3.12, Go 1.22)
- Framework e versão? (Fastify 4.x, Django 5.x, Spring Boot 3.x)
- Banco de dados e ORM? (PostgreSQL 15 com Prisma 5.x)
- Abordagem de autenticação? (JWT com cookies httpOnly, OAuth2 com Clerk)
- Framework e runner de testes? (Vitest, pytest, Go testing). Apenas o nome da ferramenta e o "não X" se couber; idiomas e padrões de teste são cobertos pelo documento de language-idioms
- Biblioteca de validação? (Zod, Pydantic, Joi)
- Algum esclarecimento "não X"? (Fastify, não Express; Vitest, não Jest)

Exemplo de bom conteúdo:

  - **Runtime**: Node.js 20.x (LTS)
  - **Framework**: Fastify 4.x (não Express)
  - **Banco de dados**: PostgreSQL 15 com Prisma ORM 5.x
  - **Autenticação**: JWT com cookies httpOnly (não localStorage)
  - **Testes**: Vitest + Testing Library (não Jest)
  - **Validação**: schemas Zod (não Joi)

Os esclarecimentos "não X" são especialmente valiosos: são antipadrões específicos do projeto que nenhuma outra skill tem como saber.
-->

[O conteúdo da stack tecnológica entra aqui]

---

## 3. Curated Knowledge Sources

<!-- INTERVIEW GUIDANCE:
Propósito: apontar a IA para as fontes em que o time realmente confia, em vez de deixá-la beber da internet genérica. Todo time tem docs oficiais que lê, posts de blog que influenciaram a arquitetura e referências internas que guardam lições duramente aprendidas.

Pergunte: "Quais são as 5 a 10 fontes em que seu time mais confia? Docs oficiais, posts de blog, referências internas?"

Perguntas de aprofundamento:
- Quais documentações oficiais vocês realmente consultam? (Não todas as docs, só as que usam)
- Há posts de blog ou artigos que moldaram sua arquitetura ou padrões?
- Vocês têm docs internos (ADRs, convenções de erro, guias de desenho de API)?
- Há fontes que explicitamente NÃO são confiáveis ou estão desatualizadas?

Exemplo de bom conteúdo:

  ### Documentação oficial
  | Tópico | Fonte | Por que confiamos |
  |--------|-------|-------------------|
  | Roteamento Fastify | https://fastify.dev/docs/latest/Guides/Getting-Started | Oficial, corresponde à nossa v4.x |
  | Relações Prisma | https://www.prisma.io/docs/orm/prisma-schema/data-model/relations | Autoridade para padrões de schema |

  ### Referências internas
  | Tópico | Caminho | O que captura |
  |--------|---------|---------------|
  | Convenções de erro | docs/lattice/error-handling.md | Nossos padrões específicos |
  | Decisões de desenho de API | docs/lattice/adr/003-api-versioning.md | Justificativa da decisão |

Mantenha curado: 5 a 10 fontes de alto valor, não uma bibliografia completa.
-->

[O conteúdo das fontes de conhecimento curadas entra aqui]

---

## 4. Project Structure

<!-- INTERVIEW GUIDANCE:
Propósito: mostrar à IA onde cada coisa mora. Quando a IA conhece o layout de diretórios, ela coloca arquivos novos no lugar certo e usa os caminhos de import corretos. Sem isso, a IA chuta, e muitas vezes chuta errado.

Pergunte: "Como é sua estrutura de diretórios? Mostre os 2 a 3 níveis de cima."

Perguntas de aprofundamento:
- Onde mora a lógica de negócio?
- Onde ficam os handlers de rota / controllers?
- Onde são definidos os tipos ou schemas?
- Existe um diretório shared/common para preocupações transversais?
- Como os testes são organizados (junto do código, diretório test/ separado)?
- Monorepo? Se sim, qual é a estrutura de pacotes/workspaces?

Exemplo de bom conteúdo:

  src/
  +-- modules/           # Módulos de funcionalidade (users/, products/, orders/)
  |   +-- [module]/
  |       +-- service.ts    # Lógica de negócio
  |       +-- routes.ts     # Handlers HTTP
  |       +-- schema.ts     # Schemas Zod
  |       +-- types.ts      # Tipos TypeScript
  +-- shared/            # Transversais (db, auth, queue)
  +-- config/            # Configuração de ambiente

Use o formato de árvore ASCII. Inclua anotações breves explicando o que cada diretório contém.
-->

[O conteúdo da estrutura do projeto entra aqui]

---

## 5. Project Conventions

<!-- INTERVIEW GUIDANCE:
Propósito: capturar convenções específicas do projeto que outras skills não conseguem inferir. Esta seção é intencionalmente enxuta: os princípios de código (nomes, desenho de funções, antipadrões) são tratados pelo átomo lt-clean-code. Inclua apenas convenções exclusivas DESTE projeto.

Pergunte: "Há convenções específicas do projeto que não seriam óbvias pela stack e pela estrutura? Por exemplo, padrões de nome de arquivo, regras de organização de módulos ou práticas próprias do time?"

Exemplos do que pertence aqui:
- "Arquivos usam kebab-case (user-service.ts, não UserService.ts)"
- "Cada módulo exporta por um arquivo barrel index.ts"
- "Feature flags são gerenciadas via LaunchDarkly; nunca fixe toggles no código"
- "Todas as respostas de API seguem o envelope { data, error, meta }"

Exemplos do que NÃO pertence aqui (cobertos por outras skills):
- Princípios de nomes de função (lt-clean-code)
- SRP, complexidade, padrões de tratamento de erro (lt-clean-code)
- Responsabilidades de camada, direção de dependência (lt-architecture)
- Desenho de agregados, value objects (lt-domain-driven-design)
- Idiomas em nível de linguagem: convenções de caixa em nomes, filosofia de tratamento de erro, padrões de teste, abordagem de DI (documento language-idioms)

Esta seção é opcional. Se o projeto não tem convenções além do que a stack já implica, pule.
-->

[O conteúdo das convenções do projeto entra aqui, ou omita se não houver]

---

## Rodapé

<!-- INTERVIEW GUIDANCE:
Inclua na saída o nome do projeto, a data de geração e o indicador de modo.
-->

---
*Gerado para [NOME DO PROJETO] em [DATA]. Modo: [override|overlay].*
*Produzido pela skill lt-knowledge-priming-refiner.*
