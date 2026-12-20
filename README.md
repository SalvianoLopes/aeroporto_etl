# aeroporto_etl

ETL em Python que extrai dados de voos, companhias aéreas, tipos de aeronave e destinos
da API pública do aeroporto de Schiphol, autenticando via OAuth 2.0 (client credentials),
e salva os resultados em arquivos CSV.

## Objetivo

Busca os voos do dia anterior (fuso de Amsterdam) e os catálogos de referência
(companhias aéreas, tipos de aeronave e destinos) da API pública do Schiphol,
organizando-os em tabelas limpas e salvando-os como CSV para análise posterior.

## Fluxo (Extrair, Transformar, Salvar)

1. **Autenticar** (`auth.py`): obtém um access token OAuth 2.0 via *client credentials*
   junto à Schiphol, com cache e renovação automática.
2. **Extrair** (`extrair.py`): busca os 4 endpoints públicos (voos, companhias aéreas,
   tipos de aeronave, destinos), paginando automaticamente pelo header `link` da resposta.
3. **Transformar** (`transformar.py`): achata o JSON aninhado em colunas planas, converte
   colunas de data/hora completas para UTC e remove duplicatas conhecidas.
4. **Salvar** (`salvar.py`): grava cada tabela como CSV (separador `;`) na pasta `dados/`.

O ponto de entrada que executa o fluxo completo é `main.py`.

## Fonte dos dados

Os dados vêm da API pública do
[Schiphol Developer Portal](https://developer.schiphol.nl/). Os CSVs gerados em
`dados/` **não são versionados neste repositório** — cada pessoa deve gerar os
seus próprios, usando suas próprias credenciais (veja a seção Credenciais abaixo).

Os dados pertencem a Schiphol e seguem os termos do Developer Center
(https://developer.schiphol.nl/terms-and-conditions). Este repositório não
inclui dados. Pelos termos específicos da Flight API, os dados obtidos não
podem ser armazenados por mais de 24 horas, então os CSVs devem ser gerados,
usados e apagados dentro desse prazo.

## Credenciais

Este projeto usa OAuth 2.0 (client credentials) com a API da Schiphol. Você precisa de
um `client_id` e um `client_secret` próprios — nunca compartilhe nem versione esses
valores.

Para obter suas credenciais:

1. Crie uma conta no portal de desenvolvedores da Schiphol.
2. Registre uma aplicação/produto para obter acesso à API pública de voos.
3. Copie o `client_id` e o `client_secret` gerados para a sua aplicação.

### Configurando o `.env`

Crie um arquivo `.env` na raiz do projeto (ele é ignorado pelo git) com:

```
SCHIPHOL_CLIENT_ID=<seu_client_id>
SCHIPHOL_CLIENT_SECRET=<seu_client_secret>
```

Recomenda-se restringir a permissão do arquivo ao seu usuário:

```
chmod 600 .env
```

## Instalação

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Como rodar

Com o `.env` configurado e o ambiente virtual ativado:

```bash
# Testa a autenticacao (nao imprime o token, so status/metadados)
python testes/teste_token.py

# Roda o ETL completo: extrai, transforma e salva os CSVs em dados/
python main.py
```

## Rodando com Docker

O ETL também roda em container (`python:3.12-slim`, build em dois estágios, usuário sem root). A chave de acesso **não entra na imagem**: ela é passada só na hora de rodar.

```bash
# Constrói a imagem
docker build -t aeroporto-etl:1.0 .

# Roda o ETL: lê as credenciais do .env e grava os CSVs em dados/ (volume)
docker run --rm --env-file .env -v "$PWD/dados:/app/dados" aeroporto-etl:1.0
```

Cuidados:

- O `.dockerignore` deixa `.env`, `dados/`, `venv/` e `.git` fora da imagem.
- O container roda como o usuário `app` (UID 1000), não como root.
- No `.env` usado com `--env-file`, escreva `CHAVE=valor` sem aspas (o Docker não as remove).
- Os CSVs seguem a regra do Schiphol de no máximo 24 h: apague `dados/` depois de analisar.

## Os 4 CSVs gerados em `dados/`

Todos usam `;` como separador.

- **`voos.csv`** — voos do dia anterior (Amsterdam). Inclui horários previstos/reais,
  gate, pier, terminal, direção do voo (`flightDirection`: `A` chegada / `D` partida),
  tipo de serviço (`serviceType`), companhia e rota.
- **`aeronaves.csv`** — catálogo de tipos de aeronave (`iataMain`, `iataSub`,
  `longDescription`, `shortDescription`).
- **`companhias.csv`** — catálogo de companhias aéreas (`iata`, `icao`, `nvls`,
  `publicName`).
- **`destinos.csv`** — catálogo de destinos (`country`, `iata`, `publicName_dutch`,
  `publicName_english`, `city`).

Apague a pasta `dados/` depois de usar (limite de 24 horas da Flight API).

## O que eu adaptei/resolvi

- Migração da autenticação de `app_id`/`app_key` para **OAuth 2.0 client
  credentials**, com cache do access token e renovação automática quando expira ou
  quando a API responde 401.
- Diagnóstico e correção de um **403 em HTML** (não um erro JSON da API): o gateway
  bloqueava o `User-Agent` padrão do `requests`; a correção foi enviar um
  `User-Agent` fixo em todas as requisições.
- Correção de um bug no **`urljoin`**: sem barra final em `BASE_URL`, o segmento
  `public` do caminho era descartado, gerando 404 em todos os endpoints.
- Correção de um bug que eu mesmo introduzi na minha transformação: o campo
  **`scheduleTime`** só traz horário (sem data), mas minha conversão genérica de
  colunas de data/hora estava convertendo-o para `datetime` com a data errada (a
  data de execução do script, não a do voo). Identifiquei e corrigi, deixando a
  coluna como texto.
- Aplicação de **`drop_duplicates()`** no catálogo de destinos, depois de
  investigar (por página) que a causa não era sobreposição de paginação, e sim
  registros sem código IATA repetidos na própria API.
- **Validação dos dados** gerados: confirmação de que os 4.762 voos extraídos
  pertencem todos a uma única data (o dia anterior em Amsterdam, sem vazamento de
  outras datas na paginação), e levantamento de qual coluna serve como chave
  única razoável em cada catálogo (`nvls` em companhias aéreas, `iata` em
  destinos, nenhuma chave granular o suficiente em aeronaves).

## Decisões e aprendizados

- **`User-Agent` obrigatório no gateway**: o gateway (Azure Application Gateway) na
  frente da API bloqueia o `User-Agent` padrão da biblioteca `requests` com um 403
  genérico (página HTML, sem corpo JSON). A sessão de extração e os scripts de teste
  enviam um `User-Agent` fixo (`aeroporto-etl/1.0`) para contornar isso.
- **`urljoin` precisa de barra final em `BASE_URL`**: com `BASE_URL` sem `/` no final,
  `urljoin` descarta o segmento `public` do caminho. A correção foi usar
  `BASE_URL = "https://api.schiphol.nl/public/"` (com barra final) e manter os
  `ENDPOINT_*` sem barra inicial, resultando em URLs como
  `https://api.schiphol.nl/public/public-flights/v4/flights`.
- **`scheduleTime` fica como texto**: esse campo da API traz só o horário
  (`HH:MM:SS`), em hora local de Amsterdam, sem data. Convertê-lo com `pd.to_datetime`
  sem uma data para ancorar fazia a biblioteca preencher a data que faltava com a data
  em que o script estava rodando — produzindo um timestamp com a data errada. A
  transformação agora detecta colunas só-de-horário e as mantém como texto.
- **`drop_duplicates()` em destinos**: a API retorna alguns destinos sem código IATA
  (pontos genéricos como "BOOREILAND" ou "Onbekend") que saem como linhas idênticas em
  todas as colunas. Investigação por página confirmou que não é sobreposição de
  paginação (algumas duplicatas caem na mesma página, não em páginas adjacentes) — é a
  própria API que tem mais de um registro sem código com o mesmo texto de exibição.
  Como as linhas são idênticas, remover a duplicata não perde informação.
- **Chaves únicas por tabela**: nenhum dos catálogos tem um código 100% confiável como
  chave primária.
  - `companhias.csv`: `nvls` é único e sem nulos — é a chave mais confiável.
  - `destinos.csv`: `iata` é único quando presente, mas várias linhas não têm código
    (destinos genéricos sem chave natural).
  - `aeronaves.csv`: o código IATA (`iataMain`+`iataSub`) não é granular o
    suficiente — vários modelos reais de aeronave compartilham o mesmo código de 3
    letras (ex.: `PAG`/`PA1` cobre 7 modelos Piper diferentes). Não há um código mais
    fino disponível na API pública.

## Análise exploratória (voos de 19/12/2026)

O script `analise.py` lê os CSVs gerados e imprime **apenas resultados agregados** (nenhum voo individual). O resultado desse dia está em `resultados/analise_2026-12-19.txt`.

Principais achados:

- **A API devolve os codeshares como linhas separadas.** Eram 4.518 linhas, mas só 1.223 voos reais (`flightName == mainFlight`). Sem esse filtro, parceiras da KLM, como DL e KQ, apareciam como grandes operadoras no Schiphol.
- A KLM opera 673 dos 1.223 voos (55%), seguida da Transavia (92) e da easyJet (71, somando EC e U2).
- As chegadas se concentram em ondas às 8h, 13h e 19h (horário de Amsterdam), padrão típico de um hub.
- Das 598 chegadas com pouso registrado, 88,8% foram pontuais ou adiantadas (até 15 min de atraso) e 7,2% atrasaram mais de 30 min.

Limitação: é um único dia (sábado, perto do Natal), então os números não devem ser generalizados.

## Créditos e origem

Este projeto é baseado no projeto da Trilha de Engenharia de Dados da
[Asimov Academy](https://asimov.academy/) (licença MIT) e foi adaptado por mim
(Salviano Lopes) para a nova autenticação OAuth 2.0 da API da Schiphol. Veja
[LICENSE](LICENSE) para os termos e avisos de copyright.

Desenvolvido com apoio do Claude Code; eu diagnostiquei, validei e decidi cada
correção.
