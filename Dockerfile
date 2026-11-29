FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

RUN addgroup --system mercadex && adduser --system --ingroup mercadex mercadex

COPY requirements.txt ./
RUN python -m pip install --upgrade pip && python -m pip install -r requirements.txt

COPY . .
RUN chmod +x /app/scripts/start-production.sh && chown -R mercadex:mercadex /app

USER mercadex

EXPOSE 8000
CMD ["/app/scripts/start-production.sh"]
