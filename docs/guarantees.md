# What attested promises

The rows are about version 0.2.2. Proofs apply to the proved build. See [other builds](portable.md).

*Proof*: Rattle's prover checked the contract that is named, for every input. *Tests* are in `tests/`. The
contracts are clauses in `src/` folders and definitions in `specs/` folders, written in AnTT.

Most contracts say "if it is a yes, then ...". A program that refuses everything keeps them all. So that a good file is taken has a row of its own, and
is held by tests.

## From files to exit status

| Step for a verification | How we know |
|---|---|
| Supply arguments, stable files and a trustworthy root. | caller and system trusted |
| Interpret the verb, option pairs, paths and policy on success. | proved by [Invocation and scan](../cli/specs/Lib.antt), tests for value syntax and errors |
| Read the named files and hash the complete artifact. | proved by `ReadFile` and `IsVerified` |
| Extract records from the bundle and decode their fields. | tested for the link from these bytes to the evidence |
| Check the evidence against the digest, root and requested policy. | proved by `Valid` and `Requested` |
| Return 0 only after writing the complete verdict. | proved by `main` and `IsSaid`, with system calls trusted |
| Distinguish refusal, I/O failure and wrong use. | tested |

Apart from a lone `--help` or `--version`, success requires `verify FILE`
and complete flag and value pairs in any order. Give `--bundle`, `--repo`
and exactly one of `--tag` and `--ref`. The optional flags are `--root`,
`--repo-id`, `--workflow` and `--commit`. No other flag or second use of
a slot is allowed. This is a necessary condition. It says nothing about
whether a particular value is well formed.

Reading the bundle is part of the proof. The [contract of verify](../review/src/lib.rt)
does not say that the checked record came from those bytes. A mix-up
could accept evidence from another bundle for the same digest and policy.

## Promises

**A yes is about what you named**

| Promise | Held by | Where |
|---|---|---|
| Status 0 means that the program was asked for `--help` or `--version` alone, or that the whole verdict was written to standard output | proof | `main` (`IsQuestion`, `IsSaid` in `cli/specs`) |
| The verdict is about the bytes that were read from FILE, from its beginning to its end | proof | `IsVerified`, `IsWholeFile` in `cli/specs`; `Holds` from passhash `hashing/sha256/specs` |
| The keys are those of one line of the root file that was named, or of `/etc/attested/trusted_root.jsonl` if none was | proof | `Valid`, `IsLine` in `review/specs`; `paths_in` in `cli/specs` |
| Each value behind an option is the one that is compared, `--tag T` means `refs/tags/T`, and a workflow without a folder is one in `.github/workflows/` | proof | `policy_in`, `scan` in `cli/specs`; `Requested` in `review/specs` |
| Without `--tag` or `--ref` there is no yes | proof | `or_nothing` in `cli/specs` |
| `--ref any` is no yes for a pull request | proof | `agrees` in `review/specs`; `made.py` |
| A line begins with `asked` exactly if the option was given, and the note about an older release comes exactly if the ref is no tag | proof | `verdict` in `review/specs` |
| The date in the verdict is the second that the log signed | proof | `Dated` in `review/specs` |
| No text from a certificate can add a line to the verdict or move the cursor: it is shown only if it is 1 to 1024 printable ASCII characters | proof | `display` in `review/specs` |

**A yes means that the record is whole**

All of these are in one theorem, `IsAttested` in `parts/attested/specs`, about the same certificate, statement and digest.

| Promise | Held by | Where |
|---|---|---|
| The certificate leads to an authority of the root file, was valid at the time that the log signed, and is for signing code | proof | `issued` in `parts/issuance/specs` |
| A certificate log of the root file signed for this certificate | proof | `promised` in `parts/promise/specs` |
| The certificate is one for GitHub Actions, has exactly one name, and repository, workflow and ref in it agree | proof | `workflow` in `parts/identity/specs` |
| Its key signed this statement | proof | `statement` in `parts/envelope/specs` |
| The public log holds this statement with this signature and certificate, signed for the time, and shows its place in the tree of a size and hash that it signed too | proof | `Logged`, `timestamp`, `tree` in `parts/rekor/specs` |
| The tree is one of the two that this version knows | proof | `origin` in `review/specs` |
| The statement is SLSA provenance v1, names no field twice, and lists the SHA-256 of your file | proof | `IsStatement` in `parts/statement/specs` |

**A no helps**

| Promise | Held by | Where |
|---|---|---|
| A good record within the limits is taken | tests with 59 real releases and 15 made-up ones; proof for a decoded record only | `releases.py`, `made.py`; `complete` in `parts/attested/src/lib.rt` |
| What gh refuses is refused here | tests: 76 releases, 79 made-up records, 2650 with one changed bit, 15 cases of sigstore-conformance | `releases.py`, `made.py`, `damaged.py`, `conformance.py` |
| The reason names what differs, or the kind of record that this version can't check | tests | `cli.py`, `made.py` |
| Each wrong call is told apart, with status 3 | tests | `cli.py` |
| After a successful check, a root modification time at least 90 full days before the signed log time triggers a warning, even for dates before 1970. | tests | `cli.py`, `made.py` |

**Leave the computer alone**

| Promise | Held by | Where |
|---|---|---|
| The program opens files only for reading, writes only to its two outputs, and has no network | proof, for each call that it makes about files | `Next` in `cli/specs` |
| Every other text on an output begins with `attested`, so it can't be taken for a verdict | proof | `says_else` in `cli/specs` |
| Any bundle ends within a second and 32 MiB of memory. FILE has no limit and isn't kept | nothing, measured by hand | [formats.md](formats.md#limits) |

## Together

| Promise | Held by | Where |
|---|---|---|
| Both batch commands reject repeated files, including aliases of `-`, before starting. Verification checks each file offline against the same policy and stops at the first failure. Fetch preserves existing records. | tests | `tests/batch.py`, `tests/refused/batch.py` |
| Once the [bundle file](formats.md#records) parses, one matching record suffices in any order. | tests | `cli.py`, `releases.py` |
| A name mismatch is reported only for a record whose signatures are good, so its text isn't made up by a stranger | tests | `made.py` |
| An older version refuses what a later kind of record needs. It doesn't take it for something else | proof for the tree of the log; tests for the rest | `origin` in `review/specs`; `made.py` |

## What we rely on

- **SHA-256, SHA-384 and ECDSA** can't be forged. The proofs say that the signatures verify by FIPS 186-5, not that nobody else could make them.
- **GitHub and Sigstore** tell the truth: which workflow asked for the certificate, and when. If an authority's key is stolen, a yes can be false.
- **The root file** is Sigstore's. Whoever can write it decides what is a yes. See [root.md](root.md).
- **The project's repository.** Who can push a tag can have anything signed.
- **Rattle's compiler, AnTT and Linux** do what they say. The build uses Rattle at the commit in [CONTRIBUTING.md](../CONTRIBUTING.md).
- **Definitions.** That `specs/` says what the RFCs, Sigstore and GitHub say was read by people and tried by tests. No proof can show that.

## What we do not promise

- **That the file is harmless**, or that it was compiled from the commit that is shown. A workflow can sign any bytes.
- **That the record comes from the bundle file.** The theorem says that good evidence exists and that the bundle was read to its end. Where the evidence was taken from
  makes no difference to a yes.
- **That the root file is new.** The program can't read a clock while it makes a claim about its calls. A copy can have a newer date than its content, and then no
  warning comes. If Sigstore withdraws a key, an old root file goes on trusting it.
- **That the file stays as it was checked.** Check it in a folder where only you can write, and install that copy.
- **That a project is the one you mean.** Take OWNER/NAME from the project's page, not from the message that sent you the file.
- **That a pipe keeps the status.** `attested verify .. | tee log && install ..` installs after a refusal, since the shell takes the status of `tee`. Say
  `set -o pipefail` in such a script.
- **Reasons.** No proof covers them. If one looks wrong, compare with `gh attestation verify`.

## Rebuilding a release

In a source checkout on Linux x86-64 with Bazelisk as bazel, Git, curl, zstd, GNU tar, gzip and a C toolchain, `tools/rebuild.sh vX.Y.Z` fetches the tag, checks the pinned Rattle compiler package, builds the program and compares the whole archive byte for byte with the download.

Allow about half an hour and 9 GB free in `TMPDIR` for a rebuild. This estimate comes from one DKIM rebuild.

## Using another release

The [caller](first-use.md) pins v0.2.2. If you import the bundled JSON
reader directly, [update its name](library.md#use-attested-with-matrix-client)
when moving to 0.2.2. Within 0.x, public types, error cases
and proof imports may change between minor releases. Rebuild the caller
and its proofs before upgrading. Check any file compatibility promises
separately.
