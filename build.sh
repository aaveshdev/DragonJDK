#!/bin/sh
# Builds DragonJDK with an installed Dragon.
#   ./build.sh                      this computer, into bin/
#   ./build.sh windows-x64          another system, into dist/windows-x64/bin/
#   DRAGON=/path/to/dragon ./build.sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)

case "$(uname -s) $(uname -m)" in
    "Linux x86_64") HOST=linux-x64 ;;
    "Linux aarch64") HOST=linux-arm64 ;;
    *) HOST= ;;
esac
TARGET=${1:-$HOST}
case "$TARGET" in
    linux-x64|linux-arm64|windows-x64) ;;
    "") echo "Name a target: linux-x64, linux-arm64 or windows-x64" >&2; exit 1 ;;
    *) echo "Unsupported target: $TARGET" >&2; exit 1 ;;
esac

DRAGON=${DRAGON:-$(command -v dragon || echo "$HOME/.dragon/dragon")}
if [ ! -x "$DRAGON" ]; then
    echo "Dragon was not found. Install it from https://dragon-lang.org/downloads or set DRAGON=/path/to/dragon" >&2
    exit 1
fi

DIR="$ROOT/dist/$TARGET/bin"
if [ "$TARGET" = "$HOST" ]; then DIR="$ROOT/bin"; fi
EXE=
case "$TARGET" in windows-*) EXE=.exe ;; esac

mkdir -p "$DIR/runtime"
TMP="$DIR/dragonjdk.tmp$EXE"
trap 'rm -f "$TMP"' EXIT
"$DRAGON" -c "$ROOT/src/main.dgn" --generic --target "$TARGET" -o "$TMP"
mv "$TMP" "$DIR/dragonjdk$EXE"

# jexe compiles these into the programs it makes.
cp "$ROOT"/src/*.dgn "$DIR/runtime/"
for tool in java javac javap jar javadoc jdeps verify jexe; do
    case "$TARGET" in
        windows-*) printf '@echo off\r\n"%%~dp0dragonjdk.exe" %s %%*\r\n' "$tool" > "$DIR/$tool.cmd" ;;
        *) printf '#!/bin/sh\nexec "$(dirname "$0")/dragonjdk" %s "$@"\n' "$tool" > "$DIR/$tool"; chmod +x "$DIR/$tool" ;;
    esac
done
echo "Built $DIR/dragonjdk$EXE"
