# Template do Refinador de Clean Code

Este template define a estrutura do documento de saída `clients/<id>/squad/knowledge/lattice/standards/clean-code.md`. Contém todo o conteúdo padrão do `defaults.md` do átomo lt-clean-code, intercalado com comentários de orientação da entrevista.

Ao produzir a saída, remova todos os comentários `<!-- INTERVIEW GUIDANCE: -->`. O documento final é uma especificação, não um registro de conversa.

---

## Frontmatter

<!-- INTERVIEW GUIDANCE:
Escolha uma das duas opções de frontmatter conforme o modo escolhido pelo usuário.
Use overlay por padrão, a menos que o usuário queira explicitamente redefinir tudo.
-->

Opção A: modo overlay (mais comum):

```yaml
---
mode: overlay
---
```

Opção B: modo override (substituição completa):

```yaml
---
mode: override
---
```

---

## Preâmbulo

<!-- INTERVIEW GUIDANCE:
Inclua o preâmbulo correspondente ao modo escolhido. Apenas um preâmbulo aparece na saída.
-->

**Preâmbulo overlay:**

> Este documento sobrepõe customizações específicas do projeto aos padrões embutidos no átomo lt-clean-code. Apenas as seções incluídas aqui diferem dos padrões: todas as outras seções permanecem como estão.
>
> As seções abaixo substituem as seções correspondentes nos padrões (associadas pelo título). Seções novas são acrescentadas depois dos padrões.

**Preâmbulo override:**

> Estes são os princípios de clean code de [NOME DO PROJETO]. Eles substituem por completo os padrões embutidos no átomo lt-clean-code.

**Sumário** (para o modo override; o modo overlay lista apenas as seções incluídas):

1. [Single Responsibility](#1-single-responsibility)
2. [Small, Focused Functions](#2-small-focused-functions)
3. [Cyclomatic Complexity](#3-cyclomatic-complexity)
4. [Meaningful Naming](#4-meaningful-naming)
5. [Parameter Design](#5-parameter-design)
6. [DRY Without Premature Abstraction](#6-dry-without-premature-abstraction)
7. [Comments and Self-Documentation](#7-comments-and-self-documentation)
8. [Error Handling](#8-error-handling)
9. [Test-Friendly Code](#9-test-friendly-code)
10. [Validation Checklist](#10-validation-checklist)

---

## 1. Single Responsibility

<!-- INTERVIEW GUIDANCE:
Resumo para o modo overlay: "O padrão diz: uma função deve fazer uma coisa (o teste do 'e': se você precisa de 'e' para descrevê-la, extraia). Para classes, coesão significa que a maioria dos métodos usa a maioria dos campos. Isso corresponde ao seu projeto?"

Perguntas de aprofundamento:
- Seu time usa classes ou o codebase é puramente funcional? (Se funcional, a orientação de coesão de classe pode ser removida)
- Quão estritamente vocês interpretam o SRP? Alguns times toleram funções de orquestração que fazem várias coisas em sequência.
- Há padrões no seu codebase em que o SRP é relaxado de propósito (ex.: cadeias de middleware, estágios de pipeline)?

Customizável: limites do que conta como "uma coisa", foco em classe vs função, alvos de extração.
Fixo: o princípio central de que unidades de código devem ter um único motivo para mudar.

Impacto entre seções: se o time é puramente funcional (sem classes), isso afeta a §2 (os alvos de extração são sempre funções), a §5 (o desenho de parâmetros muda) e a §10 (os itens de checklist sobre classes podem ser removidos).
-->

Uma função deve fazer uma coisa. Uma classe deve ter um eixo de coesão: um único motivo para mudar.

**O teste do "e"**: descreva o propósito da função numa frase. Se você precisa da palavra "e", a função faz mais de uma coisa.

```
// RUIM: esta função valida, transforma E persiste
function processOrder(rawInput):
  if rawInput.items is empty: throw Error("No items")
  if rawInput.total < 0: throw Error("Invalid total")
  items = rawInput.items.map(item => normalizeItem(item))
  total = items.reduce((sum, item) => sum + item.price * item.quantity, 0)
  discount = total > 1000 ? total * 0.1 : 0
  finalTotal = total - discount
  db.insert("orders", { items, total: finalTotal })
  emailService.send(rawInput.email, "Order confirmed")

// BOM: cada função faz uma coisa
function validateOrderInput(input):
  if input.items is empty: throw Error("No items")
  if input.total < 0: throw Error("Invalid total")

function calculateOrderTotal(items):
  subtotal = items.reduce((sum, item) => sum + item.price * item.quantity, 0)
  discount = subtotal > 1000 ? subtotal * 0.1 : 0
  return subtotal - discount

function createOrder(input):
  validateOrderInput(input)
  items = input.items.map(normalizeItem)
  total = calculateOrderTotal(items)
  return { items, total }
```

**Coesão em classes**: uma classe é coesa quando a maioria dos métodos usa a maioria das variáveis de instância. Quando um subconjunto de métodos só toca um subconjunto de campos, esse subconjunto provavelmente pertence à sua própria classe.

---

## 2. Small, Focused Functions

<!-- INTERVIEW GUIDANCE:
Resumo para o modo overlay: "O padrão diz: mire em funções abaixo de ~20 linhas, um nível de abstração por função, no máximo 2 níveis de indentação. São sinais, não regras rígidas. Isso corresponde ao seu projeto?"

Perguntas de aprofundamento:
- Seu time tem um limite de linhas diferente? (Alguns times preferem 10-15, outros toleram 30)
- Seu linter impõe um tamanho máximo de função ou aninhamento máximo?
- Há padrões em que funções mais longas são aceitáveis (ex.: handlers de máquina de estado, construtores de configuração)?

Customizável: limites de linhas, profundidade de indentação, exceções à regra.
Fixo: o princípio de que as funções devem fazer uma coisa em um nível de abstração.

Impacto entre seções: limites menores de função implicam orçamentos de complexidade menores (§3).
-->

### Limites

| Métrica | Diretriz | Justificativa |
|---------|----------|---------------|
| **Linhas por função** | Abaixo de ~20 | Uma função visível numa tela sem rolagem é mais fácil de raciocinar |
| **Níveis de abstração** | Um por função | Misturar orquestração de alto nível com detalhe de baixo nível obriga o leitor a trocar de contexto |
| **Profundidade de indentação** | No máximo 2 níveis | Cada nível de aninhamento acrescenta uma condição que o leitor precisa acompanhar de cabeça |

São sinais, não regras rígidas. Uma função de 25 linhas com um propósito claro é melhor que cinco funções de 5 linhas que obscurecem o fluxo. O objetivo é legibilidade, não contagem de linhas.

### Padrão de extração

Quando uma função faz várias coisas, extraia nomeando a intenção:

```
// ANTES: uma função misturando níveis de abstração
function renderUserProfile(userId):
  user = db.query("SELECT * FROM users WHERE id = ?", [userId])
  if user is null: return notFound()
  posts = db.query("SELECT * FROM posts WHERE author_id = ? ORDER BY date DESC LIMIT 5", [userId])
  avatar = user.avatarUrl ?? defaultAvatarUrl
  displayName = user.nickname ?? user.firstName + " " + user.lastName
  return template.render("profile", { user, posts, avatar, displayName })

// DEPOIS: cada função extraída documenta a intenção pelo nome
function renderUserProfile(userId):
  user = findUserOrFail(userId)
  posts = getRecentPosts(userId)
  profile = buildProfileViewModel(user, posts)
  return template.render("profile", profile)
```

Os nomes das funções extraídas substituem os comentários que você teria escrito.

---

## 3. Cyclomatic Complexity

<!-- INTERVIEW GUIDANCE:
Resumo para o modo overlay: "O padrão diz: mantenha a complexidade ciclomática abaixo de ~10 por função. Três técnicas de achatamento: guard clauses, extrair condicionais, operações de pipeline. Isso corresponde ao seu projeto?"

Perguntas de aprofundamento:
- Seu linter já impõe um limite de complexidade? Qual?
- Seu time prefere guard clauses ou usa outros padrões (ex.: pattern matching em linguagens funcionais)?
- Há áreas em que complexidade maior é tolerada (ex.: parsers, máquinas de estado)?

Customizável: limites de complexidade, técnicas de achatamento preferidas, exceções.
Fixo: o princípio de que aninhamento profundo e muitas ramificações corroem a legibilidade.

Impacto entre seções: limites de complexidade menores podem exigir um tamanho de função mais estrito (§2).
-->

### Limites

| Complexidade | Avaliação | Ação |
|--------------|-----------|------|
| **1-5** | Simples, fácil de testar | Nenhuma ação necessária |
| **6-10** | Moderada, ainda gerenciável | Considere extrair se a legibilidade sofrer |
| **11-20** | Alta, difícil de testar a fundo | Extraia as subdecisões para funções nomeadas |
| **21+** | Muito alta, provavelmente faz várias coisas | Decomponha com firmeza; esta função tem várias responsabilidades |

### Técnicas de achatamento

**Guard clauses** substituem condições aninhadas por saídas antecipadas:

```
// RUIM: aninhamento profundo
function getDiscount(customer, order):
  if customer is not null:
    if customer.isActive:
      if order.total > 100:
        if customer.loyaltyYears > 2:
          return 0.15
        else:
          return 0.10
      else:
        return 0.05
    else:
      return 0
  else:
    return 0

// BOM: guard clauses achatam a lógica
function getDiscount(customer, order):
  if customer is null: return 0
  if not customer.isActive: return 0
  if order.total <= 100: return 0.05
  if customer.loyaltyYears > 2: return 0.15
  return 0.10
```

**Extraia ramos condicionais** quando a própria condição é complexa:

```
// RUIM: condição inline complexa
if user.role == "admin" or (user.role == "manager" and user.department == order.department):
  // ... permitir

// BOM: condição nomeada
canApproveOrder = isAdmin(user) or isManagerOfDepartment(user, order.department)
if canApproveOrder:
  // ... permitir
```

**Troque loops por operações de pipeline** quando a linguagem suportar:

```
// RUIM: loop com acumulação e filtragem intercaladas
result = []
for item in items:
  if item.isActive:
    if item.price > threshold:
      result.push({ name: item.name, discountedPrice: item.price * 0.9 })

// BOM: o pipeline deixa cada passo explícito
result = items
  .filter(item => item.isActive)
  .filter(item => item.price > threshold)
  .map(item => ({ name: item.name, discountedPrice: item.price * 0.9 }))
```

---

## 4. Meaningful Naming

<!-- INTERVIEW GUIDANCE:
Resumo para o modo overlay: "O padrão diz: nomes revelam intenção, não implementação. Nomes booleanos usam is/has/can, funções começam por verbo, classes são baseadas em substantivo. O tamanho do nome é proporcional ao escopo. Isso corresponde ao seu projeto?"

Perguntas de aprofundamento:
- Seu time tem convenções de nomes diferentes destas? (ex.: alguns times de Go usam nomes mais curtos)
- Há abreviações específicas do domínio que SÃO aceitáveis? (ex.: `tx` para transação em código financeiro)
- Seu time usa sufixos específicos para tipos? (ex.: `Input`, `Output`, `DTO`, `Response`)
- Sua linguagem tem idiomas que se sobrepõem às regras gerais de nomes? (ex.: Go prefere nomes curtos em escopos pequenos)

Customizável: padrões de nomes, abreviações aceitáveis, convenções específicas da linguagem.
Fixo: o princípio de que os nomes devem revelar a intenção.
-->

### Padrões de nomes

| Categoria | Convenção | Bons exemplos | Maus exemplos |
|-----------|-----------|---------------|---------------|
| **Variáveis booleanas** | Prefixo `is`, `has`, `can`, `should` | `isActive`, `hasPermission`, `canRetry` | `active`, `permission`, `retry` |
| **Funções booleanas** | Mesmos prefixos das variáveis booleanas | `isExpired(token)`, `hasAccess(user, resource)` | `checkExpiry(token)`, `access(user, resource)` |
| **Funções (ações)** | Começam por verbo | `calculateTotal`, `sendNotification`, `validateInput` | `totalCalculation`, `notification`, `inputCheck` |
| **Funções (acessores)** | Prefixo `get`, `find`, `fetch` | `getUser`, `findByEmail`, `fetchLatestOrders` | `user()`, `email()`, `orders()` |
| **Classes** | Substantivo ou locução nominal | `OrderValidator`, `PaymentProcessor`, `UserRepository` | `ValidateOrder`, `ProcessPayment`, `HandleUser` |
| **Constantes** | UPPER_SNAKE_CASE ou nome descritivo | `MAX_RETRY_COUNT`, `DEFAULT_PAGE_SIZE` | `MRC`, `n`, `val` |
| **Coleções** | Substantivo no plural | `activeUsers`, `pendingOrders`, `validTokens` | `list`, `data`, `items` (quando há contexto de domínio) |
| **Maps/dicionários** | Padrão `xByY` | `userById`, `priceByProductId` | `map`, `lookup`, `dict` |

### Nomes a evitar

- **Letras soltas** além de contadores de loop (`i`, `j`, `k` em loops são aceitáveis; `d`, `x`, `t` em lógica de negócio não são)
- **Abreviações** que exigem conhecimento do projeto (`usr`, `txn`, `mgr`, `ctx`, a menos que a abreviação seja padrão da indústria, como `HTTP`, `URL`, `ID`)
- **Nomes genéricos** que não carregam informação (`data`, `info`, `temp`, `result`, `value`, `item`, a menos que o escopo seja de duas ou três linhas)
- **Nomes que codificam o tipo** (`strName`, `intCount`, `arrItems`: o sistema de tipos cuida disso)
- **Booleanos negados** (`isNotActive`, `hasNoPermission`: use a forma positiva e negue no ponto de chamada)

### Regra de escopo e tamanho

O tamanho do nome deve ser proporcional ao escopo. Uma variável de loop com corpo de duas linhas pode ser `i`. Uma constante de módulo usada em várias funções deve ser `MAX_LOGIN_ATTEMPTS_BEFORE_LOCKOUT`. Quanto maior o escopo, mais contexto o nome precisa carregar sozinho.

---

## 5. Parameter Design

<!-- INTERVIEW GUIDANCE:
Resumo para o modo overlay: "O padrão diz: 0 a 2 parâmetros é o ideal, 4 é o limite, 5+ sempre agrupe. Parâmetros booleanos são um cheiro: prefira opções nomeadas ou funções separadas. Isso corresponde ao seu projeto?"

Perguntas de aprofundamento:
- Seu time tolera mais parâmetros? (Alguns codebases funcionais aceitam contagens maiores com bons nomes)
- Vocês usam padrão builder ou padrão options para construção complexa?
- Como seu time trata objetos de configuração: prefere parâmetros explícitos ou objetos de config?
- Sua linguagem tem parâmetros nomeados (Python, Kotlin)? Isso muda se objetos de parâmetro são necessários.

Customizável: limites de contagem de parâmetros, estratégias de agrupamento, padrões específicos da linguagem.
Fixo: o princípio de que listas longas de parâmetros criam carga cognitiva e erros no ponto de chamada.

Impacto entre seções: se o time é puramente funcional (da §1), os padrões de desenho de parâmetros mudam: mais parâmetros podem ser aceitáveis se a linguagem suportar parâmetros nomeados.
-->

### Limites

| Quantidade de parâmetros | Avaliação | Ação |
|--------------------------|-----------|------|
| **0-2** | Ideal | Nenhum agrupamento necessário |
| **3** | Aceitável | Considere agrupar se os parâmetros forem relacionados |
| **4** | Limite | Agrupe parâmetros relacionados num objeto |
| **5+** | Excessivo | Sempre agrupe; a função também pode estar fazendo coisas demais |

### Padrões de agrupamento

```
// RUIM: seis parâmetros, difíceis de ler e fáceis de embaralhar nos pontos de chamada
function searchProducts(query, page, pageSize, sortBy, sortDirection, includeArchived):
  // ...

// BOM: parâmetros relacionados agrupados num objeto
function searchProducts(query, options: SearchOptions):
  // ...

class SearchOptions:
  page: number = 1
  pageSize: number = 20
  sortBy: string = "relevance"
  sortDirection: "asc" | "desc" = "desc"
  includeArchived: boolean = false
```

### Cheiro do parâmetro booleano

Um parâmetro booleano costuma significar que a função faz duas coisas: uma quando verdadeiro, outra quando falso. Considere dividir em duas funções com nomes descritivos:

```
// RUIM: o que `true` significa no ponto de chamada?
renderUser(user, true)

// BOM: a intenção é clara
renderUserCompact(user)
renderUserDetailed(user)
```

Quando o booleano representa de fato uma opção (não uma bifurcação de comportamento), um objeto de opções deixa o ponto de chamada autodocumentado:

```
// Aceitável: booleano como opção nomeada
renderUser(user, { compact: true })
```

---

## 6. DRY Without Premature Abstraction

<!-- INTERVIEW GUIDANCE:
Resumo para o modo overlay: "O padrão diz: tolere duplicação até a Regra de Três: três instâncias com o mesmo motivo para mudar. A abstração errada custa mais que nenhuma abstração. Isso corresponde ao seu projeto?"

Perguntas de aprofundamento:
- Quão agressivamente seu time extrai código compartilhado? (Alguns times extraem mais cedo, outros mais tarde)
- Há áreas em que a duplicação é explicitamente aceitável? (ex.: código de preparação de teste, configuração)
- Seu time usa geração de código que torna aceitável alguma duplicação?
- Como vocês nomeiam abstrações extraídas: há convenções?

Customizável: limite de extração (Regra de Dois vs Regra de Três), convenções de nomes para abstrações.
Fixo: o princípio de que a abstração prematura acopla preocupações sem relação.
-->

### A Regra de Três

1. **Primeira ocorrência**: escreva o código inline. Sem abstração.
2. **Segunda ocorrência**: anote a duplicação. Tolere-a. As duas instâncias podem servir a propósitos diferentes e divergir depois.
3. **Terceira ocorrência com o mesmo motivo para mudar**: agora extraia. Você tem evidência suficiente de que é um padrão genuíno, não coincidência.

### Mesmo motivo para mudar

Dois blocos de código que parecem idênticos mas servem a propósitos de negócio diferentes **não** são duplicação verdadeira. Eles vão divergir quando seus respectivos requisitos mudarem.

```
// Estes parecem idênticos mas NÃO devem ser unificados:

// Em OrderService: calcula o desconto do pedido
discount = subtotal > 1000 ? subtotal * 0.1 : 0

// Em InvoiceService: calcula o ajuste da fatura
adjustment = lineTotal > 1000 ? lineTotal * 0.1 : 0

// Por quê: descontos de pedido e ajustes de fatura são regidos por regras de negócio
// diferentes. Quando a política de desconto mudar, você não quer que a lógica da fatura
// mude junto. Compartilhar uma abstração acoplaria preocupações sem relação.
```

### Nomear a abstração

Quando você extrair, nomeie a abstração pelo **que ela faz**, não pelo fato de remover duplicação:

```
// RUIM: nomeada pela motivação da extração
function commonCalculation(amount, threshold, rate): ...

// BOM: nomeada pela intenção de negócio
function applyVolumeDiscount(amount, threshold, rate): ...
```

---

## 7. Comments and Self-Documentation

<!-- INTERVIEW GUIDANCE:
Resumo para o modo overlay: "O padrão diz: o código deve se autodocumentar pelos nomes. Comentários explicam o PORQUÊ, não o QUÊ. Exceções: padrões de regex e algoritmos complexos merecem comentários de 'o quê'. Isso corresponde ao seu projeto?"

Perguntas de aprofundamento:
- Seu time usa comentários de documentação / docstrings? Para todas as APIs públicas ou seletivamente?
- Há áreas em que comentários de "o quê" são aceitáveis no seu codebase? (ex.: SQL complexo, regras de negócio codificadas em condições)
- Vocês usam convenções de TODO/FIXME? Algum requisito de formato?
- Seu time usa JSDoc/TSDoc/Javadoc para documentação gerada?

Customizável: política de comentários de documentação, formato de TODO, exceções adicionais à regra de "sem comentários de o quê".
Fixo: o princípio de que comentários que explicam "o quê" são um cheiro de código indicando que o código deveria ser refatorado.
-->

### Framework de decisão sobre comentários

| Situação | Ação |
|----------|------|
| O código não está claro e um comentário ajudaria a explicar **o que** ele faz | Refatore o código para se autodocumentar (renomear, extrair, simplificar) |
| **Porquê** não óbvio: regra de negócio, exigência legal, gambiarra | Escreva um comentário explicando o porquê |
| Otimização de desempenho que torna o código menos legível | Comentário explicando o trade-off e qual seria a abordagem "óbvia" |
| TODO ou limitação conhecida | Comentário com prefixo `TODO:` e breve contexto |
| Documentação de API para interfaces públicas | Use comentários de documentação / docstrings com descrição dos parâmetros |
| Regex ou algoritmo complexo | Comentário explicando a intenção; a regex, em especial, se beneficia de uma descrição em linguagem simples |

### Exemplos

```
// RUIM: o comentário repete o código
// Incrementa o contador em um
counter = counter + 1

// RUIM: o comentário explica o quê, não o porquê
// Verifica se o usuário está ativo
if user.isActive:

// BOM: o comentário explica uma regra de negócio não óbvia
// A regulamentação da FTC exige um período de arrependimento para compras acima de $25.
// Durante essa janela, o pedido pode ser cancelado sem penalidade.
if order.isWithinCoolingOffPeriod():

// BOM: o comentário explica uma gambiarra
// O PostgreSQL 14 tem uma regressão no planejador de consultas com CTEs em tabelas particionadas.
// Usando uma subconsulta no lugar de um CTE até atualizarmos para o 15+.
// Veja: https://postgresql.org/bugs/12345
result = db.query("SELECT * FROM (SELECT ...)")

// BOM: o comentário explica a intenção da regex
// Casa datas ISO 8601 com fuso horário opcional: 2024-01-15T10:30:00Z
datePattern = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(Z|[+-]\d{2}:\d{2})?$/
```

---

## 8. Error Handling

<!-- INTERVIEW GUIDANCE:
Resumo para o modo overlay: "O padrão diz: falhe rápido nas fronteiras, mensagens de erro devem ser acionáveis, trate no nível certo (nem cedo demais, nem tarde demais), nunca engula erros. Usa exceções para situações realmente excepcionais. Isso corresponde ao seu projeto?"

Perguntas de aprofundamento:
- Seu time usa exceções ou tipos Result/Either para tratamento de erro?
- Vocês têm uma hierarquia de classes de erro customizada? (ex.: AppError, ValidationError, NotFoundError)
- Como seu time trata erros entre fronteiras? (ex.: erros de domínio traduzidos para códigos de status HTTP)
- Há padrões para logar vs retornar vs relançar erros?
- Seu time usa códigos de erro ou só mensagens?

Customizável: estratégia de tratamento de erro (exceções vs tipos Result), padrões de erro customizados, formato da mensagem de erro.
Fixo: o princípio de que erros devem ser tratados explicitamente e nunca engolidos em silêncio.

Impacto entre seções: se o time usa tipos Result em vez de exceções (§8), os padrões de teste mudam (§9): os caminhos de erro são testados por valores de retorno, não por blocos catch.
-->

### Princípios centrais

| Princípio | Justificativa |
|-----------|---------------|
| **Falhe rápido** | Valide na fronteira; rejeite dados ruins antes que se propaguem pelas camadas |
| **Seja explícito** | Toda operação que pode falhar deve ter tratamento de erro visível |
| **Seja acionável** | As mensagens de erro devem dizer ao chamador o que deu errado e o que fazer a respeito |
| **Trate no nível certo** | Nem cedo demais (perdendo contexto), nem tarde demais (perdendo a capacidade de se recuperar) |
| **Sem exceções para controle de fluxo** | Exceções obscurecem o caminho normal de execução; use-as para situações realmente excepcionais |

### Padrões

**Guard clauses nas fronteiras:**

```
function createUser(input):
  if not input.email: throw ValidationError("Email is required")
  if not isValidEmail(input.email): throw ValidationError("Email format is invalid: expected user@domain.tld")
  if not input.name: throw ValidationError("Name is required")
  if input.name.length > 200: throw ValidationError("Name exceeds 200-character limit")
  // o caminho feliz segue: todos os guards passaram
```

**Mensagens de erro acionáveis:**

```
// RUIM: o chamador não sabe o que fazer
throw Error("Invalid input")
throw Error("Something went wrong")
throw Error("Database error")

// BOM: o chamador sabe o que aconteceu e o que fazer
throw Error("Order total must be positive, got: -42.50")
throw Error("User with email 'a@b.com' already exists. Use updateUser() to modify existing users.")
throw Error("Connection to payments API timed out after 5s. Retry or check service status at status.payments.io")
```

**Trate no nível certo:**

```
// RUIM: erro capturado cedo demais, contexto perdido
function getUser(id):
  try:
    return db.findById("users", id)
  catch error:
    return null   // o chamador não sabe POR QUE falhou

// BOM: deixe propagar até um nível que possa tomar uma decisão
function getUser(id):
  return db.findById("users", id)   // lança se a conexão falhar
  // o chamador ou o middleware decide: tentar de novo? retornar 500? logar e alertar?
```

**Nenhum erro engolido:**

```
// RUIM: falha silenciosa, os bugs ficam invisíveis
try:
  sendNotification(user)
catch error:
  // ignorado em silêncio

// BOM: decisão explícita sobre o erro
try:
  sendNotification(user)
catch error:
  logger.warn("Notification failed for user " + user.id + ": " + error.message)
  // A notificação não é crítica; continue sem falhar a operação
```

---

## 9. Test-Friendly Code

<!-- INTERVIEW GUIDANCE:
Resumo para o modo overlay: "O padrão diz: prefira funções puras, injete dependências, evite estado oculto, empurre os efeitos colaterais para as fronteiras (Functional Core / Imperative Shell). Isso corresponde ao seu projeto?"

Perguntas de aprofundamento:
- Qual framework de teste seu time usa?
- Seu time pratica TDD ou escreve os testes depois da implementação?
- Como seu time trata mocks: prefere fakes, stubs ou mocks? Mocks mínimos?
- Há padrões para preparação de dados de teste? (Builders, factories, fixtures)
- Quão estrito seu time é com o isolamento de testes? (Alguns times aceitam estado compartilhado em testes de integração)

Customizável: especificidades do framework de teste, preferências de mock, padrões de dados de teste.
Fixo: o princípio de que código testável é código bem estruturado.

Impacto entre seções: se a §8 usa tipos Result em vez de exceções, o teste dos caminhos de erro muda: as asserções checam valores de retorno, não blocos catch.
-->

Código difícil de testar costuma ser difícil de manter. As mesmas propriedades que viabilizam os testes (dependências explícitas, sem estado oculto, funções puras no núcleo) tornam o código mais fácil de entender e modificar.

**Prefira funções puras:**

```
// RUIM: depende de estado global, o teste precisa manipular Date.now()
function isExpired(token):
  return Date.now() > token.expiresAt

// BOM: pura, todas as entradas explícitas, saída determinística
function isExpired(token, currentTime):
  return currentTime > token.expiresAt
```

**Injete dependências:**

```
// RUIM: dependência fixa no código, não dá para testar sem um serviço de e-mail real
class OrderService:
  emailClient = new SmtpEmailClient()

  confirmOrder(order):
    emailClient.send(order.customerEmail, "Order confirmed")

// BOM: injetada, teste com um mock, troque as implementações à vontade
class OrderService:
  constructor(emailClient: EmailClient):
    this.emailClient = emailClient

  confirmOrder(order):
    this.emailClient.send(order.customerEmail, "Order confirmed")
```

**Evite estado oculto:**

```
// RUIM: estado global mutável, os testes dependem da ordem
requestCount = 0

function handleRequest(req):
  requestCount = requestCount + 1
  if requestCount > RATE_LIMIT: throw Error("Rate limited")

// BOM: o estado é explícito e injetável
class RateLimiter:
  constructor(limit):
    this.limit = limit
    this.count = 0

  check():
    this.count = this.count + 1
    if this.count > this.limit: throw Error("Rate limited")

  reset():
    this.count = 0
```

**Empurre os efeitos colaterais para as fronteiras:**

```
// RUIM: lógica de negócio misturada com I/O
function applyDiscount(orderId, discountCode):
  order = db.findById("orders", orderId)
  discount = db.findOne("discounts", { code: discountCode })
  if discount.isExpired(): throw Error("Expired")
  newTotal = order.total * (1 - discount.rate)
  db.update("orders", orderId, { total: newTotal })
  emailService.send(order.email, "Discount applied")
  return newTotal

// BOM: cálculo puro separado do I/O
function calculateDiscountedTotal(orderTotal, discountRate):
  return orderTotal * (1 - discountRate)

// A camada de orquestração trata o I/O
function applyDiscount(orderId, discountCode):
  order = orderProvider.findById(orderId)
  discount = discountProvider.findByCode(discountCode)
  if discount.isExpired(): throw Error("Expired")
  newTotal = calculateDiscountedTotal(order.total, discount.rate)
  orderRepo.updateTotal(orderId, newTotal)
  notificationService.discountApplied(order.email)
  return newTotal
```

---

## 10. Validation Checklist

<!-- INTERVIEW GUIDANCE:
Esta seção deve ser consistente com todas as anteriores. Se algum limite, padrão ou estratégia foi mudado antes, atualize aqui os itens de checklist correspondentes.

Pergunte: "Este checklist resume tudo acima. A IA deve checar tudo isso ao gerar ou revisar código? Algo a acrescentar ou remover?"

Se a §1 removeu a orientação de classes (codebase funcional), remova os itens relacionados a classes.
Se a §3 mudou os limites de complexidade, atualize o item de complexidade.
Se a §8 mudou o tratamento de erro para tipos Result, atualize os itens de tratamento de erro.

Customizável: itens individuais do checklist, limites, grupos adicionais.
Fixo: é preciso ter pelo menos os grupos de desenho de função e de tratamento de erro.
-->

Use depois de gerar ou revisar código. Cada item corresponde a um princípio acima.

### Desenho de função

- [ ] Cada função faz uma coisa (passa no teste do "e")
- [ ] As funções têm menos de ~20 linhas; as exceções têm um único propósito claro
- [ ] A complexidade ciclomática é menor que ~10 por função
- [ ] A profundidade de indentação não passa de dois níveis
- [ ] Guard clauses são usadas em vez de aninhamento profundo

### Nomes

- [ ] Os nomes de função começam por verbo e revelam a intenção
- [ ] Os nomes de classe são baseados em substantivo
- [ ] Os nomes booleanos usam o prefixo `is`/`has`/`can`/`should`
- [ ] Nenhuma abreviação que exija contexto específico do projeto para ser decifrada
- [ ] O tamanho do nome é proporcional ao escopo

### Parameter Design

- [ ] As funções têm quatro parâmetros ou menos
- [ ] Parâmetros relacionados são agrupados em objetos
- [ ] Parâmetros booleanos são evitados ou embrulhados em opções nomeadas

### Abstração

- [ ] A duplicação só é extraída depois de três instâncias com o mesmo motivo para mudar
- [ ] As abstrações extraídas são nomeadas pelo que fazem, não pelo fato de reduzirem duplicação
- [ ] Nenhuma abstração prematura acoplando preocupações sem relação

### Comentários

- [ ] Nenhum comentário explicando "o quê" o código faz (refatore para se autodocumentar)
- [ ] Os comentários explicam o "porquê" de regras de negócio, gambiarras e restrições não óbvias
- [ ] Os padrões de regex têm um comentário de descrição em linguagem simples
- [ ] As APIs públicas têm comentários de documentação com descrição dos parâmetros

### Error Handling

- [ ] As entradas são validadas nas fronteiras com guard clauses
- [ ] As mensagens de erro são acionáveis (o que deu errado, o que fazer)
- [ ] Nenhum erro engolido (blocos catch vazios)
- [ ] Exceções não são usadas para controle de fluxo
- [ ] Os erros são tratados no nível com contexto suficiente para decidir

### Testabilidade

- [ ] A lógica de negócio está em funções puras sempre que possível
- [ ] As dependências são injetadas, não fixas no código
- [ ] Nenhum estado global mutável oculto
- [ ] Os efeitos colaterais ficam nas fronteiras, não intercalados com a lógica

---

## New Sections

<!-- INTERVIEW GUIDANCE:
No fim da entrevista, pergunte:
"Há seções específicas do projeto que você gostaria de acrescentar e que os padrões não cobrem?
Adições comuns:
- Idiomas específicos da linguagem (ex.: tratamento de erro em Go com if err != nil, gerenciadores de contexto em Python)
- Padrões específicos de framework (ex.: regras de hooks do React, padrões de middleware do Express)
- Acordos do time (ex.: padrões de logging, convenções de feature flags)
- Padrões de desempenho (ex.: estratégias de cache, regras de lazy loading)
- Padrões de concorrência (ex.: convenções de async/await, regras de ciclo de vida de goroutines)"

Se o usuário quiser acrescentar seções, numere-as a partir de 11.
Novas seções funcionam tanto no modo overlay quanto no override.
-->

---

## Rodapé

<!-- INTERVIEW GUIDANCE:
Inclua na saída o nome do projeto, a data de geração e o indicador de modo.
Exemplo:

---
*Gerado para [NOME DO PROJETO] em [DATA]. Modo: [overlay|override].*
*Produzido pela skill lt-clean-code-refiner.*
-->
