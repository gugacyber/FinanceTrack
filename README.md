# FinanceTrack - Seu Gerenciador de Finanças Pessoal Simplificado

## Visão Geral

O FinanceTrack é uma aplicação web simples e intuitiva para ajudar você a gerenciar suas finanças pessoais. Com ele, você pode registrar suas receitas e despesas, visualizar seu saldo atual e obter insights rápidos sobre a distribuição dos seus gastos através de gráficos. O objetivo é fornecer uma ferramenta acessível para acompanhar sua saúde financeira de forma clara e organizada.

## Funcionalidades Principais

* **Login e Autenticação:** Sistema básico de login para proteger seus dados (credenciais de teste: `teste@email.com` / `senha123`).
* **Adicionar Receitas:** Registre suas fontes de renda, como salário, freelancers, etc., com valor, categoria, data e descrição.
* **Adicionar Despesas:** Acompanhe seus gastos em diversas categorias, como alimentação, transporte, lazer, etc., com valor, categoria, data e descrição.
* **Visualizar Saldo Atual:** Veja um resumo do seu saldo, calculado automaticamente com base nas receitas e despesas registradas.
* **Gráficos:**
    * **Distribuição de Receitas por Categoria:** Gráfico de pizza mostrando a proporção de cada categoria nas suas receitas totais.
    * **Distribuição de Despesas por Categoria:** Gráfico de pizza ilustrando como suas despesas estão distribuídas entre as diferentes categorias.
    * **Evolução do Saldo Mensal (Opcional):** Gráfico de linha mostrando a tendência do seu saldo ao longo do tempo.
* **Filtros por Mês e Ano (Opcional):** Aplique filtros para analisar seus dados financeiros em períodos específicos.
* **Visualização das Últimas Transações:** Uma visão rápida das suas atividades financeiras mais recentes diretamente na página principal.

## Como Usar

1.  **Pré-requisitos:** Certifique-se de ter o Python instalado no seu sistema, juntamente com as bibliotecas Flask, pandas e matplotlib. Você pode instalá-las usando o pip:
    ```bash
    pip install Flask pandas matplotlib
    ```
2.  **Executar a Aplicação:** Navegue até o diretório do projeto no seu terminal (Git Bash, CMD, etc.) e execute o arquivo `main.py`:
    ```bash
    python main.py
    ```
3.  **Acessar no Navegador:** Abra seu navegador da web e acesse o endereço `http://127.0.0.1:5000/`.
4.  **Login:** Utilize as credenciais de teste:
    * **Email:** `teste@email.com`
    * **Senha:** `senha123`
5.  **Navegação:** Use os links na barra de navegação para acessar as diferentes seções do aplicativo.
6.  **Registro de Transações:** Nas páginas "Adicionar Receita" e "Adicionar Despesa", preencha os formulários com os detalhes da transação e clique em "Salvar".
7.  **Visualização:** Consulte seu saldo na página "Saldo Atual" e veja os gráficos na página "Gráficos". Se implementado, use os filtros para analisar períodos específicos. As últimas transações são exibidas na página principal.
8.  **Logout:** Clique em "Sair" para encerrar a sessão.

## Estrutura do Projeto