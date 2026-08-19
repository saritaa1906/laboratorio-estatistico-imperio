"""Fontes pública e privada. Dados pessoais nunca são salvos no repositório."""

from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
from urllib.request import urlopen
import os
import re
import unicodedata
from difflib import SequenceMatcher
import pandas as pd

UCI_URL = "https://archive.ics.uci.edu/static/public/222/bank+marketing.zip"
COLUNAS_SENSIVEIS = {"telefone", "nomeCliente", "cpfCnpj", "historico", "camposCRM"}


def carregar_uci():
    with urlopen(UCI_URL, timeout=30) as resposta:
        conteudo = resposta.read()
    # O pacote oficial contém outro ZIP; abrimos ambos sem gravar arquivos locais.
    with ZipFile(BytesIO(conteudo)) as pacote:
        with pacote.open("bank.zip") as zip_interno:
            with ZipFile(BytesIO(zip_interno.read())) as arquivo:
                caminho = next(nome for nome in arquivo.namelist() if nome.endswith("bank-full.csv"))
                with arquivo.open(caminho) as csv:
                    return pd.read_csv(csv, sep=";")


def pasta_argus_configurada():
    valor = os.getenv("ARGUS_REPORTS_DIR", "").strip()
    return Path(valor) if valor else None


def carregar_argus(pasta=None):
    pasta = Path(pasta or pasta_argus_configurada() or "")
    if not pasta.is_dir():
        raise FileNotFoundError("Configure ARGUS_REPORTS_DIR com a pasta dos relatórios.")
    quadros = []
    for caminho in sorted(pasta.glob("*.xlsx")):
        df = pd.read_excel(caminho, sheet_name="04 Base da API")
        df = df.drop(columns=[c for c in COLUNAS_SENSIVEIS if c in df.columns], errors="ignore")
        df["arquivo_origem"] = caminho.name
        regiao = re.search(r"Argus - ([A-Z]{2})\b", caminho.name)
        df["regiao"] = regiao.group(1) if regiao else "Não identificada"
        quadros.append(df)
    if not quadros:
        raise FileNotFoundError("Nenhum arquivo .xlsx foi encontrado.")
    dados = pd.concat(quadros, ignore_index=True)
    if "idLigacao" in dados:
        dados = dados.drop_duplicates("idLigacao", keep="last")
    if "dataHoraLigacao" in dados:
        data = pd.to_datetime(dados["dataHoraLigacao"], errors="coerce", format="ISO8601")
        dados["hora_ligacao"] = data.dt.hour
        dados["dia_do_mes"] = data.dt.day
        dados["dia_semana"] = data.dt.day_name()
    return dados


def _normalizar_nome(valor):
    texto = re.sub(r"^\s*\d+\s*-\s*", "", str(valor))
    texto = texto.replace("�", "")
    texto = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()
    return " ".join(re.findall(r"[a-z]+", texto))


def _valor_brl(valor):
    texto = str(valor)
    if texto.strip() in {"", "-", "nan"}:
        return 0.0
    parte = re.search(r"R\$\s*([\d.]+,\d{2})", texto)
    return float(parte.group(1).replace(".", "").replace(",", ".")) if parte else 0.0


def carregar_vendas_academicas(arquivo):
    """Lê o relatório HTML disfarçado de XLS e devolve produção mensal."""
    dados = pd.read_html(arquivo)[0].copy()
    dados = dados[~dados["Vendedor"].astype(str).str.contains("Total Per", case=False, na=False)]
    meses = [c for c in dados.columns if re.fullmatch(r"\d{1,2}/\d{4}", str(c))]
    for coluna in meses + (["Total"] if "Total" in dados else []):
        dados[coluna] = dados[coluna].map(_valor_brl)
    dados["vendedor_normalizado"] = dados["Vendedor"].map(_normalizar_nome)
    return dados


def relacionar_vendas_argus(argus, vendas, mes=8, ano=2026):
    """Relaciona produção e chamadas de modo agregado por operador e mês."""
    base = argus.copy()
    datas = pd.to_datetime(base["dataHoraLigacao"], errors="coerce", format="ISO8601")
    base = base[(datas.dt.month == mes) & (datas.dt.year == ano)]
    chamadas = base.groupby("usuarioOperador", dropna=False).agg(
        ligacoes=("idLigacao", "count"),
        tempo_total_segundos=("tempoSegundos", "sum"),
        tempo_medio_segundos=("tempoSegundos", "mean"),
    ).reset_index()
    chamadas = chamadas[chamadas["usuarioOperador"].astype(str).str.upper() != "DISCADOR"]
    operadores = {_normalizar_nome(v): v for v in chamadas["usuarioOperador"]}

    def melhor_operador(nome):
        tokens_nome = set(nome.split())
        candidatos = []
        for normalizado, original in operadores.items():
            tokens_op = set(normalizado.split())
            cobertura = len(tokens_nome & tokens_op) / max(1, len(tokens_op))
            similaridade = SequenceMatcher(None, nome, normalizado).ratio()
            candidatos.append((max(cobertura, similaridade), original))
        melhor = max(candidatos, default=(0, None))
        return melhor[1] if melhor[0] >= 0.72 else None

    coluna_mes = f"{mes}/{ano}"
    producao = vendas[["Vendedor", "vendedor_normalizado", coluna_mes]].copy()
    producao["usuarioOperador"] = producao["vendedor_normalizado"].map(melhor_operador)
    resultado = producao.merge(chamadas, on="usuarioOperador", how="left")
    resultado = resultado.rename(columns={coluna_mes: "producao_reais"})
    resultado["producao_por_ligacao"] = resultado["producao_reais"] / resultado["ligacoes"]
    return resultado
