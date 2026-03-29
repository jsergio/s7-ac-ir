# Usa a imagem oficial e leve do Python 3.12
FROM python:3.12-slim

WORKDIR /app

# 1. Instala apenas o gerenciador primeiro
RUN pip install poetry

# 2. Copia APENAS os arquivos de dependência
# (Isso garante que o Docker faça cache e o build seja instantâneo nas próximas vezes)
COPY pyproject.toml poetry.lock ./

# 3. Instala as dependências direto no sistema do container
RUN poetry config virtualenvs.create false && \
    poetry install --no-interaction --no-ansi --no-root

# 4. Copia o restante do código (Rotas, HTML, Lógica)
COPY . .

# 5. Expõe a porta correta que o Flask está usando
EXPOSE 8077

# 6. Comando para rodar o app (como não criamos venv, podemos chamar o python direto)
CMD ["python", "dashboard/app.py"]