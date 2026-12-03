# Qualidade de Teste: Princípios Padrão

Estes padrões sintetizam o xUnit Test Patterns de Gerard Meszaros, o TDD de Kent Beck e a orientação de testes de Martin Fowler num conjunto acionável.

Se o projeto tiver um `clients/<id>/squad/knowledge/lattice/test-quality.md` personalizado (referenciado por `clients/<id>/squad/knowledge/lattice/config.yaml`), esse documento vence.

## Índice

1. [Estrutura AAA](#1-estrutura-aaa)
2. [Um Comportamento por Teste](#2-um-comportamento-por-teste)
3. [Padrões de Asserção](#3-padrões-de-asserção)
4. [Técnicas de Isolamento de Teste](#4-técnicas-de-isolamento-de-teste)
5. [Convenções de Nomes de Teste](#5-convenções-de-nomes-de-teste)
6. [Builders e Factories de Dados de Teste](#6-builders-e-factories-de-dados-de-teste)
7. [Distribuição da Pirâmide de Testes](#7-distribuição-da-pirâmide-de-testes)
8. [Catálogo de Antipadrões](#8-catálogo-de-antipadrões)

---

## 1. Estrutura AAA

Todo teste tem três fases claras. O leitor identifica cada fase de relance.

### Boa Separação

```
function should_apply_discount_when_order_exceeds_threshold():
  // Arrange
  order = anOrder()
    .withItem("Widget", price: 500)
    .withItem("Gadget", price: 600)
    .build()
  discountPolicy = PercentageDiscount(threshold: 1000, rate: 0.10)

  // Act
  result = discountPolicy.apply(order)

  // Assert
  assertEqual(result.discount, 110.00)
  assertEqual(result.total, 990.00)
```

### Separação Ruim

```
// RUIM: As fases estão entrelaçadas; lógica no arrange e no assert
function test_discount():
  items = []
  for i in range(5):
    items.append(Item("item" + str(i), price: random(100, 500)))  // lógica no arrange
  order = Order(items)
  total = 0
  for item in items:
    total += item.price  // calculando o valor esperado manualmente
  if total > 1000:
    result = PercentageDiscount(0.10).apply(order)
    assertTrue(result.discount > 0)  // asserção vaga
  else:
    result = PercentageDiscount(0.10).apply(order)
    assertEqual(result.discount, 0)
```

### Quando o Arrange É Longo

Extraia o setup complexo para um builder/factory: nada de fase arrange com 20 linhas.

```
// RUIM: Uma fase arrange longa obscurece a intenção do teste
function should_send_welcome_email_when_user_registers():
  emailService = MockEmailService()
  userRepo = InMemoryUserRepository()
  hashService = BcryptHashService()
  validationService = UserValidationService(userRepo)
  registrationService = RegistrationService(userRepo, emailService, hashService, validationService)
  request = RegistrationRequest(
    name: "Jane Doe",
    email: "jane@example.com",
    password: "<test-fixture-password>",
    confirmPassword: "<test-fixture-password>",
    acceptedTerms: true
  )

  registrationService.register(request)

  assertTrue(emailService.wasSentTo("jane@example.com"))

// BOM: Builder e fixture simplificam o arrange
function should_send_welcome_email_when_user_registers():
  { registrationService, emailService } = aRegistrationContext().build()
  request = aRegistrationRequest().withEmail("jane@example.com").build()

  registrationService.register(request)

  assertTrue(emailService.wasSentTo("jane@example.com"))
```

---

## 2. Um Comportamento por Teste

### Dividindo um Teste de Vários Comportamentos

```
// RUIM: Testa dois comportamentos: criação e rejeição de duplicata
function test_user_registration():
  service = UserRegistrationService(InMemoryUserRepo())

  // Comportamento 1: registro com sucesso
  result = service.register("jane@example.com", "<test-fixture-password-1>")
  assertTrue(result.success)
  assertEqual(result.user.email, "jane@example.com")

  // Comportamento 2: rejeição de duplicata
  result2 = service.register("jane@example.com", "<test-fixture-password-2>")
  assertFalse(result2.success)
  assertEqual(result2.error, "Email already registered")

// BOM: Cada comportamento tem seu próprio teste
function should_register_user_with_valid_email():
  service = UserRegistrationService(InMemoryUserRepo())

  result = service.register("jane@example.com", "<test-fixture-password-1>")

  assertTrue(result.success)
  assertEqual(result.user.email, "jane@example.com")

function should_reject_registration_when_email_already_exists():
  service = UserRegistrationService(InMemoryUserRepo())
  service.register("jane@example.com", "<test-fixture-password-1>")  // setup: usuário existente

  result = service.register("jane@example.com", "<test-fixture-password-2>")

  assertFalse(result.success)
  assertEqual(result.error, "Email already registered")
```

### Várias Asserções Servem a Um Comportamento

```
// Isto é aceitável: todas as asserções verificam facetas de um comportamento (criação de usuário)
function should_create_user_with_all_fields_populated():
  result = userService.createUser(aCreateUserRequest().build())

  assertEqual(result.name, "Jane Doe")
  assertEqual(result.email, "jane@example.com")
  assertEqual(result.role, "member")
  assertNotNull(result.id)
  assertNotNull(result.createdAt)
```

---

## 3. Padrões de Asserção

### Específica vs Genérica

```
// RUIM: Asserção genérica, passa mesmo quando o comportamento está errado
function should_calculate_order_total():
  order = anOrder().withItem("Widget", price: 25.00, quantity: 3).build()

  result = order.calculateTotal()

  assertNotNull(result)        // passa se result for 0, -1 ou qualquer valor não nulo
  assertTrue(result > 0)       // passa se result for 1 ou 1000000

// BOM: Asserção específica, falha com precisão quando o comportamento está errado
function should_calculate_order_total():
  order = anOrder().withItem("Widget", price: 25.00, quantity: 3).build()

  result = order.calculateTotal()

  assertEqual(result, 75.00)   // falha se o cálculo estiver errado por qualquer valor
```

### Helpers de Asserção Customizada

```
// Quando o mesmo padrão de asserção se repete em muitos testes, extraia um helper

// SEM helper: a intenção da asserção fica enterrada na mecânica
function should_place_order_successfully():
  result = orderService.place(anOrder().build())

  assertEqual(result.status, "placed")
  assertNotNull(result.orderId)
  assertNotNull(result.placedAt)
  assertTrue(result.placedAt <= now())

// COM helper: a intenção da asserção fica clara
function should_place_order_successfully():
  result = orderService.place(anOrder().build())

  assertOrderWasPlaced(result)  // encapsula as quatro checagens acima

// O helper (definido uma vez, usado em muitos testes)
function assertOrderWasPlaced(result):
  assertEqual(result.status, "placed", "Order should have status 'placed'")
  assertNotNull(result.orderId, "Placed order should have an ID")
  assertNotNull(result.placedAt, "Placed order should have a timestamp")
  assertTrue(result.placedAt <= now(), "Placed timestamp should not be in the future")
```

### Asserir no Espaço Negativo

```
// Às vezes a asserção mais importante é que algo NÃO aconteceu
function should_not_send_email_when_order_fails_validation():
  emailService = MockEmailService()
  orderService = OrderService(emailService: emailService)
  invalidOrder = anOrder().withQuantity(-1).build()

  orderService.place(invalidOrder)

  assertEqual(emailService.sentEmails.count, 0)  // assere que nada foi enviado
```

---

## 4. Técnicas de Isolamento de Teste

### Isolamento de Banco de Dados

```
// RUIM: Testes compartilham estado do banco, dependentes de ordem
function test_create_user():
  db.insert("users", { id: 1, name: "Jane" })
  user = userRepo.findById(1)
  assertEqual(user.name, "Jane")
  // não limpa: o próximo teste pode encontrar esta linha

// BOM: Rollback de transação, cada teste começa limpo
function should_persist_user():
  transaction = db.beginTransaction()
  try:
    userRepo = UserRepository(transaction)
    userRepo.save(User(name: "Jane"))

    found = userRepo.findByName("Jane")

    assertEqual(found.name, "Jane")
  finally:
    transaction.rollback()  // sempre faz rollback: nenhum estado vaza
```

### Isolamento de Sistema de Arquivos

```
// RUIM: Testes usam um diretório compartilhado
function test_write_report():
  writeReport("/tmp/reports/test-report.csv")
  assertTrue(fileExists("/tmp/reports/test-report.csv"))
  // outros testes podem ler ou sobrescrever este arquivo

// BOM: Cada teste recebe seu próprio diretório temporário
function should_write_report_to_file():
  tempDir = createTempDirectory()
  reportPath = tempDir + "/report.csv"

  writeReport(reportPath)

  assertTrue(fileExists(reportPath))
  content = readFile(reportPath)
  assertContains(content, "Total,42.50")
  // tempDir limpo no teardown
```

### Isolamento de Tempo

```
// RUIM: O teste depende do relógio real
function should_expire_session_after_30_minutes():
  session = Session.create()
  sleep(1800)  // esperar 30 minutos: péssimo!
  assertTrue(session.isExpired())

// BOM: Injete um relógio
function should_expire_session_after_30_minutes():
  clock = FakeClock(now: "2024-01-15T10:00:00Z")
  session = Session.create(clock: clock)

  clock.advance(minutes: 30)

  assertTrue(session.isExpired(clock))
```

### Isolamento de Rede

```
// RUIM: O teste bate numa API externa real
function should_fetch_exchange_rate():
  rate = exchangeService.getRate("USD", "EUR")
  assertNotNull(rate)  // instável: depende da rede e do serviço externo

// BOM: Use um fake ou stub
function should_fetch_exchange_rate():
  fakeApi = FakeExchangeApi()
  fakeApi.setRate("USD", "EUR", 0.85)
  exchangeService = ExchangeService(api: fakeApi)

  rate = exchangeService.getRate("USD", "EUR")

  assertEqual(rate, 0.85)
```

---

## 5. Convenções de Nomes de Teste

### Padrão: should_[comportamento]_when_[condição]

```
should_apply_discount_when_order_exceeds_threshold
should_reject_order_when_inventory_insufficient
should_send_notification_when_payment_succeeds
should_return_empty_list_when_no_results_match
should_throw_validation_error_when_email_is_malformed
```

### Padrão: [método]_[cenário]_[esperado]

```
calculateTotal_withDiscountApplied_returnsReducedAmount
register_withDuplicateEmail_throwsConflictError
findByStatus_withNoMatches_returnsEmptyList
cancel_whenAlreadyCancelled_throwsIllegalStateError
```

### Nomes Antipadrão (Evite)

```
// RUIM: Estes nomes não dão valor diagnóstico quando falham
test1
testHappyPath
testEdgeCase
testCalculateTotal           // espelha o nome do método, não acrescenta contexto
testOrderValidation          // vago demais: qual validação? qual resultado?
test_it_works                // o que funciona? em que condições?
```

### Convenções Específicas de Linguagem

```
// JavaScript/TypeScript (blocos describe/it)
describe("OrderService.place"):
  it("should apply discount when order exceeds threshold")
  it("should reject order when inventory is insufficient")

// Python (unittest)
def test_should_apply_discount_when_order_exceeds_threshold(self):
def test_should_reject_order_when_inventory_insufficient(self):

// Java (JUnit)
@Test void shouldApplyDiscountWhenOrderExceedsThreshold()
@Test void shouldRejectOrderWhenInventoryInsufficient()

// Go
func TestCalculateTotal_WithDiscount_ReturnsReducedAmount(t *testing.T)
func TestCalculateTotal_WithEmptyCart_ReturnsZero(t *testing.T)
```

---

## 6. Builders e Factories de Dados de Teste

### Padrão Builder

```
// O builder fornece padrões sensatos: os testes só sobrescrevem o que importa

class OrderBuilder:
  id = "order-123"
  customerId = "customer-456"
  items = [Item("Default Widget", price: 10.00, quantity: 1)]
  status = "pending"
  createdAt = "2024-01-15T10:00:00Z"

  function withId(id): this.id = id; return this
  function withCustomerId(id): this.customerId = id; return this
  function withItem(name, price, quantity):
    this.items.append(Item(name, price, quantity)); return this
  function withNoItems(): this.items = []; return this
  function withStatus(status): this.status = status; return this
  function build(): return Order(this.id, this.customerId, this.items, this.status, this.createdAt)

function anOrder(): return OrderBuilder()

// Uso nos testes: especifique só o que importa para ESTE teste
function should_reject_order_with_no_items():
  order = anOrder().withNoItems().build()  // os outros campos usam os padrões

  result = orderService.validate(order)

  assertFalse(result.isValid)

function should_calculate_total_for_multiple_items():
  order = anOrder()
    .withItem("Widget", price: 25.00, quantity: 2)
    .withItem("Gadget", price: 15.00, quantity: 1)
    .build()

  total = order.calculateTotal()

  assertEqual(total, 65.00)
```

### Funções Factory (Alternativa Mais Simples)

```
// Quando um builder completo é exagero, uma função factory com padrões funciona
function aUser(overrides = {}):
  defaults = {
    id: "user-123",
    name: "Jane Doe",
    email: "jane@example.com",
    role: "member",
    createdAt: "2024-01-15T10:00:00Z"
  }
  return User({ ...defaults, ...overrides })

// Uso
function should_promote_user_to_admin():
  user = aUser({ role: "member" })

  user.promote("admin")

  assertEqual(user.role, "admin")
```

### Constantes Nomeadas para Valores de Fronteira

```
// RUIM: Números mágicos
function should_apply_discount():
  order = anOrder().withTotal(1500).build()  // por que 1500?

// BOM: Constantes nomeadas comunicam a intenção
ABOVE_DISCOUNT_THRESHOLD = 1500
BELOW_DISCOUNT_THRESHOLD = 500
AT_DISCOUNT_THRESHOLD = 1000

function should_apply_discount_when_above_threshold():
  order = anOrder().withTotal(ABOVE_DISCOUNT_THRESHOLD).build()

  result = discountPolicy.apply(order)

  assertTrue(result.discountApplied)

function should_not_apply_discount_when_below_threshold():
  order = anOrder().withTotal(BELOW_DISCOUNT_THRESHOLD).build()

  result = discountPolicy.apply(order)

  assertFalse(result.discountApplied)
```

---

## 7. Distribuição da Pirâmide de Testes

### Proporções de Referência

```
                  /  E2E  \          ~5-10% dos testes
                 /  Testes  \        Lentos, caros, cobrem só caminhos críticos
                /____________\
               /  Integração   \     ~15-25% dos testes
              /    Testes       \    Verificam fronteiras (banco, APIs, mensagens)
             /___________________\
            /   Testes Unitários  \  ~70-80% dos testes
           /  Rápidos, isolados,   \ Testam funções e classes individuais
          /   um comportamento cada \
         /___________________________\
```

### Quando Escrever Cada Tipo

**Teste unitário** quando:
- Testar função/método puro com entradas/saídas claras
- Testar lógica de negócio sem I/O
- Testar casos de borda/limites
- Testar caminhos de erro

**Teste de integração** quando:
- Verificar que consultas ao banco devolvem resultados corretos
- Verificar que o cliente de API interpreta corretamente as respostas externas
- Verificar que o handler de mensagens processa eventos corretamente
- Verificar que o I/O de arquivo funciona com o sistema de arquivos real

**Teste E2E** quando:
- Verificar uma jornada crítica do usuário (login, checkout, cadastro)
- Verificar que serviços implantados de forma independente funcionam juntos
- Smoke test de implantação

### Empurre a Cobertura para Baixo

Quando um teste de integração/E2E pega um bug:

1. **Escreva um teste unitário** que reproduza a falha específica
2. **Corrija o bug**: o teste unitário fica verde
3. **Mantenha o teste de nível mais alto** para regressão, mas o teste unitário passa a ser a guarda principal

O bug passa a ser pego no nível mais rápido e mais barato dali em diante.

---

## 8. Catálogo de Antipadrões

### Teste por Método

```
// RUIM: Um teste por método de produção, independentemente dos comportamentos
function test_calculateTotal():       // qual cenário? qual resultado esperado?
function test_applyDiscount():        // só o caminho feliz? casos de borda?
function test_validateOrder():        // qual regra de validação?

// BOM: Um teste por comportamento
function should_calculate_total_for_single_item()
function should_calculate_total_for_multiple_items()
function should_return_zero_for_empty_order()
function should_apply_percentage_discount_when_above_threshold()
function should_not_apply_discount_when_below_threshold()
function should_reject_order_when_no_items()
function should_reject_order_when_quantity_is_negative()
```

### Estado Mutável Compartilhado

```
// RUIM: Estado mutável em nível de classe compartilhado entre testes
class OrderTests:
  orderService = OrderService()        // compartilhado: o estado se acumula
  testOrder = Order(items: [])         // mutado por vários testes

  function test_add_item():
    testOrder.addItem(Item("Widget"))
    assertEqual(testOrder.items.count, 1)

  function test_remove_item():
    testOrder.removeItem("Widget")     // depende de test_add_item rodar antes!
    assertEqual(testOrder.items.count, 0)

// BOM: Cada teste cria seu próprio estado
class OrderTests:
  function should_add_item_to_order():
    order = anOrder().withNoItems().build()

    order.addItem(Item("Widget"))

    assertEqual(order.items.count, 1)

  function should_remove_item_from_order():
    order = anOrder().withItem("Widget").build()

    order.removeItem("Widget")

    assertEqual(order.items.count, 0)
```

### Lógica Condicional no Teste

```
// RUIM: O teste contém fluxo de controle
function test_process_orders():
  orders = getTestOrders()
  for order in orders:
    result = orderService.process(order)
    if order.total > 1000:
      assertTrue(result.hasDiscount)
    else:
      assertFalse(result.hasDiscount)

// BOM: Testes separados com entradas explícitas
function should_apply_discount_for_high_value_order():
  order = anOrder().withTotal(1500).build()

  result = orderService.process(order)

  assertTrue(result.hasDiscount)

function should_not_apply_discount_for_low_value_order():
  order = anOrder().withTotal(500).build()

  result = orderService.process(order)

  assertFalse(result.hasDiscount)
```
