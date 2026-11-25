# youtube-downloader

A Docker image that runs anywhere and gives you a web UI to download YouTube videos to the machine it runs on.

![Download queue and library](docs/preview.png)

## Setup

Requires Docker with Compose. Images are published for Raspberry Pi 3 (64-bit OS) and Apple Silicon Macs.

The image is private, so log in once with a GitHub token that has the `read:packages` scope. Create one at [GitHub token settings](https://github.com/settings/tokens). Use a classic token, since fine-grained tokens don't support `read:packages` for ghcr.io.

Then log in:

```sh
echo "$GITHUB_TOKEN" | docker login ghcr.io -u <your-github-username> --password-stdin
```

Then start the app:

```sh
docker pull ghcr.io/nickspaargaren/youtube-downloader:latest
docker compose pull
docker compose up -d
```

Or, without Compose, run the container directly:

```sh
docker run -d --name ytdl --restart unless-stopped \
  -p 127.0.0.1:8000:8000 \
  -v "$PWD/youtube-downloads:/downloads" \
  ghcr.io/nickspaargaren/youtube-downloader:latest
```

Stop and remove it with `docker rm -f ytdl`.

Open http://localhost:8000, paste a URL, and click **Add to queue**. Downloads run one at a time in the background, so you can close the page and come back later. The queue and library update live without reloading.

## Files

Downloads are saved to the `downloads/` folder next to `docker-compose.yml`. Each video gets a thumbnail, and the library on the page has a Delete button that removes both. Finished downloads move from the queue to the library. Failed jobs stay in the queue with their error until you remove them; the last 50 are kept, and the job history is stored in `downloads/jobs.db`.

## API

The API is documented at http://localhost:8000/schema (Scalar UI), with the raw OpenAPI 3.1 schema at `/schema/openapi.json`.

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/jobs` | Queue a download (`{"url": "...", "format": "video" \| "audio"}`) |
| GET | `/api/jobs` | List queued, running, and recent finished jobs |
| DELETE | `/api/jobs/{id}` | Remove a finished job |
| GET | `/api/events` | Live updates (Server-Sent Events) |
| GET | `/api/library` | List files in the library |
| DELETE | `/api/library/{name}` | Delete a file and its thumbnail |

## Update / stop

```sh
docker compose pull && docker compose up -d   # update to the latest release
docker compose down                           # stop
```

To pin a version, change the tag in `docker-compose.yml` (for example `:1.0` or `:1.0.0`).

## Local development

The app is Python with [Litestar](https://litestar.dev) and uvicorn. Install the pinned dependencies, fetch the Scalar API docs script (the Docker build does this automatically), and run the server:

```sh
pip install -r requirements.txt
mkdir -p app/static/vendor && curl -fsSL https://cdn.jsdelivr.net/npm/@scalar/api-reference@1.83.0 -o app/static/vendor/scalar.js
DOWNLOADS_DIR=./downloads uvicorn app.main:app --port 8000
```

`yt-dlp` and `ffmpeg` must be on your `PATH`.

## Releases

Releases are managed by [release-please](https://github.com/googleapis/release-please). Commits must follow [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/); pull requests are checked by commitlint.

The flow:

1. Push commits to `master`. release-please runs on every push.
2. It opens or updates one Release PR titled `chore(master): release X.Y.Z`. The version comes from your commits: `fix:` bumps the patch, `feat:` the minor, and `feat!:` or a `BREAKING CHANGE:` footer the major. `docs:`, `chore:`, and `ci:` don't create a release.
3. The Release PR contains the version bump and the changelog. Nothing is released yet.
4. Merging the Release PR creates the `vX.Y.Z` tag, the GitHub Release, and the ghcr.io image.

Don't create tags by hand, and don't edit `.release-please-manifest.json`. release-please manages both.

Commit conventions for contributors and coding agents are in [AGENTS.md](AGENTS.md).

## Commit checks (commitlint)

Pull requests are checked by `.github/workflows/commitlint.yml`. To run the same check locally:

```sh
npm install
npx commitlint --from origin/master --to HEAD --verbose
```

The rules live in `commitlint.config.js` and extend `@commitlint/config-conventional`. To check only your latest commit:

```sh
npx commitlint --from HEAD~1 --to HEAD
```

Husky runs commitlint on every commit. It's installed by `npm install`, which runs the `prepare` script. A commit with a non-conventional message is rejected before it's created.
