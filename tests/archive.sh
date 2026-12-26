#!/bin/bash
# Same arguments as tools/release.sh. Leave the checked files for upload.
set -euo pipefail
cd "$(dirname "$0")/.."
name=attested-$1-linux-x86_64
work=$(mktemp -d)
trap 'rm -rf "${work:?}"' EXIT

tools/release.sh "$@"
mv .scratch/release "$work/first"
(umask 077; TAR_OPTIONS=--format=posix GZIP=-1 POSIXLY_CORRECT=1 tools/release.sh "$@")
diff -r "$work/first" .scratch/release
assets=$PWD/.scratch/release
first=$work/first/$name.tar.gz
tools/compare-archives.sh "$first" "$assets/$name.tar.gz"
# Change just one byte of the gzip timestamp. All members still match.
printf '\001' | dd of="$first" bs=1 seek=4 conv=notrunc status=none
if tools/compare-archives.sh "$first" "$assets/$name.tar.gz" > "$work/report"; then
  echo "the comparison missed a changed byte" >&2
  exit 1
fi
grep -qF "$(sha256sum "$first")" "$work/report"
(cd "$assets" && sha256sum -c "$name.tar.gz.sha256")
mkdir "$work/empty" "$work/home"
tar -xf "$assets/$name.tar.gz" -C "$work/empty"
folder=$work/empty/$name
cmp README.md "$folder/README.md"
cmp attested-batch "$folder/attested-batch"
cmp LICENSE "$folder/LICENSE"
git ls-files -z docs | while IFS= read -r -d '' file; do cmp "$file" "$folder/$file"; done
for project in bumpalo crossbeam fdlibm flume rustix; do
  grep -qF "third_party/$project/" "$folder/LICENSES-OF-OTHERS.txt"
done

cd "$folder"
env -i HOME="$work/home" PATH=/usr/bin:/bin LC_ALL=C bash -euo pipefail <<'CHECK'
cd examples
../attested verify vintage-0.1.0-linux-x86_64.tar.gz --bundle record.jsonl \
  --repo BackendCat/vintage --tag v0.1.0 --workflow release.yml --root trusted_root.jsonl > actual 2>&1
diff -u - actual <<'EXPECTED'
GitHub Actions signed a statement for this file.
  SHA-256    8a3ce6ac7db700ba34361a07b493841477e49371281cc01d15984087c9e8c13b
  asked      --repo BackendCat/vintage
  asked      --ref refs/tags/v0.1.0
  asked      --workflow .github/workflows/release.yml
  not asked  --commit 6981c4b49c7a5318d8159a77886c6efc6eb4ebd3
  not asked  --repo-id 1511986950
  told       trigger: push
  told       runner: github-hosted
  told       started by: https://github.com/BackendCat/vintage/.github/workflows/release.yml@refs/tags/v0.1.0
  told       name of the file: vintage-0.1.0-linux-x86_64.tar.gz
  told       signed at: 2026-12-26T02:36:56Z
This tells which workflow signed the file, not whether the file is harmless.
EXPECTED
CHECK
