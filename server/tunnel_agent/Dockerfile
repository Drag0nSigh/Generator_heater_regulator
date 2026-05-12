FROM python:3.13

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

COPY requirements.txt pyproject.toml ./
COPY src ./src

RUN pip install --upgrade pip && \
    pip install -r requirements.txt && \
    pip install -e .

RUN useradd -r -u 10001 -s /usr/sbin/nologin tunnel
USER tunnel

EXPOSE 8080
CMD ["uvicorn", "tunnel_agent.asgi:app", \
     "--host", "0.0.0.0", "--port", "8080", \
     "--proxy-headers", "--forwarded-allow-ips=*", "--no-access-log"]
