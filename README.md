# Laboratório Estatístico — Grupo Império

Aplicação acadêmica em Python/Streamlit para explorar um dataset público de campanhas telefônicas bancárias. O núcleo matemático foi separado da interface e implementado sem funções estatísticas prontas.

Repositório planejado: `https://github.com/Saritaa1906/laboratorio-estatistico-imperio`

## Dataset público

Bank Marketing, UCI Machine Learning Repository: https://archive.ics.uci.edu/dataset/222/bank%2Bmarket

- 45.211 registros;
- 17 variáveis;
- licença CC BY 4.0;
- campanhas de marketing realizadas por telefone em uma instituição bancária.

## Capturas da aplicação

![Visão geral do laboratório](assets/tela-visao-geral.png)

![Estatística descritiva](assets/tela-descritiva.png)

![Simulações interativas](assets/tela-simulacoes.png)

![Descobertas estatísticas](assets/tela-descobertas.png)

## Equipe e integrante

- **Equipe:** Equipe TI Império
- **Sara Martins Oliveira de Sousa — RA 72650204**

## Executar

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Trabalhar no VS Code

1. Instale o [Visual Studio Code](https://code.visualstudio.com/) e a extensão oficial **Python**.
2. No VS Code, escolha **Arquivo → Abrir Pasta** e abra esta pasta do projeto.
3. Abra um terminal integrado e execute os comandos de instalação acima.
4. Pressione `F5` e escolha **Laboratório acadêmico** ou **Laboratório interno (Argus)**.
5. Use o painel **Testing** do VS Code para executar os testes.

O arquivo `.env` guarda apenas a configuração privada do computador e é ignorado pelo GitHub. Use `.env.example` como modelo em outras máquinas.

## Testes

```bash
pytest -q
```

Os testes validam média, mediana, moda, amplitude, variâncias e desvios amostral/populacional, quartis, percentis, coeficiente de variação, covariância, Pearson e mínimos quadrados contra NumPy, SciPy e `statistics`, com tolerância numérica documentada.

## Modo privado Argus

Os arquivos privados nunca devem ser enviados ao GitHub. No computador autorizado, defina a variável abaixo antes de iniciar:

```powershell
$env:ARGUS_REPORTS_DIR='G:\caminho\para\RELATÓRIOS ARGUS'
streamlit run app.py
```

A aplicação verifica a pasta a cada cinco minutos ou quando o usuário clica em **Atualizar agora**. Um banco SQLite sanitizado fica em `.laboratorio_cache` dentro da própria pasta privada do Argus. Arquivos já processados são reaproveitados, arquivos novos são incorporados, abas grandes divididas em `04 Base API 1`, `04 Base API 2` etc. são reunidas e campos pessoais não entram no cache. Repetições são eliminadas pela combinação de identificador e data/hora da ligação.

O painel empresarial não depende da planilha manual de vendas. A comparação com produção financeira é um estudo acadêmico local e opcional, feito por upload, sem publicar o arquivo privado.

## Autoria e transparência

Registre no histórico do projeto as contribuições reais dos integrantes e as ferramentas de apoio utilizadas, conforme as regras da instituição. Todos os integrantes devem conseguir explicar as fórmulas e o código.
