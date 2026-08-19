# Resumo executivo — Equipe TI Império

O Laboratório Estatístico do Grupo Império é uma aplicação interativa desenvolvida em Python e Streamlit para transformar conceitos de matemática e estatística em software. A versão acadêmica utiliza o dataset público Bank Marketing, da UCI Machine Learning Repository, que reúne 45.211 registros de campanhas telefônicas de uma instituição bancária. A base contém sete variáveis numéricas e dez categóricas e está disponível em https://archive.ics.uci.edu/dataset/222/bank%2Bmarket.

O núcleo matemático foi implementado em uma biblioteca própria, separada da interface. Ela calcula média, mediana, moda, amplitude, variâncias e desvios amostral/populacional, quartis, percentis, coeficiente de variação, covariância, correlação de Pearson e regressão linear por mínimos quadrados. Os resultados são validados automaticamente contra NumPy, SciPy e `statistics`, com tolerância relativa de \(10^{-12}\).

A aplicação contém estatística descritiva interativa, tabelas de frequência, histogramas, boxplots, gráficos categóricos, detecção de outliers pelo IQR e interpretações automáticas. Também demonstra a Lei dos Grandes Números e o Teorema Central do Limite por Monte Carlo, compara distribuições Normal e Exponencial, e oferece regressão linear com equação, \(R^2\), interpretação e previsão interativa.

As três principais descobertas foram: (1) apenas 11,70% das campanhas terminaram em adesão; (2) ligações com adesão duraram em média 537,29 segundos, contra 221,18 segundos nas chamadas sem adesão; e (3) contatos por celular apresentaram 14,92% de adesão, enquanto contatos com canal desconhecido tiveram 4,07%. Esses resultados são associações descritivas e não estabelecem causalidade.

A versão interna utiliza relatórios privados do Argus sem publicá-los. Um cache SQLite sanitizado incorpora automaticamente novos arquivos e alimenta indicadores históricos de ligações, operadores, regiões, duração e resultados. Dados pessoais e arquivos empresariais permanecem fora do GitHub.

**Integrante:** Sara Martins Oliveira de Sousa — RA 72650204  
**Equipe:** Equipe TI Império

