#!/bin/sh
set -eu

case "$INSTALL_CHROMIUM" in
    false) exit 0 ;;
    true) ;;
    *) echo 'INSTALL_CHROMIUM must be true or false' >&2; exit 1 ;;
esac

export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y --no-install-recommends chromium
npx --yes playwright@1.64.0 install-deps
apt-get clean
rm -rf /var/lib/apt/lists/* /root/.npm
