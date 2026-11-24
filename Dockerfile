FROM python:3.12-alpine@sha256:c5ba3deef00c7758561a0f03c26f44f10589263d40e732b8748e0d1f38f6dd89 AS build
COPY --from=ghcr.io/astral-sh/uv:0.13.9@sha256:d3b601f0c7b118bc1753febf7c41cc80981df678445e0254284eecf84db79a7d /uv /bin/uv
RUN uv venv /venv && VIRTUAL_ENV=/venv uv pip install yt-dlp==2026.11.23

FROM python:3.12-alpine@sha256:c5ba3deef00c7758561a0f03c26f44f10589263d40e732b8748e0d1f38f6dd89
RUN apk add --no-cache ffmpeg deno \
    && adduser -D app \
    && mkdir /downloads && chown app /downloads
COPY --from=build /venv /venv
COPY app.py /app/app.py
ARG APP_VERSION=dev
ENV APP_VERSION=$APP_VERSION
ENV PATH=/venv/bin:$PATH
USER app
VOLUME /downloads
EXPOSE 8000
CMD ["python", "/app/app.py"]
