# Stage 1: construção das dependências
FROM python:3.13-slim AS builder

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY requirements.txt .

# Instala as dependências da aplicação
RUN pip install --no-cache-dir --only-binary :all: \
    --prefix=/install -r requirements.txt

# Atualiza dependências com vulnerabilidades conhecidas
RUN pip install --no-cache-dir --only-binary :all: \
    --prefix=/install --upgrade \
    "setuptools>=78.1.1" \
    "urllib3>=2.8.0" \
    "msgpack>=1.2.3"


# Stage 2: execução
FROM python:3.13-slim AS runtime

# Atualiza pacotes do sistema operacional
RUN apt-get update && \
    apt-get full-upgrade -y && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Remove o pip e suas dependências internas da imagem final
RUN rm -rf \
    /usr/local/lib/python3.13/site-packages/pip \
    /usr/local/lib/python3.13/site-packages/pip-*.dist-info \
    /usr/local/bin/pip \
    /usr/local/bin/pip3 \
    /usr/local/bin/pip3.13

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/install/bin:$PATH" \
    PYTHONPATH="/install/lib/python3.13/site-packages" \
    PORT=10000

# Criação de usuário sem privilégios administrativos
RUN groupadd --system appgroup && \
    useradd --system --gid appgroup appuser

# Copia as dependências e a aplicação
COPY --from=builder /install /install
COPY . .

# Permissões da aplicação
RUN chown -R appuser:appgroup /app

USER appuser

EXPOSE 10000

# Verificação de saúde da aplicação
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request, os; urllib.request.urlopen('http://127.0.0.1:' + os.getenv('PORT', '10000') + '/health', timeout=3)"

# Inicialização com Gunicorn
CMD ["sh", "-c", "gunicorn --bind 0.0.0.0:${PORT:-10000} --workers 1 --access-logfile - --error-logfile - 'app:create_app()'"]