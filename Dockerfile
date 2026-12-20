# Estagio 1: instala as dependencias em uma pasta isolada
FROM python:3.12-slim AS build
WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# Estagio 2: imagem final, so com o necessario para rodar
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
RUN useradd --create-home --uid 1000 app
WORKDIR /app
COPY --from=build /install /usr/local
COPY --chown=app:app *.py ./
RUN mkdir dados && chown app:app dados
USER app
CMD ["python", "main.py"]
