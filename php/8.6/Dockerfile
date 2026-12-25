# syntax=docker/dockerfile:1
FROM node:26.15.1-trixie-slim AS node
FROM composer/composer:2.11.4-bin AS composer
FROM mlocati/php-extension-installer:2.13.4 AS extensions

FROM php:8.6.1-cli-trixie AS base
# PHP 8.6 support currently requires these extension prereleases.
ARG REDIS_VERSION=6.4.0RC1
# Install the upstream release tag; this prerelease is not on PECL.
ARG XDEBUG_SOURCE=xdebug/xdebug@3.6.0alpha1

COPY --from=extensions /usr/bin/install-php-extensions /usr/local/bin/install-php-extensions

# Pinned PECL releases still use XtOffsetOf, removed in PHP 8.6.
RUN --mount=type=bind,source=php/common/install.sh,target=/tmp/install.sh \
    CFLAGS="$CFLAGS -DXtOffsetOf=offsetof" sh /tmp/install.sh
COPY php/common/imagemagick-policy.xml /etc/ImageMagick-7/policy.xml

COPY --from=node /usr/local/bin/node /usr/local/bin/node
COPY --from=node /usr/local/lib/node_modules/npm /usr/local/lib/node_modules/npm
RUN --mount=type=bind,source=php/common/install-node.sh,target=/tmp/install-node.sh \
    sh /tmp/install-node.sh
COPY --from=composer /composer /usr/local/bin/composer

FROM base AS runtime
ARG INSTALL_CHROMIUM=false
RUN --mount=type=bind,source=php/common/install-chromium.sh,target=/tmp/install-chromium.sh \
    sh /tmp/install-chromium.sh

ENV PATH="./vendor/bin:/usr/local/bin:$PATH"

WORKDIR /var/www

FROM runtime AS test
RUN --mount=type=bind,source=tests,target=/tmp/image-tests \
    sh /tmp/image-tests/smoke.sh "$INSTALL_CHROMIUM"
