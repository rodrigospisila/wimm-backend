'''
# Documentação da API Wimm

Esta documentação detalha os endpoints da API RESTful do Wimm, o aplicativo de gerenciamento financeiro. A API é responsável por toda a lógica de negócio, manipulação de dados e autenticação.

**URL Base**: `/api`

## Autenticação

A API utiliza **JWT (JSON Web Tokens)** para autenticação. Todas as requisições a endpoints protegidos devem incluir o token de acesso no cabeçalho `Authorization`.

```
Authorization: Bearer <seu_token_jwt>
```

### 1. Autenticação de Usuário (`/auth`)

#### `POST /auth/register`

Registra um novo usuário no sistema.

-   **Requisição**:

    ```json
    {
      "name": "Nome do Usuário",
      "email": "usuario@email.com",
      "password": "senha_forte"
    }
    ```

-   **Resposta (201 - Created)**:

    ```json
    {
      "message": "User registered successfully",
      "access_token": "seu_token_jwt",
      "user": {
        "id": 1,
        "name": "Nome do Usuário",
        "email": "usuario@email.com"
      }
    }
    ```

#### `POST /auth/login`

Autentica um usuário e retorna um token de acesso.

-   **Requisição**:

    ```json
    {
      "email": "usuario@email.com",
      "password": "senha_forte"
    }
    ```

-   **Resposta (200 - OK)**:

    ```json
    {
      "access_token": "seu_token_jwt",
      "user": { ... }
    }
    ```

#### `GET /auth/me`

Retorna os dados do usuário autenticado.

-   **Protegido**: Sim
-   **Resposta (200 - OK)**:

    ```json
    {
      "user": { ... } // Dados do usuário
    }
    ```

### 2. Carteiras (`/wallets`)

Gerencia as carteiras do usuário.

#### `GET /wallets/`

Lista todas as carteiras do usuário.

-   **Protegido**: Sim
-   **Resposta (200 - OK)**:

    ```json
    {
      "wallets": [ ... ] // Lista de carteiras
    }
    ```

#### `POST /wallets/`

Cria uma nova carteira.

-   **Protegido**: Sim
-   **Requisição**:

    ```json
    {
      "name": "Nome da Carteira",
      "type": "checking", // ou "savings", "investment", "other"
      "initial_balance": 1000.00
    }
    ```

-   **Resposta (201 - Created)**:

    ```json
    {
      "message": "Wallet created successfully",
      "wallet": { ... } // Dados da carteira criada
    }
    ```

### 3. Categorias (`/categories`)

Gerencia as categorias de transações.

#### `GET /categories/`

Lista todas as categorias e subcategorias do usuário.

-   **Protegido**: Sim
-   **Resposta (200 - OK)**:

    ```json
    {
      "categories": [ ... ] // Lista de categorias
    }
    ```

#### `POST /categories/`

Cria uma nova categoria.

-   **Protegido**: Sim
-   **Requisição**:

    ```json
    {
      "name": "Nome da Categoria",
      "type": "expense", // ou "income", "transfer"
      "parent_category_id": null // ID da categoria pai, se for uma subcategoria
    }
    ```

-   **Resposta (201 - Created)**:

    ```json
    {
      "message": "Category created successfully",
      "category": { ... } // Dados da categoria criada
    }
    ```

### 4. Transações (`/transactions`)

Gerencia as transações financeiras.

#### `GET /transactions/`

Lista as transações com filtros opcionais.

-   **Protegido**: Sim
-   **Query Params**:
    -   `page`, `per_page`: Para paginação.
    -   `wallet_id`, `category_id`, `type`: Para filtrar.
    -   `start_date`, `end_date`: Para filtrar por período.
    -   `search`: Para buscar na descrição e notas.
-   **Resposta (200 - OK)**:

    ```json
    {
      "transactions": [ ... ],
      "pagination": { ... }
    }
    ```

#### `POST /transactions/`

Cria uma nova transação.

-   **Protegido**: Sim
-   **Requisição**:

    ```json
    {
      "description": "Descrição da Transação",
      "amount": 150.00,
      "type": "expense",
      "wallet_id": 1,
      "category_id": 1,
      "date": "2025-09-20T12:00:00Z"
    }
    ```

-   **Resposta (201 - Created)**:

    ```json
    {
      "message": "Transaction created successfully",
      "transaction": { ... }
    }
    ```

### 5. Cartões de Crédito (`/credit-cards`)

Gerencia os cartões de crédito do usuário.

#### `GET /credit-cards/`

Lista todos os cartões de crédito do usuário.

-   **Protegido**: Sim
-   **Resposta (200 - OK)**:

    ```json
    {
      "credit_cards": [ ... ]
    }
    ```

#### `POST /credit-cards/`

Adiciona um novo cartão de crédito.

-   **Protegido**: Sim
-   **Requisição**:

    ```json
    {
      "name": "Nome do Cartão",
      "limit": 5000.00,
      "closing_day": 15,
      "due_day": 25
    }
    ```

-   **Resposta (201 - Created)**:

    ```json
    {
      "message": "Credit card created successfully",
      "credit_card": { ... }
    }
    ```

#### `GET /credit-cards/<card_id>/bill`

Retorna a fatura atual de um cartão de crédito.

-   **Protegido**: Sim
-   **Resposta (200 - OK)**:

    ```json
    {
      "bill": { ... } // Detalhes da fatura
    }
    ```
'''
