# Contributing

## Before a change

- Open an issue first for a change of a promise: a clause in a `src/` folder, or a definition in a `specs/` folder. A weaker clause, or a
  precondition, breaks callers' proofs. A stronger clause breaks none.
- What gh refuses is never taken. What gh takes may be refused, with a reason that a person can use.
- No text may sound as if a yes made a file harmless.
- A new feature gets rows in [docs/guarantees.md](docs/guarantees.md), and is held against each row that is there. A row gets weaker only with a line in the
  changelog.

## Setting up

You need x86-64 Linux, [Bazelisk](https://bazel.build/install/bazelisk) as `bazel`, a C compiler and Python 3. Rattle has to
be in `.cache/upstream`, at commit `3237c1496bb7566637d2bacf51c67d8c984d4e56` and with its compiler in `rattle/build/rattle`.
[rattle-prebuilt](https://github.com/BackendCat/rattle-prebuilt#on-your-computer) says how to unpack one that is already built.

## Checks

```sh
bazel build //...                          # with all proofs
bazel test //...                           # the parts
python3 tests/refused/faults.py            # plants 26 faults, which the proofs have to refuse
python3 -I tests/refused/inputs.py bazel-bin/cli/attested_cli  # five offline refusals with made-up files
tests/run.sh bazel-bin/cli/attested_cli    # the program with real records, compared with gh
tests/made.sh                              # the program with the pins of a made-up log, and 79 mistakes and forgeries for it
python3 tests/made.py bazel-bin/tests/made/cli/attested_cli --gh
python3 tests/batch.py bazel-bin/tests/made/cli/attested_cli
python3 tests/refused/batch.py bazel-bin/tests/made/cli/attested_cli
```

`tests/run.sh` needs gh with a login, and a network. `tests/made.py` needs the package `cryptography`. Two are run by hand:

```sh
python3 tests/releases.py bazel-bin/cli/attested_cli trusted_root.jsonl    # 76 releases, over 1 GB
git clone https://github.com/C2SP/wycheproof && git -C wycheproof checkout cb2308fa39a7451e03405ef4796d62dc9924d82d
python3 tests/wycheproof/generate.py wycheproof/testvectors_v1             # 988 vectors for ECDSA
bazel test //tests/wycheproof
```

A fault that is planted needs a place in `tests/refused/faults.py`: what stands there, what is planted, and the function whose contract it breaks. Keep the names of
the steps, or the refusal only says that a name is missing.

## If Sigstore opens a new tree

`review/src/lib.rt` and `review/specs/Lib.antt` name the two trees. Read the new number from https://rekor.sigstore.dev/api/v1/log on a computer that you trust, and compare it
with a second source before it goes in. The old ones stay, for old releases.

## A release

A tag `vVERSION` starts `.github/workflows/release.yml`. It builds with all proofs, runs the tests, signs where the archive comes from, and leaves a draft that a
person publishes. `tools/release.sh VERSION` makes the same archive by hand and publishes nothing.

## Rules

- A new function gets its `requires` and `ensures`. A proof has no hole (`?`) and no `axiom`.
- A definition follows its standard, and names the section. Code that is copied stands in `third_party/README.md`, with its source, its commit and each change.
- Comments say why, not what. Text in code and documents is plain ASCII, except for AnTT's own symbols and real output.
