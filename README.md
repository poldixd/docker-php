# Docker PHP Image

Personal PHP CLI images for testing Laravel applications in CI, published as
[`poldixd/php`](https://hub.docker.com/r/poldixd/php).

Supported tags: `8.2`, `8.3`, `8.4`, `8.5`, `8.6`, plus a `-chromium` variant of each.
All are built for `linux/amd64` and `linux/arm64` on Debian Trixie.

## Included tools

- Composer, Node.js 26 (including its bundled npm), Corepack and Yarn.
- MySQL/MariaDB client, Git, SSH client and rsync.
- PHP extensions for MySQL, PostgreSQL, SQLite, Redis, MongoDB, image processing,
  and Xdebug coverage. See `php/common/install.sh` for the shared installation.
- ImageMagick and Ghostscript, with PDF conversion explicitly allowed.
- Chromium and Playwright system dependencies **only** in `-chromium` images.
  Playwright browsers and the project's Playwright package are not preinstalled.

Xdebug coverage is enabled by default, so `pest --coverage` works without extra
configuration. Set `XDEBUG_MODE=off` in jobs that do not need coverage to avoid
its overhead. PCOV is not installed.
PHP 8.6 uses [Xdebug `3.6.0alpha1`](https://xdebug.org/updates), which adds
PHP 8.6 support, and [Redis `6.4.0RC1`](https://pecl.php.net/package/redis/6.4.0RC1)
for PHP 8.6 compatibility. These are prereleases; earlier PHP versions keep
Xdebug `3.5.3` and Redis `6.3.0`.

PHPCS is no longer installed globally: declare lint tools in your application's
`composer.json` and use the versions recorded in its `composer.lock`.

## Build locally

Run from the repository root. The existing Dockerfile paths are unchanged;
installation logic and the ImageMagick policy are shared in `php/common/`.
The default target also runs the smoke tests.

```bash
docker build --build-arg INSTALL_CHROMIUM=false \
  -t poldixd/php:8.4 -f php/8.4/Dockerfile .

docker build --build-arg INSTALL_CHROMIUM=true \
  -t poldixd/php:8.4-chromium -f php/8.4/Dockerfile .
```

For troubleshooting only, `--target runtime` skips the smoke tests.

## Use in GitLab CI

```yaml
test:
  stage: test
  image: poldixd/php:8.4
  script:
    - composer install --no-interaction --prefer-dist
    - php vendor/bin/pest --coverage
```

For browser tests, use `poldixd/php:8.4-chromium`. Configure your browser tool
explicitly when using system Chromium (`/usr/bin/chromium`). A root-run Chromium
needs `--no-sandbox`; use it for trusted application tests. Playwright projects
that use downloaded browsers should install the browser version matching their
locked Playwright package. System dependencies here are pinned to Playwright
1.64.0 and may need updating when your project upgrades Playwright.

## Builds and maintenance

Pull requests build and test both variants on native AMD64 without registry
credentials. New commits cancel older runs of the same PR. Each build job has
a 30-minute timeout and a failure cancels the remaining PR builds.

PRs and main pushes select the PHP versions whose directories changed. Edits
to `README.md`, `LICENSE` or `.github/dependabot.yml` alone skip image builds.
Shared files and unknown paths select every version. A main push uses this
selection only when the previous tip matches the last successful main push.
After a skipped or failed push, a force push, or an unavailable run history,
all versions are built. Manual and weekly runs also build all versions.
Use `Image checks` as the required branch-protection check. It covers skipped
builds as well as build and publication failures.

Main pushes, manual runs and weekly runs use separate native AMD64 and ARM64
runners. Each runner builds the base image first, then reuses the PHP and Node
layers for Chromium. PHP extensions are compiled before Node and Composer are
added, so tool updates can reuse them. Both variants run their own smoke tests
on every build, including SQLite, Xdebug coverage, PDF conversion, command-line
tools and a Chromium launch on the browser variant.

Only main publishes images and writes the BuildKit cache. Each PHP version
and architecture shares one cache across variants, exported from the Chromium
build. Weekly builds refresh Debian packages before reusing the new base.
After all selected builds pass, one job checks the digests for both architectures
and publishes the multi-platform tags in sequence. A Docker Hub failure can
leave some tags updated and others unchanged.

PHP, Composer, Node and the extension installer use explicit release tags.
Dependabot checks Dockerfiles every weekday at 08:00 Europe/Berlin and GitHub
Actions every Monday at the same time. It groups updates for each shared tool
across the PHP directories. Shared PECL versions are pinned in
`php/common/install.sh`, Corepack and Yarn in `php/common/install-node.sh`,
and Playwright in `php/common/install-chromium.sh`.
PHP 8.6's Redis and Xdebug overrides are pinned in its Dockerfile.
Its build also aliases the removed `XtOffsetOf` macro to `offsetof` for the
pinned PECL releases. Keep all Dockerfiles' tool image versions in sync.
Debian packages and upstream image tags remain mutable;
these builds are not bit-for-bit reproducible.

## Contributing

Feel free to create a pull request.

## Credits

Special thanks to [edbizarro](https://github.com/edbizarro).
