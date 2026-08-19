# Roteiro do vídeo — 3 a 5 minutos

## 0:00–0:30 — Apresentação

“Olá, meu nome é Sara Martins Oliveira de Sousa, RA 72650204, da Equipe TI Império. Desenvolvi um laboratório estatístico em Python e Streamlit usando o dataset público Bank Marketing da UCI, com 45.211 campanhas telefônicas.”

## 0:30–1:10 — Núcleo próprio

Abra `minhastats.py` e mostre `media`, `variancia`, `correlacao_pearson` e `regressao_linear`. Explique que os cálculos exibidos não usam funções estatísticas prontas. Mostre rapidamente `tests/test_minhastats.py` e execute `pytest -q`.

## 1:10–2:00 — Estatística descritiva

Na aba **Descritiva**, escolha `duration`. Mostre média, mediana, variância, desvio, quartis, CV, classes de frequência, histograma, boxplot, outliers e interpretação da assimetria. Depois selecione uma variável categórica.

## 2:00–2:45 — Simulações e distribuições

Na aba **Simulações**, altere número de lançamentos e experimentos da Lei dos Grandes Números. No TCL, compare tamanhos de amostra diferentes. Em **Distribuições**, mostre as curvas Normal e Exponencial e explique que menor distância KS indica maior proximidade descritiva.

## 2:45–3:30 — Regressão

Escolha duas variáveis numéricas, mostre dispersão, Pearson, equação, R² e faça uma previsão. Diga claramente: “correlação não implica causalidade”.

## 3:30–4:30 — Descobertas

Apresente as três descobertas oficiais: taxa geral de adesão, duração média por desfecho e diferença entre canais de contato. Mencione as limitações.

## 4:30–5:00 — Encerramento

Mostre o GitHub, o README e os testes aprovados. Finalize explicando que existe um modo privado do Grupo Império, mas nenhum dado empresarial foi publicado.

