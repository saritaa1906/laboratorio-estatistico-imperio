# Relatório — Laboratório Estatístico do Grupo Império

> Documento em construção. Substituir todos os campos `PREENCHER` antes da entrega.

## 1. Identificação

- Grupo: Equipe TI Império
- Integrante: Sara Martins Oliveira de Sousa — RA 72650204

## 2. Dataset e justificativa

Utilizamos o dataset público Bank Marketing da UCI, composto por 45.211 registros de campanhas telefônicas de uma instituição bancária. A escolha aproxima o conteúdo acadêmico da atuação de uma promotora de crédito sem publicar informações privadas da empresa.

Fonte: https://archive.ics.uci.edu/dataset/222/bank%2Bmarket

## 3. Núcleo estatístico próprio

Para dados \(x_1,\ldots,x_n\), a média foi implementada como \(\bar{x}=\frac{1}{n}\sum x_i\). A variância amostral utiliza \(s^2=\frac{\sum(x_i-\bar{x})^2}{n-1}\). A covariância, a correlação de Pearson, os percentis por interpolação linear e os mínimos quadrados também foram programados em `minhastats.py`.

Os testes comparam os resultados com NumPy e SciPy usando tolerância relativa de \(10^{-12}\).

## 4. Módulos

PREENCHER com capturas e explicações após a validação visual final.

## 5. Descobertas

1. **Adesão pouco frequente:** 11,70% dos 45.211 registros terminaram em adesão ao produto. A base é desequilibrada, portanto a análise deve considerar proporções e não apenas contagens absolutas.
2. **Duração e desfecho:** as ligações com adesão duraram em média 537,29 segundos, enquanto as ligações sem adesão duraram 221,18 segundos. Essa associação não demonstra que aumentar artificialmente a duração causaria adesão.
3. **Canal de contato:** contatos por celular apresentaram 14,92% de adesão, contatos telefônicos 13,42% e contatos com canal desconhecido 4,07%. A diferença pode refletir seleção do público e qualidade cadastral, e não somente o canal utilizado.

## 6. Limitações

Os resultados são descritivos e não estabelecem causalidade. O dataset é histórico e pertence a outra instituição, portanto não representa diretamente os clientes atuais do Grupo Império.

O estudo complementar de produtividade relaciona os relatórios por vendedor/operador e mês. A planilha disponível informa produção financeira em reais, não quantidade de contratos, e não contém um identificador que associe cada venda a uma chamada. Além disso, o relatório Argus analisado cobre apenas parte de agosto. Portanto, a comparação serve para exploração descritiva e não deve ser chamada de taxa de conversão.

## 7. Apoio tecnológico

O projeto foi desenvolvido com apoio de ferramenta de inteligência artificial para estruturação, revisão e testes. A integrante revisou as decisões, executou a aplicação e deve ser capaz de explicar as fórmulas e limitações utilizadas.
