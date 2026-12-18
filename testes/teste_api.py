"""Teste manual dos endpoints da API do Schiphol (sem expor credenciais ou access_token)."""

import sys
from pathlib import Path
from urllib.parse import urljoin

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from auth import get_token
from constantes import (
    BASE_URL,
    ENDPOINT_AIRCRAFT_TYPES,
    ENDPOINT_AIRLINES,
    ENDPOINT_DESTINATIONS,
    ENDPOINT_FLIGHTS,
)
from extrair import obter_data_ontem_amsterdam

TIMEOUT_SEGUNDOS = 10
TAMANHO_ERRO_IMPRESSO = 200


def _montar_headers():
    return {
        "Authorization": f"Bearer {get_token()}",
        "Accept": "application/json",
        "User-Agent": "aeroporto-etl/1.0",
    }


def testar_flights():
    print("== flights ==")
    data_ontem = obter_data_ontem_amsterdam()
    url = urljoin(BASE_URL, ENDPOINT_FLIGHTS)
    resposta = requests.get(
        url,
        headers=_montar_headers(),
        params={"scheduleDate": data_ontem},
        timeout=TIMEOUT_SEGUNDOS,
    )

    print(f"status: {resposta.status_code}")

    if resposta.status_code != 200:
        print(f"erro: {resposta.text[:TAMANHO_ERRO_IMPRESSO]}")
        return

    dados = resposta.json()
    voos = dados.get("flights", [])

    print(f"quantidade_flights: {len(voos)}")
    print(f"header_link_existe: {'sim' if 'link' in resposta.headers else 'nao'}")
    print(f"nomes_headers_resposta: {list(resposta.headers.keys())}")

    if voos:
        print(f"campos_primeiro_voo: {list(voos[0].keys())}")
    else:
        print("campos_primeiro_voo: (lista vazia)")


def testar_endpoint_simples(nome, endpoint):
    print(f"== {nome} ==")
    url = urljoin(BASE_URL, endpoint)
    resposta = requests.get(url, headers=_montar_headers(), timeout=TIMEOUT_SEGUNDOS)

    print(f"status: {resposta.status_code}")

    if resposta.status_code != 200:
        print(f"erro: {resposta.text[:TAMANHO_ERRO_IMPRESSO]}")
        return

    dados = resposta.json()
    if isinstance(dados, dict):
        print(f"chaves_nivel_superior: {list(dados.keys())}")
    elif isinstance(dados, list):
        print(f"resposta_e_lista: {len(dados)} itens")
    else:
        print(f"tipo_resposta_inesperado: {type(dados).__name__}")


def main():
    testar_flights()
    testar_endpoint_simples("airlines", ENDPOINT_AIRLINES)
    testar_endpoint_simples("aircrafttypes", ENDPOINT_AIRCRAFT_TYPES)
    testar_endpoint_simples("destinations", ENDPOINT_DESTINATIONS)


if __name__ == "__main__":
    main()
