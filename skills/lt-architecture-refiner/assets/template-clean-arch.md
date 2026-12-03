# Template do Refinador de Arquitetura

Este template define a estrutura do documento de saída `clients/<id>/squad/knowledge/lattice/standards/architecture.md` para o estilo clean architecture. Contém todo o conteúdo padrão do `clean-architecture-defaults.md` do átomo de arquitetura, intercalado com comentários de orientação da entrevista.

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

> Este documento sobrepõe customizações específicas do projeto aos padrões de clean architecture embutidos no átomo de arquitetura. Apenas as seções incluídas aqui diferem dos padrões: todas as outras seções permanecem como estão.
>
> As seções abaixo substituem as seções correspondentes nos padrões (associadas pelo título). Seções novas são acrescentadas depois dos padrões.

**Preâmbulo override:**

> Estes são os princípios de clean architecture de [NOME DO PROJETO]. Eles substituem por completo os padrões de clean architecture embutidos no átomo de arquitetura.

**Sumário** (para o modo override; o modo overlay lista apenas as seções incluídas):

1. [Layer Responsibilities](#1-layer-responsibilities)
2. [Dependency Direction](#2-dependency-direction)
3. [Per-Layer Rules](#3-per-layer-rules)
4. [Command and Query Flows](#4-command-and-query-flows)
5. [Example Violations and Fixes](#5-example-violations-and-fixes)
6. [Validation Checklist](#6-validation-checklist)

---

## 1. Layer Responsibilities

<!-- INTERVIEW GUIDANCE:
Pergunte: "Quais camadas seu codebase usa? Esta é a estrutura padrão de 4 camadas. Ela corresponde ao seu projeto, ou vocês usam camadas diferentes?"

Mostre a tabela abaixo e o mapeamento de diretórios.

Perguntas de aprofundamento:
- Vocês têm camadas extras (ex.: uma camada de handlers Mediator/CQRS entre controllers e services)?
- Vocês usam nomes diferentes para estas camadas (ex.: "adapters" em vez de "controllers", "usecases" em vez de "services")?
- Vocês têm subcategorias de infraestrutura além de repositories/providers (ex.: pastas separadas de mensageria, cache, external-api)?
- Há uma camada shared/common para preocupações transversais?

Customizável: nomes das camadas, responsabilidades, nomes de diretório, camadas adicionais.
Fixo: é preciso ter pelo menos a camada interna (domain) e as externas. A regra de dependência para dentro deve valer.

Impacto entre seções: os nomes de camada escolhidos aqui devem ser usados de forma consistente em TODAS as seções seguintes.
Se camadas extras forem adicionadas, a §2 (diagrama de dependência) e a §3 (regras por camada) devem incluí-las.
-->

| Camada | Responsabilidade | Depende de | Dependida por |
|--------|------------------|------------|---------------|
| **Controllers / Handlers** | Traduzem a entrada externa (HTTP, gRPC, CLI, eventos) em chamadas da aplicação e formatam as respostas | Application Services | Nada (ponto de entrada) |
| **Application Services** | Orquestram casos de uso: validam, chamam o domínio, coordenam a infraestrutura por interfaces | Domain, interfaces de Infrastructure | Controllers |
| **Domain** | Regras de negócio, entidades, value objects, serviços de domínio, eventos de domínio | Nada (mais interna) | Application Services, Infrastructure (via interfaces) |
| **Infrastructure: Repositories** | Persistem e recuperam objetos de domínio em operações que mudam estado. Implementam interfaces definidas no domínio | Domain (para as interfaces) | Application Services (injetados) |
| **Infrastructure: Providers** | Buscam dados em operações somente de leitura. Retornam DAOs diretamente. Sem interface de domínio | Nada (classe concreta ou interface da camada de aplicação) | Application Services (injetados) |
| **Infrastructure: Other** | APIs externas, I/O de arquivo, mensageria, cache, notificações | Domain (para as interfaces, quando aplicável) | Application Services (injetados) |

### Typical Directory Mapping

```
src/
├── controllers/        # ou handlers/, routes/, api/
│   ├── UserController
│   └── OrderController
├── services/           # ou usecases/, application/
│   ├── OrderService                # trata os fluxos de comando e de consulta
│   └── UserService                 # um serviço por conceito de domínio
├── domain/             # ou core/, model/
│   ├── entities/
│   │   ├── Order
│   │   └── User
│   ├── value-objects/
│   │   ├── Money
│   │   └── Email
│   ├── services/
│   │   └── PricingService
│   ├── events/
│   │   └── OrderPlaced
│   └── repositories/   # apenas interfaces -- para operações que mudam estado
│       ├── OrderRepository
│       └── UserRepository
└── infrastructure/     # ou adapters/, persistence/
    ├── repositories/   # muda estado: implementa interfaces definidas no domínio
    │   ├── PostgresOrderRepository  (implements OrderRepository)
    │   └── PostgresUserRepository   (implements UserRepository)
    ├── providers/      # somente leitura: sem interface de domínio, retorna DAOs
    │   ├── UserProvider
    │   └── OrderProvider
    ├── external/
    │   └── StripePaymentGateway
    └── messaging/
        └── KafkaEventPublisher
```

Note as duas pastas irmãs sob `infrastructure/`: `repositories/` (para fluxos de comando, implementando interfaces de domínio) e `providers/` (para fluxos de consulta, sem interface de domínio).

---

## 2. Dependency Direction

<!-- INTERVIEW GUIDANCE:
Pergunte: "A regra padrão é que as dependências só apontam para dentro. Seu projeto segue isso, ou vocês têm exceções?"

Mostre o diagrama ASCII abaixo.

Perguntas de aprofundamento:
- Como seu projeto trata a Inversão de Dependência? Container de DI, injeção manual ou fornecida pelo framework?
- Que formato vocês usam para os dados que cruzam fronteiras? DTOs, objetos simples, primitivos?
- Há exceções intencionais à regra de só para dentro?

Customizável: mecanismo de DI, formato dos dados que cruzam fronteiras, notas adicionais.
Fixo: a regra central de dependência só para dentro é inegociável.

Se o usuário acrescentou camadas extras na §1, atualize o diagrama para incluí-las.
-->

```
┌──────────────────────────────────────────────────┐
│  Controllers / Handlers         (mais externa)   │
│    │                                             │
│    ▼                                             │
│  Application Services                            │
│    │                                             │
│    ▼                                             │
│  Domain                          (mais interna)  │
│    ▲                                             │
│    │ implementa interfaces                       │
│  Infrastructure                  (externa)       │
└──────────────────────────────────────────────────┘

As dependências fluem SOMENTE para DENTRO.
Infrastructure depende de Domain (ela implementa interfaces do domínio).
Domain NÃO depende de NADA fora de si mesmo.
```

A Infrastructure fica no anel externo, mesmo implementando interfaces definidas no anel interno. A dependência no código-fonte aponta para dentro (a infraestrutura importa a interface do domínio), enquanto a chamada em tempo de execução vai para fora. Isso é Inversão de Dependência: o mecanismo usado sempre que uma camada interna precisa acionar algo numa camada externa.

**Os dados que cruzam fronteiras** devem ser estruturas simples: DTOs, objetos simples, primitivos. Mapeie dos formatos externos para os tipos da camada de aplicação, para dentro, e dos objetos de domínio para os DTOs de resposta, para fora. Esse isolamento faz o contrato da API e o schema do banco evoluírem de forma independente.

---

## 3. Per-Layer Rules

<!-- INTERVIEW GUIDANCE:
Percorra cada subseção, uma por vez. Para cada camada, mostre os padrões e pergunte:
"Isto corresponde a como seu time usa esta camada? Algo a acrescentar, remover ou mudar?"

Decisões-chave aqui se propagam para a §4:
- O padrão de serviço da §3.2 (serviço unificado vs handlers CQRS) afeta os fluxos de comando e de consulta da §4.
- O padrão Provider da §3.4 (sim/não) afeta a §4.2 e a §4.3.

Se camadas extras foram adicionadas na §1, acrescente uma nova subseção (3.5, 3.6 etc.) para cada uma.

Customizável: todos os itens de cada camada. Pode adicionar/remover itens.
Fixo: cada camada deve ter "o que pertence", "o que não pertence" e "violações comuns".
-->

### 3.1 Controllers / Handlers

**O que pertence aqui:**
- Definições de rotas HTTP e parsing da requisição
- Validação de entrada (formato, presença, não regras de negócio)
- Formatação da resposta e mapeamento de códigos de status
- Integração do middleware de autenticação
- DTOs de requisição/resposta

**O que não pertence aqui:**
- Avaliação de regras de negócio ("se o total do pedido > 100, aplicar desconto")
- Chamadas diretas ao banco de dados
- Construção de objeto de domínio a partir da entrada bruta (use um mapper ou factory)

**Violações comuns:**
- O controller lê do BD, aplica lógica e grava de volta, tudo num único método
- Condicionais de regra de negócio em ações do controller
- Retornar entidades de domínio diretamente como JSON

### 3.2 Application Services

<!-- INTERVIEW GUIDANCE:
Decisão-chave: seu time usa o padrão de serviço unificado (um serviço por conceito de domínio, com métodos de comando e de consulta) ou o padrão CQRS (handlers de comando e handlers de consulta separados)?

Esta decisão afeta a §4 (Fluxos de comando e de consulta). Registre a escolha e leve-a adiante.
-->

Um serviço por conceito de domínio (ex.: `OrderService`, `UserService`). Cada serviço contém métodos de comando e métodos de consulta, usando caminhos de infraestrutura diferentes para cada um.

**Métodos de comando (mudam estado: criar, atualizar, excluir):**
- Orquestração: validar → criar/hidratar o domínio → persistir via Repository → publicar evento
- Gerenciamento da fronteira de transação
- Verificações de autorização
- Chamada da infraestrutura por interfaces de repositório definidas no domínio

**Métodos de consulta (leituras: get, list, search):**
- Chamam o Provider para buscar dados como DAOs
- Mapeiam DAOs para DTOs de resposta
- Sem construção de objeto de domínio

**Padrão do construtor do serviço:**
- Injete Repository (para comandos) e Provider (para consultas) no mesmo serviço
- O serviço decide qual caminho de infraestrutura usar conforme a operação

**Application services vs domain services:** os application services orquestram fluxos de trabalho e coordenam as fronteiras de infraestrutura. Os domain services executam lógica de negócio pura que atravessa entidades/value objects, sem I/O.

**Violações comuns:**
- O serviço contém toda a lógica de negócio enquanto as entidades são meros portadores de dados (modelo de domínio anêmico)
- Importar classes concretas de repositório em vez de interfaces
- Construir objetos de domínio em operações de leitura quando um Provider bastaria

### 3.3 Domain

**O que pertence aqui:**
- Entidades com comportamento (não só dados)
- Value objects (Money, Email, OrderId: imutáveis, igualdade por atributos)
- Domain services (lógica de negócio que não cabe naturalmente numa única entidade)
- Eventos de domínio (OrderPlaced, PaymentReceived)
- Interfaces de repositório (contratos que a infraestrutura implementa)
- Métodos factory para criação de objetos complexos

**O que não pertence aqui:**
- Imports de qualquer camada externa
- Anotações de framework (@Entity, @Column, @RestController)
- Tipos específicos de banco de dados (ResultSet, Document, Row)
- Tipos específicos de HTTP (Request, Response, Headers)

**Violações comuns:**
- Entidades anotadas com decoradores de ORM
- Domain services chamando repositórios diretamente em vez de receber dados por meio dos application services

### 3.4 Infrastructure

<!-- INTERVIEW GUIDANCE:
Decisão-chave: seu projeto usa o padrão Provider para operações de leitura?

Se sim: os Providers moram em infrastructure/providers/, retornam DAOs, sem interface de domínio.
Se não: todo acesso a dados passa por Repositories. Isso muda a §4.2, a §4.3 e a §6.

Registre a escolha e leve-a adiante para a §4.
-->

Dois padrões distintos de acesso a dados, mais outros mecanismos técnicos:

**Repositories (`infrastructure/repositories/`):**
- Implementam interfaces definidas em `domain/repositories/`
- Aceitam e retornam **objetos de domínio**
- Internamente mapeiam entre objetos de domínio e DAOs
- Usados exclusivamente em operações que mudam estado

**Providers (`infrastructure/providers/`):**
- Sem interface no domínio: o contrato mora na camada de aplicação ou é uma classe concreta
- Retornam **DAOs** diretamente
- Usados exclusivamente em operações de leitura
- Otimizados para desempenho de consulta, sem o custo de construir o domínio

**Outras infraestruturas:** clientes de API externa, I/O de arquivo, filas de mensagens, caches, notificações.

**Violações comuns:**
- Métodos de repositório contendo lógica de negócio
- Tipos concretos de infraestrutura expostos aos application services
- Usar Repository em consultas somente de leitura (custo de mapeamento desnecessário)
- Provider retornando entidades de domínio em vez de DAOs

---

## 4. Command and Query Flows

<!-- INTERVIEW GUIDANCE:
Esta seção depende das decisões da §3:
- Se a §3.2 escolheu serviços unificados: apresente os fluxos como mostrado abaixo.
- Se a §3.2 escolheu CQRS: adapte os fluxos para usar handlers de comando/consulta separados.
- Se a §3.4 escolheu não usar o padrão Provider: adapte a §4.2 e a §4.3 para usar Repository nas leituras.

Percorra cada subseção. Mostre o diagrama de fluxo e o pseudocódigo, depois pergunte:
"Isto corresponde a como seu projeto trata [comandos/consultas]?"
-->

Todo endpoint se encaixa em um destes dois fluxos. Escolher o fluxo certo é a primeira decisão estrutural ao gerar código.

Um único serviço trata os dois fluxos. O `OrderService` tem métodos de comando (`createOrder`, `updateOrder`) que usam Repository por meio do domínio, e métodos de consulta (`getOrder`, `listOrders`) que usam Provider diretamente. A separação comando/consulta é uma distinção de *fluxo* dentro do serviço, não uma divisão em nível de classe.

### 4.1 Command Flow (Create, Update, Delete)

As operações que mudam estado engajam a pilha inteira. A camada de domínio impõe invariantes e regras de negócio antes de qualquer mudança de estado ser persistida.

```
Controller (Request DTO)
  → Application Service
    → Domain (criado/hidratado, regras de negócio impostas)
      → Repository (aceita Domain, converte para DAO, persiste)
```

O exemplo a seguir demonstra a Inversão de Dependência na fronteira domínio/infraestrutura: a interface é definida no domínio e implementada na infraestrutura:

```
// domain/repositories/ -- interface no domínio
interface OrderRepository
  save(order: Order): void
  findById(id: OrderId): Order or null

// infrastructure/repositories/ -- implementação
class PostgresOrderRepository implements OrderRepository
  save(order: Order):
    dao = OrderDAO.fromDomain(order)
    db.insert("orders", dao)

  findById(id: OrderId): Order or null
    dao = db.findOne("orders", { id: id.value })
    return dao ? OrderDAO.toDomain(dao) : null

// services/ -- orquestração
class OrderService
  constructor(orderRepo: OrderRepository)

  createOrder(command: CreateOrderCommand): OrderId
    order = Order.create(command.items, command.customerId)
    orderRepo.save(order)
    return order.id
```

### 4.2 Query Flow (Get, List, Search)

As operações de leitura contornam o domínio por completo. Não há invariantes a proteger, então construir o domínio é custo desnecessário.

```
Controller (parâmetros da requisição)
  → Application Service
    → Provider (retorna o DAO direto ao serviço)
  ← O serviço mapeia o DAO para o Response DTO
← O controller retorna o Response DTO
```

O exemplo a seguir mostra os dois fluxos num único serviço, com mapeamento explícito de DTO:

```
// Application Service -- tanto Repository (comandos) quanto Provider (consultas)
class UserService
  constructor(userRepo: UserRepository, userProvider: UserProvider)
    // userRepo para operações que mudam estado
    // userProvider para operações de leitura

  // Fluxo de comando: passa pelo domínio, usa Repository
  registerUser(command: RegisterUserCommand): String
    user = User.create(command.email, command.name)
    userRepo.save(user)
    return user.id.value

  // Fluxo de consulta: contorna o domínio, usa Provider, mapeia DAO para response DTO
  getUser(userId: String): UserResponse
    dao = userProvider.findById(userId)
    if dao is null: throw NotFoundError("User not found")
    return UserResponse.fromDAO(dao)

  listActiveUsers(page: Integer, size: Integer): List<UserResponse>
    daos = userProvider.listActive(page, size)
    return daos.map(UserResponse.fromDAO)

// Infraestrutura -- Provider (em infrastructure/providers/)
// Sem interface de domínio. Classe concreta ou interface da camada de aplicação.
class UserProvider
  findById(id: String): UserDAO or null
    return db.findOne("users", { id })

  listActive(page: Integer, size: Integer): List<UserDAO>
    return db.query(
      "SELECT * FROM users WHERE active = true LIMIT ? OFFSET ?",
      [size, page * size]
    )

// Response DTO -- seleção explícita de campos, não uma repassagem do DAO.
// Campos internos do BD são removidos; os nomes são moldados para o contrato da API.
class UserResponse
  id: String
  name: String
  email: String
  active: Boolean

  static fromDAO(dao: UserDAO): UserResponse
    return new UserResponse(dao.id, dao.name, dao.email, dao.active)
    // dao.passwordHash, dao.internalFlags, dao.createdAt são excluídos de propósito
```

### 4.3 Provider vs Repository: Structural Comparison

| Aspecto | Repository | Provider |
|---------|-----------|----------|
| **Propósito** | Persistir e recuperar objetos de domínio em operações que mudam estado | Buscar dados em operações somente de leitura |
| **Interface definida em** | `domain/repositories/` | Camada de aplicação ou classe concreta na infraestrutura |
| **Aceita** | Objetos de domínio (entidades, agregados) | Parâmetros primitivos de consulta |
| **Retorna** | Objetos de domínio | DAOs (data access objects) |
| **Chamado por** | Métodos de comando (create, update, delete) | Métodos de consulta (get, list, search) |
| **Envolvimento do domínio** | Total: invariantes impostas | Nenhum: os dados fluem BD → response DTO |
| **Mapeamento** | Domain ↔ DAO (bidirecional) | DAO → Response DTO (unidirecional, feito no serviço) |

### 4.4 When a Read Needs Domain

Raramente, uma leitura exige lógica de domínio, por exemplo, um controle de acesso que depende do estado do domínio. Nesses casos, use a estrutura do fluxo de comando mesmo sem mudança de estado. O envolvimento do domínio se justifica pela regra de negócio.

---

## 5. Example Violations and Fixes

<!-- INTERVIEW GUIDANCE:
Mostre os quatro pares RUIM/BOM abaixo. Pergunte:
"Há antipadrões específicos do projeto que você gostaria de acrescentar? Exemplos comuns:
- Violações específicas de framework (ex.: colocar lógica de negócio em middleware)
- Padrões do time que já causaram problemas
- Padrões de incidentes passados ou de revisões de código"

Customizável: pode acrescentar novos pares violação/correção. Pode modificar os exemplos existentes para usar a terminologia do projeto.
Fixo: as quatro violações centrais devem permanecer, a menos que o usuário tenha um bom motivo para remover alguma.
-->

### Business Logic in Controller

```
// RUIM: o controller toma decisões de negócio
class OrderController
  createOrder(request):
    items = request.body.items
    total = 0
    for each item in items:
      total = total + item.price * item.quantity
      if item.quantity > 100: total = total * 0.9   // regra de negócio no controller
    if total > 10000: throw Error("Order limit exceeded")  // regra de negócio
    db.query("INSERT INTO orders...", [total])       // acesso direto ao BD

// BOM: o controller delega ao serviço
class OrderController
  constructor(orderService: OrderService)

  handle(request):
    command = CreateOrderCommand.fromRequest(request)
    result = orderService.createOrder(command)
    return OrderResponse.from(result)
```

### Domain Depending on Infrastructure

```
// RUIM: a entidade de domínio depende da infraestrutura
class Order
  dbClient = new DatabaseClient()

  calculateTotal(): Money
    taxRate = dbClient.findConfig("tax_rate")   // I/O dentro do domínio: violação
    // ...

// BOM: o domínio define a interface e recebe os dados
interface TaxRateProvider
  getCurrentRate(region: Region): TaxRate

class Order
  calculateTotal(taxRate: TaxRate): Money
    // lógica de negócio pura, sem I/O

class OrderService
  constructor(taxRates: TaxRateProvider, orders: OrderRepository)

  createOrder(command: CreateOrderCommand):
    rate = taxRates.getCurrentRate(command.region)
    order = Order.create(command.items)
    total = order.calculateTotal(rate)
    // ...
```

### Leaking Data Formats

```
// RUIM: o modelo do banco é retornado diretamente pela API
class UserController
  getUser(request):
    user = db.findOne("users", { id: request.params.id })
    return user                 // expõe passwordHash, IDs internos, nomes de coluna do BD

// BOM: mapeie na fronteira
class UserController
  constructor(userService: UserService)

  handle(request):
    return userService.getUser(request.params.id)   // retorna o Response DTO
```

### God Class

```
// RUIM: uma classe faz tudo -- validação, HTTP, regras de negócio, persistência, e-mail, mensageria
class OrderService
  createOrder(data):
    // 130+ linhas cobrindo 7 responsabilidades

// BOM: decomposta por responsabilidade e camada
// domain/entities/Order              -- regras de negócio
// domain/repositories/OrderRepository -- interface de persistência
// infrastructure/repositories/PostgresOrderRepository -- implementação de persistência
// infrastructure/external/InventoryClient -- API externa
// infrastructure/messaging/OrderEventPublisher -- mensageria
// services/OrderService              -- apenas orquestração
```

---

## 6. Validation Checklist

<!-- INTERVIEW GUIDANCE:
Mostre os seis grupos abaixo. Pergunte:
"A IA deve checar tudo isso ao gerar ou revisar código? Algo a acrescentar ou remover?"

Se o usuário escolheu não usar o padrão Provider na §3.4, remova ou adapte o grupo
"Separação dos fluxos de comando / consulta" para refletir acesso a dados só por Repository.

Customizável: pode acrescentar ou remover verificações individuais. Pode acrescentar novos grupos.
Fixo: é preciso ter pelo menos os grupos de posicionamento de camada e de direção de dependência.
-->

Use depois de gerar ou revisar código. Cada item corresponde a um princípio estrutural.

### Layer Placement

- [ ] A lógica de negócio (regras, cálculos, decisões) está na camada de domínio
- [ ] A orquestração de casos de uso está nos application services
- [ ] As preocupações de HTTP/transporte estão apenas nos controllers
- [ ] Os detalhes de banco de dados e de API externa estão apenas na infraestrutura

### Dependency Direction

- [ ] A camada de domínio tem zero imports de camadas externas
- [ ] Os application services dependem do domínio e de interfaces (não de infraestrutura concreta)
- [ ] A infraestrutura implementa interfaces definidas no domínio
- [ ] Não há dependências circulares entre camadas

### Boundary Integrity

- [ ] Os dados que cruzam para dentro são mapeados para tipos de domínio (não objetos brutos de requisição)
- [ ] Os dados que cruzam para fora são mapeados para response DTOs (não entidades de domínio)
- [ ] Tipos de framework (modelos de ORM, objetos de requisição HTTP) não aparecem no domínio

### Command / Query Flow Separation

- [ ] As operações que mudam estado usam o Fluxo de comando: Controller → Service → Domain → Repository
- [ ] As operações de leitura usam o Fluxo de consulta: Controller → Service → Provider → DAO → Response DTO
- [ ] As interfaces de Repository são definidas em `domain/repositories/`
- [ ] Os contratos de Provider NÃO são definidos no domínio
- [ ] Os Repositories aceitam e retornam objetos de domínio; os Providers retornam DAOs
- [ ] Nenhum objeto de domínio é construído em fluxos de consulta sem justificativa explícita
- [ ] Os serviços mapeiam DAOs diretamente para Response DTOs sem passar pelo domínio

### Single Responsibility

- [ ] Cada classe/módulo tem um único motivo para mudar
- [ ] Nenhuma classe atravessa várias camadas
- [ ] As classes de infraestrutura não contêm regras de negócio

### Testability

- [ ] A lógica de domínio pode ser testada em unidade sem mockar I/O
- [ ] Os application services podem ser testados mockando as interfaces de infraestrutura
- [ ] Os controllers podem ser testados independentemente da lógica de negócio
- [ ] Os serviços do fluxo de consulta podem ser testados mockando Providers (retornam DAOs, sem preparar domínio)

---

## New Sections

<!-- INTERVIEW GUIDANCE:
No fim da entrevista, pergunte:
"Há seções específicas do projeto que você gostaria de acrescentar e que os padrões não cobrem?
Adições comuns:
- Convenções de nomes (nomes de arquivo, de classe, padrões de nome de método)
- Regras específicas de framework (ex.: estrutura de módulos do NestJS, convenções de Bean do Spring)
- Acordos do time (ex.: itens do checklist de revisão de PR, regras de propriedade de código)
- Padrões de tratamento de erro (como os erros se propagam entre camadas)
- Padrões de teste (organização dos arquivos de teste, estratégias de mock)"

Se o usuário quiser acrescentar seções, numere-as a partir de 7.
Novas seções funcionam tanto no modo overlay quanto no override.
-->

---

## Rodapé

<!-- INTERVIEW GUIDANCE:
Inclua na saída o nome do projeto, a data de geração e o indicador de modo.
Exemplo:

---
*Gerado para [NOME DO PROJETO] em [DATA]. Modo: [overlay|override].*
*Produzido pela skill lt-architecture-refiner.*
-->
