# Agent instructions

## Commits

All commits must follow [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/). CI runs commitlint on pull requests and rejects invalid messages.

Format: `<type>(optional scope): <description>` in lowercase imperative mood, under 72 characters.

Types used in this repo:

- `feat:` a new user-facing feature. Bumps the minor version on release.
- `fix:` a bug fix. Bumps the patch version on release.
- `feat!:` or a `BREAKING CHANGE:` footer for incompatible changes. Bumps the major version.
- `ci:` changes to GitHub Actions workflows, commitlint, or release-please config. No release.
- `chore:` maintenance such as dependency pins, tooling, or config. No release.
- `docs:` README and documentation only. No release.
- `chore(deps):` dependency updates (Dependabot uses this form). No release.

Rules:

- One logical change per commit. Keep feature code, CI, and docs in separate commits so each is easy to review.
- Don't commit downloaded media (`downloads/`), `node_modules/`, or `.playwright-mcp/`. They're gitignored.
- Only use `feat:` or `fix:` for changes that should appear in a release. Using `feat:` for a refactor or a docs change creates an unnecessary release.
- Don't edit `.release-please-manifest.json` by hand. release-please manages it.

## Releases

release-please runs on every push to `master`. It keeps one open Release PR with the next version and changelog. A release happens only when that PR is merged, which creates the tag, the GitHub Release, and the ghcr.io image.

Don't create tags by hand. Don't merge a Release PR without the user's approval.

## Checks before committing

- Run `npx commitlint --from <base> --to HEAD` to validate messages.
- Confirm `git status` shows only the intended files.
