# Projeto aeroporto_etl
ETL com a API publica de voos do aeroporto Schiphol (OAuth 2.0 client credentials).

## Regras
- Responda em portugues do Brasil.
- Peca aprovacao antes de qualquer comando. Nunca use sudo, rm -rf ou chmod -R.
- Nunca leia, mostre ou copie o arquivo .env, chaves, tokens ou senhas.
- Nunca imprima headers nem o access_token. Nao registre credenciais em log.
- Credenciais so por variaveis de ambiente: SCHIPHOL_CLIENT_ID e SCHIPHOL_CLIENT_SECRET.
- Nenhum comando aws, docker ou deploy sem aprovacao.
- Dados gerados ficam em dados/ (ignorado pelo git).
