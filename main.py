from flask import Flask, render_template, request, redirect, url_for, session
import pandas as pd
from datetime import datetime
import io
import base64
import matplotlib.pyplot as plt

app = Flask(__name__)
app.secret_key = 'chave_secreta_para_sessao'  # Não esqueça de uma chave secreta forte!

RECEITAS_CSV = 'receitas.csv'
DESPESAS_CSV = 'despesas.csv'

def carregar_dados(arquivo):
    try:
        return pd.read_csv(arquivo)
    except FileNotFoundError:
        return pd.DataFrame(columns=['Valor', 'Categoria', 'Data', 'Descrição'])

def salvar_dados(df, arquivo):
    df.to_csv(arquivo, index=False)

def adicionar_transacao(arquivo, dados):
    df = carregar_dados(arquivo)
    novo_registro = pd.DataFrame([dados])
    df = pd.concat([df, novo_registro], ignore_index=True)
    salvar_dados(df, arquivo)

def calcular_saldo():
    receitas_df = carregar_dados(RECEITAS_CSV)
    despesas_df = carregar_dados(DESPESAS_CSV)
    total_receitas = receitas_df['Valor'].sum() if not receitas_df.empty else 0
    total_despesas = despesas_df['Valor'].sum() if not despesas_df.empty else 0
    return total_receitas - total_despesas

def gerar_grafico_pizza(arquivo, tipo, mes=None, ano=None):
    df = carregar_dados(arquivo)
    if df.empty:
        return None

    if mes:
        df['Data'] = pd.to_datetime(df['Data'])
        df = df[df['Data'].dt.month == int(mes)]
    if ano:
        df['Data'] = pd.to_datetime(df['Data'])
        df = df[df['Data'].dt.year == int(ano)]

    if df.empty:
        return None

    categoria_valor = df.groupby('Categoria')['Valor'].sum()
    plt.figure(figsize=(8, 8))
    plt.pie(categoria_valor, labels=categoria_valor.index, autopct='%1.1f%%', startangle=140)
    plt.title(f'Distribuição de {tipo} por Categoria')
    img = io.BytesIO()
    plt.savefig(img, format='png')
    img.seek(0)
    plot_url = base64.b64encode(img.getvalue()).decode('utf8')
    plt.close()
    return plot_url

def gerar_grafico_linha_saldo(mes=None, ano=None):
    receitas_df = carregar_dados(RECEITAS_CSV)
    despesas_df = carregar_dados(DESPESAS_CSV)

    if receitas_df.empty and despesas_df.empty:
        return None

    receitas_df['Data'] = pd.to_datetime(receitas_df['Data'])
    despesas_df['Data'] = pd.to_datetime(despesas_df['Data'])

    if mes:
        receitas_df = receitas_df[receitas_df['Data'].dt.month == int(mes)]
        despesas_df = despesas_df[despesas_df['Data'].dt.month == int(mes)]
    if ano:
        receitas_df = receitas_df[receitas_df['Data'].dt.year == int(ano)]
        despesas_df = despesas_df[despesas_df['Data'].dt.year == int(ano)]

    if receitas_df.empty and despesas_df.empty:
        return None

    receitas_df['MesAno'] = receitas_df['Data'].dt.to_period('M')
    despesas_df['MesAno'] = despesas_df['Data'].dt.to_period('M')

    saldo_mensal = pd.DataFrame()

    receitas_mensais = receitas_df.groupby('MesAno')['Valor'].sum().reset_index()
    receitas_mensais['Tipo'] = 'Receita'
    saldo_mensal = pd.concat([saldo_mensal, receitas_mensais])

    despesas_mensais = despesas_df.groupby('MesAno')['Valor'].sum().reset_index()
    despesas_mensais['Valor'] = -despesas_mensais['Valor']
    despesas_mensais['Tipo'] = 'Despesa'
    saldo_mensal = pd.concat([saldo_mensal, despesas_mensais])

    saldo_mensal = saldo_mensal.pivot_table(index='MesAno', columns='Tipo', values='Valor', fill_value=0).reset_index()
    saldo_mensal['Saldo'] = saldo_mensal['Receita'].cumsum() + saldo_mensal['Despesa'].cumsum()

    plt.figure(figsize=(10, 6))
    plt.plot(saldo_mensal['MesAno'].astype(str), saldo_mensal['Saldo'], marker='o', linestyle='-')
    plt.title('Evolução do Saldo Mensal')
    plt.xlabel('Mês/Ano')
    plt.ylabel('Saldo Acumulado')
    plt.grid(True)
    img = io.BytesIO()
    plt.savefig(img, format='png')
    img.seek(0)
    plot_url = base64.b64encode(img.getvalue()).decode('utf8')
    plt.close()
    return plot_url

@app.route('/')
def login_page():
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        # Aqui você colocaria sua lógica de autenticação real
        if email == 'teste@email.com' and password == 'senha123':
            session['logged_in'] = True
            return redirect(url_for('pagina_principal'))
        else:
            return render_template('login.html', error='Email ou senha inválidos')
    return redirect(url_for('login_page'))

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('login_page'))

@app.route('/pagina_principal')
def pagina_principal():
    if 'logged_in' in session:
        saldo = calcular_saldo()
        return render_template('pagina_principal.html', saldo=saldo)
    else:
        return redirect(url_for('login_page'))

@app.route('/adicionar_receita', methods=['GET', 'POST'])
def adicionar_receita():
    if 'logged_in' not in session:
        return redirect(url_for('login_page'))
    if request.method == 'POST':
        valor = float(request.form['valor'])
        categoria = request.form['categoria']
        data = request.form['data']
        descricao = request.form['descricao']
        adicionar_transacao(RECEITAS_CSV, {'Valor': valor, 'Categoria': categoria, 'Data': data, 'Descrição': descricao})
        return redirect(url_for('pagina_principal'))
    return render_template('adicionar_receita.html')

@app.route('/adicionar_despesa', methods=['GET', 'POST'])
def adicionar_despesa():
    if 'logged_in' not in session:
        return redirect(url_for('login_page'))
    if request.method == 'POST':
        valor = float(request.form['valor'])
        categoria = request.form['categoria']
        data = request.form['data']
        descricao = request.form['descricao']
        adicionar_transacao(DESPESAS_CSV, {'Valor': valor, 'Categoria': categoria, 'Data': data, 'Descrição': descricao})
        return redirect(url_for('pagina_principal'))
    return render_template('adicionar_despesa.html')

@app.route('/ver_saldo')
def ver_saldo():
    if 'logged_in' not in session:
        return redirect(url_for('login_page'))
    saldo = calcular_saldo()
    return render_template('ver_saldo.html', saldo=saldo)

@app.route('/gerar_graficos', methods=['GET'])
def gerar_graficos():
    if 'logged_in' not in session:
        return redirect(url_for('login_page'))
    mes = request.args.get('mes')
    ano = request.args.get('ano')
    grafico_receitas = gerar_grafico_pizza(RECEITAS_CSV, 'Receitas', mes, ano)
    grafico_despesas = gerar_grafico_pizza(DESPESAS_CSV, 'Despesas', mes, ano)
    grafico_saldo = gerar_grafico_linha_saldo(mes, ano)
    return render_template('graficos.html', grafico_receitas=grafico_receitas, grafico_despesas=grafico_despesas, grafico_saldo=grafico_saldo, now=datetime)

if __name__ == '__main__':
    app.run(debug=True)