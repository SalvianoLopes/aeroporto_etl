"""Extracao de dados da API publica do Schiphol, com paginacao automatica."""

import time
from datetime import datetime, timedelta
from urllib.parse import urljoin

import pytz
import requests

from auth import get_token, renovar_token
from constantes import BASE_URL

TIMEOUT_SEGUNDOS = 10
PAUSA_ENTRE_PAGINAS_SEGUNDOS = 0.5
TAMANHO_PAGINA_PADRAO = 100

FUSO_AMSTERDAM = pytz.timezone("Europe/Amsterdam")

USER_AGENT = "aeroporto-etl/1.0"

_sessao = requests.Session()
_sessao.headers.update({"User-Agent": USER_AGENT})


def obter_data_ontem_amsterdam():
    """Retorna a data de ontem no fuso horario de Amsterdam, no formato YYYY-MM-DD."""
    agora_amsterdam = datetime.now(FUSO_AMSTERDAM)
    ontem = agora_amsterdam - timedelta(days=1)
    return ontem.strftime("%Y-%m-%d")


def _montar_headers():
    return {
        "Authorization": f"Bearer {get_token()}",
        "Accept": "application/json",
    }


def _fazer_requisicao(url, params=None):
    """Executa um GET e, se vier 401, renova o token e tenta novamente uma unica vez."""
    resposta = _sessao.get(url, headers=_montar_headers(), params=params, timeout=TIMEOUT_SEGUNDOS)

    if resposta.status_code == 401:
        renovar_token()
        resposta = _sessao.get(url, headers=_montar_headers(), params=params, timeout=TIMEOUT_SEGUNDOS)

    resposta.raise_for_status()
    return resposta


def _extrair_lista(dados):
    """Extrai a lista de registros do JSON (primeiro valor que for uma lista)."""
    if isinstance(dados, list):
        return dados
    for valor in dados.values():
        if isinstance(valor, list):
            return valor
    return []


def get_endpoint(endpoint, endpoint_id=None, params=None):
    """
    Busca todos os registros de um endpoint, paginando automaticamente.

    Na primeira chamada envia os parametros recebidos em `params`. Nas chamadas
    seguintes, segue a URL do header "link" (rel="next") sem reenviar os
    parametros, o que evita erro 400 por parametro duplicado (ex: scheduleDate).

    Se o header "link" nao existir (ex: na nova gateway), cai automaticamente
    para paginacao por page/pageSize. VERIFICAR se esse formato de paginacao
    esta correto para a nova gateway antes de confiar nos resultados.
    """
    url = urljoin(BASE_URL, endpoint)
    if endpoint_id is not None:
        url = f"{url}/{endpoint_id}"

    registros = []
    parametros = dict(params) if params else {}
    pagina_atual = 0
    usar_paginacao_por_pagina = False

    while True:
        if usar_paginacao_por_pagina:
            parametros_requisicao = {
                **parametros,
                "page": pagina_atual,
                "pageSize": TAMANHO_PAGINA_PADRAO,
            }
            resposta = _fazer_requisicao(url, params=parametros_requisicao)
        elif pagina_atual == 0:
            resposta = _fazer_requisicao(url, params=parametros)
        else:
            resposta = _fazer_requisicao(url, params=None)

        dados = resposta.json()
        pagina = _extrair_lista(dados)
        registros.extend(pagina)

        link_next = resposta.links.get("next")

        if link_next:
            url = link_next["url"]
            pagina_atual += 1
        elif pagina_atual == 0 and not usar_paginacao_por_pagina and pagina:
            print(
                "Aviso: header 'link' (rel=next) nao encontrado na resposta. "
                "Usando paginacao alternativa por page/pageSize (VERIFICAR)."
            )
            usar_paginacao_por_pagina = True
            pagina_atual = 1
        elif usar_paginacao_por_pagina and pagina:
            pagina_atual += 1
        else:
            break

        time.sleep(PAUSA_ENTRE_PAGINAS_SEGUNDOS)

    return registros
