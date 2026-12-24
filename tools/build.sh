#!/usr/bin/env bash
# Compiles the library for this computer into src/astroeph/.
# Needs ../astroeph and ../astroeph-c beside this folder.
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
cd "$here/../astroeph-c"
source tools/env.sh
# setup.py puts these versions into the name of the wheel.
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
