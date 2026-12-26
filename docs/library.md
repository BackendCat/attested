# From Rattle

The [download gate](first-use.md) includes the root overrides, policy and a refusal.

[examples/gate](../examples/gate/src/main.rt) shows the whole of it: `hashing::hash` for the file, `review::verify` for the question, and `review::verdict` for the text.
None of them opens a file, and none asks the caller for a proof. For a file that doesn't fit into memory, `hashing` has `start`, `add` and `finish`.

## In your MODULE.bazel

Bazel reads the overrides of your module only, so it has to name what `attested` needs too:

```python
bazel_dep(name = "attested")
git_override(module_name = "attested", remote = "https://github.com/BackendCat/attested.git", tag = "v0.2.2")

bazel_dep(name = "passhash")
git_override(module_name = "passhash", remote = "https://github.com/BackendCat/passhash.git", tag = "v0.3.0")

bazel_dep(name = "ratchet")
git_override(module_name = "ratchet", remote = "https://github.com/BackendCat/ratchet.git", tag = "v0.4.1")  # e320c70d620b98b5526a4dc93f07e94832b7fdd8

bazel_dep(name = "treelog")
git_override(module_name = "treelog", remote = "https://github.com/BackendCat/treelog.git", tag = "v0.1.0")
```

Rattle itself is as in [MODULE.bazel](../MODULE.bazel). Then `deps = ["@attested//hashing", "@attested//review", ..]`.

## Use attested with matrix-client

As of 0.2.2 the two JSON readers have different crate names. Calls to
`hashing` and `review` stay the same. If you use attested's reader directly,
keep the Bazel label `@attested//third_party/coilson`. Change
`coilson::read` to `attested_coilson::read` and the prefix of proof
imports from `Rattle.coilson` to `Rattle.attested_coilson`.

## The packages

| Package | What it does |
| --- | --- |
| `review` | the question, the answer, the text of the verdict. What `verify` promises is `Valid` and `Requested` |
| `hashing` | SHA-256, whole or in parts |
| `cli` | the program: arguments, files, status |

These three are the interface. What is below `parts/` can change in any version. It is there to be read, from the outside in:

| Package | What it does |
| --- | --- |
| `parts/sigstore` | reads a bundle from JSON |
| `parts/trusted` | takes the keys out of a root file, and compares them with it again |
| `parts/attested` | the decision about a decoded bundle: all the checks below, for one certificate, one statement and one digest |
| `parts/issuance` | the certificate and its chain |
| `parts/identity` | what the certificate says of repository, workflow, ref, commit |
| `parts/promise`, `parts/certificate` | the certificate log's signature, over the certificate as it was before that signature was put in |
| `parts/envelope` | the signature on the statement |
| `parts/statement` | the statement: strict JSON, type, digests |
| `parts/entry`, `parts/rekor`, `parts/merkle` | the entry of the public log, its signed time, its place in the signed tree |
| `parts/signature` | ECDSA with the digest that goes with the key |

`third_party/` has the code of others: [where from, and under which licences](../third_party/README.md).
