"""Constantes de configuracao da API publica de voos do Schiphol."""

# Base da API publica. Usada com urljoin(BASE_URL, endpoint) em extrair.py.
# BASE_URL precisa terminar com "/" e os ENDPOINT_* nao podem comecar com "/",
# senao o urljoin descarta o segmento "public":
# urljoin("https://api.schiphol.nl/public/", "public-flights/v4/flights")
# resulta em "https://api.schiphol.nl/public/public-flights/v4/flights".
BASE_URL = "https://api.schiphol.nl/public/"

TOKEN_URL = "https://api.auth.schiphol.nl/oauth/token"
AUDIENCE = "https://api.schiphol.nl/public"

# Endpoint de voos (confirmado no pedido original).
ENDPOINT_FLIGHTS = "public-flights/v4/flights"

# Caminhos confirmados na documentacao oficial do Schiphol.
ENDPOINT_AIRLINES = "public-flights/v4/airlines"
ENDPOINT_AIRCRAFT_TYPES = "public-flights/v4/aircrafttypes"
ENDPOINT_DESTINATIONS = "public-flights/v4/destinations"
