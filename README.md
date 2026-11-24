# youtube-downloader

Minimal yt-dlp container with a localhost web UI. Paste a YouTube URL, and the video is saved to `downloads/` next to `docker-compose.yml`.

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

Open http://localhost:8000, paste a URL, and click **Download**.

## Files

Downloads are saved to the `downloads/` folder next to `docker-compose.yml`. Each video gets a thumbnail, and the list on the page has a Delete button that removes both.

## Update / stop

```sh
docker compose pull && docker compose up -d   # update to the latest release
docker compose down                           # stop
```

To pin a version, change the tag in `docker-compose.yml` (for example `:1.0` or `:1.0.0`).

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
