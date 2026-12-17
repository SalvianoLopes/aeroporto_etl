"""Ponto de entrada do ETL: extrai, transforma e salva os dados de voos do Schiphol."""

from constantes import (
    ENDPOINT_AIRCRAFT_TYPES,
    ENDPOINT_AIRLINES,
    ENDPOINT_DESTINATIONS,
    ENDPOINT_FLIGHTS,
)
from extrair import get_endpoint, obter_data_ontem_amsterdam
from salvar import salvar_csv
from transformar import (
    transformar_aeronaves,
    transformar_companhias,
    transformar_destinos,
    transformar_voos,
)


def main():
    print("Iniciando ETL de voos do Schiphol...")

    data_ontem = obter_data_ontem_amsterdam()

    print(f"Extraindo voos do dia {data_ontem}...")
    voos = get_endpoint(ENDPOINT_FLIGHTS, params={"scheduleDate": data_ontem})
    print(f"  {len(voos)} voos extraidos.")

    print("Extraindo tipos de aeronave...")
    aeronaves = get_endpoint(ENDPOINT_AIRCRAFT_TYPES)
    print(f"  {len(aeronaves)} tipos de aeronave extraidos.")

    print("Extraindo companhias aereas...")
    companhias = get_endpoint(ENDPOINT_AIRLINES)
    print(f"  {len(companhias)} companhias aereas extraidas.")

    print("Extraindo destinos...")
    destinos = get_endpoint(ENDPOINT_DESTINATIONS)
    print(f"  {len(destinos)} destinos extraidos.")

    print("Transformando dados...")
    df_voos = transformar_voos(voos)
    df_aeronaves = transformar_aeronaves(aeronaves)
    df_companhias = transformar_companhias(companhias)
    df_destinos = transformar_destinos(destinos)

    print("Salvando arquivos CSV em dados/...")
    salvar_csv(df_voos, "voos.csv")
    salvar_csv(df_aeronaves, "aeronaves.csv")
    salvar_csv(df_companhias, "companhias.csv")
    salvar_csv(df_destinos, "destinos.csv")

    print("ETL concluido com sucesso.")


if __name__ == "__main__":
    main()
