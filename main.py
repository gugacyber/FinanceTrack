import base64
import io
import math
import os
from datetime import datetime
from secrets import token_hex

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from flask import Flask, redirect, render_template, request, session, url_for

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RECEITAS_CSV = os.path.join(BASE_DIR, "receitas.csv")
DESPESAS_CSV = os.path.join(BASE_DIR, "despesas.csv")
COLUNAS = ["Valor", "Categoria", "Data", "Descrição"]

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or token_hex(32)

DEMO_EMAIL = os.environ.get("FINANCETRACK_EMAIL", "teste@email.com")
DEMO_PASSWORD = os.environ.get("FINANCETRACK_PASSWORD", "senha123")


def carregar_dados(arquivo):
    try:
        return pd.read_csv(arquivo)
    except (FileNotFoundError, pd.errors.EmptyDataError):
        return pd.DataFrame(columns=COLUNAS)


def salvar_dados(df, arquivo):
    df.to_csv(arquivo, index=False)


def adicionar_transacao(arquivo, dados):
    df = carregar_dados(arquivo)
    novo_registro = pd.DataFrame([dados], columns=COLUNAS)
    if df.empty:
        df = novo_registro
    else:
        df = pd.concat([df, novo_registro], ignore_index=True)
    salvar_dados(df, arquivo)


def calcular_saldo():
    receitas_df = carregar_dados(RECEITAS_CSV)
    despesas_df = carregar_dados(DESPESAS_CSV)
    total_receitas = receitas_df["Valor"].sum() if not receitas_df.empty else 0
    total_despesas = despesas_df["Valor"].sum() if not despesas_df.empty else 0
    return total_receitas - total_despesas


def validar_transacao(form):
    """Valida os dados do formulário e retorna (dados, erros)."""
    erros = []

    valor_raw = (form.get("valor") or "").strip()
    valor = None
    try:
        valor = float(valor_raw)
        if not math.isfinite(valor) or valor <= 0:
            erros.append("O valor deve ser um número maior que zero.")
            valor = None
    except ValueError:
        erros.append("Informe um valor numérico válido.")

    categoria = (form.get("categoria") or "").strip()
    if not categoria:
        erros.append("Informe uma categoria.")

    data_raw = (form.get("data") or "").strip()
    data = None
    try:
        data = datetime.strptime(data_raw, "%Y-%m-%d").date().isoformat()
    except ValueError:
        erros.append("Informe uma data válida (AAAA-MM-DD).")

    descricao = (form.get("descricao") or "").strip()

    if erros:
        return None, erros

    return {
        "Valor": valor,
        "Categoria": categoria,
        "Data": data,
        "Descrição": descricao,
    }, []


def _parse_filtro(valor):
    if valor is None or str(valor).strip() == "":
        return None
    try:
        return int(valor)
    except (TypeError, ValueError):
        return None


def gerar_grafico_pizza(arquivo, tipo, mes=None, ano=None):
    df = carregar_dados(arquivo)
    if df.empty:
        return None

    df = df.copy()
    df["Data"] = pd.to_datetime(df["Data"], errors="coerce")
    df = df.dropna(subset=["Data"])

    if mes:
        df = df[df["Data"].dt.month == mes]
    if ano:
        df = df[df["Data"].dt.year == ano]

    if df.empty:
        return None

    categoria_valor = df.groupby("Categoria")["Valor"].sum()
    fig, ax = plt.subplots(figsize=(8, 8))
    ax.pie(
        categoria_valor,
        labels=categoria_valor.index,
        autopct="%1.1f%%",
        startangle=140,
    )
    ax.set_title(f"Distribuição de {tipo} por Categoria")
    img = io.BytesIO()
    fig.savefig(img, format="png")
    plt.close(fig)
    img.seek(0)
    return base64.b64encode(img.getvalue()).decode("utf8")


def gerar_grafico_linha_saldo(mes=None, ano=None):
    receitas_df = carregar_dados(RECEITAS_CSV).copy()
    despesas_df = carregar_dados(DESPESAS_CSV).copy()

    if receitas_df.empty and despesas_df.empty:
        return None

    for df in (receitas_df, despesas_df):
        df["Data"] = pd.to_datetime(df["Data"], errors="coerce")
        df.dropna(subset=["Data"], inplace=True)

    if mes:
        receitas_df = receitas_df[receitas_df["Data"].dt.month == mes]
        despesas_df = despesas_df[despesas_df["Data"].dt.month == mes]
    if ano:
        receitas_df = receitas_df[receitas_df["Data"].dt.year == ano]
        despesas_df = despesas_df[despesas_df["Data"].dt.year == ano]

    if receitas_df.empty and despesas_df.empty:
        return None

    receitas_df["MesAno"] = receitas_df["Data"].dt.to_period("M")
    despesas_df["MesAno"] = despesas_df["Data"].dt.to_period("M")

    receitas_mensais = receitas_df.groupby("MesAno")["Valor"].sum().reset_index()
    receitas_mensais["Tipo"] = "Receita"

    despesas_mensais = despesas_df.groupby("MesAno")["Valor"].sum().reset_index()
    despesas_mensais["Valor"] = -despesas_mensais["Valor"]
    despesas_mensais["Tipo"] = "Despesa"

    partes = []
    if not receitas_mensais.empty:
        partes.append(receitas_mensais)
    if not despesas_mensais.empty:
        partes.append(despesas_mensais)
    if not partes:
        return None

    saldo_mensal = pd.concat(partes, ignore_index=True).pivot_table(
        index="MesAno", columns="Tipo", values="Valor", fill_value=0
    )

    for coluna in ("Receita", "Despesa"):
        if coluna not in saldo_mensal.columns:
            saldo_mensal[coluna] = 0

    saldo_mensal = saldo_mensal.reset_index()
    saldo_mensal["Saldo"] = (
        saldo_mensal["Receita"].cumsum() + saldo_mensal["Despesa"].cumsum()
    )

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(
        saldo_mensal["MesAno"].astype(str),
        saldo_mensal["Saldo"],
        marker="o",
        linestyle="-",
    )
    ax.set_title("Evolução do Saldo Mensal")
    ax.set_xlabel("Mês/Ano")
    ax.set_ylabel("Saldo Acumulado")
    ax.grid(True)
    img = io.BytesIO()
    fig.savefig(img, format="png")
    plt.close(fig)
    img.seek(0)
    return base64.b64encode(img.getvalue()).decode("utf8")


@app.route("/")
def login_page():
    return render_template("login.html")


@app.route("/login", methods=["POST"])
def login():
    email = (request.form.get("email") or "").strip()
    password = request.form.get("password") or ""
    if email == DEMO_EMAIL and password == DEMO_PASSWORD:
        session.clear()
        session["logged_in"] = True
        return redirect(url_for("pagina_principal"))
    return render_template("login.html", error="Email ou senha inválidos"), 401


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login_page"))


@app.route("/pagina_principal")
def pagina_principal():
    if not session.get("logged_in"):
        return redirect(url_for("login_page"))
    saldo = calcular_saldo()
    return render_template("pagina_principal.html", saldo=saldo)


@app.route("/adicionar_receita", methods=["GET", "POST"])
def adicionar_receita():
    if not session.get("logged_in"):
        return redirect(url_for("login_page"))
    if request.method == "POST":
        dados, erros = validar_transacao(request.form)
        if erros:
            return render_template(
                "adicionar_receita.html", error=" ".join(erros)
            ), 400
        adicionar_transacao(RECEITAS_CSV, dados)
        return redirect(url_for("pagina_principal"))
    return render_template("adicionar_receita.html")


@app.route("/adicionar_despesa", methods=["GET", "POST"])
def adicionar_despesa():
    if not session.get("logged_in"):
        return redirect(url_for("login_page"))
    if request.method == "POST":
        dados, erros = validar_transacao(request.form)
        if erros:
            return render_template(
                "adicionar_despesa.html", error=" ".join(erros)
            ), 400
        adicionar_transacao(DESPESAS_CSV, dados)
        return redirect(url_for("pagina_principal"))
    return render_template("adicionar_despesa.html")


@app.route("/ver_saldo")
def ver_saldo():
    if not session.get("logged_in"):
        return redirect(url_for("login_page"))
    saldo = calcular_saldo()
    return render_template("ver_saldo.html", saldo=saldo)


@app.route("/gerar_graficos", methods=["GET"])
def gerar_graficos():
    if not session.get("logged_in"):
        return redirect(url_for("login_page"))
    mes = _parse_filtro(request.args.get("mes"))
    ano = _parse_filtro(request.args.get("ano"))
    grafico_receitas = gerar_grafico_pizza(RECEITAS_CSV, "Receitas", mes, ano)
    grafico_despesas = gerar_grafico_pizza(DESPESAS_CSV, "Despesas", mes, ano)
    grafico_saldo = gerar_grafico_linha_saldo(mes, ano)
    return render_template(
        "graficos.html",
        grafico_receitas=grafico_receitas,
        grafico_despesas=grafico_despesas,
        grafico_saldo=grafico_saldo,
        now=datetime,
    )


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
