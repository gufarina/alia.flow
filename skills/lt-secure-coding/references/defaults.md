# Código Seguro: Princípios Padrão

Um `clients/<id>/squad/knowledge/lattice/secure-coding.md` personalizado (via `clients/<id>/squad/knowledge/lattice/config.yaml`) sobrescreve este.

## Índice

1. [Identificação de Fronteiras de Confiança](#1-identificação-de-fronteiras-de-confiança)
2. [Padrões de Validação de Entrada](#2-padrões-de-validação-de-entrada)
3. [Padrões de Consulta Parametrizada](#3-padrões-de-consulta-parametrizada)
4. [Codificação de Saída por Contexto](#4-codificação-de-saída-por-contexto)
5. [Padrões de Checagem de Autorização](#5-padrões-de-checagem-de-autorização)
6. [Padrões de Gestão de Segredos](#6-padrões-de-gestão-de-segredos)
7. [Padrões de Prevenção de Injeção](#7-padrões-de-prevenção-de-injeção)

---

## 1. Identificação de Fronteiras de Confiança

Fronteira de confiança = dados cruzam níveis de confiança. Encontre-as primeiro.

### Fronteiras de Confiança Comuns

```
                  NÃO CONFIÁVEL                       CONFIÁVEL
                ┌──────────────┐                  ┌──────────────┐
                │  Navegador / │ Requisição HTTP  │  Controller  │
                │  App Mobile  │ ───────────────► │  (Fronteira) │
                └──────────────┘                  └──────┬───────┘
                                                         │ validado
                ┌──────────────┐                  ┌──────▼───────┐
                │  API         │ Resposta de API  │  Serviço de  │
                │  Externa     │ ───────────────► │  Aplicação   │
                └──────────────┘                  └──────┬───────┘
                                                         │ validado
                ┌──────────────┐                  ┌──────▼───────┐
                │  Banco de    │ Resultado da     │  Repository  │
                │  Dados (pode │ consulta         │  (Fronteira) │
                │  estar       │ ───────────────► └──────────────┘
                │  envenenado) │
                └──────────────┘
```

### Checklist de Identificação de Fronteira

Para cada função/módulo, pergunte:

1. **De onde vêm os dados?** Fora da aplicação = cruza fronteira.
2. **Foram validados antes?** Se não, valide aqui.
3. **Podem ter sido adulterados?** Cookies, parâmetros de URL, formulários, headers = controlados pelo usuário.
4. **Vêm de outro serviço?** Até serviços internos podem devolver dado ruim se comprometidos/com bug.

### Padrão: Anotação de Fronteira de Confiança

```
// RUIM: Nenhuma consciência da fronteira de confiança
function handleRequest(req):
  userId = req.params.userId
  return db.query("SELECT * FROM users WHERE id = " + userId)

// BOM: Fronteira de confiança identificada e defendida de forma explícita
function handleRequest(req):
  // FRONTEIRA DE CONFIANÇA: req.params é entrada controlada pelo usuário
  userId = validateAndParseUserId(req.params.userId)  // valida na fronteira
  return userRepository.findById(userId)               // parametrizado internamente
```

---

## 2. Padrões de Validação de Entrada

### Por Tipo

**Validação de string:**
```
// RUIM: Aceita qualquer string
function setUsername(name):
  this.username = name

// BOM: Valida formato, tamanho e conteúdo
function setUsername(name):
  if name is null or name.trim().length == 0:
    throw ValidationError("Username is required")
  if name.length > 50:
    throw ValidationError("Username must be 50 characters or fewer")
  if not matches(name, /^[a-zA-Z0-9_-]+$/):
    throw ValidationError("Username may only contain letters, numbers, hyphens, and underscores")
  this.username = name.trim()
```

**Validação de número:**
```
// RUIM: Confia que a entrada é um número válido
function setQuantity(qty):
  this.quantity = qty

// BOM: Checa o tipo e o intervalo
function setQuantity(qty):
  if not isInteger(qty):
    throw ValidationError("Quantity must be an integer")
  if qty < 1 or qty > 10000:
    throw ValidationError("Quantity must be between 1 and 10,000")
  this.quantity = qty
```

**Validação de e-mail:**
```
// RUIM: Validação só por regex (pouco confiável para e-mail)
function setEmail(email):
  if not matches(email, /.*@.*/): throw Error("Invalid")
  this.email = email

// BOM: Validação estrutural + limites de tamanho
function setEmail(email):
  if email is null or email.trim().length == 0:
    throw ValidationError("Email is required")
  if email.length > 254:
    throw ValidationError("Email exceeds maximum length")
  if not isValidEmailFormat(email):  // use uma biblioteca bem testada
    throw ValidationError("Invalid email format")
  this.email = email.toLowerCase().trim()
```

**Validação de URL:**
```
// RUIM: Aceita qualquer URL
function setCallbackUrl(url):
  this.callbackUrl = url

// BOM: Valida esquema, domínio e estrutura
function setCallbackUrl(url):
  parsed = parseUrl(url)
  if parsed.scheme not in ["https"]:
    throw ValidationError("Only HTTPS URLs are allowed")
  if parsed.host in BLOCKED_HOSTS or isPrivateIp(parsed.host):
    throw ValidationError("URL points to a restricted destination")
  this.callbackUrl = parsed.toString()  // normalizada
```

**Validação de caminho de arquivo:**
```
// RUIM: Aceita qualquer caminho
function readFile(userPath):
  return fs.read(userPath)

// BOM: Canonicaliza e valida contra uma allowlist
function readFile(userPath):
  canonicalPath = fs.realpath(UPLOAD_DIR + "/" + userPath)
  if not canonicalPath.startsWith(UPLOAD_DIR):
    throw SecurityError("Path traversal detected")
  return fs.read(canonicalPath)
```

---

## 3. Padrões de Consulta Parametrizada

### SQL (Direto)

```
// RUIM: Concatenação de string, injeção de SQL
function findUser(username):
  query = "SELECT * FROM users WHERE username = '" + username + "'"
  return db.execute(query)

// BOM: Consulta parametrizada
function findUser(username):
  query = "SELECT * FROM users WHERE username = ?"
  return db.execute(query, [username])
```

### Padrões de ORM

```
// RUIM: Consulta crua com interpolação através do ORM
function searchProducts(term):
  return orm.rawQuery("SELECT * FROM products WHERE name LIKE '%" + term + "%'")

// BOM: Query builder do ORM com parâmetros vinculados
function searchProducts(term):
  return orm.products
    .where("name", "LIKE", "%" + term + "%")  // o ORM cuida da parametrização
    .findMany()
```

### NoSQL (Bancos de Documentos)

```
// RUIM: Entrada do usuário direto no operador da consulta
function findUser(input):
  return db.users.find({ username: input })
  // se input for { "$gt": "" }, isto devolve todos os usuários

// BOM: Extraia explicitamente o valor escalar esperado
function findUser(input):
  if typeof input != "string":
    throw ValidationError("Username must be a string")
  return db.users.find({ username: input })
```

### Montagem Dinâmica de Consultas

```
// RUIM: Nomes de coluna dinâmicos vindos da entrada do usuário
function sortBy(column):
  return db.execute("SELECT * FROM products ORDER BY " + column)

// BOM: Allowlist para identificadores dinâmicos
ALLOWED_SORT_COLUMNS = {"name", "price", "created_at"}

function sortBy(column):
  if column not in ALLOWED_SORT_COLUMNS:
    throw ValidationError("Invalid sort column")
  return db.execute("SELECT * FROM products ORDER BY " + column)
  // column vem de uma allowlist fixa, não é controlada pelo usuário
```

---

## 4. Codificação de Saída por Contexto

O mesmo dado precisa de codificação diferente conforme o local de renderização. Não existe uma única função "sanitize".

### Contexto HTML

```
// RUIM: Dado cru do usuário em HTML
function renderGreeting(username):
  return "<h1>Hello, " + username + "</h1>"
  // se username for "<script>alert('xss')</script>", isto executa

// BOM: Codifique em HTML o dado do usuário
function renderGreeting(username):
  return "<h1>Hello, " + htmlEncode(username) + "</h1>"
  // htmlEncode converte < > & " ' em suas entidades HTML
```

### Contexto JSON

```
// RUIM: Interpolação de string em JSON
function buildResponse(message):
  return '{"message": "' + message + '"}'
  // se message contiver aspas, isto quebra ou injeta

// BOM: Use um serializador JSON
function buildResponse(message):
  return JSON.stringify({ message: message })
```

### Contexto URL

```
// RUIM: Dado cru do usuário na URL
function buildLink(searchTerm):
  return "/search?q=" + searchTerm

// BOM: Codifique em URL o dado do usuário
function buildLink(searchTerm):
  return "/search?q=" + urlEncode(searchTerm)
```

### Contexto Shell

```
// RUIM: Dado do usuário em comando de shell
function convertFile(filename):
  exec("convert " + filename + " output.png")

// BOM: Evite o shell por completo; use execução direta de processo
function convertFile(filename):
  if not matches(filename, /^[a-zA-Z0-9._-]+$/):
    throw ValidationError("Invalid filename")
  execDirect(["convert", filename, "output.png"])  // sem interpretação de shell
```

---

## 5. Padrões de Checagem de Autorização

### Padrão Middleware

```
// Autorização imposta no nível de middleware
// Vale para todas as rotas que casam com o padrão

router.use("/admin/*", requireRole("admin"))
router.use("/api/orders/:id", requireOwnership("order"))

function requireRole(role):
  return (req, res, next) =>
    if req.user.role != role:
      return res.status(403).json({ error: "Forbidden" })
    next()
```

### Padrão de Camada de Serviço (Defesa em Profundidade)

```
// Mesmo com middleware, verifique na camada de serviço
class OrderService:
  function cancelOrder(orderId, requestingUserId):
    order = this.orderRepository.findById(orderId)
    if order is null:
      throw NotFoundError("Order not found")

    // Checagem de autorização na camada de serviço: defesa em profundidade
    if order.userId != requestingUserId and not this.isAdmin(requestingUserId):
      throw ForbiddenError("Not authorized to cancel this order")

    order.cancel()
    this.orderRepository.save(order)
```

### Padrão Decorator/Atributo

```
// Anotação de autorização em nível de linguagem
@authorize(roles: ["admin", "manager"])
function deleteUser(userId):
  // autorização já verificada pelo decorator
  user = userRepository.findById(userId)
  user.deactivate()
  userRepository.save(user)
```

### Autorização em Nível de Recurso

```
// RUIM: Só checa se o usuário está autenticado
function getDocument(docId, user):
  if not user.isAuthenticated:
    throw UnauthorizedError()
  return documentRepository.findById(docId)  // qualquer usuário autenticado acessa qualquer documento

// BOM: Checa se o usuário está autorizado para este recurso específico
function getDocument(docId, user):
  if not user.isAuthenticated:
    throw UnauthorizedError()
  document = documentRepository.findById(docId)
  if not document.isAccessibleBy(user):
    throw ForbiddenError("Not authorized to access this document")
  return document
```

---

## 6. Padrões de Gestão de Segredos

### Variáveis de Ambiente

```
// RUIM: Fixo no código-fonte
const DB_PASSWORD = "<hardcoded-literal>"
const API_KEY = "<hardcoded-literal>"

// BOM: Vindo do ambiente
const DB_PASSWORD = env.require("DB_PASSWORD")  // lança erro se não estiver definida
const API_KEY = env.require("API_KEY")
```

### Integração com Gerenciador de Segredos

```
// Para sistemas de produção com rotação de segredos
class DatabaseConfig:
  function getConnectionString():
    secret = secretManager.getSecret("db/production/credentials")
    return buildConnectionString(
      host: secret.host,
      port: secret.port,
      user: secret.username,
      password: secret.password
    )
    // o objeto secret sai de escopo e é coletado pelo garbage collector
```

### Registro em Log com Segurança

```
// RUIM: Registrar credenciais em log
log.info("Connecting to DB with user=" + dbUser + " password=" + dbPassword)
log.info("API request with key: " + apiKey)

// BOM: Registre o evento, não o segredo
log.info("Connecting to DB", { user: dbUser, host: dbHost })  // sem a senha
log.info("API request initiated", { endpoint: url, hasApiKey: true })  // existência, não o valor
```

### Padrão de Rotação de Credenciais

```
// Projete para rotação: aceite várias credenciais válidas durante a transição
class ApiAuthenticator:
  function validateKey(providedKey):
    validKeys = secretManager.getSecret("api/valid-keys")  // devolve um array
    return validKeys.any(key => secureCompare(key, providedKey))
    // durante a rotação, tanto a chave antiga quanto a nova são válidas
```

---

## 7. Padrões de Prevenção de Injeção

### Injeção de SQL

```
// VULNERÁVEL: Concatenação de string
query = "SELECT * FROM users WHERE email = '" + email + "' AND status = 'active'"
// Ataque: email = "' OR '1'='1' --"

// CORRIGIDO: Parametrizada
query = "SELECT * FROM users WHERE email = ? AND status = 'active'"
db.execute(query, [email])
```

### Injeção de Comando

```
// VULNERÁVEL: Execução de shell com entrada do usuário
function compressFile(filename):
  exec("tar -czf archive.tar.gz " + filename)
  // Ataque: filename = "file.txt; rm -rf /"

// CORRIGIDO: Evite o shell; use execução direta com array de argumentos
function compressFile(filename):
  if not matches(filename, /^[a-zA-Z0-9._-]+$/):
    throw ValidationError("Invalid filename characters")
  execDirect(["tar", "-czf", "archive.tar.gz", filename])
```

### Prevenção de XSS

```
// VULNERÁVEL: Saída sem codificação
function renderComment(comment):
  return "<div class='comment'>" + comment.text + "</div>"

// CORRIGIDO: Codificação ciente do contexto
function renderComment(comment):
  return "<div class='comment'>" + htmlEncode(comment.text) + "</div>"

// TAMBÉM CORRIGIDO: Use um motor de templates com escape automático
// A maioria dos frameworks modernos (React, Angular, Jinja2, Thymeleaf) faz escape automático por padrão
// Cuidado com marcadores "raw" ou "safe" que desligam o escape
```

### Path Traversal

```
// VULNERÁVEL: Construção direta de caminho
function serveFile(filename):
  path = "/var/uploads/" + filename
  return readFile(path)
  // Ataque: filename = "../../etc/passwd"

// CORRIGIDO: Canonicalize e valide
function serveFile(filename):
  basePath = "/var/uploads"
  requestedPath = realpath(basePath + "/" + filename)
  if not requestedPath.startsWith(basePath + "/"):
    throw SecurityError("Access denied: path traversal attempt")
  return readFile(requestedPath)
```

### Prevenção de SSRF

```
// VULNERÁVEL: O servidor busca qualquer URL
function fetchWebhook(url):
  return httpClient.get(url)
  // Ataque: url = "http://169.254.169.254/latest/meta-data/" (metadados da AWS)

// CORRIGIDO: Valide o esquema e o destino da URL
ALLOWED_SCHEMES = {"https"}
BLOCKED_IP_RANGES = ["10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "169.254.0.0/16"]

function fetchWebhook(url):
  parsed = parseUrl(url)
  if parsed.scheme not in ALLOWED_SCHEMES:
    throw SecurityError("Only HTTPS URLs are allowed")
  resolvedIp = dns.resolve(parsed.host)
  if isInRange(resolvedIp, BLOCKED_IP_RANGES):
    throw SecurityError("URL resolves to a blocked IP range")
  return httpClient.get(url)
```
