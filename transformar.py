"""Transformacao dos dados brutos da API em DataFrames pandas."""

import re

import pandas as pd

# Campos que trazem so o horario (HH:MM:SS), sem data, como "scheduleTime" da API
# do Schiphol. Esse horario e local de Amsterdam, nao UTC, e sem uma data para
# ancorar nao da para converter para datetime corretamente: pd.to_datetime
# preencheria a data que falta com a data de hoje (a data em que o script roda),
# o que fica errado. Por isso essas colunas ficam como texto.
PADRAO_HORA_SEM_DATA = re.compile(r"^\d{2}:\d{2}:\d{2}$")


def _eh_coluna_hora_sem_data(serie):
    valores = serie.dropna().astype(str)
    if valores.empty:
        return False
    return valores.str.match(PADRAO_HORA_SEM_DATA).all()


def _achatar_e_converter_datas(registros):
    """Achata o JSON (campos aninhados viram colunas planas) e converte para UTC
    apenas as colunas com data e hora completas (colunas so com horario, sem
    data, ficam como texto em horario local de Amsterdam)."""
    df = pd.json_normalize(registros, sep="_")

    colunas_candidatas = [coluna for coluna in df.columns if any(p in coluna.lower() for p in ("date", "time"))]
    for coluna in colunas_candidatas:
        if _eh_coluna_hora_sem_data(df[coluna]):
            continue
        df[coluna] = pd.to_datetime(df[coluna], errors="coerce", utc=True)

    return df


def transformar_voos(registros):
    """Transforma a lista de voos em um DataFrame."""
    return _achatar_e_converter_datas(registros)


def transformar_aeronaves(registros):
    """Transforma a lista de tipos de aeronave em um DataFrame."""
    return _achatar_e_converter_datas(registros)


def transformar_companhias(registros):
    """Transforma a lista de companhias aereas em um DataFrame."""
    return _achatar_e_converter_datas(registros)


def transformar_destinos(registros):
    """Transforma a lista de destinos em um DataFrame.

    Remove duplicatas de linha inteira: a API traz alguns destinos sem codigo
    IATA (pontos genericos como "BOOREILAND" ou "Onbekend") que saem repetidos
    como linhas identicas em todas as colunas. Nao ha evidencia de sobreposicao
    na paginacao (ela segue o header "link", que e por cursor); o mais provavel
    e que a propria API retorne esses placeholders mais de uma vez. Como as
    linhas sao identicas, remover a duplicata nao descarta nenhuma informacao.
    """
    df = _achatar_e_converter_datas(registros)
    return df.drop_duplicates()
