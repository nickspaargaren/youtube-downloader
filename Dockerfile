FROM python:3.15-alpine@sha256:0f9552bb28711333da16915ec146f5e6bb44a7fdac9ced15dc17c2e0206346dd AS build
COPY --from=ghcr.io/astral-sh/uv:0.13.9@sha256:d3b601f0c7b118bc1753febf7c41cc80981df678445e0254284eecf84db79a7d /uv /bin/uv
COPY requirements.txt /requirements.txt
RUN uv venv /venv && VIRTUAL_ENV=/venv uv pip install -r /requirements.txt

FROM python:3.15-alpine@sha256:0f9552bb28711333da16915ec146f5e6bb44a7fdac9ced15dc17c2e0206346dd
RUN apk add --no-cache ffmpeg deno \
    && adduser -D app \
    && mkdir /downloads && chown app /downloads
COPY --from=build /venv /venv
COPY app /app/app
ADD --checksum=sha256:dca741e8aac648751e3787945440eee5856ef11064c85753533168440c22f1c9 --chmod=644 https://cdn.jsdelivr.net/npm/@scalar/api-reference@1.83.0 /app/app/static/vendor/scalar.js
ARG APP_VERSION=dev
ENV APP_VERSION=$APP_VERSION
ENV PATH=/venv/bin:$PATH
WORKDIR /app
USER app
VOLUME /downloads
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--timeout-graceful-shutdown", "5"]
