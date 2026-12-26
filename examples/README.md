# Check a release offline

Run this in the examples folder of the unpacked archive.

```sh
../attested verify vintage-0.1.0-linux-x86_64.tar.gz --bundle record.jsonl \
  --repo BackendCat/vintage --tag v0.1.0 --workflow release.yml --root trusted_root.jsonl
```

The first line is "GitHub Actions signed a statement for this file."
The SHA-256 is 8a3ce6ac7db700ba34361a07b493841477e49371281cc01d15984087c9e8c13b.

These are public files from 26 December 2026. Leave the example archive packed.
It is the [vintage release](https://github.com/BackendCat/vintage/releases/download/v0.1.0/vintage-0.1.0-linux-x86_64.tar.gz).
The record is the bundle from [GitHub](https://api.github.com/repos/BackendCat/vintage/attestations/sha256:8a3ce6ac7db700ba34361a07b493841477e49371281cc01d15984087c9e8c13b)
without the download URL. The [Sigstore root](https://raw.githubusercontent.com/sigstore/root-signing/main/targets/trusted_root.json)
is a snapshot for this example. For a file of your own get a root independently.
See [how to get the root](../docs/root.md).
