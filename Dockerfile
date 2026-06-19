FROM python:3.10-slim

WORKDIR /code

RUN pip install fastapi uvicorn sqlalchemy psycopg2-binary pydantic

COPY ./app /code/app

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]