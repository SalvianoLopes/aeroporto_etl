"""Testa variacoes de headers em public-flights/v4/flights para descobrir por que o
gateway devolve 403 (sem expor credenciais ou access_token)."""

import sys
from pathlib import Path
from urllib.parse import urljoin

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from auth import get_token
from constantes import BASE_URL, ENDPOINT_FLIGHTS
from extrair import obter_data_ontem_amsterdam

TIMEOUT_SEGUNDOS = 10
TAMANHO_CORPO_IMPRESSO = 150


def _extrair_title_ou_trecho(texto):
    inicio = texto.find("<title>")
    fim = texto.find("</title>")
    if inicio != -1 and fim != -1:
        return texto[inicio + len("<title>") : fim]
    return texto[:TAMANHO_CORPO_IMPRESSO]


def _testar_variante(nome, headers):
    url = urljoin(BASE_URL, ENDPOINT_FLIGHTS)
    data_ontem = obter_data_ontem_amsterdam()

    resposta = requests.get(
        url,
        headers=headers,
        params={"scheduleDate": data_ontem},
        timeout=TIMEOUT_SEGUNDOS,
    )

    print(f"{nome}: status {resposta.status_code}")
    if resposta.status_code != 200:
        print(f"{nome}: corpo -> {_extrair_title_ou_trecho(resposta.text)}")


def main():
    token = get_token()
    base = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json",
    }

    variante_a = dict(base)

    variante_b = dict(base)
    variante_b["User-Agent"] = "aeroporto-etl/1.0"

    variante_c = dict(base)
    variante_c["ResourceVersion"] = "v4"

    variante_d = dict(base)
    variante_d["User-Agent"] = "aeroporto-etl/1.0"
    variante_d["ResourceVersion"] = "v4"

    _testar_variante("A (atual)", variante_a)
    _testar_variante("B (+User-Agent)", variante_b)
    _testar_variante("C (+ResourceVersion)", variante_c)
    _testar_variante("D (+User-Agent+ResourceVersion)", variante_d)


if __name__ == "__main__":
    main()
