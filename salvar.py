"""Salvamento dos DataFrames em arquivos CSV."""

import os

PASTA_DADOS = "dados"


def salvar_csv(df, nome_arquivo):
    """Salva um DataFrame em dados/<nome_arquivo> como CSV (separador ';'), criando a pasta se preciso."""
    os.makedirs(PASTA_DADOS, exist_ok=True)
    caminho = os.path.join(PASTA_DADOS, nome_arquivo)
    df.to_csv(caminho, sep=";", index=False)
    return caminho
