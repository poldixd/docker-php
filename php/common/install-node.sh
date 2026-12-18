#!/bin/sh
set -eu

# npm is supplied with the pinned official Node image; avoid curl | bash.
ln -s /usr/local/lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm
ln -s /usr/local/lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx
npm install --global corepack@0.36.0
corepack enable
corepack install --global yarn@4.18.1
rm -rf /root/.npm
