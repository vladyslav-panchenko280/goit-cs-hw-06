FROM python:3.11-slim

WORKDIR /app

RUN pip install --no-cache-dir poetry

COPY pyproject.toml ./

RUN poetry config virtualenvs.create false

RUN poetry install --without dev

COPY . .

EXPOSE 3000 5001

CMD ["python", "main.py"]

