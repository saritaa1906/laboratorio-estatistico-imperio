from pathlib import Path
from math import ceil, log2
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from scipy.stats import norm, expon

import minhastats as ms
from data_sources import (carregar_argus, carregar_resumo_argus, carregar_uci, carregar_vendas_academicas,
                          relacionar_vendas_argus, pasta_argus_configurada)

st.set_page_config(page_title="Laboratório Estatístico | Grupo Império", page_icon="📊", layout="wide")
st.markdown("""
<style>
.stApp { background: #0b0b0b; color: #f7f7f7; }
[data-testid="stSidebar"] { background: #050505; border-right: 1px solid #D4AF37; }
h1, h2, h3 { color: #D4AF37 !important; }
[data-testid="stMetric"] { background:#151515; border:1px solid #6f5b1c; padding:16px; border-radius:10px; }
.stButton > button { background:#D4AF37; color:#050505; border:0; font-weight:700; }
.stTabs [data-baseweb="tab-list"] { gap:8px; }
.stTabs [data-baseweb="tab"] { background:#151515; border-radius:8px 8px 0 0; }
</style>
""", unsafe_allow_html=True)
logo = Path("assets/logo-leao.png")
if logo.exists():
    st.sidebar.image(str(logo), width="stretch")
st.title("📊 Laboratório Estatístico — Grupo Império")
st.caption("Equipe TI Império · Sara Martins Oliveira de Sousa · RA 72650204")

@st.cache_data(ttl=300, show_spinner="Atualizando os dados...")
def obter_dados(fonte):
    return carregar_uci() if fonte == "Dataset público UCI" else carregar_resumo_argus()

fontes = ["Dataset público UCI"]
if pasta_argus_configurada(): fontes.append("Relatórios privados Argus")
fonte = st.sidebar.selectbox("Fonte de dados", fontes)
if st.sidebar.button("Atualizar agora"):
    st.cache_data.clear(); st.rerun()

try:
    df = obter_dados(fonte)
except Exception as erro:
    st.error(f"Não foi possível carregar os dados: {erro}"); st.stop()

numericas = [c for c in df.select_dtypes(include="number").columns if not c.lower().startswith("id")]
categoricas = list(df.select_dtypes(exclude="number").columns)
total_exibido = df.attrs.get("total_registros", len(df))
st.sidebar.metric("Registros", f"{total_exibido:,}".replace(",", "."))
st.sidebar.caption("Atualização automática a cada 5 minutos; botão para atualização imediata.")

if fonte == "Relatórios privados Argus":
    inicio, operacional = st.tabs(["Dados", "Painel operacional"])
    descritiva = simulacoes = distribuicoes = regressao = descobertas = None
else:
    inicio, descritiva, simulacoes, distribuicoes, regressao, descobertas = st.tabs([
        "Dados", "Descritiva", "Simulações", "Distribuições", "Regressão", "Descobertas"
    ])
    operacional = None

with inicio:
    st.subheader("Visão geral")
    a, b, c = st.columns(3)
    a.metric("Registros", total_exibido); b.metric("Variáveis numéricas", len(numericas)); c.metric("Variáveis categóricas", len(categoricas))
    st.dataframe(df.drop(columns=["arquivo_origem"], errors="ignore").head(100), width="stretch")
    st.info("Na entrega acadêmica é utilizada a base pública Bank Marketing da UCI. A fonte Argus permanece privada.")

if operacional is not None:
    with operacional:
        st.subheader("Operação de ligações — atualização automática")
        datas_validas = df["data_ligacao"].dropna()
        inicio_padrao, fim_padrao = datas_validas.min().date(), datas_validas.max().date()
        periodo = st.date_input("Período analisado", value=(inicio_padrao, fim_padrao), min_value=inicio_padrao, max_value=fim_padrao)
        if isinstance(periodo, (tuple, list)) and len(periodo) == 2:
            inicio, fim = pd.Timestamp(periodo[0]), pd.Timestamp(periodo[1]) + pd.Timedelta(days=1)
            operacao = df[(df["data_ligacao"] >= inicio) & (df["data_ligacao"] < fim)]
        else:
            operacao = df
        humanas = operacao[operacao["usuarioOperador"].astype(str).str.upper() != "DISCADOR"]
        total_ligacoes = int(operacao["ligacoes"].sum())
        total_humanas = int(humanas["ligacoes"].sum())
        duracao_media = humanas["tempo_total_segundos"].sum() / total_humanas if total_humanas else 0
        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Total de ligações", f"{total_ligacoes:,}".replace(",", "."))
        c2.metric("Ligações humanas", f"{total_humanas:,}".replace(",", "."))
        c3.metric("Operadores", humanas["usuarioOperador"].nunique())
        c4.metric("Duração média", f"{duracao_media:.0f} s")
        c5.metric("Regiões", operacao["regiao"].nunique())

        mensal_total = operacao.groupby("mes_referencia")["ligacoes"].sum().rename("total").reset_index()
        mensal_humanas = humanas.groupby("mes_referencia")["ligacoes"].sum().rename("humanas").reset_index()
        mensal = mensal_total.merge(mensal_humanas, on="mes_referencia", how="left").fillna(0)
        mensal_longo = mensal.melt(id_vars="mes_referencia", value_vars=["total", "humanas"], var_name="tipo", value_name="ligacoes")
        st.plotly_chart(px.line(mensal_longo, x="mes_referencia", y="ligacoes", color="tipo", markers=True, title="Evolução mensal das ligações", color_discrete_map={"total":"#D4AF37", "humanas":"#F7F7F7"}), width="stretch")

        ranking = humanas.groupby("usuarioOperador").agg(ligacoes=("ligacoes", "sum"), tempo_total=("tempo_total_segundos", "sum")).reset_index()
        ranking["duracao_media"] = ranking["tempo_total"] / ranking["ligacoes"]
        ranking = ranking.sort_values("ligacoes", ascending=False)
        esquerda, direita = st.columns(2)
        esquerda.plotly_chart(px.bar(ranking.head(20), x="usuarioOperador", y="ligacoes", title="20 operadores com mais ligações humanas", color_discrete_sequence=["#D4AF37"]), width="stretch")
        regiao = operacao.groupby("regiao")["ligacoes"].sum().reset_index().sort_values("ligacoes", ascending=False)
        direita.plotly_chart(px.bar(regiao, x="regiao", y="ligacoes", title="Ligações por região", color_discrete_sequence=["#D4AF37"]), width="stretch")
        resultado = humanas.assign(resultado=humanas["resultadoLigacao"].fillna("Não informado")).groupby("resultado")["ligacoes"].sum().nlargest(12).reset_index()
        st.plotly_chart(px.bar(resultado, x="ligacoes", y="resultado", orientation="h", title="Principais resultados das ligações", color_discrete_sequence=["#D4AF37"]), width="stretch")
        erros = df.attrs.get("erros_leitura", [])
        if erros:
            st.warning(f"{len(erros)} arquivo(s) não puderam ser lidos. Consulte o administrador do painel.")
        st.caption("Este painel não usa a planilha manual de vendas. Ele é atualizado somente pelos novos relatórios Argus encontrados na pasta configurada.")

if fonte == "Relatórios privados Argus":
    st.stop()

with descritiva:
    tipo = st.radio("Tipo de variável", ["Numérica", "Categórica"], horizontal=True)
    if tipo == "Numérica" and numericas:
        col = st.selectbox("Variável", numericas, key="desc_num")
        valores = df[col].dropna().astype(float).tolist()
        q1, q2, q3 = ms.quartis(valores); iqr = q3-q1
        limite_i, limite_s = q1-1.5*iqr, q3+1.5*iqr
        modas = ms.moda(valores)
        tabela = pd.DataFrame({"Medida":["Média","Mediana","Moda","Amplitude","Variância amostral","Desvio-padrão amostral","Q1","Q3","CV (%)"],
          "Valor":[ms.media(valores),ms.mediana(valores),modas[0],ms.amplitude(valores),ms.variancia(valores),ms.desvio_padrao(valores),q1,q3,ms.coeficiente_variacao(valores)]})
        amostra_grafico = df[[col]].dropna().sample(min(50000, len(valores)), random_state=42)
        l, r = st.columns(2); l.dataframe(tabela, hide_index=True, width="stretch")
        l.plotly_chart(px.histogram(amostra_grafico, x=col, nbins=30, title="Histograma"), width="stretch")
        r.plotly_chart(px.box(amostra_grafico, y=col, title="Boxplot"), width="stretch")
        outliers = sum(v < limite_i or v > limite_s for v in valores)
        assimetria = "à direita" if ms.media(valores) > ms.mediana(valores) else "à esquerda" if ms.media(valores) < ms.mediana(valores) else "aproximadamente simétrica"
        st.write(f"Foram detectados **{outliers} outliers** pela regra do IQR. A relação entre média e mediana sugere distribuição **{assimetria}**.")
        numero_classes = max(1, ceil(1 + log2(len(valores))))
        classes = pd.cut(pd.Series(valores), bins=numero_classes).value_counts(sort=False)
        st.dataframe(pd.DataFrame({"Classe":classes.index.astype(str),"Frequência":classes.values,"Frequência relativa (%)":classes.values/len(valores)*100}), hide_index=True)
    elif categoricas:
        col = st.selectbox("Variável", categoricas, key="desc_cat")
        freq = df[col].fillna("Ausente").astype(str).value_counts().reset_index()
        freq.columns = ["Categoria", "Frequência"]
        freq["Frequência relativa (%)"] = freq["Frequência"] / freq["Frequência"].sum() * 100
        st.dataframe(freq, hide_index=True)
        grafico_cat = freq.head(20)
        a, b = st.columns(2)
        a.plotly_chart(px.bar(grafico_cat, x="Categoria", y="Frequência", title="Frequência por categoria"), width="stretch")
        if len(freq) <= 10:
            b.plotly_chart(px.pie(freq, names="Categoria", values="Frequência", title="Participação relativa"), width="stretch")
        else:
            b.info("O gráfico de pizza é omitido quando há mais de 10 categorias para preservar a legibilidade.")

with simulacoes:
    st.subheader("Lei dos Grandes Números")
    n = st.slider("Número de lançamentos", 100, 10000, 2000, 100)
    repeticoes_lgn = st.slider("Número de experimentos", 1, 20, 5)
    semente = st.number_input("Semente aleatória", min_value=0, value=42, step=1)
    rng = np.random.default_rng(int(semente)); fig = go.Figure()
    for indice in range(repeticoes_lgn):
        moedas = rng.integers(0, 2, n)
        acumulada = np.cumsum(moedas) / np.arange(1, n+1)
        fig.add_scatter(y=acumulada, name=f"Experimento {indice + 1}", opacity=.65)
    fig.add_scatter(y=[.5]*n, name="Probabilidade teórica", line={"color":"#D4AF37", "width":3})
    st.plotly_chart(fig, width="stretch")
    st.write("À medida que o número de lançamentos aumenta, as frequências relativas tendem a se aproximar da probabilidade teórica de 0,5.")
    st.subheader("Teorema Central do Limite")
    col = st.selectbox("Variável do dataset", numericas, key="tcl")
    tamanho = st.slider("Tamanho da amostra", 2, 200, 30); repeticoes = st.slider("Número de amostras", 100, 5000, 1000, 100)
    base = df[col].dropna().astype(float).to_numpy(); medias=[]
    for _ in range(repeticoes): medias.append(ms.media(rng.choice(base, tamanho, replace=True).tolist()))
    media_medias = ms.media(medias); desvio_medias = ms.desvio_padrao(medias, amostral=False)
    eixo = np.linspace(min(medias), max(medias), 250)
    fig_tcl = go.Figure()
    fig_tcl.add_histogram(x=medias, nbinsx=35, histnorm="probability density", name="Médias amostrais")
    fig_tcl.add_scatter(x=eixo, y=norm.pdf(eixo, media_medias, desvio_medias), name="Normal de referência", line={"color":"#D4AF37"})
    st.plotly_chart(fig_tcl, width="stretch")
    st.write(f"Média original: **{ms.media(base):.3f}** · Média das médias: **{media_medias:.3f}** · Desvio das médias: **{desvio_medias:.3f}**")
    st.write("Ao aumentar o tamanho da amostra, a distribuição das médias tende a ficar mais concentrada e próxima da forma Normal prevista pelo TCL.")

with distribuicoes:
    col = st.selectbox("Variável contínua", numericas, key="dist")
    dados = df[col].dropna().astype(float).to_numpy(); positivos = dados[dados >= 0]
    x = np.linspace(float(np.min(dados)), float(np.percentile(dados, 99)), 300)
    mu, sigma = ms.media(dados), ms.desvio_padrao(dados, amostral=False)
    dados_grafico = np.random.default_rng(42).choice(dados, min(50000, len(dados)), replace=False)
    fig = go.Figure(); fig.add_histogram(x=dados_grafico, histnorm="probability density", nbinsx=40, name="Dados", opacity=.55)
    fig.add_scatter(x=x, y=norm.pdf(x, mu, sigma), name=f"Normal (μ={mu:.2f}, σ={sigma:.2f})")
    if len(positivos):
        escala = ms.media(positivos); fig.add_scatter(x=x[x>=0], y=expon.pdf(x[x>=0], scale=escala), name=f"Exponencial (escala={escala:.2f})")
    st.plotly_chart(fig, width="stretch")
    ordenados = np.sort(dados_grafico)
    ecdf_superior = np.arange(1, len(ordenados) + 1) / len(ordenados)
    ecdf_inferior = np.arange(0, len(ordenados)) / len(ordenados)
    cdf_normal = norm.cdf(ordenados, mu, sigma)
    d_normal = max(np.max(ecdf_superior - cdf_normal), np.max(cdf_normal - ecdf_inferior))
    texto_ajuste = f"Distância KS descritiva da Normal: **{d_normal:.3f}**."
    if len(positivos) == len(dados):
        cdf_exp = expon.cdf(ordenados, scale=ms.media(positivos))
        d_exp = max(np.max(ecdf_superior - cdf_exp), np.max(cdf_exp - ecdf_inferior))
        texto_ajuste += f" Distância da Exponencial: **{d_exp:.3f}**. Neste comparativo, a menor distância indica maior proximidade empírica."
    st.write(texto_ajuste)
    st.caption("As distâncias são descritivas porque os parâmetros foram estimados na própria amostra; não constituem, isoladamente, prova de ajuste perfeito.")

with regressao:
    xcol = st.selectbox("Variável X", numericas, key="rx"); ycol = st.selectbox("Variável Y", numericas, index=min(1,len(numericas)-1), key="ry")
    pares = df[[xcol,ycol]].dropna(); xs, ys = pares[xcol].astype(float).tolist(), pares[ycol].astype(float).tolist()
    try:
        intercepto, inclinacao, r2 = ms.regressao_linear(xs,ys); correlacao=ms.correlacao_pearson(xs,ys)
        pares_grafico = pares.sample(min(10000, len(pares)), random_state=42)
        fig=px.scatter(pares_grafico,x=xcol,y=ycol,opacity=.35); linha_x=[min(xs),max(xs)]; fig.add_scatter(x=linha_x,y=[intercepto+inclinacao*v for v in linha_x],name="Reta")
        st.plotly_chart(fig,width="stretch"); st.write(f"**ŷ = {intercepto:.4f} + {inclinacao:.4f}x** · Pearson: **{correlacao:.4f}** · R²: **{r2:.4f}**")
        intensidade = "forte" if abs(correlacao) >= .7 else "moderada" if abs(correlacao) >= .4 else "fraca"
        sentido = "positiva" if inclinacao > 0 else "negativa" if inclinacao < 0 else "nula"
        st.write(f"A inclinação indica que, para cada unidade adicional de **{xcol}**, a estimativa de **{ycol}** varia {inclinacao:.4f} unidade(s). A associação linear é **{intensidade} e {sentido}**; o modelo explica aproximadamente **{r2 * 100:.1f}%** da variação observada em Y.")
        entrada=st.number_input("Digite X para prever Y",value=float(ms.media(xs))); st.metric("Predição de Ŷ",f"{intercepto+inclinacao*entrada:.4f}")
        st.warning("Correlação não implica causalidade. A predição é uma estimativa descritiva dentro do contexto observado.")
    except ValueError as erro: st.warning(str(erro))

with descobertas:
    st.subheader("Três descobertas do relatório")
    if fonte == "Dataset público UCI":
        positivos = df[df["y"] == "yes"]
        negativos = df[df["y"] == "no"]
        taxa = len(positivos) / len(df) * 100
        st.markdown(f"**1. Apenas {taxa:.2f}% das campanhas terminaram em adesão.** O desfecho é desequilibrado, então a quantidade absoluta de recusas deve ser interpretada junto com a taxa.")
        desfechos = df["y"].value_counts().rename_axis("adesao").reset_index(name="registros")
        st.plotly_chart(px.bar(desfechos, x="adesao", y="registros", color_discrete_sequence=["#D4AF37"]), width="stretch")

        duracao_sim = ms.media(positivos["duration"])
        duracao_nao = ms.media(negativos["duration"])
        st.markdown(f"**2. Ligações com adesão duraram, em média, {duracao_sim:.1f} segundos; sem adesão, {duracao_nao:.1f} segundos.** A associação não prova que prolongar artificialmente uma chamada causará adesão.")
        medias_duracao = pd.DataFrame({"adesao": ["yes", "no"], "duracao_media": [duracao_sim, duracao_nao]})
        st.plotly_chart(px.bar(medias_duracao, x="adesao", y="duracao_media", color_discrete_sequence=["#D4AF37"]), width="stretch")

        canais = []
        for canal, grupo in df.groupby("contact"):
            canais.append({"canal": canal, "taxa_adesao": sum(grupo["y"] == "yes") / len(grupo) * 100})
        taxas_canal = pd.DataFrame(canais).sort_values("taxa_adesao", ascending=False)
        melhor = taxas_canal.iloc[0]
        pior = taxas_canal.iloc[-1]
        st.markdown(f"**3. O canal {melhor['canal']} apresentou {melhor['taxa_adesao']:.2f}% de adesão, contra {pior['taxa_adesao']:.2f}% em {pior['canal']}.** A diferença pode refletir seleção de público e disponibilidade de contato, não apenas o canal.")
        st.plotly_chart(px.bar(taxas_canal, x="canal", y="taxa_adesao", color_discrete_sequence=["#D4AF37"]), width="stretch")
    else:
        st.info("No modo empresarial, use o Painel operacional para acompanhar ligações, operadores, regiões e resultados.")
    if fonte == "Dataset público UCI" and pasta_argus_configurada():
        st.divider()
        st.subheader("Estudo complementar: produção × ligações")
        st.caption("Uso acadêmico local. O arquivo de vendas não é usado no painel empresarial nem publicado no repositório.")
        venda = st.file_uploader("Selecione o relatório mensal de vendedores (.xls)", type=["xls", "html"])
        if venda:
            try:
                vendas = carregar_vendas_academicas(venda)
                relacao = relacionar_vendas_argus(carregar_resumo_argus(), vendas)
                st.dataframe(relacao.drop(columns=["vendedor_normalizado"], errors="ignore"), width="stretch", hide_index=True)
                validos = relacao.dropna(subset=["ligacoes", "producao_reais"])
                if len(validos) >= 2:
                    r = ms.correlacao_pearson(validos["ligacoes"], validos["producao_reais"])
                    st.plotly_chart(px.scatter(validos, x="ligacoes", y="producao_reais", hover_name="usuarioOperador", size="producao_por_ligacao", color_discrete_sequence=["#D4AF37"]), width="stretch")
                    st.write(f"Correlação descritiva entre ligações e produção no recorte disponível: **{r:.3f}**.")
                st.warning("Os períodos não são perfeitamente equivalentes e não existe identificador de venda por ligação. A análise é agregada e não demonstra causalidade ou conversão individual.")
            except Exception as erro:
                st.error(f"Não foi possível analisar o relatório: {erro}")

