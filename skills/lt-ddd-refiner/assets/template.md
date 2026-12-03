# Template do Refinador de DDD

Este template define a estrutura do documento de saída `clients/<id>/squad/knowledge/lattice/standards/ddd-principles.md`. Contém todo o conteúdo padrão do `defaults.md` do átomo lt-domain-driven-design, intercalado com comentários de orientação da entrevista.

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

> Este documento sobrepõe customizações específicas do projeto aos padrões embutidos no átomo lt-domain-driven-design. Apenas as seções incluídas aqui diferem dos padrões: todas as outras seções permanecem como estão.
>
> As seções abaixo substituem as seções correspondentes nos padrões (associadas pelo título). Seções novas são acrescentadas depois dos padrões.

**Preâmbulo override:**

> Estes são os princípios de domain-driven design de [NOME DO PROJETO]. Eles substituem por completo os padrões embutidos no átomo lt-domain-driven-design.

**Sumário** (para o modo override; o modo overlay lista apenas as seções incluídas):

1. [Aggregate Design Rules](#1-aggregate-design-rules)
2. [Entity Patterns](#2-entity-patterns)
3. [Value Object Patterns](#3-value-object-patterns)
4. [Domain Service Rules](#4-domain-service-rules)
5. [Domain Event Patterns](#5-domain-event-patterns)
6. [Repository Patterns](#6-repository-patterns)
7. [Object Creation Patterns](#7-object-creation-patterns)
8. [Decomposition Guide](#8-decomposition-guide)
9. [Validation Checklist — Detailed](#9-validation-checklist--detailed)

---

## 1. Aggregate Design Rules

<!-- INTERVIEW GUIDANCE:
Pergunte: "Como vocês pensam as fronteiras de agregado? Esta é a abordagem padrão: agregados são fronteiras de consistência, não agrupamentos de conveniência. Isso corresponde ao pensamento do seu time?"

Mostre o princípio da fronteira de consistência e a heurística de tamanho.

Perguntas de aprofundamento:
- Qual o tamanho dos seus agregados atuais? Algum parece grande demais ou lento demais para carregar?
- Há casos em que uma única transação atualiza vários agregados?
- Como vocês tratam a consistência eventual entre agregados? Eventos de domínio? Sagas?
- Há agregados disputados com frequência por vários usuários?

Customizável: limites de tamanho, exceções de referência por ID, abordagem de fronteira de transação, exemplos de código.
Fixo: o princípio da fronteira de consistência é inegociável. Os agregados devem impor invariantes pela raiz.

Impacto entre seções: as fronteiras de agregado definidas aqui afetam a §6 (um repositório por aggregate root), a §5 (eventos entre agregados) e a §8 (gatilhos de decomposição).
-->

As fronteiras de agregado são a decisão de desenho mais difícil do DDD. Todo o resto decorre de acertá-las.

### Princípio da fronteira de consistência

Um agregado é o conjunto de objetos que **precisam** estar imediatamente consistentes depois de cada transação. Não "coisas que se relacionam". Não "coisas que compartilham uma tabela do banco". Especificamente: os objetos cujo estado combinado precisa satisfazer uma invariante verificada de forma atômica.

Pergunte: *"Se esta entidade mudar, o que mais PRECISA ser válido no mesmo instante?"* Só esses objetos pertencem ao mesmo agregado.

### Heurística de tamanho

Comece com o **menor agregado possível**: uma entidade raiz mais seus value objects. Acrescente entidades internas apenas quando uma invariante transacional as forçar para dentro. Se você está debatendo se algo pertence ao agregado, quase certamente não pertence.

Agregados pequenos carregam rápido, entram em conflito raramente e escalam bem. Agregados grandes são lentos, disputados e frágeis.

**Antipadrão: Agregado deus**: muitas entidades internas, carga lenta, alta contenção → decomponha. Mantenha só o que compartilha invariante transacional.

### Referência por identidade

Os agregados referenciam outros agregados apenas por ID, nunca por referência direta de objeto. Referências de objeto criam acoplamento oculto, ampliam o escopo da transação e impossibilitam distribuir os agregados de forma independente.

```
// ERRADO: Order guarda uma referência direta a Customer
class Order
  customer: Customer          // puxa Customer para o escopo de transação de Order

// CERTO: Order guarda a identidade de Customer
class Order
  customerId: CustomerId      // acoplamento frouxo, escopos de transação separados
```

### Regra de uma transação

Cada agregado define uma fronteira de transação. Uma única operação de negócio deve modificar no máximo um agregado por transação. Se você precisa de dois agregados atualizados de forma atômica, ou a fronteira está errada (una-os) ou você deve aceitar consistência eventual via eventos de domínio.

**Antipadrão: Transação entre agregados**: atualizar dois agregados numa transação → use evento de domínio + consistência eventual.

### Posse de invariante

Toda regra de negócio pertence a exatamente um agregado: aquele cuja raiz a impõe. Se uma regra de fato atravessa dois agregados, uma de três coisas é verdade:
1. A fronteira está errada: eles deveriam ser um só agregado.
2. Um agregado pode ser dono da regra ao receber o estado do outro como valor (não como referência).
3. A regra é uma questão de consistência eventual: imponha via eventos de domínio e ações compensatórias.

### Exemplo de código: agregado Order com LineItems

Os LineItems ficam dentro do agregado Order porque a invariante "o total do pedido deve ser igual à soma dos subtotais dos itens" exige consistência atômica.

```
class Order                                   // Aggregate Root
  id: OrderId
  customerId: CustomerId                      // referência por ID, não por objeto
  status: OrderStatus
  lineItems: List<LineItem>                   // entidade interna: dentro do agregado

  static create(customerId, items):
    guard items is not empty
    order = new Order(OrderId.generate(), customerId, DRAFT, [])
    for each item in items:
      order.addLineItem(item.productId, item.quantity, item.unitPrice)
    return order

  addLineItem(productId, quantity, unitPrice):
    guard status is DRAFT
    guard quantity > 0
    lineItem = new LineItem(LineItemId.generate(), productId, quantity, unitPrice)
    lineItems.add(lineItem)

  removeLineItem(lineItemId):
    guard status is DRAFT
    guard lineItems contains lineItemId
    lineItems.remove(lineItemId)

  confirm():
    guard lineItems is not empty
    guard status is DRAFT
    status = CONFIRMED
    raise OrderConfirmed(id, customerId, total(), confirmedAt: now())

  total(): Money
    return lineItems.sum(item => item.subtotal())

class LineItem                                // Entidade interna
  id: LineItemId
  productId: ProductId
  quantity: Quantity
  unitPrice: Money

  subtotal(): Money
    return unitPrice.multiply(quantity.value)
```

Customer é um agregado separado, referenciado por `CustomerId`. Tem ciclo de vida, invariantes e fronteira de transação próprios. Carregar um Order nunca deve exigir carregar um Customer.

### Exemplo de código: decompondo um agregado deus

Antes: Shipment está incorretamente dentro de Order:

```
class Order
  lineItems: List<LineItem>
  shipment: Shipment          // sem invariante compartilhada com lineItems
  trackingHistory: List<TrackingEvent>  // cresce de forma independente de Order
```

Depois: Shipment extraído para o próprio agregado:

```
class Order
  lineItems: List<LineItem>
  // shipment removido: sem invariante transacional compartilhada

class Shipment                // Aggregate Root separado
  id: ShipmentId
  orderId: OrderId            // referencia Order por ID
  trackingHistory: List<TrackingEvent>

  recordTrackingEvent(event):
    trackingHistory.add(event)
    if event.type is DELIVERED:
      raise ShipmentDelivered(id, orderId)
```

Order e Shipment evoluem de forma independente. Quando uma remessa é entregue, um evento de domínio notifica o contexto de Order, se necessário.

---

## 2. Entity Patterns

<!-- INTERVIEW GUIDANCE:
Pergunte: "Como vocês tratam identidade e ciclo de vida das entidades? O padrão: entidades têm identificadores tipados, métodos ricos em comportamento e transições de estado impostas. Isso corresponde ao seu projeto?"

Perguntas de aprofundamento:
- Suas entidades hoje têm comportamento ou são em sua maioria portadoras de dados (anêmicas)?
- Como vocês tratam a identidade: IDs tipados, UUIDs crus, IDs gerados pelo banco?
- Vocês usam máquinas de estado para as transições de ciclo de vida das entidades?
- Há padrões de ciclo de vida específicos do domínio (ex.: fluxos de aprovação, processos de vários passos)?

Customizável: estratégia de identidade, padrões de ciclo de vida, convenções específicas de guard clause, exemplos de código.
Fixo: as entidades devem ter igualdade baseada em identidade e devem encapsular comportamento (não ser anêmicas).

Impacto entre seções: os padrões de identidade da entidade afetam a §3 (value objects de ID tipado) e a §6 (assinaturas de findById do repositório).
-->

### Identidade

Uma entidade tem uma identidade persistente que sobrevive a mudanças de estado. Um Order continua sendo o mesmo Order, seja o status DRAFT ou CONFIRMED. A identidade costuma ser um identificador tipado (value object que embrulha um ID cru).

### Igualdade

Duas entidades são iguais se, e somente se, tiverem a mesma identidade, independentemente dos valores de seus atributos. Um Order com id=123 é a mesma entidade, seu total seja $50 ou $500.

```
class Entity
  equals(other):
    return this.id == other.id

  hashCode():
    return hash(this.id)
```

### Entidades ricas em comportamento

As entidades encapsulam regras de negócio como métodos. Se uma entidade só tem getters e setters, a lógica que deveria morar nela vazou para outro lugar (tipicamente os application services).

**Antipadrão: Modelo de domínio anêmico**: entidade só portadora de dados com getter/setter; toda a lógica nos serviços → mova as regras de negócio para a entidade.

```
// ERRADO: entidade anêmica, só portadora de dados
class Account
  balance: Money
  status: AccountStatus

// O serviço faz todo o trabalho
class AccountService
  withdraw(accountId, amount):
    account = repository.findById(accountId)
    if account.status != ACTIVE: throw InactiveAccountError
    if account.balance < amount: throw InsufficientFundsError
    account.balance = account.balance - amount
    repository.save(account)

// CERTO: entidade rica, com comportamento e regras dentro
class Account
  balance: Money
  status: AccountStatus

  withdraw(amount):
    guard status is ACTIVE else throw InactiveAccountError
    guard balance >= amount else throw InsufficientFundsError
    balance = balance.subtract(amount)
    raise FundsWithdrawn(id, amount, balance)
```

### Ciclo de vida

As entidades têm um ciclo de vida: criação → transições de estado → possível desativação ou conclusão. Cada transição deve impor suas pré-condições.

```
class Order
  // Criação
  static create(customerId, items): Order

  // Transições de estado: cada uma com pré-condições
  confirm():
    guard status is DRAFT
    status = CONFIRMED

  ship(trackingNumber):
    guard status is CONFIRMED
    status = SHIPPED

  cancel():
    guard status in [DRAFT, CONFIRMED]  // não pode cancelar pedido enviado
    status = CANCELLED
```

---

## 3. Value Object Patterns

<!-- INTERVIEW GUIDANCE:
Pergunte: "Quais conceitos de domínio do seu projeto deveriam ser value objects em vez de primitivos? Estes são os mais comuns. Quais se aplicam, e o que vocês acrescentariam?"

Mostre a tabela do catálogo comum de value objects.

Perguntas de aprofundamento:
- Vocês hoje usam strings/números crus para conceitos de domínio como dinheiro, e-mail, IDs?
- Há value objects específicos do domínio e únicos do seu negócio (ex.: PolicyNumber, ISIN, SKU)?
- Quão estrita deve ser a validação na construção?
- Vocês usam IDs tipados para aggregate roots? Para todas as entidades?

Customizável: catálogo de value objects (acrescentar/remover itens), rigor da validação, implementações específicas de value object.
Fixo: os value objects devem ser imutáveis e autovalidantes. A igualdade deve ser baseada em atributos.

Impacto entre seções: os value objects escolhidos aqui são usados em toda a §1 (exemplos de agregado) e na §2 (IDs tipados).
-->

### Os atributos o definem

Um value object não tem identidade. Ele é definido inteiramente por seus atributos. Dois objetos Money com amount=10 e currency=USD são o mesmo Money: não existe o conceito de "qual deles".

### Imutabilidade

Os value objects nunca mudam depois de criados. Operações que "modificariam" um value object retornam uma nova instância. Isso elimina bugs de aliasing e os torna seguros para compartilhar.

```
class Money
  amount: Decimal               // imutável após a construção
  currency: Currency

  add(other: Money): Money
    guard currency == other.currency
    return new Money(amount + other.amount, currency)

  subtract(other: Money): Money
    guard currency == other.currency
    guard amount >= other.amount
    return new Money(amount - other.amount, currency)

  multiply(factor: Number): Money
    return new Money(amount * factor, currency)
```

### Autovalidação

Um value object se valida na construção. Se o construtor tiver sucesso, o valor é válido. Estados inválidos são irrepresentáveis.

```
class Email
  address: String

  constructor(raw: String):
    guard raw matches email pattern else throw InvalidEmailError
    guard length(raw) <= 254 else throw InvalidEmailError
    address = lowercase(trim(raw))

  localPart(): String
    return address.split("@")[0]

  domain(): String
    return address.split("@")[1]
```

### Igualdade

Dois value objects são iguais quando todos os seus atributos são iguais. Sem comparação de identidade.

```
class Money
  equals(other):
    return this.amount == other.amount
       and this.currency == other.currency
```

### Catálogo comum de value objects

Estes conceitos de domínio quase sempre devem ser value objects, não primitivos crus:

| Conceito | Em vez de | Por quê |
|----------|-----------|---------|
| **Money** | number/decimal | Carrega a moeda, impede aritmética entre moedas diferentes |
| **Email** | string | Autovalida o formato, normaliza a caixa |
| **PhoneNumber** | string | Valida o formato, normaliza o código do país |
| **Address** | várias strings | Agrupa campos relacionados, valida completude |
| **DateRange** | duas datas | Impõe início < fim, oferece lógica de sobreposição/contenção |
| **TimeSlot** | dois horários | Impõe início < fim, impede sobreposição |
| **Quantity** | inteiro | Impõe não negativo, oferece aritmética |
| **Percentage** | number | Impõe a faixa 0-100 (ou 0-1), impede mau uso |
| **Typed ID** (OrderId, CustomerId) | string/UUID | Impede passar o tipo de ID errado ao método errado |
| **Status** | string/enum | Encapsula transições válidas, impede estados inválidos |

### Exemplo de código: identificador tipado

```
class OrderId
  value: UUID

  constructor(raw: UUID):
    guard raw is not null
    value = raw

  static generate(): OrderId
    return new OrderId(UUID.random())

  static from(raw: String): OrderId
    return new OrderId(UUID.parse(raw))

  equals(other: OrderId): Boolean
    return this.value == other.value

  toString(): String
    return value.toString()
```

Identificadores tipados evitam uma classe de bugs em que um CustomerId é passado por engano onde se espera um OrderId. O sistema de tipos pega isso em tempo de compilação.

**Antipadrão: Obsessão por primitivos**: e-mail como string crua, dinheiro como number, ID como UUID → embrulhe num value object.

**Antipadrão: Entidade/Value object mal identificado**: aplique o teste de identidade: *"O negócio rastreia instâncias individuais ao longo do tempo?"* Mesmos atributos = mesma coisa? Value object. Ciclo de vida diferente por instância? Entidade.

### Exemplo de código: Status como value object com comportamento

```
class OrderStatus
  value: String                // DRAFT, CONFIRMED, SHIPPED, DELIVERED, CANCELLED

  static DRAFT = new OrderStatus("DRAFT")
  static CONFIRMED = new OrderStatus("CONFIRMED")
  static SHIPPED = new OrderStatus("SHIPPED")
  static DELIVERED = new OrderStatus("DELIVERED")
  static CANCELLED = new OrderStatus("CANCELLED")

  canTransitionTo(target: OrderStatus): Boolean
    allowed = {
      DRAFT: [CONFIRMED, CANCELLED],
      CONFIRMED: [SHIPPED, CANCELLED],
      SHIPPED: [DELIVERED],
      DELIVERED: [],
      CANCELLED: []
    }
    return target in allowed[this.value]

  transitionTo(target: OrderStatus): OrderStatus
    guard canTransitionTo(target) else throw InvalidStatusTransitionError(this, target)
    return target
```

---

## 4. Domain Service Rules

<!-- INTERVIEW GUIDANCE:
Pergunte: "Vocês usam domain services para lógica de negócio que atravessa várias entidades? Esta é a regra padrão: domain services são sem estado, de computação pura, sem I/O. Isso corresponde?"

Mostre a tabela comparativa entre domain service e application service.

Perguntas de aprofundamento:
- Vocês hoje têm lógica de negócio que atravessa várias entidades? Onde ela mora?
- Há confusão no seu time sobre o que pertence a um domain service e a um application service?
- Algum dos seus atuais "domain services" faz chamadas a banco ou API? (Isso os tornaria application services.)

Customizável: exemplos, convenções de nomes, padrões específicos de domain service para o projeto.
Fixo: os domain services devem ser sem estado e puros (sem I/O). A distinção em relação aos application services é inegociável.
-->

### Quando usar

Um domain service encapsula lógica de negócio que **atravessa várias entidades ou value objects** e não tem casa natural em nenhum deles sozinho. O teste-chave: se a lógica opera sobre dados de vários agregados ou entidades e nenhuma entidade "é dona" do cálculo, ela pertence a um domain service.

### Quando NÃO usar

- **Lógica de uma única entidade** → pertence à própria entidade
- **Orquestração e coordenação de fluxo de trabalho** → pertence ao application service
- **Operações de I/O** (banco, HTTP, mensageria) → pertencem à infraestrutura
- **Transformação de dados para consumidores externos** → pertence ao application service ou a um mapper

### Ausência de estado

Os domain services são sem estado. Recebem tudo de que precisam como parâmetros e retornam resultados. Sem estado interno, sem referências retidas a entidades.

### Domínio puro: sem I/O

Um domain service executa computação de negócio pura. Não chama bancos, APIs nem sistemas de arquivos. Se a lógica exige dados externos, o application service busca esses dados e os passa ao domain service.

**Antipadrão: Vazamento de lógica de domínio**: regra de negócio em controller ou application service → extraia para objeto de domínio ou domain service.

### A distinção: Domain service vs Application service

| Aspecto | Domain Service | Application Service |
|---------|---------------|---------------------|
| **Contém** | Regras de negócio e computações | Orquestração de fluxo de trabalho |
| **Estado** | Sem estado | Sem estado |
| **I/O** | Nenhum: computação pura | Coordena I/O via infraestrutura |
| **Dependências** | Apenas outros objetos de domínio | Domínio + interfaces de infraestrutura |
| **Exemplo** | Calcular o preço dados o produto, o nível do cliente e as regras de desconto | Buscar o produto no repositório, buscar o cliente, chamar o serviço de preço, salvar o pedido |

### Exemplo de código: PricingService

```
// Domain Service: computação de negócio pura, sem I/O
class PricingService

  calculatePrice(product: Product, customerTier: CustomerTier, discountRules: List<DiscountRule>): Money
    basePrice = product.basePrice()
    tierDiscount = customerTier.discountPercentage()
    priceAfterTier = basePrice.multiply(1 - tierDiscount.value)

    for each rule in discountRules:
      if rule.appliesTo(product):
        priceAfterTier = rule.apply(priceAfterTier)

    guard priceAfterTier.isPositive()
    return priceAfterTier
```

### Exemplo de código: o que NÃO pertence a um domain service

```
// ERRADO: isto é orquestração, pertence a um application service
class PricingService
  constructor(productRepo, customerRepo, discountRepo)

  calculatePrice(productId, customerId):
    product = productRepo.findById(productId)       // I/O: não é domínio
    customer = customerRepo.findById(customerId)     // I/O: não é domínio
    discounts = discountRepo.findActive()            // I/O: não é domínio
    return compute(product, customer.tier, discounts)

// CERTO: o application service orquestra, o domain service computa
class OrderApplicationService
  constructor(productRepo, customerRepo, discountRepo, pricingService)

  createOrder(command):
    product = productRepo.findById(command.productId)
    customer = customerRepo.findById(command.customerId)
    discounts = discountRepo.findActive()
    price = pricingService.calculatePrice(product, customer.tier, discounts)
    order = Order.create(command.customerId, product, price)
    orderRepo.save(order)
```

---

## 5. Domain Event Patterns

<!-- INTERVIEW GUIDANCE:
Pergunte: "Quando os eventos de domínio devem ser disparados no seu projeto? O padrão: nomes no passado, carregam dados suficientes, usados para coordenação entre agregados. Isso corresponde?"

Perguntas de aprofundamento:
- Vocês hoje usam eventos de domínio? Se sim, com qual convenção de nomes?
- Como vocês tratam hoje a coordenação entre agregados? Chamadas diretas? Eventos? Sagas?
- Vocês precisam de event sourcing, ou só de eventos de domínio para comunicação?
- Quais eventos importam no seu domínio? A quais mudanças de estado as outras partes do sistema reagem?

Customizável: convenções de nomes, estrutura do payload, estratégia de publicação de eventos, eventos de domínio específicos.
Fixo: os eventos devem ser fatos no passado (não comandos). Os eventos devem ser definidos na camada de domínio.

Impacto entre seções: os eventos de domínio definidos aqui são usados na §1 (coordenação entre agregados).
-->

### Convenção de nomes

Os eventos de domínio são nomeados no **passado**: descrevem algo que já aconteceu no domínio. São fatos, não comandos.

| Bom | Ruim |
|-----|------|
| OrderPlaced | PlaceOrder (comando, não evento) |
| PaymentReceived | ProcessPayment (comando) |
| InventoryReserved | ReserveInventory (comando) |
| CustomerDeactivated | DeactivateCustomer (comando) |
| ShipmentDelivered | DeliverShipment (comando) |

### Payload

Um evento carrega dados suficientes para descrever o que aconteceu sem exigir que o consumidor consulte de volta os detalhes:

- **ID do agregado**: qual agregado mudou
- **Valores relevantes**: os dados que descrevem a mudança
- **Timestamp**: quando aconteceu
- **Opcional**: ID de correlação para rastreio, ID do ator/usuário

Não ponha o estado inteiro do agregado no evento. Inclua apenas o que os consumidores precisam.

### Quando disparar eventos

- **Coordenação entre agregados**: OrderConfirmed → o InventoryService reserva o estoque
- **Preocupações de notificação**: PaymentReceived → enviar e-mail de confirmação
- **Trilha de auditoria**: qualquer mudança de estado significativa que os stakeholders de negócio queiram acompanhar
- **Consistência eventual**: quando dois agregados precisam refletir, com o tempo, o mesmo fato de negócio

NÃO dispare eventos para mudanças internas triviais de estado às quais nada mais reage.

### Onde os eventos moram

Os eventos de domínio são **definidos na camada de domínio**: fazem parte da linguagem ubíqua. São publicados pelo agregado (coletados durante a operação) ou pelo application service depois de persistir.

### Não é event sourcing

A abordagem padrão são eventos de domínio para **comunicação e coordenação**, não como mecanismo de persistência. Os agregados são persistidos por seus repositórios num banco de dados. Os eventos são um canal lateral para notificar outras partes do sistema.

Event sourcing (persistir eventos como fonte da verdade e reconstruir o estado a partir deles) é uma escolha arquitetural separada, com trade-offs próprios. Não confunda os dois.

### Exemplo de código: evento OrderConfirmed

```
class OrderConfirmed                          // Domain Event
  orderId: OrderId
  customerId: CustomerId
  totalAmount: Money
  confirmedAt: Timestamp

  constructor(orderId, customerId, totalAmount, confirmedAt):
    this.orderId = orderId
    this.customerId = customerId
    this.totalAmount = totalAmount
    this.confirmedAt = confirmedAt
```

### Exemplo de código: disparando eventos a partir de um agregado

```
class Order
  id: OrderId
  status: OrderStatus
  domainEvents: List<DomainEvent>             // coletados, ainda não publicados

  confirm():
    guard status is DRAFT
    guard lineItems is not empty
    status = CONFIRMED
    domainEvents.add(new OrderConfirmed(id, customerId, total(), now()))

  pullDomainEvents(): List<DomainEvent>
    events = copy(domainEvents)
    domainEvents.clear()
    return events
```

O application service persiste o agregado e depois publica os eventos coletados:

```
class OrderApplicationService
  constructor(orderRepo, eventPublisher)

  confirmOrder(orderId):
    order = orderRepo.findById(orderId)
    order.confirm()
    orderRepo.save(order)
    eventPublisher.publishAll(order.pullDomainEvents())
```

---

## 6. Repository Patterns

<!-- INTERVIEW GUIDANCE:
Pergunte: "Como vocês tratam a persistência dos seus agregados? O padrão: um repositório por aggregate root, semântica de coleção, interface no domínio, retorna agregados completos. Isso corresponde?"

Perguntas de aprofundamento:
- Vocês têm repositórios para entidades que não são root? (Isso seria uma violação.)
- Seus repositórios retornam objetos parciais ou DTOs? (Deveriam retornar agregados completos.)
- Vocês usam o padrão Provider (da Clean Architecture) para consultas otimizadas para leitura, ou todas as consultas passam pelos repositórios?
- Como vocês tratam consultas complexas de relatório?

Customizável: convenções de método de repositório, padrões de consulta, escolhas específicas de infraestrutura.
Fixo: um repositório por aggregate root. Interface na camada de domínio. Retorna agregados completamente constituídos.

Impacto entre seções: os padrões de repositório aqui devem se alinhar com a §1 (um por aggregate root) e integrar com o padrão Provider da Clean Architecture nos fluxos de leitura.
-->

### Um por aggregate root

Repositórios existem apenas para aggregate roots, não para entidades internas nem value objects. Se `LineItem` está dentro do agregado `Order`, não existe `LineItemRepository`. Você salva e carrega o agregado Order inteiro pelo `OrderRepository`.

### Semântica de coleção

Pense num repositório como uma coleção em memória de agregados. A interface deve parecer adicionar a, buscar em e remover de uma coleção, e não emitir consultas SQL.

```
interface OrderRepository
  save(order: Order): void
  findById(id: OrderId): Order or null
  findByCustomerId(customerId: CustomerId): List<Order>
  remove(order: Order): void
```

### Interface no domínio, implementação na infraestrutura

A interface do repositório é definida na camada de domínio: é uma porta. A implementação mora na infraestrutura e trata da mecânica real de persistência (SQL, ORM, document store). Isso já é imposto pela Clean Architecture; o DDD define o contrato semântico.

### Retorna agregados completamente constituídos

Um repositório retorna agregados completos, com todas as entidades internas e value objects devidamente montados. Nunca objetos parciais, nunca DTOs, nunca linhas cruas do banco. O consumidor recebe um objeto de domínio pronto para uso, com todas as invariantes já satisfeitas.

```
// ERRADO: retornar dados parciais ou crus
interface OrderRepository
  findById(id: OrderId): OrderDAO              // dados crus, não domínio
  findOrderWithoutItems(id: OrderId): Order    // agregado parcial

// CERTO: agregado completo
interface OrderRepository
  findById(id: OrderId): Order or null         // agregado completo
```

### O que NÃO pertence a um repositório

- **Consultas complexas de relatório**: joins de várias tabelas, agregações, analytics → use um Provider (fluxo de consulta da Clean Architecture)
- **Operações em massa**: atualizações em massa, exclusões em lote → use operações em nível de infraestrutura
- **Busca com filtros complexos**: busca full-text, consultas facetadas → use um Provider ou infraestrutura de busca dedicada

O trabalho do repositório é persistir e reconstituir agregados em operações de comando. As consultas otimizadas para leitura pertencem aos Providers.

### Exemplo de código: interface de repositório

```
interface OrderRepository
  save(order: Order): void
  findById(id: OrderId): Order or null
  remove(order: Order): void

interface CustomerRepository
  save(customer: Customer): void
  findById(id: CustomerId): Customer or null
  findByEmail(email: Email): Customer or null
```

### Exemplo de código: Repository vs Provider

```
// Repository: para o fluxo de comando, retorna objetos de domínio
interface OrderRepository                      // interface em domain/repositories/
  save(order: Order): void
  findById(id: OrderId): Order or null

// Provider: para o fluxo de consulta, retorna DAOs
class OrderProvider                            // classe concreta em infrastructure/providers/
  findOrderSummaries(customerId, page, size): List<OrderSummaryDAO>
  findOrderDetails(orderId): OrderDetailsDAO or null
  countOrdersByStatus(status): Integer
```

---

## 7. Object Creation Patterns

<!-- INTERVIEW GUIDANCE:
Pergunte: "Como seu time trata a criação de agregados? Há várias abordagens válidas: factory methods na aggregate root, classes factory independentes, padrão builder ou construtores simples. Qual seu time prefere, ou vocês gostariam de orientação?"

Este é um sinal de ambiguidade no átomo de DDD: nenhum padrão único é prescrito. A entrevista deve trazer à tona a preferência do time.

Perguntas de aprofundamento:
- Seus cenários de criação de agregado são simples (construtor/factory method) ou complexos (várias fontes de dados, montagem em vários passos)?
- Seu time já usa um padrão de criação específico (factory, builder)?
- Vocês precisam de reconstituição para reconstruir agregados a partir da persistência?
- Vocês têm fluxos de criação que envolvem validação externa ou consulta de dados?

Customizável: escolha do padrão de criação (factory method, factory independente, builder, construtor simples), convenções de criação, implementações específicas.
Fixo: a criação deve impor as invariantes de tempo de criação. A reconstituição deve ser separada da criação inicial.
-->

A criação de agregados complexos deve encapsular validação e montagem. Existem várias abordagens válidas: a escolha do padrão de criação (factory method, factory independente, builder) depende da complexidade da montagem e das convenções do time. Veja os Sinais de ambiguidade no SKILL.md.

### Factory method estático (o mais comum)

Na maioria dos casos, um factory method estático na raiz é a abordagem mais simples e melhor. Ele impõe as invariantes de criação e retorna um agregado totalmente válido.

```
class Order
  static create(customerId: CustomerId, items: List<OrderItemRequest>): Order
    guard items is not empty else throw EmptyOrderError
    guard customerId is not null

    order = new Order(
      id: OrderId.generate(),
      customerId: customerId,
      status: OrderStatus.DRAFT,
      lineItems: [],
      createdAt: now()
    )

    for each item in items:
      order.addLineItem(item.productId, item.quantity, item.unitPrice)

    return order
```

### Factory independente

Use uma factory independente quando a criação exigir dados de várias fontes ou quando a lógica de montagem for complexa o bastante para merecer a própria classe.

```
class LoanApplicationFactory
  constructor(creditScoreService: CreditScoreService, riskPolicy: RiskPolicy)

  create(applicant: Applicant, requestedAmount: Money, term: LoanTerm): LoanApplication
    creditScore = creditScoreService.scoreFor(applicant)
    riskLevel = riskPolicy.assess(creditScore, requestedAmount, term)

    guard riskLevel is not PROHIBITED else throw LoanProhibitedError

    return new LoanApplication(
      id: LoanApplicationId.generate(),
      applicantId: applicant.id,
      requestedAmount: requestedAmount,
      term: term,
      riskLevel: riskLevel,
      status: LoanApplicationStatus.PENDING
    )
```

Nota: o `creditScoreService` aqui é um domain service (computação pura a partir dos dados do solicitante), não uma chamada de infraestrutura. Se for preciso I/O externo para obter o score de crédito, o application service deve buscá-lo antes e passá-lo.

### Reconstituição

As implementações de repositório usam reconstituição para reconstruir agregados a partir de dados armazenados. Isso contorna a validação de tempo de criação (os dados já eram válidos quando persistidos pela primeira vez), mas reconstrói toda a estrutura interna.

```
class Order
  // Usado pelo repositório para reconstruir a partir da persistência: pula as invariantes de criação
  static reconstitute(id, customerId, status, lineItems, createdAt): Order
    return new Order(id, customerId, status, lineItems, createdAt)
```

---

---

## 8. Decomposition Guide

<!-- INTERVIEW GUIDANCE:
Pergunte: "Vocês já precisaram quebrar agregados que cresceram demais? O guia padrão oferece sinais de alerta e um processo de decomposição passo a passo. Isso corresponde à sua experiência?"

Perguntas de aprofundamento:
- Vocês têm agregados que parecem grandes demais ou lentos demais para carregar?
- Como vocês decidem quando algo deve ser extraído de um agregado?
- Vocês têm limites específicos do time para o tamanho do agregado?

Customizável: limites dos sinais de alerta, passos de decomposição, exemplos específicos.
Fixo: o princípio da decomposição (separar por fronteira de invariante, não por conveniência) é inegociável.

Nota: os antipadrões relacionados ao tamanho do agregado (agregado deus, transação entre agregados) agora estão embutidos na §1 Regras de desenho de agregado.
-->

### Sinais de alerta

Um agregado precisa de decomposição quando:

1. **Entidades internas demais** (mais de 3 a 5): questione se todas compartilham invariante transacional com a raiz.
2. **Várias invariantes sem relação**: regras que nunca referenciam as entidades umas das outras provavelmente pertencem a agregados separados.
3. **Métodos que tocam só um subconjunto**: se os métodos da raiz só operam sobre algumas entidades internas, esse subconjunto pode ser o próprio agregado.
4. **Carga lenta**: "preciso carregar tudo para validar uma coisa": a fronteira está grossa demais.
5. **Alta contenção**: vários usuários entram em conflito com frequência no mesmo agregado porque modificam partes sem relação.
6. **Contagem de entidades crescendo**: novas funcionalidades continuam acrescentando entidades ao agregado em vez de criar agregados novos.

### Decomposição passo a passo

1. **Liste todas as invariantes** que a aggregate root impõe hoje.
2. **Agrupe as entidades pela participação em invariantes**: quais entidades estão envolvidas em quais invariantes?
3. **Identifique grupos independentes**: entidades que participam de invariantes separadas e sem sobreposição são candidatas à extração.
4. **Extraia para um novo agregado**: crie uma nova aggregate root para o grupo extraído. Troque a referência direta por uma referência por ID.
5. **Adicione eventos de domínio**: se o agregado original precisa reagir a mudanças no agregado extraído (ou vice-versa), use eventos de domínio.
6. **Verifique**: cada agregado resultante deve poder ser carregado e salvo de forma independente. Nenhuma invariante entre agregados deve exigir transação compartilhada.

### Exemplo antes/depois

Antes: o agregado `Course` gerencia matrícula e notas:

```
class Course                               // Agregado deus
  id: CourseId
  title: String
  maxEnrollment: Integer
  enrollments: List<Enrollment>            // invariante: count <= maxEnrollment
  gradebook: Gradebook                     // preocupação separada
  assignments: List<Assignment>            // preocupação separada

  enroll(studentId):
    guard enrollments.count < maxEnrollment
    enrollments.add(new Enrollment(studentId))

  gradeAssignment(studentId, assignmentId, score):
    // toca só gradebook/assignments, nunca enrollment
    gradebook.record(studentId, assignmentId, score)
```

Depois: matrícula e notas são agregados separados:

```
class Course                               // Agregado de matrícula
  id: CourseId
  title: String
  maxEnrollment: Integer
  enrollments: List<Enrollment>

  enroll(studentId):
    guard enrollments.count < maxEnrollment
    enrollments.add(new Enrollment(studentId))
    raise StudentEnrolled(id, studentId)

class CourseGradebook                      // Agregado de notas
  id: GradebookId
  courseId: CourseId                        // referência por ID
  assignments: List<Assignment>
  grades: List<Grade>

  gradeAssignment(studentId, assignmentId, score):
    guard assignments contains assignmentId
    grades.add(new Grade(studentId, assignmentId, score))
```

Cada agregado carrega de forma independente. A contenção na matrícula não bloqueia a atribuição de notas. Novas funcionalidades de notas não arriscam quebrar as invariantes de matrícula.

---

## 9. Validation Checklist — Detailed

<!-- INTERVIEW GUIDANCE:
Mostre os seis grupos abaixo. Pergunte:
"A IA deve checar tudo isso ao gerar ou revisar código de domínio? Algo a acrescentar ou remover?"

Customizável: pode acrescentar ou remover verificações individuais. Pode acrescentar novos grupos.
Fixo: é preciso ter pelo menos os grupos de verificações de agregado e de entidade.
-->

Use depois de gerar ou revisar código de domínio. Agrupado por padrão.

### Verificações de agregado

- [ ] Cada agregado tem uma entidade raiz claramente identificada
- [ ] Só a raiz é acessível de fora do agregado
- [ ] As entidades internas não são referenciadas diretamente por código externo
- [ ] Os outros agregados são referenciados por ID, não por objeto
- [ ] Cada agregado cabe numa única transação
- [ ] No máximo ~3 a 5 entidades internas (se houver mais, questione a fronteira)
- [ ] Toda entidade interna participa de pelo menos uma invariante imposta pela raiz

### Verificações de entidade

- [ ] Cada entidade tem um identificador tipado (value object, não string/UUID cru)
- [ ] A igualdade se baseia na identidade, não nos atributos
- [ ] As regras de negócio são métodos da entidade, não estão em serviços externos
- [ ] As transições de estado impõem pré-condições (guard clauses)
- [ ] Nenhum setter público que contorne as regras de negócio

### Verificações de value object

- [ ] Os value objects são imutáveis: as operações retornam novas instâncias
- [ ] Construtores autovalidantes: estados inválidos são irrepresentáveis
- [ ] A igualdade se baseia nos atributos, não na identidade
- [ ] Os primitivos de conceitos de domínio foram trocados por value objects (Money, Email, OrderId)
- [ ] Nenhum campo de identidade (id) em value objects

### Verificações de domain service

- [ ] Sem estado: nenhum estado interno retido entre chamadas
- [ ] Computação de domínio pura: sem I/O, sem dependências de infraestrutura
- [ ] A lógica realmente atravessa várias entidades ou value objects
- [ ] Não duplica lógica que pertence a uma única entidade

### Verificações de evento de domínio

- [ ] Nomeado no passado (OrderPlaced, não PlaceOrder)
- [ ] Carrega dados suficientes para descrever o que aconteceu (ID do agregado + valores relevantes)
- [ ] Não carrega o estado inteiro do agregado
- [ ] Disparado para coordenação entre agregados e mudanças de estado significativas
- [ ] Definido na camada de domínio

### Verificações de repositório

- [ ] Um repositório por aggregate root, não por entidade
- [ ] Interface definida na camada de domínio, implementação na infraestrutura
- [ ] Semântica de coleção (save, findById, remove)
- [ ] Retorna agregados completamente constituídos, não objetos parciais nem DTOs
- [ ] Sem consultas complexas de relatório: elas pertencem aos Providers

---

## New Sections

<!-- INTERVIEW GUIDANCE:
No fim da entrevista, pergunte:
"Há seções específicas do projeto que você gostaria de acrescentar e que os padrões não cobrem?
Adições comuns:
- Glossário de linguagem ubíqua (definições de termos compartilhadas entre especialistas de domínio e desenvolvedores)
- Fronteiras de bounded context (o que está no escopo, o que não está)
- Artefatos de event storming (se o time usa event storming para descoberta)
- Catálogo de invariantes específicas do domínio (regras de negócio do projeto)
- Padrões de teste para objetos de domínio (como testar agregados, value objects)"

Se o usuário quiser acrescentar seções, numere-as a partir de 10.
Novas seções funcionam tanto no modo overlay quanto no override.
-->

---

## Rodapé

<!-- INTERVIEW GUIDANCE:
Inclua na saída o nome do projeto, a data de geração e o indicador de modo.
Exemplo:

---
*Gerado para [NOME DO PROJETO] em [DATA]. Modo: [overlay|override].*
*Produzido pela skill lt-ddd-refiner.*
-->
