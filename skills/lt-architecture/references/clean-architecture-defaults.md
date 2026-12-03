# Clean Architecture: Princípios Padrão

## 1. Responsabilidades das Camadas

| Camada | Responsabilidade | Depende de | Dependida por |
|-------|---------------|------------|----------------|
| **Controllers / Handlers** | Traduzem a entrada externa (HTTP, gRPC, CLI, eventos) em chamadas à aplicação e formatam as respostas | Serviços de Aplicação | Ninguém (ponto de entrada) |
| **Serviços de Aplicação** | Orquestram casos de uso: validam, chamam o domínio, coordenam a infraestrutura via interfaces | Domínio, interfaces da Infraestrutura | Controllers |
| **Domínio** | Regras de negócio, entidades, objetos de valor, serviços de domínio, eventos de domínio | Nada (mais interna) | Serviços de Aplicação, Infraestrutura (via interfaces) |
| **Infraestrutura: Repositories** | Persistem/recuperam objetos de domínio em operações que mudam estado. Implementam interfaces definidas pelo domínio | Domínio (para as interfaces) | Serviços de Aplicação (injetados) |
| **Infraestrutura: Providers** | Buscam dados em operações só de leitura. Devolvem DAOs diretamente. Sem interface de domínio | Nada (classe concreta ou interface da camada de aplicação) | Serviços de Aplicação (injetados) |
| **Infraestrutura: Outros** | APIs externas, I/O de arquivo, mensageria, cache, notificações | Domínio (para interfaces, quando aplicável) | Serviços de Aplicação (injetados) |

### Mapeamento Típico de Diretórios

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
│   └── repositories/   # só interfaces: para operações que mudam estado
│       ├── OrderRepository
│       └── UserRepository
└── infrastructure/     # ou adapters/, persistence/
    ├── repositories/   # muda estado: implementa interfaces definidas no domínio
    │   ├── PostgresOrderRepository  (implements OrderRepository)
    │   └── PostgresUserRepository   (implements UserRepository)
    ├── providers/      # só leitura: sem interface de domínio, devolve DAOs
    │   ├── UserProvider
    │   └── OrderProvider
    ├── external/
    │   └── StripePaymentGateway
    └── messaging/
        └── KafkaEventPublisher
```

Note as duas pastas irmãs sob `infrastructure/`: `repositories/` (fluxos de comando, implementando interfaces de domínio) e `providers/` (fluxos de consulta, sem interface de domínio).

---

## 2. Direção de Dependência

```
┌──────────────────────────────────────────────────┐
│  Controllers / Handlers         (mais externa)   │
│    │                                             │
│    ▼                                             │
│  Serviços de Aplicação                           │
│    │                                             │
│    ▼                                             │
│  Domínio                         (mais interna)  │
│    ▲                                             │
│    │ implementa interfaces                       │
│  Infraestrutura                  (externa)       │
└──────────────────────────────────────────────────┘

As dependências fluem SOMENTE PARA DENTRO.
A Infraestrutura depende do Domínio (ela implementa interfaces do domínio).
O Domínio NÃO depende de nada fora dele.
```

A Infraestrutura fica no anel externo embora implemente interfaces definidas no anel interno. A dependência de código-fonte aponta para dentro (a infraestrutura importa a interface do domínio), e a chamada em tempo de execução vai para fora. É a Inversão de Dependência, o mecanismo usado quando a camada interna precisa acionar a camada externa.

**Dados que cruzam fronteiras** são estruturas simples: DTOs, objetos simples, primitivos. Mapeie formatos externos para tipos da camada de aplicação ao entrar, e objetos de domínio para DTOs de resposta ao sair. Isolamento significa que o contrato da API e o esquema do banco evoluem de forma independente.

---

## 3. Regras por Camada

### 3.1 Controllers / Handlers

**O que pertence aqui:**
- Definições de rotas HTTP, parsing de requisição
- Validação de entrada (formato, presença; não regras de negócio)
- Formatação de resposta, mapeamento de código de status
- Integração de middleware de autenticação
- DTOs de requisição/resposta

**O que não pertence aqui:**
- Avaliação de regra de negócio ("se o total do pedido > 100, aplicar desconto")
- Chamadas diretas ao banco
- Construção de objeto de domínio a partir da entrada crua (use mapper/factory)

**Violações comuns:**
- O controller lê o banco, aplica lógica e grava de volta, tudo num método só
- Condicionais de regra de negócio nas ações do controller
- Devolver entidades de domínio direto como JSON

### 3.2 Serviços de Aplicação

Um serviço por conceito de domínio (por exemplo, `OrderService`, `UserService`). Cada serviço tem métodos de comando e métodos de consulta, usando caminhos de infraestrutura diferentes.

**Métodos de comando (mudam estado: criar, atualizar, apagar):**
- Orquestração: validar → criar/hidratar o domínio → persistir via Repository → publicar evento
- Gestão da fronteira de transação
- Checagens de autorização
- Chamar a infraestrutura por interfaces de repository definidas no domínio

**Métodos de consulta (leituras: get, list, search):**
- Chamam o Provider para buscar dados como DAOs
- Mapeiam DAOs para DTOs de resposta
- Sem construção de objeto de domínio

**Padrão de construtor do serviço:**
- Injete Repository (comandos) e Provider (consultas) no mesmo serviço
- O serviço decide qual caminho de infraestrutura usar conforme a operação

**Serviços de aplicação vs serviços de domínio:** serviços de aplicação orquestram fluxos de trabalho e coordenam fronteiras de infraestrutura. Serviços de domínio executam lógica de negócio pura que abrange entidades/objetos de valor, sem I/O.

**Violações comuns:**
- O serviço contém toda a lógica de negócio enquanto as entidades são meros recipientes de dados (modelo de domínio anêmico)
- Importar classes concretas de repository em vez de interfaces
- Construir objetos de domínio em operações de leitura quando um Provider bastaria

### 3.3 Domínio

**O que pertence aqui:**
- Entidades com comportamento (não só dados)
- Objetos de valor (Money, Email, OrderId: imutáveis, igualdade por atributos)
- Serviços de domínio (lógica de negócio que não cabe naturalmente numa única entidade)
- Eventos de domínio (OrderPlaced, PaymentReceived)
- Interfaces de repository (contratos que a infraestrutura implementa)
- Métodos factory para criação de objetos complexos

**O que não pertence aqui:**
- Imports de camada externa
- Anotações de framework (@Entity, @Column, @RestController)
- Tipos específicos de banco (ResultSet, Document, Row)
- Tipos específicos de HTTP (Request, Response, Headers)

**Violações comuns:**
- Entidades anotadas com decorators de ORM
- Serviços de domínio chamando repositories diretamente em vez de receber os dados pelos serviços de aplicação

### 3.4 Infraestrutura

Dois padrões distintos de acesso a dados, mais outros mecanismos técnicos:

**Repositories (`infrastructure/repositories/`):**
- Implementam interfaces definidas em `domain/repositories/`
- Aceitam/devolvem **objetos de domínio**
- Mapeiam internamente entre objetos de domínio e DAOs
- Usados exclusivamente em operações que mudam estado

**Providers (`infrastructure/providers/`):**
- Sem interface no domínio: o contrato vive na camada de aplicação ou é uma classe concreta
- Devolvem **DAOs** diretamente
- Usados exclusivamente em operações de leitura
- Desempenho de consulta otimizado, sem o custo de construir o domínio

**Outras de infraestrutura:** clientes de API externa, I/O de arquivo, filas de mensagens, caches, notificações.

**Violações comuns:**
- Métodos de repository contendo lógica de negócio
- Tipos concretos de infraestrutura expostos aos serviços de aplicação
- Usar Repository em consultas só de leitura (custo de mapeamento desnecessário)
- Provider devolvendo entidades de domínio em vez de DAOs

---

## 4. Fluxos de Comando e de Consulta

Todo endpoint cai em um destes fluxos. Escolher o fluxo certo é a primeira decisão estrutural ao gerar código.

Um único serviço trata os dois fluxos. `OrderService` tem métodos de comando (`createOrder`, `updateOrder`) que usam Repository passando pelo domínio, e métodos de consulta (`getOrder`, `listOrders`) que usam Provider diretamente. A separação comando/consulta é uma distinção de *fluxo* dentro do serviço, não uma divisão em nível de classe.

### 4.1 Fluxo de Comando (Criar, Atualizar, Apagar)

Operações que mudam estado acionam a pilha completa. A camada de domínio impõe invariantes e regras de negócio antes de a mudança de estado ser persistida.

```
Controller (Request DTO)
  → Serviço de Aplicação
    → Domínio (criado/hidratado, regras de negócio impostas)
      → Repository (aceita Domínio, converte para DAO, persiste)
```

O exemplo demonstra a Inversão de Dependência na fronteira domínio/infraestrutura: interface definida no domínio, implementada na infraestrutura:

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
  constructor(orderRepo: OrderRepository, eventPublisher: EventPublisher)

  createOrder(command: CreateOrderCommand): OrderId
    order = Order.create(command.items, command.customerId)
    orderRepo.save(order)
    eventPublisher.publishAll(order.pullDomainEvents())
    return order.id
```

### 4.2 Fluxo de Consulta (Get, List, Search)

Operações de leitura contornam o domínio por completo. Não há invariantes a proteger, então construir o domínio é custo desnecessário.

**DAO (Data Access Object)**: registro simples que espelha o resultado da consulta ao banco. Não é entidade de domínio. O serviço mapeia DAOs para DTOs de resposta, selecionando só os campos de que o consumidor da API precisa.

```
Controller (parâmetros da requisição)
  → Serviço de Aplicação
    → Provider (devolve o DAO direto ao serviço)
  ← O serviço mapeia o DAO para o Response DTO
← O Controller devolve o Response DTO
```

O exemplo mostra os dois fluxos num único serviço com mapeamento explícito de DTO:

```
// Serviço de Aplicação -- tem Repository (comandos) e Provider (consultas)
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

// Response DTO -- seleção explícita de campos, não repasse do DAO.
// Campos internos do banco são removidos; os nomes seguem o contrato da API.
class UserResponse
  id: String
  name: String
  email: String
  active: Boolean

  static fromDAO(dao: UserDAO): UserResponse
    return new UserResponse(dao.id, dao.name, dao.email, dao.active)
    // dao.passwordHash, dao.internalFlags, dao.createdAt ficam de fora de propósito
```

### 4.3 Provider vs Repository: Comparação Estrutural

| Aspecto | Repository | Provider |
|--------|-----------|----------|
| **Propósito** | Persistir/recuperar objetos de domínio em operações que mudam estado | Buscar dados em operações só de leitura |
| **Interface definida em** | `domain/repositories/` | Camada de aplicação ou classe concreta na infraestrutura |
| **Aceita** | Objetos de domínio (entidades, agregados) | Parâmetros de consulta primitivos |
| **Devolve** | Objetos de domínio | DAOs (data access objects) |
| **Chamado por** | Métodos de comando (create, update, delete) | Métodos de consulta (get, list, search) |
| **Envolvimento do domínio** | Total: invariantes impostas | Nenhum: dados fluem do banco → response DTO |
| **Mapeamento** | Domínio ↔ DAO (bidirecional) | DAO → Response DTO (unidirecional, feito no serviço) |

### 4.4 Quando a Leitura Precisa do Domínio

Raramente, uma leitura exige lógica de domínio, por exemplo controle de acesso que depende do estado do domínio. Esses casos usam a estrutura do fluxo de comando mesmo sem mudança de estado. O envolvimento do domínio é justificado pela regra de negócio.

---

## 5. Exemplos de Violações e Correções

### Lógica de Negócio no Controller

```
// RUIM: O controller toma decisões de negócio
class OrderController
  createOrder(request):
    items = request.body.items
    total = 0
    for each item in items:
      total = total + item.price * item.quantity
      if item.quantity > 100: total = total * 0.9   // regra de negócio no controller
    if total > 10000: throw Error("Order limit exceeded")  // regra de negócio
    db.query("INSERT INTO orders...", [total])       // acesso direto ao banco

// BOM: O controller delega ao serviço
class OrderController
  constructor(orderService: OrderService)

  handle(request):
    command = CreateOrderCommand.fromRequest(request)
    result = orderService.createOrder(command)
    return OrderResponse.from(result)
```

### Domínio Dependendo de Infraestrutura

```
// RUIM: A entidade de domínio depende da infraestrutura
class Order
  dbClient = new DatabaseClient()

  calculateTotal(): Money
    taxRate = dbClient.findConfig("tax_rate")   // I/O dentro do domínio: violação
    // ...

// BOM: O domínio define a interface, recebe os dados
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

### Formatos de Dados Vazando

```
// RUIM: Modelo do banco devolvido direto pela API
class UserController
  getUser(request):
    user = db.findOne("users", { id: request.params.id })
    return user                 // expõe passwordHash, IDs internos, nomes de coluna do banco

// BOM: Mapeie na fronteira
class UserController
  constructor(userService: UserService)

  handle(request):
    return userService.getUser(request.params.id)   // devolve Response DTO
```

### Classe Deus

```
// RUIM: Uma classe faz tudo: validação, HTTP, regras de negócio, persistência, e-mail, mensageria
class OrderService
  createOrder(data):
    // 130+ linhas cobrindo 7 responsabilidades

// BOM: Decomposta por responsabilidade e camada
// domain/entities/Order              -- regras de negócio
// domain/repositories/OrderRepository -- interface de persistência
// infrastructure/repositories/PostgresOrderRepository -- implementação de persistência
// infrastructure/external/InventoryClient -- API externa
// infrastructure/messaging/OrderEventPublisher -- mensageria
// services/OrderService              -- apenas orquestração
```

