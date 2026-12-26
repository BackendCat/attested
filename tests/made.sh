#!/usr/bin/env bash
# Builds the program with the pins of the made-up log of tests/made.py, from copies of review/ and cli/ in tests/made/. The program itself
# has no option for that. Then: python3 tests/made.py bazel-bin/tests/made/cli/attested_cli [--gh]
# BUILD is the command that builds a label.
set -euo pipefail
cd "$(dirname "$0")/.."
made=tests/made
rm -rf "${made:?}"
mkdir "$made"
cp -r review cli "$made"
# In the specification a text is a list of numbers.
numbers() { printf '%s' "$1" | od -An -v -tu1 | tr -s ' \n' ' ' | sed 's/^ //; s/ $//; s/ /, /g'; }
change() {
  grep -qF "$2" "$made/$1" || { echo "no '$2' in $1" >&2; exit 1; }
  sed -i "s#$2#$3#g" "$made/$1"
}
old="rekor.sigstore.dev - 4550998590437189948"
new="made.example - 77"
change review/src/lib.rt "$old" "$new"
change review/specs/Lib.antt "$(numbers "$old")" "$(numbers "$new")"
change review/src/lib.rt "https://rekor.sigstore.dev" "https://made.example"
change review/src/lib.rt "wNI9atQGlz+VWfO6LRygH4QUfY/8W4RFwiT5i5WRgB0=" "2k7sgtKFEWXSq832vYdXLyPFFiyZdAkUG3hRhGkdx4A="
change cli/BUILD.bazel '"//review"' '"//tests/made/review"'
${BUILD:-bazel build} "${MODULE:-}//$made/cli:attested_cli"
