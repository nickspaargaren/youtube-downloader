# youtube-downloader

Minimal yt-dlp container with a localhost web UI. Paste a YouTube URL, and the video is saved to a Docker volume.

## Setup

Requires Docker with Compose. Builds for macOS (Apple Silicon) and Raspberry Pi 3 running 64-bit OS.

```sh
docker compose up -d --build
```

Open http://localhost:8000, paste a URL, and click **Download**.

## Files

Downloads are saved to the `downloads/` folder next to `docker-compose.yml`.

## Stop / update

```sh
docker compose down          # stop (volume is kept)
docker compose up -d --build # rebuild after changes
```

## Multi-arch builds (optional)

The image is built for the host architecture by default. For a Raspberry Pi 3 (64-bit OS) built from a Mac:

```sh
docker buildx build --platform linux/arm64 -t youtube-downloader --load .
```
