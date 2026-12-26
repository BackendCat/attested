# Keep a cached tool on a policy mismatch

This caller uses the public attested tag `v0.2.2`. The same signed archive passes for its own tag and fails for the next one. An empty bundle file also fails. In use, supply a root you trust independently of the download. Choose which claims to require explicitly. Here commit is unchecked. Treat the error string as a diagnostic.

On success, the contract of `review::verify` ties the evidence to the digest, root and requested policy.
Tests cover whether the evidence came from the supplied bundle. The caller must hash the bytes it installs.

Start in an empty directory on x86-64 Linux with AVX2. Use Bash, Git, GCC, Python 3, curl,
GNU tar, zstd, sha256sum and Bazelisk installed as `bazel`. The compiler
archive is the unofficial Rattle build used in CI. The root module supplies
all overrides, including those needed by dependencies.

```bash
set -euo pipefail
mkdir -p .cache/upstream src proofs
curl -fsSL https://github.com/BackendCat/rattle-prebuilt/releases/download/rattle-3237c1496/rattle-3237c1496-linux-x86_64.tar.zst -o .cache/compiler.tar.zst
echo 'b731d6d0c3fdf9127c165cf757b36b632e22212b0be28afb4628922cb0bb698f  .cache/compiler.tar.zst' | sha256sum -c -
tar --zstd -xf .cache/compiler.tar.zst -C .cache/upstream
echo .cache > .bazelignore
cat > .bazelversion <<'END'
9.3.1
END
cat > .bazelrc <<'END'
build --incompatible_strict_action_env
build --sandbox_default_allow_network=false
build --keep_going
try-import %workspace%/.cache/upstream/rattle/user.bazelrc
END
cat > MODULE.bazel <<'END'
module(name = "useattested")
bazel_dep(name = "attested")
git_override(module_name = "attested", remote = "https://github.com/BackendCat/attested.git", tag = "v0.2.2")

bazel_dep(name = "passhash")
git_override(module_name = "passhash", remote = "https://github.com/BackendCat/passhash.git", tag = "v0.3.0")

bazel_dep(name = "ratchet")
git_override(module_name = "ratchet", remote = "https://github.com/BackendCat/ratchet.git", tag = "v0.4.1")  # e320c70d620b98b5526a4dc93f07e94832b7fdd8

bazel_dep(name = "treelog")
git_override(module_name = "treelog", remote = "https://github.com/BackendCat/treelog.git", tag = "v0.1.0")
bazel_dep(name = "rattle")
local_path_override(module_name = "rattle", path = ".cache/upstream/rattle")
END
cat > BUILD.bazel <<'END'
load("@rattle//bazel:rules.bzl", "rattle_binary")

rattle_binary(
    name = "check",
    deps = ["@attested//hashing", "@attested//review", "@rattle//library/std"],
)
END
cat > src/main.rt <<'END'
#![targets("x86_64-linux")]

use review::{Policy, Wanted, verify};

fn admit(bundle: &[u8], root: &[u8], download: &[u8], tag: &[u8]) -> bool {
    let policy = Policy {
        repo: b"BackendCat/vintage".to_vec(),
        workflow: Some(b".github/workflows/release.yml".to_vec()),
        branch: Wanted::Exactly(tag.to_vec()),
        repository_id: Some(b"1511986950".to_vec()),
        commit: None,
    };
    verify(&hashing::hash(download), bundle, root, &policy).is_ok()
}

#[unconfined]
fn main() -> u8 {
    let Ok(data) = std::fs::read("vintage-0.1.0-linux-x86_64.tar.gz") else { return 2; };
    let Ok(record) = std::fs::read("record.jsonl") else { return 3; };
    let Ok(root) = std::fs::read("trusted_root.jsonl") else { return 4; };
    if !admit(&record, &root, &data, b"refs/tags/v0.1.0") { return 6; }
    if admit(&record, &root, &data, b"refs/tags/v0.1.1") { return 5; }
    if admit(b"", &root, &data, b"refs/tags/v0.1.0") { return 1; }
    println!("keep cached tool");
    0
}
END
cat > proofs/Lib.antt <<'END'
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where
pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic
END
curl -fsSL https://raw.githubusercontent.com/BackendCat/attested/v0.2.2/examples/record.jsonl -o record.jsonl
curl -fsSL https://raw.githubusercontent.com/BackendCat/attested/v0.2.2/examples/trusted_root.jsonl -o trusted_root.jsonl
curl -fsSL https://raw.githubusercontent.com/BackendCat/attested/v0.2.2/examples/vintage-0.1.0-linux-x86_64.tar.gz -o vintage-0.1.0-linux-x86_64.tar.gz
bazel build //:check
"$PWD/bazel-bin/check"
```

Expect `keep cached tool` and exit status 0. A nonzero exit means a check or
setup step failed.
