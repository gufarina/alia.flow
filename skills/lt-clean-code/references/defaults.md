# Código Limpo: Princípios Padrão

Padrões embutidos de código limpo. Guardrails opinativos, sobrescrevíveis pela Resolução de Configuração do SKILL.md.

## 1. Responsabilidade Única

A função faz uma coisa só. A classe tem um único eixo de coesão, um único motivo para mudar.

**Teste do "e"**: descreva o propósito da função em uma frase. Precisou da palavra "e"? A função faz mais de uma coisa. Extraia cada responsabilidade para uma função nomeada: o nome da função É a documentação.

**Coesão de classe**: a classe é coesa quando a maioria dos métodos usa a maioria das variáveis de instância. Um subconjunto de métodos mexe só num subconjunto de campos? Esse subconjunto provavelmente pertence a uma classe própria.

---

## 2. Funções Pequenas e Focadas

### Limites

| Métrica | Diretriz |
|--------|-----------|
| **Linhas por função** | Abaixo de ~20 |
| **Níveis de abstração** | Um por função |
| **Profundidade de indentação** | Máx. 2 níveis |

São sinais, não regras rígidas. Uma função de 25 linhas com um propósito claro é melhor que cinco funções de 5 linhas que escondem o fluxo. O objetivo é legibilidade, não contar linhas.

### Padrão de Extração

A função faz várias coisas? Extraia nomeando a intenção:

```
// ANTES: Uma função misturando níveis de abstração
function renderUserProfile(userId):
  user = db.query("SELECT * FROM users WHERE id = ?", [userId])
  if user is null: return notFound()
  posts = db.query("SELECT * FROM posts WHERE author_id = ? ORDER BY date DESC LIMIT 5", [userId])
  avatar = user.avatarUrl ?? defaultAvatarUrl
  displayName = user.nickname ?? user.firstName + " " + user.lastName
  return template.render("profile", { user, posts, avatar, displayName })

// DEPOIS: Cada função extraída documenta a intenção pelo nome
function renderUserProfile(userId):
  user = findUserOrFail(userId)
  posts = getRecentPosts(userId)
  profile = buildProfileViewModel(user, posts)
  return template.render("profile", profile)
```

Os nomes das funções extraídas substituem os comentários que você escreveria. `buildProfileViewModel` documenta que construímos um view model: o nome da função É o comentário.

---

## 3. Complexidade Ciclomática

### Limites

| Complexidade | Avaliação | Ação |
|-----------|------------|--------|
| **1-5** | Simples, fácil de testar | Nenhuma ação |
| **6-10** | Moderada, administrável | Considere extrair se a legibilidade sofrer |
| **11-20** | Alta, difícil de testar a fundo | Extraia subdecisões para funções nomeadas |
| **21+** | Muito alta, provavelmente faz várias coisas | Decomponha de forma agressiva; a função tem várias responsabilidades |

### Técnicas de Achatamento

1. **Cláusulas de guarda**: troque condições aninhadas por retornos antecipados, achatando o aninhamento e reduzindo a profundidade de indentação
2. **Extrair condições nomeadas**: expressões booleanas complexas → variável ou função nomeada (`canApproveOrder = isAdmin(user) or isManagerOfDepartment(user, order.department)`)
3. **Pipeline em vez de laços**: quando a linguagem permitir, troque o laço com acumulação por uma cadeia filter/map, em que cada passo é explícito

---

## 4. Nomes Significativos

### Padrões de Nomenclatura

| Categoria | Convenção | Bons exemplos | Maus exemplos |
|----------|-----------|---------------|---------------|
| **Variáveis booleanas** | prefixo `is`, `has`, `can`, `should` | `isActive`, `hasPermission`, `canRetry` | `active`, `permission`, `retry` |
| **Funções booleanas** | Mesmos prefixos das variáveis booleanas | `isExpired(token)`, `hasAccess(user, resource)` | `checkExpiry(token)`, `access(user, resource)` |
| **Funções (ações)** | Verbo primeiro | `calculateTotal`, `sendNotification`, `validateInput` | `totalCalculation`, `notification`, `inputCheck` |
| **Funções (acessores)** | prefixo `get`, `find`, `fetch` | `getUser`, `findByEmail`, `fetchLatestOrders` | `user()`, `email()`, `orders()` |
| **Classes** | Substantivo ou locução nominal | `OrderValidator`, `PaymentProcessor`, `UserRepository` | `ValidateOrder`, `ProcessPayment`, `HandleUser` |
| **Constantes** | UPPER_SNAKE_CASE ou nome descritivo | `MAX_RETRY_COUNT`, `DEFAULT_PAGE_SIZE` | `MRC`, `n`, `val` |
| **Coleções** | Substantivo no plural | `activeUsers`, `pendingOrders`, `validTokens` | `list`, `data`, `items` (quando há contexto de domínio) |
| **Mapas/dicionários** | padrão `xByY` | `userById`, `priceByProductId` | `map`, `lookup`, `dict` |

### Nomes a Evitar

- **Letras únicas** além de contadores de laço (`i`, `j`, `k` em laços tudo bem; `d`, `x`, `t` em regra de negócio NÃO)
- **Abreviações** que exigem conhecimento do projeto (`usr`, `txn`, `mgr`, `ctx`, a menos que sejam padrão da indústria como `HTTP`, `URL`, `ID`)
- **Nomes genéricos** que não carregam informação (`data`, `info`, `temp`, `result`, `value`, `item`, a menos que o escopo seja de 2 a 3 linhas)
- **Nomes que codificam o tipo** (`strName`, `intCount`, `arrItems`: o sistema de tipos cuida disso)
- **Booleanos negados** (`isNotActive`, `hasNoPermission`: use a forma positiva e negue no ponto de chamada)

### Regra do Comprimento pelo Escopo

O comprimento do nome é proporcional ao escopo. A variável de laço com corpo de 2 linhas pode ser `i`. Uma constante de módulo usada em várias funções deveria ser `MAX_LOGIN_ATTEMPTS_BEFORE_LOCKOUT`. Quanto maior o escopo, mais contexto o nome precisa carregar sozinho.

### Números e Strings Mágicos

Teste de extração: **o leitor pararia para perguntar "por que este valor específico?"** Se sim, extraia uma constante nomeada. O valor é autoevidente pelo contexto? Deixe inline: a constante adicionaria indireção sem clareza.

| Cenário | Ação | Exemplo |
|----------|--------|---------|
| Significado não autoevidente | Extrair constante nomeada | `MAX_RETRIES = 3`, `SESSION_TIMEOUT_MS = 30_000`, `DEFAULT_PAGE_SIZE = 25` |
| Aparece em vários lugares | Extrair constante nomeada | Limite usado em três funções de validação diferentes |
| Literal de coleção vazia | Deixar inline | `return []`, `users = []`, `new Map()` |
| Zero como índice inicial | Deixar inline | `startIndex = 0`, `offset = 0` |
| Identidade matemática | Deixar inline | `percentage / 100`, `radians * (180 / Math.PI)` |
| Status HTTP em chamada de framework | Deixar inline | `res.status(404).json(...)`, `Response(data, status=200)` |
| Padrão booleano | Deixar inline | `enabled = false`, `verbose = true` como valores iniciais |

---

## 5. Design de Parâmetros

### Limites

| Qtd. de parâmetros | Avaliação | Ação |
|----------------|------------|--------|
| **0-2** | Ideal | Sem necessidade de agrupar |
| **3** | Aceitável | Considere agrupar se os parâmetros forem relacionados |
| **4** | Limite | Agrupe parâmetros relacionados num objeto |
| **5+** | Excessivo | Sempre agrupe; a função também pode estar fazendo demais |

### Padrões de Agrupamento

```
// RUIM: Seis parâmetros, difícil de ler e fácil de errar a ordem nos pontos de chamada
function searchProducts(query, page, pageSize, sortBy, sortDirection, includeArchived):
  // ...

// BOM: Parâmetros relacionados agrupados num objeto
function searchProducts(query, options: SearchOptions):
  // ...

class SearchOptions:
  page: number = 1
  pageSize: number = 20
  sortBy: string = "relevance"
  sortDirection: "asc" | "desc" = "desc"
  includeArchived: boolean = false
```

### Cheiro do Parâmetro Booleano

Um parâmetro booleano costuma significar que a função faz duas coisas: uma quando verdadeiro, outra quando falso. Divida em duas funções com nomes descritivos:

```
// RUIM: O que `true` significa no ponto de chamada?
renderUser(user, true)

// BOM: A intenção é clara
renderUserCompact(user)
renderUserDetailed(user)
```

O booleano representa de fato uma opção (e não uma bifurcação de comportamento)? Um objeto de opções deixa o ponto de chamada autodocumentado:

```
// Aceitável: booleano como opção nomeada
renderUser(user, { compact: true })
```

---

## 6. DRY Sem Abstração Prematura

### A Regra dos Três

1. **Primeira ocorrência**: escreva o código inline. Sem abstração.
2. **Segunda ocorrência**: anote a duplicação. Tolere. Duas instâncias podem servir a propósitos diferentes e divergir depois.
3. **Terceira ocorrência com o mesmo motivo para mudar**: agora extraia. Há evidência suficiente de que é um padrão genuíno, não coincidência.

### Mesmo Motivo para Mudar

Dois blocos de código que parecem idênticos mas servem a propósitos de negócio diferentes NÃO são duplicação verdadeira. Vão divergir quando seus respectivos requisitos mudarem.

```
// Estes parecem idênticos mas NÃO devem ser unificados:

// Em OrderService: calcula o desconto do pedido
discount = subtotal > 1000 ? subtotal * 0.1 : 0

// Em InvoiceService: calcula o ajuste da fatura
adjustment = lineTotal > 1000 ? lineTotal * 0.1 : 0

// Por quê: descontos de pedido e ajustes de fatura são governados por regras de
// negócio diferentes. Quando a política de desconto mudar, você não quer que a
// lógica da fatura mude junto. Compartilhar uma abstração acoplaria preocupações
// não relacionadas.
```

### Nomeando a Abstração

Ao extrair, nomeie a abstração pelo que ela **faz**, não pelo fato de remover duplicação:

```
// RUIM: Nomeada pela motivação da extração
function commonCalculation(amount, threshold, rate): ...

// BOM: Nomeada pela intenção de negócio
function applyVolumeDiscount(amount, threshold, rate): ...
```

---

## 7. Comentários e Autodocumentação

### Framework de Decisão sobre Comentários

| Situação | Ação |
|-----------|--------|
| Código pouco claro, comentário ajudaria a explicar **o quê** ele faz | Refatore o código para ser autodocumentado (renomear, extrair, simplificar) |
| **Por quê** não óbvio: regra de negócio, exigência legal, workaround | Escreva um comentário explicando o porquê |
| Otimização de desempenho que deixa o código menos legível | Comentário explicando o tradeoff e qual seria a abordagem "óbvia" |
| TODO ou limitação conhecida | Comentário com prefixo `TODO:` e contexto breve |
| Documentação de API para interfaces públicas | Use comentários de doc / docstrings com descrição dos parâmetros |
| Regex ou algoritmo complexo | Comentário explicando a intenção; regex em especial ganha com uma descrição em linguagem simples |

### Exemplos

```
// BOM: O comentário explica uma regra de negócio não óbvia
// Regulamentos da FTC exigem período de arrependimento para compras acima de US$ 25.
// Durante essa janela, o pedido pode ser cancelado sem penalidade.
if order.isWithinCoolingOffPeriod():

// BOM: O comentário explica um workaround
// O PostgreSQL 14 tem uma regressão no planejador de consultas com CTEs em tabelas particionadas.
// Usando subconsulta em vez de CTE até atualizar para 15+.  Ver: postgresql.org/bugs/12345
result = db.query("SELECT * FROM (SELECT ...)")

// BOM: O comentário explica a intenção do regex
// Casa datas ISO 8601 com fuso opcional: 2024-01-15T10:30:00Z
datePattern = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(Z|[+-]\d{2}:\d{2})?$/
```

---

## 8. Tratamento de Erros

### Princípios Centrais

- **Falhe rápido**: valide na fronteira; rejeite dado ruim antes que ele se propague pelas camadas
- **Seja explícito**: toda operação que pode falhar tem tratamento de erro visível
- **Seja acionável**: mensagens de erro dizem ao chamador o que deu errado e o que fazer
- **Trate no nível certo**: nem cedo demais (perde contexto), nem tarde demais (perde a capacidade de recuperar)
- **Sem exceções como controle de fluxo**: use exceções só para situações verdadeiramente excepcionais

### Padrões

**Cláusulas de guarda nas fronteiras:**

```
function createUser(input):
  if not input.email: throw ValidationError("Email is required")
  if not isValidEmail(input.email): throw ValidationError("Email format is invalid: expected user@domain.tld")
  if not input.name: throw ValidationError("Name is required")
  if input.name.length > 200: throw ValidationError("Name exceeds 200-character limit")
  // o caminho feliz segue aqui: todas as guardas passaram
```

**Mensagens de erro acionáveis:**

```
// RUIM: O chamador não sabe o que fazer
throw Error("Invalid input")
throw Error("Something went wrong")
throw Error("Database error")

// BOM: O chamador sabe o que aconteceu e o que fazer
throw Error("Order total must be positive, got: -42.50")
throw Error("User with email 'a@b.com' already exists. Use updateUser() to modify existing users.")
throw Error("Connection to payments API timed out after 5s. Retry or check service status at status.payments.io")
```

> **Nota sobre fronteira de confiança**: essas mensagens acionáveis são adequadas para erros em nível de aplicação (serviço para serviço, registrados no servidor). Em fronteiras de confiança (respostas HTTP, UI voltada ao usuário), retire os detalhes internos (e-mails, nomes de método) e devolva uma mensagem genérica porém acionável com ID de correlação. Veja `lt-secure-coding`.

**Trate no nível certo**: nem cedo demais (perde contexto, o chamador não consegue decidir), nem tarde demais (perde a capacidade de recuperar). Deixe os erros se propagarem até a camada que tenha contexto suficiente para tomar uma decisão significativa. Capturar e devolver null esconde se a falha foi "não encontrado", "erro de conexão" ou "permissão negada".

**Sem erros engolidos**: blocos catch vazios tornam os bugs invisíveis. Sempre registre em log, relance ou documente explicitamente por que ignorar é seguro:

```
try:
  sendNotification(user)
catch error:
  logger.warn("Notification failed for user " + user.id + ": " + error.message)
  // A notificação não é crítica; seguir sem falhar a operação
```

---

## 9. Código Fácil de Testar

Projete para testabilidade por padrão:

1. **Prefira funções puras**: todas as entradas explícitas como parâmetros (sem `Date.now()`, sem globais). Saída determinística. O mais fácil de testar.
2. **Injete dependências**: injeção por construtor/parâmetro em vez de `new` dentro dos métodos. Permite mockar e trocar implementações.
3. **Evite estado oculto**: sem variáveis mutáveis em nível de módulo. Encapsule o estado em objetos explícitos com capacidade de reset.
4. **Empurre efeitos colaterais para as fronteiras**: separe a lógica de negócio pura (cálculo, validação) do I/O (banco, rede, sistema de arquivos). Núcleo puro + casca fina de orquestração.

**Antipadrão: Função Deus com I/O embutido**: função que lê do banco, aplica regra de negócio, grava no banco e envia notificações num único corpo. Extraia o cálculo puro e deixe a camada de orquestração cuidar do I/O.

---
