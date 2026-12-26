#!/bin/bash
# Makes the file of a release in `.scratch/release/`: an archive with the program and all licences. Beside it lies its SHA-256.
# This publishes nothing.
# Usage: tools/release.sh VERSION [PROGRAM]
# PROGRAM is what a build with all proofs made. Without it, that build is done first. PASSHASH, RATCHET and TREELOG name the folders of these
# libraries, at the versions in MODULE.bazel. Without them, the ones that Bazel fetched are taken.
set -euo pipefail

cd "$(dirname "$0")/.."
umask 022
unset TAR_OPTIONS GZIP POSIXLY_CORRECT
version=$1
[[ $version =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] && grep -Fxq "    version = \"$version\"," MODULE.bazel || {
  echo "expected the version in MODULE.bazel" >&2
  exit 1
}
if [[ -n $(git status --porcelain) ]]; then
  echo "there are changes without a commit, so nobody could make the same release" >&2
  exit 1
fi
if [[ $# -lt 2 ]]; then
  bazel build //cli:attested_cli
fi
program=${2:-bazel-bin/cli/attested_cli}
if [[ $(file -bL "$program") != *static* ]]; then
  echo "$program needs libraries of the system" >&2
  exit 1
fi
if [[ $("$program" --version) != "attested $version" ]]; then
  echo "$program is $("$program" --version), not $version" >&2
  exit 1
fi
if [[ -z ${PASSHASH:-} || -z ${RATCHET:-} || -z ${TREELOG:-} ]]; then
  libraries=$(bazel info output_base)/external
fi

name=attested-$version-linux-x86_64
mkdir -p .scratch
out=$(mktemp -d .scratch/pack.XXXXXXXX)
trap 'rm -rf "${out:?}"' EXIT
mkdir "$out/$name"
install -m 755 "$program" "$out/$name/attested"
install -m 755 attested-batch "$out/$name/attested-batch"
tools/licenses.sh "${PASSHASH:-$libraries/passhash+}" "${RATCHET:-$libraries/ratchet+}" "${TREELOG:-$libraries/treelog+}" > "$out/$name/LICENSES-OF-OTHERS.txt"

# Only tracked documents, linked files and example inputs belong in the archive.
git -c tar.umask=0022 archive HEAD -- \
  LICENSE README.md CHANGELOG.md docs CONTRIBUTING.md SECURITY.md examples/README.md examples/record.jsonl \
  examples/trusted_root.jsonl examples/vintage-0.1.0-linux-x86_64.tar.gz examples/gate/src/main.rt \
  cli/specs/Lib.antt review/src/lib.rt \
  review/specs/Lib.antt third_party/README.md hashing/src/lib.rt hashing/licenses/sha2-MIT MODULE.bazel | tar -xf - -C "$out/$name"

committed=$(git log -1 --format=%ct)
(
  cd "$out"
  tar --sort=name --owner=0 --group=0 --numeric-owner --mtime="@$committed" -c "$name" | gzip -n9 > "$name.tar.gz"
  sha256sum "$name.tar.gz" | tee "$name.tar.gz.sha256"
  rm -r "${name:?}"
)
# Leave no files from a previous version in the upload.
rm -rf .scratch/release
mv "$out" .scratch/release
trap - EXIT
