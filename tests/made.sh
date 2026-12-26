#!/usr/bin/env bash
# tests/made.sh FOLDER: a copy of this repository with the pins of the made-up
# log of tests/made.py. The program itself has no way to change its pins.
# Then, in FOLDER: bazel build //cli:attested_cli
#                  python3 tests/made.py bazel-bin/cli/attested_cli --gh
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$1"
git -C "$here" ls-files -z | rsync -a --from0 --files-from=- "$here/" "$1/"
change() {
  grep -qF "$2" "$1" || { echo "no '$2' in $1" >&2; exit 1; }
  sed -i "s#$2#$3#g" "$1"
}
# In the specification a text is a list of numbers.
numbers() { printf '%s' "$1" | od -An -v -tu1 | tr -s ' \n' ' ' | sed 's/^ //; s/ $//; s/ /, /g'; }
change "$1/review/src/lib.rt" "rekor.sigstore.dev - 4550998590437189948" "made.example - 77"
change "$1/review/specs/Lib.antt" "$(numbers "rekor.sigstore.dev - 4550998590437189948")" "$(numbers "made.example - 77")"
change "$1/review/src/lib.rt" "https://rekor.sigstore.dev" "https://made.example"
change "$1/review/src/lib.rt" "wNI9atQGlz+VWfO6LRygH4QUfY/8W4RFwiT5i5WRgB0=" \
  "2k7sgtKFEWXSq832vYdXLyPFFiyZdAkUG3hRhGkdx4A="
