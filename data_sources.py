"""Fontes pública e privada. Dados pessoais nunca são salvos no repositório."""

from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
from urllib.request import urlopen
from functools import lru_cache
import os
import re
import sqlite3
import unicodedata
from difflib import SequenceMatcher
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd

UCI_URL = "https://archive.ics.uci.edu/static/public/222/bank+marketing.zip"
COLUNAS_SENSIVEIS = {"telefone", "nomeCliente", "cpfCnpj", "historico", "camposCRM"}
COLUNAS_CACHE = ["idLigacao", "dataHoraLigacao", "resultadoLigacao", "tempoSegundos", "usuarioOperador"]


def _converter_data_argus(serie):
    """Converte tanto ISO com fuso quanto números seriais do Excel."""
    resultado = pd.Series(pd.NaT, index=serie.index, dtype="datetime64[ns]")
    numeros = pd.to_numeric(serie, errors="coerce")
    mascara_numerica = numeros.notna()
    if mascara_numerica.any():
        resultado.loc[mascara_numerica] = pd.to_datetime(
            numeros.loc[mascara_numerica], unit="D", origin="1899-12-30", errors="coerce"
        )
    mascara_texto = ~mascara_numerica & serie.notna()
    if mascara_texto.any():
        textos = serie.loc[mascara_texto].astype(str)
        mascara_iso = textos.str.match(r"^\d{4}-\d{2}-\d{2}")
        if mascara_iso.any():
            datas_utc = pd.to_datetime(textos.loc[mascara_iso], errors="coerce", format="ISO8601", utc=True)
            resultado.loc[datas_utc.index] = datas_utc.dt.tz_convert("America/Sao_Paulo").dt.tz_localize(None)
        if (~mascara_iso).any():
            outros = pd.to_datetime(textos.loc[~mascara_iso], errors="coerce", format="mixed", dayfirst=True)
            resultado.loc[outros.index] = outros
    return resultado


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


@lru_cache(maxsize=256)
def _carregar_arquivo_argus(caminho_texto, tamanho, modificado_ns):
    """Lê um arquivo apenas quando caminho, tamanho ou data de modificação mudam."""
    caminho = Path(caminho_texto)
    # O motor Calamine (Rust) reduz bastante o tempo de leitura dos relatórios
    # históricos. Mantemos o fallback para ambientes antigos.
    try:
        excel = pd.ExcelFile(caminho, engine="calamine")
    except ImportError:
        excel = pd.ExcelFile(caminho)
    abas = [nome for nome in excel.sheet_names if nome == "04 Base da API" or nome.startswith("04 Base API")]
    if not abas:
        raise ValueError("Nenhuma aba de dados da API foi encontrada.")
    partes = [pd.read_excel(excel, sheet_name=aba) for aba in abas]
    df = pd.concat(partes, ignore_index=True)
    df = df.drop(columns=[c for c in COLUNAS_SENSIVEIS if c in df.columns], errors="ignore")
    df["arquivo_origem"] = caminho.name
    regiao = re.search(r"Argus - ([A-Z]{2})\b", caminho.name)
    df["regiao"] = regiao.group(1) if regiao else "Não identificada"
    return df


def carregar_argus(pasta=None):
    pasta = Path(pasta or pasta_argus_configurada() or "")
    if not pasta.is_dir():
        raise FileNotFoundError("Configure ARGUS_REPORTS_DIR com a pasta dos relatórios.")
    quadros = []
    erros = []
    for caminho in sorted(pasta.glob("*.xlsx")):
        try:
            estado = caminho.stat()
            quadros.append(_carregar_arquivo_argus(str(caminho), estado.st_size, estado.st_mtime_ns))
        except Exception as erro:
            erros.append(f"{caminho.name}: {erro}")
    if not quadros:
        raise FileNotFoundError("Nenhum arquivo .xlsx foi encontrado.")
    dados = pd.concat(quadros, ignore_index=True)
    if "idLigacao" in dados:
        dados = dados.drop_duplicates("idLigacao", keep="last")
    if "dataHoraLigacao" in dados:
        local = _converter_data_argus(dados["dataHoraLigacao"])
        dados["data_ligacao"] = local
        dados["mes_referencia"] = local.dt.to_period("M").astype(str)
        dados["hora_ligacao"] = local.dt.hour
        dados["dia_do_mes"] = local.dt.day
        dados["dia_semana"] = local.dt.day_name()
    dados.attrs["erros_leitura"] = erros
    return dados


def carregar_resumo_argus(pasta=None):
    """Atualiza um SQLite privado incremental e devolve dados agregados."""
    pasta = Path(pasta or pasta_argus_configurada() or "")
    if not pasta.is_dir():
        raise FileNotFoundError("Configure ARGUS_REPORTS_DIR com a pasta dos relatórios.")
    pasta_cache = pasta / ".laboratorio_cache"
    pasta_cache.mkdir(exist_ok=True)
    banco = pasta_cache / "argus_operacional_v5.db"
    conexao = sqlite3.connect(banco)
    conexao.execute("PRAGMA journal_mode=WAL")
    conexao.execute("""CREATE TABLE IF NOT EXISTS arquivos (
        nome TEXT PRIMARY KEY, tamanho INTEGER, modificado_ns INTEGER, status TEXT, mensagem TEXT
    )""")
    conexao.execute("""CREATE TABLE IF NOT EXISTS ligacoes (
        idLigacao INTEGER, data_ligacao TEXT, usuarioOperador TEXT,
        resultadoLigacao TEXT, tempoSegundos REAL, regiao TEXT, arquivo_origem TEXT
        , PRIMARY KEY (idLigacao, data_ligacao)
    )""")
    conhecidos = {linha[0]: (linha[1], linha[2]) for linha in conexao.execute("SELECT nome, tamanho, modificado_ns FROM arquivos WHERE status='ok'")}
    processados, erros, pendentes = 0, [], []
    for caminho in sorted(pasta.glob("*.xlsx")):
        estado = caminho.stat()
        if conhecidos.get(caminho.name) == (estado.st_size, estado.st_mtime_ns):
            continue
        pendentes.append((caminho, estado.st_size, estado.st_mtime_ns))

    def preparar(item):
        caminho, tamanho, modificado_ns = item
        bruto = _carregar_arquivo_argus(str(caminho), tamanho, modificado_ns)
        faltantes = [c for c in COLUNAS_CACHE if c not in bruto.columns]
        if faltantes:
            raise ValueError(f"Colunas ausentes: {', '.join(faltantes)}")
        parte = bruto[COLUNAS_CACHE + ["regiao", "arquivo_origem"]].copy()
        datas = _converter_data_argus(parte["dataHoraLigacao"])
        parte["data_ligacao"] = datas
        parte = parte.dropna(subset=["idLigacao", "data_ligacao"])
        parte["data_ligacao"] = parte["data_ligacao"].astype(str)
        parte = parte[["idLigacao", "data_ligacao", "usuarioOperador", "resultadoLigacao", "tempoSegundos", "regiao", "arquivo_origem"]]
        return caminho, tamanho, modificado_ns, parte

    trabalhadores = min(4, max(1, len(pendentes)))
    with ThreadPoolExecutor(max_workers=trabalhadores) as executor:
      futuros = {executor.submit(preparar, item): item for item in pendentes}
      for futuro in as_completed(futuros):
        caminho, tamanho, modificado_ns = futuros[futuro]
        try:
            caminho, tamanho, modificado_ns, parte = futuro.result()
            parte.to_sql("novas_ligacoes", conexao, if_exists="replace", index=False, chunksize=5000)
            conexao.execute("""INSERT OR IGNORE INTO ligacoes
                (idLigacao, data_ligacao, usuarioOperador, resultadoLigacao, tempoSegundos, regiao, arquivo_origem)
                SELECT idLigacao, data_ligacao, usuarioOperador, resultadoLigacao, tempoSegundos, regiao, arquivo_origem
                FROM novas_ligacoes""")
            conexao.execute("INSERT OR REPLACE INTO arquivos VALUES (?, ?, ?, 'ok', '')", (caminho.name, tamanho, modificado_ns))
            conexao.commit()
            processados += 1
        except Exception as erro:
            mensagem = str(erro)
            erros.append(f"{caminho.name}: {mensagem}")
            conexao.execute("INSERT OR REPLACE INTO arquivos VALUES (?, ?, ?, 'erro', ?)", (caminho.name, tamanho, modificado_ns, mensagem))
            conexao.commit()
    resumo = pd.read_sql_query("""SELECT
        substr(data_ligacao, 1, 10) AS data_ligacao,
        usuarioOperador, resultadoLigacao, regiao,
        COUNT(*) AS ligacoes,
        SUM(COALESCE(tempoSegundos, 0)) AS tempo_total_segundos
        FROM ligacoes
        GROUP BY substr(data_ligacao, 1, 10), usuarioOperador, resultadoLigacao, regiao
        ORDER BY data_ligacao""", conexao)
    total_registros = conexao.execute("SELECT COUNT(*) FROM ligacoes").fetchone()[0]
    conexao.close()
    resumo["data_ligacao"] = pd.to_datetime(resumo["data_ligacao"], errors="coerce")
    resumo["mes_referencia"] = resumo["data_ligacao"].dt.to_period("M").astype(str)
    resumo.attrs.update({"erros_leitura": erros, "arquivos_processados": processados, "total_registros": total_registros, "banco_privado": str(banco)})
    return resumo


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
    if "ligacoes" in base.columns:
        datas = pd.to_datetime(base["data_ligacao"], errors="coerce")
        base = base[(datas.dt.month == mes) & (datas.dt.year == ano)]
        chamadas = base.groupby("usuarioOperador", dropna=False).agg(
            ligacoes=("ligacoes", "sum"),
            tempo_total_segundos=("tempo_total_segundos", "sum"),
        ).reset_index()
        chamadas["tempo_medio_segundos"] = chamadas["tempo_total_segundos"] / chamadas["ligacoes"]
    else:
        datas = _converter_data_argus(base["dataHoraLigacao"])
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
