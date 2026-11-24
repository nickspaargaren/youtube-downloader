# Changelog

## [1.5.0](https://github.com/nickspaargaren/youtube-downloader/compare/v1.4.1...v1.5.0) (2026-11-24)


### Features

* show processing phase in the queue ([#20](https://github.com/nickspaargaren/youtube-downloader/issues/20)) ([36e106c](https://github.com/nickspaargaren/youtube-downloader/commit/36e106c0604c61514410519c6fd03ba4d05ccca1))

## [1.4.1](https://github.com/nickspaargaren/youtube-downloader/compare/v1.4.0...v1.4.1) (2026-11-24)


### Bug Fixes

* show queued downloads immediately with a placeholder ([7ed13f9](https://github.com/nickspaargaren/youtube-downloader/commit/7ed13f9fe8cac8280dca3681578ec55fdf39983f))

## [1.4.0](https://github.com/nickspaargaren/youtube-downloader/compare/v1.3.1...v1.4.0) (2026-11-24)


### Features

* add background download worker and job routes ([348d0aa](https://github.com/nickspaargaren/youtube-downloader/commit/348d0aa871a039ed5a7e1d84dedd737167ced601))
* add openapi docs ([a8e4ff6](https://github.com/nickspaargaren/youtube-downloader/commit/a8e4ff6fc1cb8d9119ecaf5224b387ce379e4b12))
* add sqlite job store ([4f0f1f2](https://github.com/nickspaargaren/youtube-downloader/commit/4f0f1f2c506f5664741be53595b959e91b8448f4))
* move finished downloads from the queue to the library ([af53654](https://github.com/nickspaargaren/youtube-downloader/commit/af53654a5ed487150c7c3ce25c7e7f48aade0cc2))
* show live download queue and progress in the ui ([adceaa6](https://github.com/nickspaargaren/youtube-downloader/commit/adceaa623a6dc17643960a763663004fa6a09b2d))
* show thumbnail, title and progress for running downloads ([2983c15](https://github.com/nickspaargaren/youtube-downloader/commit/2983c15deabf44618455215b986e4218f72fef4f))
* stream job updates over server-sent events ([6ae8abd](https://github.com/nickspaargaren/youtube-downloader/commit/6ae8abd102c375e883a2a4d5a92098df557d8b7a))


### Bug Fixes

* hide queued and running downloads until title and thumbnail are known ([234c0a2](https://github.com/nickspaargaren/youtube-downloader/commit/234c0a21842abe307ef606ddf7995767b21cda20))
* improve layout of failed and library rows ([03c9cbe](https://github.com/nickspaargaren/youtube-downloader/commit/03c9cbe64a88fe972a1a3e5310da42f80d94cd60))

## [1.3.1](https://github.com/nickspaargaren/youtube-downloader/compare/v1.3.0...v1.3.1) (2026-11-24)


### Bug Fixes

* re-download videos deleted from the library ([2cc0209](https://github.com/nickspaargaren/youtube-downloader/commit/2cc0209dd8e93c26f3b50a15b6c41b3918956776))
* remove product name from eyebrow on download page ([1e2a532](https://github.com/nickspaargaren/youtube-downloader/commit/1e2a53288e79c81c3bb76eb640face287465c47d))
* show clear messages for failed downloads and deletes ([0722236](https://github.com/nickspaargaren/youtube-downloader/commit/0722236d0237d14443ea4470a6f1e2ce692636e3))

## [1.3.0](https://github.com/nickspaargaren/youtube-downloader/compare/v1.2.2...v1.3.0) (2026-11-24)


### Features

* redesign download page with library view ([263d51e](https://github.com/nickspaargaren/youtube-downloader/commit/263d51e66e5314d89fa5534cfe95a1334f57c61a))

## [1.2.2](https://github.com/nickspaargaren/youtube-downloader/compare/v1.2.1...v1.2.2) (2026-11-24)


### Bug Fixes

* prefer h264 so videos play in safari ([#12](https://github.com/nickspaargaren/youtube-downloader/issues/12)) ([3a807b4](https://github.com/nickspaargaren/youtube-downloader/commit/3a807b43a4a5c0f582a52252b771b97b67978e29))

## [1.2.1](https://github.com/nickspaargaren/youtube-downloader/compare/v1.2.0...v1.2.1) (2026-11-24)


### Bug Fixes

* restore download form script ([a843e7c](https://github.com/nickspaargaren/youtube-downloader/commit/a843e7c7b4b2d08f71cf7beaedc0e64bb50d040d))

## [1.2.0](https://github.com/nickspaargaren/youtube-downloader/compare/v1.1.1...v1.2.0) (2026-11-24)


### Features

* show docker image version in ui ([64f2b4e](https://github.com/nickspaargaren/youtube-downloader/commit/64f2b4eb65d67bd87a04007eb785b28b2dfb2997))

## [1.1.1](https://github.com/nickspaargaren/youtube-downloader/compare/v1.1.0...v1.1.1) (2026-11-24)


### Bug Fixes

* finish downloads when the client disconnects ([92fdf38](https://github.com/nickspaargaren/youtube-downloader/commit/92fdf3812075c05880db0a1bd0884b258be694f1))
* show yt-dlp errors on the download page ([b5da249](https://github.com/nickspaargaren/youtube-downloader/commit/b5da249802831fe59cde35150dd0fcb1f583580f))

## [1.1.0](https://github.com/nickspaargaren/youtube-downloader/compare/v1.0.0...v1.1.0) (2026-11-24)


### Features

* add audio-only mp3 download option ([a7a39ce](https://github.com/nickspaargaren/youtube-downloader/commit/a7a39cea744f84ad3b0921f3e308f7d34d4d043c))
* mark SponsorBlock segments as chapters ([750045d](https://github.com/nickspaargaren/youtube-downloader/commit/750045d499feab71bf7af3e188acb9542342ff49))
* skip videos that were already downloaded ([57d3641](https://github.com/nickspaargaren/youtube-downloader/commit/57d36412ced72d1350ddfb8af1c2cded62f0629e))

## 1.0.0 (2026-11-24)


### Features

* add docker compose setup with bind-mounted downloads ([236a905](https://github.com/nickspaargaren/youtube-downloader/commit/236a9054be14030febdbde1d787f7542cae2d8f4))
* add Dockerfile with pinned yt-dlp, uv and python base ([99c2677](https://github.com/nickspaargaren/youtube-downloader/commit/99c26774e7bf65a1ffa47a15cab266b4a13dfcf0))
* add web UI with progress bar, file list, thumbnails and delete ([857caf7](https://github.com/nickspaargaren/youtube-downloader/commit/857caf78d4506a25a42e84e24f51cb1361eaf8e2))
