# attested

How do you verify a public GitHub release download without logging in?
`attested` checks offline whether the GitHub Actions workflow you name signed a build attestation for that file.

To use it in your own Rattle project, copy the [complete example](docs/first-use.md) and build it. Before you move to a newer version, read [what can change](docs/guarantees.md#using-another-release).

In a proved [Rattle](https://github.com/anthropics/rattle) build, a yes applies to the bytes read and every condition marked `asked`.
The proof also rules out a successful check with an unknown flag, a repeated flag or both `--tag` and `--ref`.
It says nothing about whether the file is safe.
Check the file name and processor separately. The same workflow can sign several downloads for one tag.
This version needs public repositories and [Rekor v1 records](docs/formats.md). Refresh the [trusted keys](docs/root.md) with each batch.

[![proved build](https://github.com/BackendCat/attested/actions/workflows/proved.yml/badge.svg)](https://github.com/BackendCat/attested/actions/workflows/proved.yml)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

[One static program](#install) for x86-64 Linux, about 470 KB. See [Mac and ARM](docs/portable.md). [Fetch the record](#install) and [check which keys you trust](#whom-you-trust), or try the included files.

## Example

This example starts in a directory with the three files fetched in [Install](#install) and assumes `attested` is on your PATH.
The command checks the tag `v0.1.0`. It labels the commit **not asked** because the command omits `--commit`.

```sh
attested verify vintage-0.1.0-linux-x86_64.tar.gz --bundle record.json \
  --repo BackendCat/vintage --tag v0.1.0 --workflow release.yml --root trusted_root.json
```

<!-- output of the next script -->
```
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
```

`asked` was compared with your question. `not asked` and `told` show details you did not require.
The file name comes from the signed statement and the signing time from the public log. For the next release,
download the new archive and fetch its record with the new archive's hash. Change the file name and `--tag` together.
Keep `--repo` and `--workflow` fixed when checking releases from this workflow.

## Install

The proved build is for x86-64 Linux with AVX2.
[Mac, ARM Linux and older PCs](docs/portable.md) have optional `-unproved` downloads.
Unproved means this build lacks Rattle's compiler proof.
For these files set `file` as in [Download and check](docs/portable.md#download-and-check), then run
`gh attestation verify "$file" --repo BackendCat/attested --source-ref refs/tags/v0.2.2 --signer-workflow BackendCat/attested/.github/workflows/unproved.yml`.

### Proved build

For a first download, the checksum beside the archive checks for damage. Both files come from the same place.
To check who signed it, run just the first `curl` command without the trailing `&&`.
Then run the `gh attestation verify` command at the end of this section before unpacking.
Continue at `sha256sum` after verification succeeds.

To download, check the checksum and start the program:

<!-- script -->
```sh
curl -fLO "https://github.com/BackendCat/attested/releases/download/v0.2.2/attested-0.2.2-linux-x86_64.tar.gz{,.sha256}" &&
  sha256sum -c attested-0.2.2-linux-x86_64.tar.gz.sha256 &&
  tar -xf attested-0.2.2-linux-x86_64.tar.gz &&
  cd attested-0.2.2-linux-x86_64 &&
  ./attested --version
```

<!-- output -->
```text
attested 0.2.2
```

The archive includes [the download, its record and a root for this offline check](examples/README.md).

<!-- script -->
```sh
(cd examples && ../attested verify vintage-0.1.0-linux-x86_64.tar.gz --bundle record.jsonl \
  --repo BackendCat/vintage --tag v0.1.0 --workflow release.yml --root trusted_root.jsonl)
```

Then fetch the archive from above, its record and Sigstore's public keys. No login is needed, and the last call says yes in the same words:

```sh
curl -fLO https://github.com/BackendCat/vintage/releases/download/v0.1.0/vintage-0.1.0-linux-x86_64.tar.gz &&
  hash=$(sha256sum vintage-0.1.0-linux-x86_64.tar.gz | cut -d ' ' -f 1) &&
  curl -fo record.json https://api.github.com/repos/BackendCat/vintage/attestations/sha256:$hash &&
  curl -fo trusted_root.json https://raw.githubusercontent.com/sigstore/root-signing/main/targets/trusted_root.json &&
  ./attested verify vintage-0.1.0-linux-x86_64.tar.gz --bundle record.json \
    --repo BackendCat/vintage --tag v0.1.0 --workflow release.yml --root trusted_root.json
```

For the keys you trust this connection. If you have gh and a login, [take them from gh](docs/root.md#what-you-trust-by-it), which checks who signed them. It
gets the record too:

```sh
gh attestation download vintage-0.1.0-linux-x86_64.tar.gz --repo BackendCat/vintage
gh attestation trusted-root > trusted_root.new && mv trusted_root.new trusted_root.jsonl
```

Then say `--bundle sha256:*.jsonl --root trusted_root.jsonl`. After that you can check on a computer without a network.

To verify your first copy with GitHub CLI (`gh`), run this in the folder where you downloaded the program:

```sh
gh attestation verify attested-0.2.2-linux-x86_64.tar.gz --repo BackendCat/attested --source-ref refs/tags/v0.2.2
```

[CONTRIBUTING.md](CONTRIBUTING.md) says how to build it with all proofs, and [docs/library.md](docs/library.md) how to call it from Rattle.
[examples/gate](examples/gate/src/main.rt) shows how to check a file before installing an update.

## Take several downloads offline

Keep `attested-batch` beside `attested`. In a private staging directory on a connected
machine, save one public GitHub response per file. No login is needed. This sends
the repository and each SHA-256 to GitHub. A successful fetch alone proves nothing.

```sh
./attested-batch fetch OWNER/REPO linux.tar.gz wheels/*.whl
```

Take the files and their `.attestation.json` neighbors to the offline machine.
Get the [trusted root](docs/root.md) separately. Supply the expected tag, workflow
and full commit from your release policy. Use an explicit list if a missing file matters.

```sh
./attested-batch verify OWNER/REPO trusted_root.jsonl v1 release.yml "$commit" linux.tar.gz wheels/*.whl
```

Wait for the **whole call** to exit with status 0 before installing anything.
Keep the staging directory unchanged during each call. Both commands check all
listed downloads before the first request or verdict. They reject missing files,
line breaks in paths and repeated files, including links to the same file.
`-` names a file. Listing both `-` and `./-` gives status 3.

Verification runs offline. It checks for each record in turn, prints a shell-quoted
`Checking` line to both outputs before calling `attested` and stops at the first failure.
Check file names separately. Tests cover the Bash helper. The proofs cover
individual verdicts in the proved build.

On Linux use Bash 4 or later and GNU coreutils. The Mac helper needs Python 3.
Fetch also needs curl and room for a hard link. It leaves existing records alone.
Use a new directory for a retry.

## In GitHub Actions

Check the release before unpacking or running it. This job uses the record published with jq.
The expected project, tag and workflow come from your workflow file.

```yaml
name: attested
on: workflow_dispatch
permissions:
  contents: read
jobs:
  check:
    runs-on: ubuntu-24.04
    steps:
      - run: |
          url=https://github.com/jqlang/jq/releases
          curl -fsSLO --retry 2 "$url/download/jq-1.8.2/{jq-linux-amd64,jq-attestation.json}"
      - uses: BackendCat/attested@1ff76ecaeee3070368c3e3efa10d555bb93c918a
        with:
          file: jq-linux-amd64
          bundle: jq-attestation.json
          repo: jqlang/jq
          tag: jq-1.8.2
          workflow: ci.yml
```

The Action runs attested 0.2.1. It streams one download and reads up to 1 MiB each for the record and the root file.
It can accept a file built for another processor by the same workflow at the same tag. Check the platform separately.
For offline batches use the separate `attested-batch` command.

The Action gets fresh [Sigstore keys](docs/root.md) with `gh attestation trusted-root` and puts the verdict in the job summary.
If you omit `bundle`, it asks GitHub for a public record by file digest. Shared runners can hit the anonymous request limit.

## Which mistake each option catches

| Say | and this is refused |
| --- | --- |
| `--repo OWNER/NAME` | a fork, or another project with a similar name |
| `--tag v1.2.3` | an older release with a known hole, which is genuine too |
| `--workflow release.yml` | a file that another workflow of the project signed, such as a nightly build |
| `--repo-id 1511986950` | a new owner of an old name. GitHub's number stays, and a first verdict shows it |
| `--commit SHA` | a tag that was moved |

`--repo` and one of `--tag` and `--ref` are required. If a release was built from a branch, the certificate names that branch.
For a build from `main`, ask for `--ref refs/heads/main`, and the verdict notes that an older release would pass too.
`--ref any` takes each tag and branch, but no pull request.

The status is 0 for yes, 1 for refused, 2 if a file can't be read or the verdict can't be written, and 3 for a wrong call. `attested
--help` has all options.

For several files, [check every signed name and digest with gh](docs/release-set.md). This catches a file named for another processor.

## Whom you trust

- GitHub, that it names the workflow truthfully to Sigstore.
- Sigstore's authority and logs. `trusted_root.jsonl` holds their public keys. gh fetches them and checks them against a list of key
  holders that is built into gh.
- The project, and everybody who can push a tag there.

An old root file still trusts keys that Sigstore has withdrawn. Refresh it with
each batch of downloads. After a successful check, `attested` warns if the
root file was last written at least 90 full days before the signed log time.
[Keep the root file current](docs/root.md) explains when this warning can miss an old copy.

## Guarantees

- For `verify`, status 0 means that the whole verdict was written, for the bytes read from the files you named, and that each `asked` line fits.
- The certificate, both logs, the signature and the statement are checked together, for one certificate and one digest.
- The rules are written in [AnTT](review/specs/Lib.antt), and Rattle's prover checks the program against them.

Not proved: that a good file is always taken, and that the reasons for a refusal are right. Tests hold those: 76 releases of 35 projects,
79 made-up mistakes and forgeries, and records with one changed bit, each compared with gh. gh refused nothing that was taken here.
[docs/guarantees.md](docs/guarantees.md) says where each promise is held.

## Limits

- On one Linux builder 200 offline checks of copies of the same 285 KiB release archive took 2.34 seconds. The loop and command used up to 20 MiB together.
- Only build provenance (SLSA v1) of GitHub Actions, for public repositories. GitHub's record of a release names no workflow and is refused.
- Not yet: Rekor v2, RFC 3161 timestamps, workflows of another repository. Each is refused by its name.
- If Sigstore opens a new tree of its log, new releases need a new version of this program.

## Others

- [gh attestation verify](https://cli.github.com/manual/gh_attestation_verify) asks the same question. It checks all of the kinds above,
  container images too, and refreshes the keys itself. Where gh is at hand, use it with `--source-ref` and `--signer-workflow`.
- [cosign](https://github.com/sigstore/cosign) checks signatures of any signer, on files and images.
- [sigstore-python](https://github.com/sigstore/sigstore-python) and [sigstore-go](https://github.com/sigstore/sigstore-go) are libraries for
  all of Sigstore.

Did it find something, or miss something? [Tell us](https://github.com/BackendCat/attested/issues)

## License

MIT, see [LICENSE](LICENSE). It contains code of exograph, hognose and coilson, Apache-2.0: [third_party](third_party/README.md).

AI agents (Claude and Codex) wrote the code, the proofs and the texts. [docs/guarantees.md](docs/guarantees.md) says what is proved, what is tested and what is trusted.
