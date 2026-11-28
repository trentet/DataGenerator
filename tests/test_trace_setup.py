# trace: TC-DG-01, TC-DG-02, TC-DG-03, TC-DG-04, TC-DG-05, TC-DG-06, TC-DG-07
"""Tests for the trace setup of this repository (SPEC.md, spec/trace.json, TC-DG-01 to TC-DG-07).

Run: HELM_TRACE_PY=<helm-toolbox>/tools/requirements-as-specs/trace/trace.py python -m unittest discover -s tests -v
on a full clone (the trace check reads the whole history). His words are proved against the private record,
HELM_TRACE_RECORD or else <helm-toolbox>/records/his-messages.jsonl.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
HOOK = REPO / ".githooks" / "pre-push"
WORKFLOW = REPO / ".github" / "workflows" / "trace.yml"
RETRO = "9a3910b34a88eb71b4269e14d304ac16ce66a21b"
ZERO = "0" * 40


def trace_py():
    path = os.environ.get("HELM_TRACE_PY", "")
    if not path or not Path(path).is_file():
        raise AssertionError("HELM_TRACE_PY must name trace.py in a helm-toolbox clone (got %r)" % path)
    return str(Path(path).resolve())


def record_path():
    """The private copy of his messages the check proves references against."""
    path = os.environ.get("HELM_TRACE_RECORD") or str(Path(trace_py()).parents[3] / "records" / "his-messages.jsonl")
    if not Path(path).is_file():
        raise AssertionError("no private record of his messages at %r (set HELM_TRACE_RECORD)" % path)
    return str(Path(path).resolve())


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8", check=True)


def run_trace(repo, rev="HEAD"):
    out = Path(tempfile.mkdtemp(prefix="dg-trace-")) / "out.json"
    try:
        p = subprocess.run([sys.executable, "-I", trace_py(), "--repo", str(repo), "--rev", rev, "--record",
                            record_path(), "--json", str(out)],
                           capture_output=True, text=True, encoding="utf-8")
        return p, json.loads(out.read_text(encoding="utf-8"))
    finally:
        shutil.rmtree(out.parent, True)


def held_files():
    """File paths in the 'Code held for his decision' table of SPEC.md."""
    text = (REPO / "SPEC.md").read_text(encoding="utf-8")
    section = text.split("## Code held for his decision", 1)[1].split("\n## ", 1)[0]
    return {m.group(1) for m in re.finditer(r"^\|\s*([^|\s]+\.[A-Za-z0-9]+)\s*\|", section, re.M)}


def run_hook(cwd, sha, env_trace, env_record=None):
    env = dict(os.environ)
    env.pop("HELM_TRACE_PY", None)
    env.pop("HELM_TRACE_RECORD", None)
    if env_trace is not None:
        env["HELM_TRACE_PY"] = env_trace
    if env_record is not None:
        env["HELM_TRACE_RECORD"] = env_record
    line = "refs/heads/t %s refs/heads/t %s\n" % (sha, ZERO)
    return subprocess.run(["sh", str(HOOK), "origin", "https://example.invalid/r"], cwd=cwd, input=line,
                          capture_output=True, text=True, encoding="utf-8", env=env)


TEXT = "Alpha beta gamma. Delta epsilon zeta."


def piece(tests):
    entry = {"id": "M1", "at": "2026-11-28T00:00:00Z", "where": "test", "text": TEXT,
             "sha256": hashlib.sha256(TEXT.encode("utf-8")).hexdigest()}
    return {"version": 1, "record": [entry],
            "requirements": [{"id": "R-1", "source": "M1", "quote": "Alpha beta gamma."}],
            "use_cases": [{"id": "U-1", "requirements": ["R-1"], "text": "u"}], "tests": tests}


class TempRepo:
    def __init__(self, test):
        self.dir = Path(tempfile.mkdtemp(prefix="dg-hook-"))
        test.addCleanup(shutil.rmtree, self.dir, True)
        git(self.dir, "init", "-q")
        git(self.dir, "config", "user.name", "t")
        git(self.dir, "config", "user.email", "t@example.invalid")
        git(self.dir, "config", "core.autocrlf", "false")

    def commit(self, files):
        for name, body in files.items():
            p = self.dir / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(body if isinstance(body, str) else json.dumps(body, indent=1), encoding="utf-8")
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-q", "-m", "c")
        return git(self.dir, "rev-parse", "HEAD").stdout.strip()


TEST_A = {"id": "TC-A", "use_case": "U-1", "requirements": ["R-1"], "file": "t_test.py"}


class TraceSetup(unittest.TestCase):

    def test_dg01_spec_names_every_untraced_file(self):
        """TC-DG-01: every code file the check reports with untraced lines is in SPEC.md's held table, and the held
        table names no file the check does not report as untraced."""
        p, out = run_trace(REPO)
        untraced = {f for f, c in out["files"].items() if c["untraced"]}
        self.assertEqual(untraced, held_files(), p.stdout)
        for f, c in out["files"].items():
            if f not in held_files():
                self.assertEqual(c["untraced"], 0, f)

    def test_dg02_hook_refuses_failing_commit(self):
        """TC-DG-02: a commit with an untraced code line is refused by the pre-push hook."""
        r = TempRepo(self)
        sha = r.commit({"trace.json": piece([]), "code.py": "print(1)\n"})
        p = run_hook(r.dir, sha, trace_py())
        self.assertNotEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("UNTRACED code.py:1", p.stdout)

    def test_dg03_hook_lets_passing_commit_through(self):
        """TC-DG-03: requirement, test, code committed in that order and all traced: the hook exits 0."""
        r = TempRepo(self)
        r.commit({"trace.json": piece([])})
        r.commit({"trace.json": piece([TEST_A]), "t_test.py": "# trace: TC-A\nassert True\n"})
        sha = r.commit({"code.py": "# trace: TC-A\nprint(1)\n"})
        p = run_hook(r.dir, sha, trace_py())
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("TRACE PASS", p.stdout)

    def test_dg04_hook_refuses_when_check_missing(self):
        """TC-DG-04: no trace check to run (unset, or a path that is not a file), or no private record of his
        messages: the push is refused."""
        r = TempRepo(self)
        r.commit({"trace.json": piece([])})
        r.commit({"trace.json": piece([TEST_A]), "t_test.py": "# trace: TC-A\nassert True\n"})
        sha = r.commit({"code.py": "# trace: TC-A\nprint(1)\n"})
        for env_trace in (None, "", str(r.dir / "no-such-trace.py")):
            p = run_hook(r.dir, sha, env_trace)
            self.assertNotEqual(p.returncode, 0, repr(env_trace))
            self.assertIn("HELM_TRACE_PY", p.stdout + p.stderr)
        p = run_hook(r.dir, sha, trace_py(), str(r.dir / "no-such-record.jsonl"))
        self.assertNotEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("HELM_TRACE_RECORD", p.stdout + p.stderr)

    def test_dg03_hook_lets_branch_deletion_through(self):
        """TC-DG-03: a deleted ref pushes no commit, so nothing fails and the hook exits 0."""
        p = run_hook(REPO, ZERO, trace_py())
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_dg05_workflow_runs_check_on_every_push(self):
        """TC-DG-05: the workflow runs on push and pull request, fetches the whole history, reads helm-toolbox main
        with the HELM_TOOLBOX_TOKEN secret, runs these tests and the trace check, and fails without the secret."""
        text = WORKFLOW.read_text(encoding="utf-8")
        self.assertRegex(text, r"(?m)^on:\s*$")
        self.assertRegex(text, r"(?m)^  push:\s*$")
        self.assertRegex(text, r"(?m)^  pull_request:\s*$")
        self.assertEqual(text.count("fetch-depth: 0"), 1)
        self.assertIn("repository: trentet/helm-toolbox", text)
        self.assertIn("ref: main", text)
        self.assertIn("token: ${{ secrets.HELM_TOOLBOX_TOKEN }}", text)
        self.assertIn("python3 -m unittest discover -s tests -v", text)
        self.assertRegex(text, r"python3 -I \.helm-toolbox/tools/requirements-as-specs/trace/trace\.py --repo \. "
                               r"--record \.helm-toolbox/records/his-messages\.jsonl --json ")
        lines = text.split("\n")
        start = next(i for i, l in enumerate(lines) if l.strip() == "- name: Secret for the private helm-toolbox repository")
        run_at = next(i for i in range(start, len(lines)) if lines[i].strip() == "run: |")
        indent = len(lines[run_at + 1]) - len(lines[run_at + 1].lstrip())
        body = []
        for l in lines[run_at + 1:]:
            if l.strip() and len(l) - len(l.lstrip()) < indent:
                break
            body.append(l[indent:])
        script = "\n".join(body)
        for token, code in (("", 1), ("x", 0)):
            env = dict(os.environ, TOKEN=token)
            p = subprocess.run(["bash", "-c", script], env=env, capture_output=True, text=True)
            self.assertEqual(p.returncode, code, p.stdout + p.stderr)

    def test_dg06_retroactive_until_is_master_before_tracing(self):
        """TC-DG-06: retroactive_until is 9a3910b, an ancestor of HEAD with no trace.json, the parent of the first
        commit that added trace.json."""
        root = json.loads((REPO / "trace.json").read_text(encoding="utf-8"))
        self.assertEqual(root["retroactive_until"], RETRO)
        subprocess.run(["git", "-C", str(REPO), "merge-base", "--is-ancestor", RETRO, "HEAD"], check=True)
        self.assertNotIn("trace.json", git(REPO, "ls-tree", "--name-only", RETRO).stdout.split())
        first = git(REPO, "log", "--reverse", "--format=%H", "--diff-filter=A", "--", "trace.json").stdout.split()[0]
        self.assertEqual(git(REPO, "rev-parse", first + "^").stdout.strip(), RETRO)

    def test_dg07_only_held_lines_are_gaps(self):
        """TC-DG-07: at HEAD the only gaps are UNTRACED lines in held files: no ORDER gap, every requirement named by
        a test case, every reference proved against the private record, no full text of his words in this public
        repository."""
        p, out = run_trace(REPO)
        held = held_files()
        for g in out["gaps"]:
            self.assertEqual(g["kind"], "UNTRACED", g)
            self.assertIn(g["detail"].split(":")[0], held, g)


if __name__ == "__main__":
    unittest.main()
