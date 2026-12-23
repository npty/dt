#!/bin/sh
# Puts the pinned Blood toolchain in .toolchain/ (about 210 MB). Changes nothing outside this folder.
set -eu
cd "$(dirname "$0")/.."
v=0.0.19
[ -x ".toolchain/toolchains/v$v/blood" ] && exit 0
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
curl -fsSL "https://github.com/anomalyco/blood/raw/v$v/tools/install/install.sh" -o "$tmp/install.sh"
sh "$tmp/install.sh" --version "$v" --root "$PWD/.toolchain" --no-default
