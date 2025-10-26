# Getting our base image
FROM python:3.11-alpine3.15

WORKDIR /app
COPY . .

RUN pip install -r requirements.txt --no-cache-dir

CMD python app.py
