"""Testa a obtencao do token OAuth sem expor credenciais nem o access_token."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from auth import ErroAutenticacao, obter_info_token


def main():
    try:
        info = obter_info_token()
    except ErroAutenticacao as erro:
        if erro.status_code is not None:
            print(f"status: {erro.status_code}")
        print(f"error: {erro.erro}")
        print(f"error_description: {erro.descricao}")
        return

    print("status: 200")
    print(f"token_type: {info['token_type']}")
    print(f"expires_in: {info['expires_in']}")


if __name__ == "__main__":
    main()
