'''
# Wimm - Where Is My Money?

**Wimm** é um aplicativo de gerenciamento financeiro completo, projetado para ajudar os usuários a ter um controle claro e eficiente de suas finanças pessoais. Com uma interface intuitiva e funcionalidades poderosas, o Wimm simplifica o acompanhamento de despesas, receitas, orçamentos e investimentos.

## Visão Geral

O Wimm foi desenvolvido com o objetivo de ser uma ferramenta indispensável para quem busca organização financeira. Ele permite que os usuários conectem suas contas bancárias, cartões de crédito e investimentos em um único lugar, proporcionando uma visão consolidada de sua vida financeira.

### Principais Funcionalidades

- **Dashboard Intuitivo**: Visualize um resumo completo de suas finanças, incluindo saldo total, despesas recentes, receitas e progresso de metas.
- **Gerenciamento de Contas**: Adicione e gerencie múltiplas contas, como contas correntes, poupança, investimentos e carteiras digitais.
- **Controle de Despesas e Receitas**: Registre transações de forma rápida e fácil, categorizando-as para uma análise detalhada.
- **Orçamentos Personalizados**: Crie orçamentos mensais para diferentes categorias e acompanhe seu progresso em tempo real.
- **Metas Financeiras**: Defina metas de economia e investimento, como uma viagem, a compra de um imóvel ou a aposentadoria.
- **Relatórios Detalhados**: Gere relatórios e gráficos personalizados para entender seus hábitos de consumo e identificar oportunidades de economia.
- **Sincronização Bancária**: Conecte suas contas bancárias com segurança para importar transações automaticamente.

## Arquitetura do Sistema

O Wimm é construído sobre uma arquitetura de microsserviços moderna e escalável, garantindo performance e segurança.

- **Backend**: Desenvolvido com **Flask (Python)**, o backend é responsável por toda a lógica de negócio, processamento de dados e segurança. Ele se comunica com o banco de dados e expõe uma API RESTful para o frontend.
- **Frontend**: O frontend é uma aplicação **React** que simula uma experiência mobile, proporcionando uma interface de usuário rica e interativa. Ele consome os dados da API do backend para exibir as informações financeiras.
- **Banco de Dados**: Utilizamos o **PostgreSQL** como banco de dados principal, garantindo a integridade e a segurança dos dados dos usuários.

## Como Executar o Projeto

Para executar o projeto em um ambiente de desenvolvimento, siga os passos abaixo.

### Pré-requisitos

- Python 3.9+
- Node.js 16+
- PostgreSQL

### Backend (Flask)

1.  **Clone o repositório**:

    ```bash
    git clone https://github.com/manus-team/wimm-backend.git
    cd wimm-backend
    ```

2.  **Crie e ative um ambiente virtual**:

    ```bash
    python -m venv venv
    source venv/bin/activate
    ```

3.  **Instale as dependências**:

    ```bash
    pip install -r requirements.txt
    ```

4.  **Configure as variáveis de ambiente**:

    Crie um arquivo `.env` na raiz do projeto e adicione as seguintes variáveis:

    ```
    DATABASE_URL=postgresql://user:password@localhost/wimm
    SECRET_KEY=your_secret_key
    JWT_SECRET_KEY=your_jwt_secret_key
    ```

5.  **Execute as migrações do banco de dados**:

    ```bash
    flask db upgrade
    ```

6.  **Inicie o servidor**:

    ```bash
    python src/main.py
    ```

### Frontend (React)

1.  **Navegue até o diretório do frontend**:

    ```bash
    cd ../wimm-frontend
    ```

2.  **Instale as dependências**:

    ```bash
    pnpm install
    ```

3.  **Inicie o servidor de desenvolvimento**:

    ```bash
    pnpm run dev
    ```

## Contribuição

Ficamos felizes em receber contribuições da comunidade! Se você deseja contribuir, por favor, siga nosso guia de contribuição e o código de conduta.

## Licença

Este projeto está licenciado sob a Licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.
'''
