# Relatório — Laboratório Estatístico do Grupo Império

## 1. Identificação

- Grupo: Equipe TI Império
- Integrante: Sara Martins Oliveira de Sousa — RA 72650204

## 2. Dataset e justificativa

Utilizamos o dataset público Bank Marketing da UCI, composto por 45.211 registros de campanhas telefônicas de uma instituição bancária. A escolha aproxima o conteúdo acadêmico da atuação de uma promotora de crédito sem publicar informações privadas da empresa.

Fonte: https://archive.ics.uci.edu/dataset/222/bank%2Bmarket

## 3. Núcleo estatístico próprio

Para dados \(x_1,\ldots,x_n\), a média foi implementada como \(\bar{x}=\frac{1}{n}\sum x_i\). A variância populacional utiliza \(\sigma^2=\frac{1}{n}\sum(x_i-\mu)^2\) e a amostral utiliza \(s^2=\frac{1}{n-1}\sum(x_i-\bar{x})^2\). O desvio-padrão é a raiz quadrada da variância e o coeficiente de variação é \(CV=\frac{s}{|\bar{x}|}\times100\%\).

Os percentis usam interpolação linear na posição \((n-1)p/100\). A covariância amostral é \(cov(X,Y)=\frac{\sum(x_i-\bar{x})(y_i-\bar{y})}{n-1}\), e Pearson é \(r=\frac{cov(X,Y)}{s_Xs_Y}\).

Na regressão simples, a inclinação é \(b_1=\frac{\sum(x_i-\bar{x})(y_i-\bar{y})}{\sum(x_i-\bar{x})^2}\), o intercepto é \(b_0=\bar{y}-b_1\bar{x}\) e as previsões usam \(\hat{y}=b_0+b_1x\). O coeficiente \(R^2=1-\frac{SQ_{res}}{SQ_{tot}}\).

Os testes automatizados comparam todas as funções com NumPy, SciPy ou `statistics`, usando tolerância relativa de \(10^{-12}\). Também verificam entradas vazias, percentis inválidos, variáveis constantes, tamanhos incompatíveis e média zero.

## 4. Módulos

### Módulo 0 — Dados reais

A aplicação baixa o `bank-full.csv` diretamente do pacote oficial da UCI. A base possui 45.211 registros, sete variáveis numéricas e dez categóricas, superando os mínimos da atividade.

### Módulo 1 — Núcleo estatístico

As funções ficam em `minhastats.py`, separadas da interface. NumPy e SciPy não são usados para calcular as medidas exibidas; servem como referência nos testes e para curvas teóricas/simulações.

### Módulo 2 — Estatística descritiva

O usuário escolhe uma variável. Para numéricas, a aplicação apresenta tabela de medidas, frequência por classes de Sturges, histograma, boxplot, outliers pela regra do IQR e interpretação de assimetria. Para categóricas, mostra frequências absoluta/relativa, barras e pizza quando há até dez categorias.

![Tela de estatística descritiva](assets/tela-descritiva.png)

### Módulo 3 — Probabilidade e simulação

A Lei dos Grandes Números é demonstrada com lançamentos de moeda e vários experimentos controláveis. O TCL usa reamostragem de uma variável real; o usuário escolhe tamanho da amostra, número de amostras e semente, observando a distribuição das médias e uma Normal de referência.

![Tela de simulações](assets/tela-simulacoes.png)

### Módulo 4 — Distribuições teóricas

Curvas Normal e Exponencial são sobrepostas ao histograma. Seus parâmetros são estimados pelos dados e a distância KS descritiva auxilia a comparação visual, com ressalva de que os parâmetros foram estimados na própria amostra.

### Módulo 5 — Correlação e regressão

O usuário escolhe X e Y e recebe dispersão, Pearson próprio, reta por mínimos quadrados próprios, equação, \(R^2\), interpretação, alerta de causalidade e campo para previsão interativa.

### Módulo 6 — Descobertas

As três descobertas são calculadas pela aplicação e apresentadas com números, gráficos e limitações interpretativas.

![Tela de descobertas](assets/tela-descobertas.png)

## 5. Descobertas

1. **Adesão pouco frequente:** 11,70% dos 45.211 registros terminaram em adesão ao produto. A base é desequilibrada, portanto a análise deve considerar proporções e não apenas contagens absolutas.
2. **Duração e desfecho:** as ligações com adesão duraram em média 537,29 segundos, enquanto as ligações sem adesão duraram 221,18 segundos. Essa associação não demonstra que aumentar artificialmente a duração causaria adesão.
3. **Canal de contato:** contatos por celular apresentaram 14,92% de adesão, contatos telefônicos 13,42% e contatos com canal desconhecido 4,07%. A diferença pode refletir seleção do público e qualidade cadastral, e não somente o canal utilizado.

## 6. Limitações

Os resultados são descritivos e não estabelecem causalidade. O dataset é histórico e pertence a outra instituição, portanto não representa diretamente os clientes atuais do Grupo Império.

O estudo complementar de produtividade relaciona os relatórios por vendedor/operador e mês. A planilha disponível informa produção financeira em reais, não quantidade de contratos, e não contém um identificador que associe cada venda a uma chamada. Além disso, o relatório Argus analisado cobre apenas parte de agosto. Portanto, a comparação serve para exploração descritiva e não deve ser chamada de taxa de conversão.

## 7. Apoio tecnológico

O projeto foi desenvolvido com apoio de ferramenta de inteligência artificial para estruturação, revisão e testes. A integrante revisou as decisões, executou a aplicação e deve ser capaz de explicar as fórmulas e limitações utilizadas.
