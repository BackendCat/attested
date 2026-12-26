# Verification notes

## Which question is answered

For a GitHub Actions signing certificate issued by Fulcio, does a
logged DSSE statement name the SHA-256 of these bytes? Are the source
repository, signer and requested constraints the ones in the certificate?
The statement must have in-toto type v1 and predicate type
`https://slsa.dev/provenance/v1`. Its predicate contents are supplied
by the workflow. In particular, the source commit printed here comes
from the certificate. The log supplies the time.

Compare the [gh attestation verify manual](https://cli.github.com/manual/gh_attestation_verify)
and [cosign verify-blob-attestation](https://github.com/sigstore/cosign/blob/main/doc/cosign_verify-blob-attestation.md).
The names below refer to the same inputs or checks. Policies differ.

| attested | gh attestation verify | cosign verify-blob-attestation |
| --- | --- | --- |
| FILE and `--bundle` | artifact and `--bundle` | blob and `--bundle` |
| `--repo` and `--workflow` | `--repo`, `--signer-workflow OWNER/NAME/PATH` | `--certificate-identity` for the full signer URI |
| GitHub Actions issuer | GitHub Actions | `--certificate-oidc-issuer https://token.actions.githubusercontent.com` |
| `--ref`, `--commit` | `--source-ref`, `--source-digest` | separate source constraints here |
| SLSA v1 | `--predicate-type https://slsa.dev/provenance/v1` | `--type` selects the predicate |
| `--root` | `--custom-trusted-root` | `--trusted-root` |

The signing workflow must be under `.github/workflows/` in the source
repository and at the source ref. Paths with `@` are unsupported.
A caller in another repository cannot satisfy the signer constraint.
Use `--repo-id` for an exact decimal repository number. A check without
`--commit` still needs a full commit in the certificate.

## Formats and limits

Use [the public root](trust.md), one JSON object. Use one Sigstore
v0.3 JSON bundle or GitHub JSONL. Each line of JSONL must parse and
pass the bundle field check. A blank record, duplicate keys, aliases
or unknown bundle fields can invalidate the file. The signed statement
can have additional fields. The first record meeting the policy wins.
If none does, stderr gives the failed checks. Treat all values in a
refusal as untrusted. Do not copy the reported values into the policy
to get a match. On a digest mismatch check the exact release asset.
On a trust failure refresh the root independently and fetch the bundle
again. For timestamp-only release records request build provenance with
`gh attestation download FILE --repo OWNER/NAME --predicate-type https://slsa.dev/provenance/v1`.
A publisher may have none.

| Input | Inclusive bound |
| --- | --- |
| File | 134217728 bytes (128 MiB) |
| Entire bundle file, entire root file | 1048576 bytes each |
| Records in bundle file | 30 |
| JSON depth, fields per object, including decoded statement | 128, 256 |
| Authorities, certificate logs, transparency logs | 8 each |
| Merkle siblings | 64 of 32 bytes each |
| Paths to local files | 4095 bytes each |
| Repository, workflow, source ref, decimal repository number | 1024 printable ASCII bytes each |
| Commit | 40 lower-case hex digits |

One leaf certificate, one certificate log signature, one DSSE signature
and one Rekor v1 entry with signed time and signed checkpoint. P-256
and P-384. No RFC 3161 timestamps, private roots or Rekor v2. Root
times use UTC seconds with optional three-digit milliseconds. Use
padded standard base64. [Trust and freshness](trust.md) are separate
from the time checks.

The duplicate-key scan compares a name with those remaining in its
object. In one local run of the [width benchmark](../tests/width/src/main.rt)
before the bound, 2000, 4000, 8000 and 16000 distinct fields took
about 2, 9, 35 and 96 ms. The new linear scan counts unquoted colons
by level before parsing. It refused 16000 fields in about 2 ms.
At most 255 later names per key remain for the decoded check.
Direct users of `statement::strict` on untrusted bytes should call
`statement::narrow` first. The CLI and Sigstore wire readers do so.

## What the proofs cover

- [IsAttested](../attested/specs/Lib.antt) and IsSigned have both
  directions for decoded inputs. The signer, statement signature,
  subject digest and name, certificate chain, log body, time and tree
  are checked together. The failed branch supplies the reason. A second
  verifier does not try to guess why it failed.
- [The Merkle adapter](../merkle/specs/PathProof.antt) proves both
  directions for the same signed root, entry, position, size and all
  siblings. It checks the width on both sides and reverses the path for
  [treelog](https://github.com/BackendCat/treelog/tree/3e2dded6f11b978d90adb40aedc217d61c60f456).
  Its tree interpretation assumes distinct hashes for distinct inputs
  among the inputs compared.
- [The wire reader](../sigstore/src/lib.rt) proves both directions for
  a string member decoded as base64, assuming byte values in the
  converse. Full completeness of the wire readers is open. Success
  proves existence of decoded evidence. It does not prove a unique
  decoding of the whole bundle file.
- [review](../review/specs/Lib.antt) checks the five policy fields.
  [The command](../cli/specs/Lib.antt) ties exit zero to the complete
  reads of the three files named by the arguments, including the default
  root when omitted. The proof includes selected trust records for
  those root bytes, the five requested constraints, verified evidence
  for the file digest and a full write of the corresponding verdict
  including the newline. The file sessions reach EOF. The theorem
  does not specify a complete wire decoder or protect a pathname
  from later changes.

## Comparisons on 2026-12-26

gh 2.105.0 used its default predicate and a local root. All artifacts
were read as data. No published executable was run.

| Inputs | Both accepted | Both refused | gh alone accepted | attested alone accepted |
| --- | ---: | ---: | ---: | ---: |
| Individual release records | 19 | 18 | 0 | 0 |
| Whole multi-record downloads | 4 | 1 | 0 | 0 |
| Single-byte edits | 0 | 10562 | 37 | 0 |
| GitHub DSSE comparison with conformance fixtures | 1 | 14 | 0 | 0 |
| Generated fixtures with a test-only log pin | 19 | 66 | 18 | 0 |

### Releases

For each row, in its own directory, use the commands below. Rows
marked * use the SLSA filter shown above. Compare each line separately
and also the whole download. Both gh's original multi-root output
and the extracted public root gave the same results with gh.

```sh
gh release download "$tag" -R "$repo" -p "$asset" -O file
gh attestation download file --repo "$repo"
python3 tests/compare.py ./attested file sha256:*.jsonl "$repo" trusted_root.json
```

Current and old refer to the two independently pinned Rekor trees.
Both tools accepted all 13 current and six of seven old build records.
The remaining old record uses a reusable signer in
`taiki-e/github-actions`. The requested source repository alone did
not authorize that signer. The 17 release records carry
`https://in-toto.io/attestation/release/v0.2` and timestamp evidence.
gh found no matching SLSA provenance there. This CLI refuses the
unsupported timestamp format. A mixed download from pnpm succeeded
on its build record.

| Repository | Tag | Asset | Per-line result |
| --- | --- | --- | --- |
| BackendCat/turnabout | v0.2.1 | turnabout | current, current |
| BackendCat/unsatcert | v0.2.1 | unsatcert-0.2.1-linux-x86_64.tar.gz | current, current |
| BurntSushi/ripgrep | 16.0.0 | ripgrep-16.0.0-i686-pc-windows-msvc.zip | old |
| anchore/grype | v0.124.0 | grype_0.124.0_checksums.txt | release refused |
| anchore/syft | v1.58.0 | syft_1.58.0_checksums.txt | release refused |
| aquasecurity/trivy | v0.77.0 | trivy_0.77.0_checksums.txt | release refused |
| aquasecurity/trivy | v0.77.0 | trivy_0.77.0_Linux-PPC64LE.rpm | old * |
| astral-sh/ruff | 0.17.8 | sha256.sum | release refused |
| astral-sh/ruff | 0.17.8 | ruff-installer.ps1 | current * |
| astral-sh/ruff | 0.12.0 | ruff-installer.ps1 | release refused |
| astral-sh/uv | 0.14.0 | sha256.sum | release refused |
| astral-sh/uv | 0.14.0 | uv-installer.ps1 | current * |
| astral-sh/uv | 0.8.0 | uv-installer.ps1 | release refused |
| cargo-bins/cargo-binstall | v1.31.0 | cargo-binstall-aarch64-apple-darwin.full.zip.minisig2 | current * |
| cli/cli | v2.108.0 | gh_2.108.0_checksums.txt | release refused |
| cli/cli | v2.108.0 | gh_2.108.0_linux_amd64.tar.gz | current, current, current * |
| cli/cli | v2.60.0 | gh_2.60.0_linux_386.tar.gz | old |
| cli/cli | v2.65.0 | gh_2.65.0_linux_386.tar.gz | old |
| denoland/deno | v2.9.10 | lib.deno.d.ts | 6 release refused |
| github/github-mcp-server | v2.4.2 | github-mcp-server_2.4.2_checksums.txt | current * |
| goreleaser/goreleaser | v2.20.7 | checksums.txt | release refused |
| goreleaser/goreleaser | v2.20.7 | goreleaser_2.20.7_linux_amd64.flatpak | current * |
| goreleaser/goreleaser | v2.10.2 | goreleaser_Linux_i386.tar.gz.sbom.json | old |
| pnpm/pnpm | v12.30.1 | pnpm-win32-arm64.zip | release refused, current |
| sharkdp/fd | v10.5.2 | fd-musl_10.5.2_armhf.deb | old * |
| sigstore/cosign | v3.1.7 | cosign-linux-amd64-kms.sigstore.json | release refused |
| taiki-e/cargo-llvm-cov | v0.9.4 | cargo-llvm-cov-aarch64-pc-windows-msvc.zip | old refused * |

### One edit at each byte

The tag line of BackendCat/turnabout v0.2.1 including LF was 10599
bytes. Flip the low bit of one byte at a time, always starting with
the unmodified line. Both accepted the original. The table lists all
edits accepted only by gh. Offsets start at zero.

| Offsets | Count | Reason for refusal here |
| --- | ---: | --- |
| 53 | 1 | Bundle version changed from v0.3 to v0.2 |
| 2623-2626, 2640-2644 | 9 | Log kind or version changed |
| 2939-2940 | 2 | Tree size disagrees with checkpoint |
| 3931-3948 | 18 | Checkpoint signature label differs from pinned host |
| 2595, 2816, 3137, 3325, 4048, 10426, 10591 | 7 | Noncanonical base64 pad bits in log ID, time signature, two siblings, checkpoint signature, payload or DSSE signature |

These are observations about acceptance. For example, changing pad
bits need not change the decoded bytes. This test does not show that
gh accepted a signature for different file bytes.

```sh
head -1 sha256:*.jsonl > one.json
sha256sum one.json trusted_root.json
python3 tests/cli.py ./attested turnabout sha256:*.jsonl trusted_root.json
python3 tests/compare.py ./attested turnabout one.json BackendCat/turnabout trusted_root.json --sweep
```

The test used the first public line from gh's root download including
LF. The repeat run reused gh exit codes for this same input.

```text
5a65594f9e38e8db2079d4e20f386e176d377b85efe2b229325a466de3c0e43c  one.json
3c2cc7f357dc064ec527fdcd78da6e9245c21a381e1abaa0f2b62b186bcac1a1  trusted_root.json
```

### sigstore-conformance

Used the [bundle-verify fixtures](https://github.com/sigstore/sigstore-conformance/tree/c1624868f2fc2ad15a67159304d70e8d74703294/test/assets/bundle-verify)
at c1624868f2fc2ad15a67159304d70e8d74703294. The
[adapter](../tests/conformance.py) maps the artifact, bundle, trust
file, GitHub workflow identity and ref onto both tools. It uses the
case's own trust file when present. Of 80 cases, 57 use message
signatures (including managed keys), and eight require another
identity. Signing, raw signatures and arbitrary issuers have no
corresponding command here.

```sh
python3 tests/conformance.py ./attested sigstore-conformance/test/assets/bundle-verify trusted_root.json
```

| Fixtures | Expected | Both tools | Where attested stopped |
| --- | --- | --- | --- |
| happy-path-intoto-in-dsse-v3 | accept | accept | Verified |
| Malformed JSON and three DSSE negatives | refuse | refuse | Parser, signature or signed log body |
| Five in-toto negatives with custom roots | refuse | refuse | Unsupported root |
| Three Rekor v2 negatives | refuse | refuse | Unsupported root |
| intoto-with-custom-trust-root | accept | refuse | Unsupported root and v0.2 format |
| rekor2-dsse-happy-path | accept | refuse | Unsupported root and log version |

The eight early refusals do not test the faults inside the unsupported
profiles. This is a fixture comparison only.

### Generated cases

A separate test build used the generated log ID, host and tree in
place of the current public pin. There is no command-line bypass.
[The test driver](../tests/mock.py) compared the same made-up root,
workflow, file and ref with gh in 103 cases. The 18 cases accepted
only by gh fall into these groups.

| Count | Extra requirement here |
| ---: | --- |
| 2 | Explicit pull request ref and required source commit |
| 6 | Certificate constraints, key usages and CA flag encoding |
| 4 | A single signer URI and the expected issuer extension |
| 3 | Pinned tree and host, matching checkpoint size |
| 3 | No additional timestamp evidence, in-toto v1, correct log kind |

Both refused an unknown bundle field, a second snake-case envelope
field, an added signature key ID and an ambiguous statement field.
Both can accept a side branch when no ref is required. The tests
also check the displayed trigger, runner, starting workflow, repository
number and subject name when a subject lacks a SHA-256.
