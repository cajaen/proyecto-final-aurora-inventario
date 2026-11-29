FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

RUN addgroup --system aurora && adduser --system --ingroup aurora aurora

COPY requirements.txt ./
RUN python -m pip install --upgrade pip && python -m pip install -r requirements.txt

COPY . .
RUN chmod +x /app/scripts/start-production.sh && chown -R aurora:aurora /app

USER aurora

EXPOSE 8000
CMD ["/app/scripts/start-production.sh"]
