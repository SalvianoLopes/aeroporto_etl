"""Autenticacao OAuth 2.0 (client credentials) com a API do Schiphol."""

import os
import time

import requests
from dotenv import load_dotenv

from constantes import AUDIENCE, TOKEN_URL

load_dotenv()

TIMEOUT_SEGUNDOS = 10
MARGEM_RENOVACAO_SEGUNDOS = 60

_cache = {
    "access_token": None,
    "token_type": None,
    "expires_in": None,
    "expira_em": 0,
}


class ErroAutenticacao(Exception):
    """Erro ao obter o token de acesso. Nunca guarda o access_token nem o client_secret."""

    def __init__(self, status_code, erro, descricao):
        self.status_code = status_code
        self.erro = erro
        self.descricao = descricao
        super().__init__(f"status={status_code} error={erro} error_description={descricao}")


def _solicitar_token():
    client_id = os.getenv("SCHIPHOL_CLIENT_ID")
    client_secret = os.getenv("SCHIPHOL_CLIENT_SECRET")

    if not client_id or not client_secret:
        raise ErroAutenticacao(
            status_code=None,
            erro="credenciais_ausentes",
            descricao="SCHIPHOL_CLIENT_ID e SCHIPHOL_CLIENT_SECRET precisam estar definidos no .env",
        )

    dados = {
        "grant_type": "client_credentials",
        "client_id": client_id,
        "client_secret": client_secret,
        "audience": AUDIENCE,
    }

    resposta = requests.post(TOKEN_URL, data=dados, timeout=TIMEOUT_SEGUNDOS)

    if resposta.status_code != 200:
        try:
            corpo = resposta.json()
        except ValueError:
            corpo = {}
        raise ErroAutenticacao(
            status_code=resposta.status_code,
            erro=corpo.get("error", "desconhecido"),
            descricao=corpo.get("error_description", ""),
        )

    corpo = resposta.json()
    return corpo["access_token"], corpo["token_type"], corpo["expires_in"]


def _token_valido():
    return (
        _cache["access_token"] is not None
        and time.time() < _cache["expira_em"] - MARGEM_RENOVACAO_SEGUNDOS
    )


def get_token():
    """Retorna um access_token valido, renovando-o automaticamente quando necessario."""
    if not _token_valido():
        access_token, token_type, expires_in = _solicitar_token()
        _cache["access_token"] = access_token
        _cache["token_type"] = token_type
        _cache["expires_in"] = expires_in
        _cache["expira_em"] = time.time() + expires_in

    return _cache["access_token"]


def renovar_token():
    """Forca a renovacao do token, ignorando o cache atual (usado apos um 401)."""
    _cache["access_token"] = None
    _cache["expira_em"] = 0
    return get_token()


def obter_info_token():
    """Garante que ha um token valido e retorna apenas metadados seguros (sem o access_token)."""
    get_token()
    return {"token_type": _cache["token_type"], "expires_in": _cache["expires_in"]}
