"""Run offline against the two generated made.example fixture sets.

Requires a test build pinned to the fixture log. Keep those pins out of
production. The program under test cannot install its own origins.
"""
import json
from pathlib import Path
import subprocess
import sys


binary = Path(sys.argv[1]).resolve()
workflow = ".github/workflows/release.yml"
base = ["--repo", "made/tool"]
counts = [0, 0, 0]
for directory in map(Path, sys.argv[2:]):
    cases = json.loads(next(directory.glob("cases*.json")).read_text())
    for name, _, ref in cases:
        artifact = "program-windows" if name == "subject_other_file" else "program"
        common = [artifact, "--bundle", name + ".json", *base]
        cli = [binary, "verify", *common, "--root", "root.json", "--workflow", workflow]
        gh = ["gh", "attestation", "verify", *common, "--custom-trusted-root",
              "root.json", "--signer-workflow", "made/tool/" + workflow]
        if ref:
            cli.extend(["--ref", ref])
            gh.extend(["--source-ref", ref])

        def run(cmd):
            return subprocess.run(cmd, cwd=directory, capture_output=True, text=True, timeout=30)

        other = run(gh)
        result = run(cli)
        if other.returncode and not result.returncode:
            sys.exit(f"WRONG {name} {other.stderr}")
        assert result.returncode in (0, 1), result
        if result.returncode:
            assert not result.stdout and "expected" in result.stderr, result
        if result.returncode != other.returncode:
            print(name, result.stderr.strip())
            counts[2] += 1
        else:
            counts[result.returncode] += 1

        expected = {
            "control_tag": "Source commit: " + "11" * 20,
            "pull_request_target_on_main": "Trigger: pull_request_target",
            "self_hosted_on_main": "Runner: self-hosted",
            "called_by_other_workflow": "comment-bot.yml",
            "subject_other_file": "Subject name: program-windows",
            "side_branch_any_ref": "Source ref: refs/heads/side",
            "name_taken_over": "Repository number: 999",
            "st_predicate_says_other_commit": "Source commit: " + "11" * 20,
        }
        if name in expected:
            assert expected[name] in result.stdout, (name, result)
        if name in {"no_commit", "unknown_bundle_field", "snake_case_twin", "keyid_added",
                    "st_capital_twin", "pull_request_any_ref", "garbage_tsa_timestamp"}:
            assert result.returncode == 1, name
        if name == "control_tag":
            assert run(cli + ["--commit", "22" * 20]).returncode == 1
            assert run(cli + ["--commit", "11" * 20]).returncode == 0
        if name == "pull_request_any_ref":
            assert "refs/pull/7/merge" in run(cli + ["--ref", "refs/pull/7/merge"]).stdout
        if name == "name_taken_over":
            assert run(cli + ["--repo-id", "100"]).returncode == 1
        if name == "subject_other_file":
            cli[2] = "program"
            assert "Subject name: program-linux" in run(cli).stdout

print("both accepted, both refused, gh alone accepted", counts)
