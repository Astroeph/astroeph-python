#!/usr/bin/env bash
# Compiles the library for this computer into src/astroeph/; with the argument
# "macos-arm64" for Apple chips, on any Mac.
# Needs ../astroeph and ../astroeph-c beside this folder.
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
cd "$here/../astroeph-c"
source tools/env.sh
# setup.py puts these versions into the name of the wheel.
if [ "${1:-}" = macos-arm64 ]; then
  export MACOSX_DEPLOYMENT_TARGET=11.0
  cargo build --release --target aarch64-apple-darwin
  cp target/aarch64-apple-darwin/release/libastroeph.dylib "$here/src/astroeph/"
  exit
fi
if [ "$(uname -m)" = arm64 ]; then
  export MACOSX_DEPLOYMENT_TARGET=11.0
else
  export MACOSX_DEPLOYMENT_TARGET=10.12
fi
cargo build --release
case $(uname -s) in
  Darwin) file=libastroeph.dylib ;;
  Linux) file=libastroeph.so ;;
  *) file=astroeph.dll ;;
esac
cp "target/release/$file" "$here/src/astroeph/$file"
echo "src/astroeph/$file"
