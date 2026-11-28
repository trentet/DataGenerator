# DataGenerator: specification and trace

Status: requirements, test cases and code, committed in that order. Requirements first, test cases next, code last, each in its own commit, so the order check of the trace tool can prove the order from history.

The trace tool is helm-toolbox `tools/requirements-as-specs/trace/trace.py` (its own spec is `SPEC.md` beside it). Run it on a full clone of this repository:

```
python trace.py --repo <this clone> --json out.json
```

## Requirements

Each requirement is one whole sentence of his, listed with its source in `spec/trace.json`. The record entries there hold his whole message, where it is saved, and its SHA-256. They are byte-for-byte the entries helm-toolbox's trace.json holds (copied by code); MESSAGE 239 and 243 are checked against the Drive record of his messages with `--drive-record`, and the 28 Nov 07:39:29 UTC message was compared with the server's copy of it.

| Id | Source | His sentence starts |
|----|----|----|
| DG-R01 | cmsg_014sRMa7YCd1Su9e2oYFRLuiEnX2jcHqaA9S464N7bmHzA, 27 Nov 2026 22:42:01 UTC, helm-dev | "It is unacceptable for any repository that we have anywhere to not have an end to end and complete specification document ..." |
| DG-R02 | same | "So this must be fixed across every repository that we have ..." |
| DG-R03 | cmsg_01NaNcKrc2fAuZ7CC9FRxm2aMJkhEJoPggBQvi664NnP2G, 28 Nov 2026 07:39:29 UTC, rules | "I mean, it’s a general concept across every single repository that we have ..." |
| DG-R04 | same | "That means that if there’s a single line of code in an entire code base ..." |
| DG-R05 | HISMSG-239 (Drive 1i2sKKLDsED3ATd38fZ7I-fu59Z77sfkv, MESSAGE 239, 14 Nov 2026 11:15 AM CST) | "By the way, there is an expectation that there’s like an actual specification document ..." |
| DG-R06 | cmsg_01NaNcKrc2fAuZ7CC9FRxm2aEV5R7tVhbt1YyWPn2TxMWz, 28 Nov 2026 01:26:29 UTC, rules | "In fact, I would even say that the test cases are required to be written before the actual code ..." |
| DG-R07 | HISMSG-243 (same file, MESSAGE 243, 14 Nov 2026 12:41 PM CST) | "It’s unacceptable for there to be any any single requirement or specification that does not have test cases ..." |

### My readings (mine, not his words)

- D1 (DG-R03, DG-R04): this repository is one of "every single repository that we have", so every code line in it is checked by the trace tool.
- D2 (DG-R02): `.githooks/pre-push` runs the trace check on every commit being pushed and refuses the push on any gap. It finds the check through `HELM_TRACE_PY` (the path of trace.py in a helm-toolbox clone); when the check cannot be found the push is refused, because a push that skips the check is a push without proof of traceability. Turn it on in a clone with `git config core.hooksPath .githooks`.
- D3 (DG-R02, DG-R03): `.github/workflows/trace.yml` runs the tests and the trace check on every push and pull request, on the whole history. helm-toolbox is a private repository, so the workflow reads it with the secret `HELM_TOOLBOX_TOKEN`; without that secret the run fails and says so. It uses helm-toolbox `main`, so the check it runs is never older than the shared one.
- D4 (DG-R05): `retroactive_until` in the root trace.json is `9a3910b` (master when tracing began). Code last changed at or before it is traced afterwards: it still needs a marker, but is not held to the order check.
- D5 (DG-R06, DG-R07): requirements, test cases and code are committed in that order; every requirement is named by a test case and every test case by a use case.

## Code held for his decision

No sentence in his saved words describes what this program does. Searched: the Drive record of his messages (file 1i2sKKLDsED3ATd38fZ7I-fu59Z77sfkv, 351 messages) for "DataGenerator", "Data Generator", "data generator", "random string" and "ASCII": no message is about this program. So none of its lines can be traced to a requirement in his words, and none is removed. Each file below stays untraced (the trace check reports it) until he decides.

| File | Non-blank lines | Last changed | Held because |
|----|----|----|----|
| ConsoleApp1/Generator.cs | 73 | 264629b, 18 Jul 2017 (dboyerpd); first added 762fcf8 (Trent) | no requirement in his words |
| ConsoleApp1/Program.cs | 39 | 9a3910b, 18 Jul 2017 (dboyerpd); first added 762fcf8 (Trent) | no requirement in his words |
| ConsoleApp1/Properties/AssemblyInfo.cs | 32 | 762fcf8, 18 Jul 2017 (Trent) | no requirement in his words |

Not code for the trace tool (no code extension, no `#!`): README.md, .gitattributes, .gitignore, ConsoleApp1.sln, ConsoleApp1/App.config, ConsoleApp1/ConsoleApp1.csproj, this file, the trace.json files.

## Use cases

Listed in `spec/trace.json` (`use_cases`), UC-DG-01 to UC-DG-07.

## Test cases

In `tests/test_trace_setup.py`; run with `HELM_TRACE_PY=<helm-toolbox>/tools/requirements-as-specs/trace/trace.py python3 -m unittest discover -s tests -v` on a full clone.

| Id | Use case | Requirements | Expected |
|----|----|----|----|
| TC-DG-01 | UC-DG-01 | DG-R01, DG-R03, DG-R04 | Files with untraced lines at HEAD are exactly the files in the held table above; every other code file has 0 untraced lines. |
| TC-DG-02 | UC-DG-02 | DG-R02 | A commit with an untraced code line: the pre-push hook exits non-zero and prints UNTRACED. |
| TC-DG-03 | UC-DG-03 | DG-R02 | Requirement, test, code in order and traced: the hook exits 0 with TRACE PASS; a branch deletion exits 0. |
| TC-DG-04 | UC-DG-04 | DG-R02 | HELM_TRACE_PY unset, empty, or not a file: the hook exits non-zero and names HELM_TRACE_PY. |
| TC-DG-05 | UC-DG-05 | DG-R02, DG-R03 | The workflow runs on push and pull_request with fetch-depth 0, reads helm-toolbox main with HELM_TOOLBOX_TOKEN, runs the tests and trace.py; its secret step exits 1 without the secret and 0 with it. |
| TC-DG-06 | UC-DG-06 | DG-R05 | retroactive_until is 9a3910b, an ancestor of HEAD, has no trace.json, and is the parent of the first commit adding trace.json. |
| TC-DG-07 | UC-DG-07 | DG-R06, DG-R07 | At HEAD every gap the trace check reports is UNTRACED in a held file: no ORDER, missing-test, quote or record gap. |
