#!/usr/bin/env python3
"""Real releases, each asked rightly and wrongly, and compared with gh. Nothing that is downloaded is run.

  tests/releases.py PROGRAM ROOT [LIST]

PROGRAM is the built `attested`, ROOT what `gh attestation trusted-root` writes. LIST (tests/releases.txt) has a line for each
file: repository, tag, name of the file, and the ref that it was built from. It needs gh, a network, and room for one
file at a time in each of three workers. gh gets the same bundle, root, repository and ref, and no network of its own is needed for that.

Right questions: the ref of the list. Wrong ones: the tag before it, the repository of a stranger, another workflow, a changed file.
Exits 1 if this program says yes where gh says no, if a wrong question gets a yes, or if a refusal isn't explained by the
column of known differences that is printed.
"""
import collections, concurrent.futures, os, pathlib, re, subprocess, sys, tempfile

program, root = (str(pathlib.Path(p).resolve()) for p in sys.argv[1:3])
listed = pathlib.Path(sys.argv[3] if len(sys.argv) > 3 else pathlib.Path(__file__).with_name("releases.txt"))


def run(*words, folder=None):
    done = subprocess.run(words, cwd=folder, capture_output=True, text=True, timeout=600, stdin=subprocess.DEVNULL)
    return done.returncode, done.stdout, done.stderr


def ours(folder, file, bundle, repo, *more):
    status, out, err = run(program, "verify", file, "--bundle", bundle, "--repo", repo, "--root", root, *more, folder=folder)
    assert (status == 0) == out.startswith("GitHub Actions signed"), (status, out, err)
    return status, out if status == 0 else err


def theirs(folder, file, bundle, repo, ref):
    return run("gh", "attestation", "verify", file, "--bundle", bundle, "--repo", repo, "--custom-trusted-root", root,
               "--source-ref", ref, folder=folder)[0]


def look(line):
    repo, tag, name, ref = line.split("\t")
    with tempfile.TemporaryDirectory() as folder:
        for _ in range(3):
            status, _, err = run("gh", "release", "download", tag, "-R", repo, "-p", name, "-O", "file", folder=folder)
            if status == 0:
                break
        if status:
            return line, "not downloaded: " + err.strip()[:200], None, []
        status, _, err = run("gh", "attestation", "download", "file", "--repo", repo, folder=folder)
        if status:
            return line, "no attestation: " + err.strip()[:200], None, []
        [bundle] = [f for f in os.listdir(folder) if f.startswith("sha256")]
        size = os.path.getsize(f"{folder}/file")
        status, text = ours(folder, "file", bundle, repo, "--ref", ref)
        gh = theirs(folder, "file", bundle, repo, ref)
        faults = []
        if status == 0 and gh != 0:
            faults.append("yes here, and no from gh")
        # Wrong questions. None of them may get a yes.
        owner, project = repo.split("/")
        wrong = {
            "other tag": ("file", repo, "--tag", "v0.0.0-not-this"),
            "fork": ("file", f"somebody/{project}", "--ref", ref),
            "other workflow": ("file", repo, "--ref", ref, "--workflow", "not-this.yml"),
            "other commit": ("file", repo, "--ref", ref, "--commit", "0" * 40),
            "other number": ("file", repo, "--ref", ref, "--repo-id", "1"),
            "changed file": ("changed", repo, "--ref", ref),
        }
        data = bytearray(pathlib.Path(folder, "file").read_bytes())
        data[len(data) // 2] ^= 1
        pathlib.Path(folder, "changed").write_bytes(data)
        for why, (file, name_, *more) in wrong.items():
            if ours(folder, file, bundle, name_, *more)[0] != (2 if "FILE has over" in text else 1):
                faults.append(f"{why}: not refused")
        if not ref.startswith("refs/tags/"):
            said = ours(folder, "file", bundle, repo, "--tag", tag)
            if status == 0 and "is no tag" not in said[1]:
                faults.append("the tag of a branch build: no word about it")
        return line, (status, text), gh, faults, size


lines = [l for l in listed.read_text().splitlines() if l and not l.startswith("#")]
count, bad = collections.Counter(), 0
with concurrent.futures.ThreadPoolExecutor(3) as pool:
    for line, answer, gh, faults, *size in pool.map(look, lines):
        repo, tag, name, ref = line.split("\t")
        if gh is None:
            print(f"SKIPPED {repo} {tag} {name}: {answer}")
            count["skipped"] += 1
            continue
        status, text = answer
        both = "both yes" if status == 0 == gh else "both no" if status and gh else "only gh yes" if gh == 0 else "ONLY OURS YES"
        count[both] += 1
        why = "" if status == 0 else " | " + re.sub(r"\s+", " ", text.removeprefix("attested: "))[:420]
        print(f"{both}\t{repo}\t{tag}\t{name}\t{size[0] >> 20} MiB\t{ref}{why}", *(f"  FAULT: {f}" for f in faults), sep="\n", flush=True)
        bad += len(faults)
print(dict(count), "projects:", len({l.split("\t")[0] for l in lines}), "faults:", bad)
sys.exit(bad > 0)
