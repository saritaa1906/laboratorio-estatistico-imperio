# Laboratório Estatístico — Grupo Império

Aplicação acadêmica em Python/Streamlit para explorar um dataset público de campanhas telefônicas bancárias. O núcleo matemático foi separado da interface e implementado sem funções estatísticas prontas.

Repositório planejado: `https://github.com/Saritaa1906/laboratorio-estatistico-imperio`

## Dataset público

Bank Marketing, UCI Machine Learning Repository: https://archive.ics.uci.edu/dataset/222/bank%2Bmarket

- 45.211 registros;
- 17 variáveis;
- licença CC BY 4.0;
- campanhas de marketing realizadas por telefone em uma instituição bancária.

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

## Testes

```bash
pytest -q
```

## Modo privado Argus

Os arquivos privados nunca devem ser enviados ao GitHub. No computador autorizado, defina a variável abaixo antes de iniciar:

```powershell
$env:ARGUS_REPORTS_DIR='G:\Meu Drive\GRUPO IMPÉRIO\LEADS\ARGUS\RELATÓRIOS ARGUS'
streamlit run app.py
```

A aplicação relê a pasta a cada cinco minutos ou quando o usuário clica em **Atualizar agora**, consolida a aba `04 Base da API`, remove campos pessoais da visualização e elimina ligações duplicadas pelo identificador.

O painel empresarial não depende da planilha manual de vendas. A comparação com produção financeira é um estudo acadêmico local e opcional, feito por upload, sem publicar o arquivo privado.

## Autoria e transparência

Registre no histórico do projeto as contribuições reais dos integrantes e as ferramentas de apoio utilizadas, conforme as regras da instituição. Todos os integrantes devem conseguir explicar as fórmulas e o código.
