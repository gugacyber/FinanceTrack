# FinanceTrack

Gerenciador financeiro pessoal simples e intuitivo, feito com Flask. Permite registrar receitas e despesas, acompanhar o saldo atual e visualizar a distribuição dos gastos e a evolução do saldo em gráficos.

## Funcionalidades

- **Login:** proteção básica por sessão (credenciais de demonstração: `teste@email.com` / `senha123`).
- **Adicionar receitas e despesas:** valor, categoria, data, descrição e validação dos dados enviados.
- **Saldo atual:** calculado automaticamente a partir dos arquivos CSV.
- **Gráficos:** pizza de receitas/despesas por categoria e linha da evolução mensal do saldo, com filtro opcional por mês e ano.
- **Dados persistentes:** armazenados em `receitas.csv` e `despesas.csv`.

## Stack

- Python 3
- Flask (sessões e templates Jinja2)
- pandas (leitura/escrita dos CSVs e agregações)
- matplotlib (geração dos gráficos em PNG)
- HTML/CSS

## Como rodar localmente

```bash
cd FinanceTrack
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Acesse `http://127.0.0.1:5000/` e faça login com:

- **Email:** `teste@email.com`
- **Senha:** `senha123`

### Configuração opcional (variáveis de ambiente)

| Variável | Descrição | Padrão |
| --- | --- | --- |
| `SECRET_KEY` | Chave de assinatura das sessões (defina em produção) | gerada aleatoriamente |
| `FINANCETRACK_EMAIL` | Email de login | `teste@email.com` |
| `FINANCETRACK_PASSWORD` | Senha de login | `senha123` |
| `FLASK_DEBUG` | Use `1` para ativar o modo debug | desativado |

## Estrutura

```text
FinanceTrack/
├── main.py                 # Rotas, validação, cálculos e gráficos
├── templates/              # Páginas Jinja2 (login, formulários, saldo, gráficos)
├── static/                 # Estilos CSS
├── receitas.csv            # Receitas registradas
├── despesas.csv            # Despesas registradas
├── requirements.txt        # Dependências
└── .gitignore
```

## Próximos passos

- Substituir o login de demonstração por autenticação real com senha criptografada.
- Migrar a persistência de CSV para SQLite ou outro banco de dados.
- Adicionar testes automatizados das rotas e dos cálculos.
- Proteção CSRF nos formulários e página de cadastro de usuário.
- Melhorar a responsividade e a acessibilidade das páginas.
