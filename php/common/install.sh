#!/bin/sh
set -eu
export DEBIAN_FRONTEND=noninteractive

apt-get update
apt-get install -y --no-install-recommends \
    bash ca-certificates curl ghostscript imagemagick git \
    libatomic1 libstdc++6 mariadb-client openssh-client rsync unzip

# The installer manages and removes its own temporary build dependencies.
install-php-extensions \
    bcmath bz2 calendar exif gd gmp imagick-3.8.1 intl \
    mongodb-2.5.5 mysqli opcache pcntl pdo_mysql pdo_pgsql pgsql \
    "redis-${REDIS_VERSION:-6.3.0}" soap sockets "${XDEBUG_SOURCE:-xdebug-3.5.3}" xsl zip

printf '%s\n' 'memory_limit=-1' > /usr/local/etc/php/conf.d/zz-ci.ini
printf '%s\n' 'xdebug.mode=coverage' > /usr/local/etc/php/conf.d/zz-xdebug.ini

apt-get clean
rm -rf /var/lib/apt/lists/* /tmp/pear
