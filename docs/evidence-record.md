# Matchio – Evidence Record

**Criterion:** AC-02 (refined as QS-01) · **Issue:** [#1](https://github.com/leonie1605/matchio/issues/1) · **Change:** [PR #2](https://github.com/leonie1605/matchio/pull/2) · **Tools:** Robot Framework + GitHub Actions

**Team:** Anna, Maja, Leonie · DHBW Mannheim, Software Life Cycle, WIMBIT25B · 13 December 2026

## 1. Acceptance criterion
- **AC-02 (project brief, 30 Nov 2026):** Given the profile "nut allergy", when the user checks a product with no allergen data, then the result is "cannot be verified" and never "fits".
- **Refined as QS-01 (Session 2, 5 Dec 2026):** 3 of 3 test products without allergen data must give "cannot be verified" **and** a reason that says that allergen data is missing ("no allergen data"); 0 of 3 may give "fits".
- **Repeatable check:** Robot Framework test `QS-01 Products without allergen data are never "fits"` in `tests/acceptance.robot`, written before the app code (commit `233a42a`). Expected results were set by the team, not by the AI. GitHub Actions runs it on every push and pull request.

## 2. Traceability
| Step | What | Evidence |
|---|---|---|
| Criterion | AC-02 (refined as QS-01) | Project brief, group PDF Session 2 |
| Test | `QS-01 …` written before the code | Commit `233a42a` |
| Original version | Copilot-generated v1 | Commit `e76930a`, tag `v1` |
| Finding | QS-01 fails: wrong reason text | Robot 3/4 (E1, E3), [CI run #1](https://github.com/leonie1605/matchio/actions/runs/47543637888/job/145747264296) red (E2), browser (E4) |
| Issue | [#1](https://github.com/leonie1605/matchio/issues/1) "QS-01: reason for products without allergen data does not say 'no allergen data'" | Label `bug` |
| Change | Branch `fix/issue-1-reason-text`, commit `f8f648c` (2 lines) | E5–E7, AI log #10/#11 |
| Pull request | [#2](https://github.com/leonie1605/matchio/pull/2) "Fixes #1", approved by a second team member | E9, E12 |
| Tool output after | Robot 4/4 local (E8); GitHub Actions green on PR and on `main` (runs #3–#6) | E9, E14 |
| Reproduction | Second team member, own Codespace: 4/4 passed, browser shows new reason | E10, E11, E12 |
| Release | Merge `ffcab36`, Issue #1 closed, tag `v1.1` (`f564736`) | E13, E15 |
| Regression after later change | Design change `v1.2` (`250a852`): `checker.py`, `tests/`, `data/` unchanged; Robot 4/4 on `main` | E16, [CI on main](https://github.com/leonie1605/matchio/actions/runs/48821698919) |

## 3. Before: version v1 (`e76930a`, checked again on `779e7fd`)
- **Robot:** 4 tests, 3 passed, **1 failed**. AC-01 (ingredients), AC-01 (traces) and the control test passed. QS-01 failed for all 3 products: *'Allergen and trace information is empty.' does not contain 'no allergen data'* (E1, E3).
- **GitHub Actions:** run #1 on `21e56b8` failed with the same message (E2); run #2 on `779e7fd` also failed.
- **Browser:** organic milk `4061462043048` → "cannot be verified", reason "Allergen and trace information is empty." (E4).
- **Assessment:** the result was safe (never "fits"), but the reason did not tell the user *why*. This is the deviation from QS-01.

## 4. Change and AI assistance
- **Attempt 1 – rejected.** We asked Copilot to change only the reason text. It changed **one** line (the branch for data that is missing or not a list) and reported "Changed only the requested reason text" (E5). Our 3 test products have *empty* lists and hit a second branch (lines 58–61), which was still unchanged (E6). We compared the diff with the failing Robot message and pressed Undo.
- **Attempt 2 – kept.** Revised prompt naming both places. Copilot changed **two** lines (+2 −2), both now "No allergen data available for this product." (E7). No logic, results or other files changed.
- **Lesson:** the AI's own summary sounded correct but was incomplete. The diff and the failing test showed the gap.

## 5. After: version v1.1 (`f564736`)
- **Robot (local, criterion + regression):** 4 tests, 4 passed (E8). QS-01 = criterion; AC-01 (ingredients), AC-01 (traces), control = regression checks.
- **GitHub Actions:** green on the pull request (runs #3, #4), after the merge (#5, `ffcab36`) and after the README note (#6, `f564736`) (E9, E14).
- **Reproduced** by a second team member in her own Codespace: 4/4 passed; milk shows "No allergen data available for this product." (E10, E11). She approved PR #2 (E12).
- **Regression after the later design change (v1.2):** the check logic was not touched (`git diff v1.1 v1.2`: only `app.py` display code, `templates/`, `static/`). Robot 4/4 on `main` after the merge (E16), CI green.

## 6. Release decision
Criteria from Lecture 5, slide 9:

- **The tagged version runs from the instructions:** yes. `python app.py` as described in the README; second person started it in her own Codespace.
- **The main scenario passes:** yes. Robot 4/4 locally, in a second Codespace and in GitHub Actions.
- **The team knows what to show:** yes. Milk before/after, the rejected Copilot attempt, the green runs.

**Decision: ready to demo.** Demo app `v1.2`, submission version `v1.2.1` (documentation only), fallback `v1.1`.

## 7. What the evidence supports – and what still needs checking
**Supported:** for the 3 saved products with empty allergen and trace lists, Matchio gives "cannot be verified" with the reason "No allergen data available for this product." and never "fits". AC-01 still passes for all 11 nut products, and all 6 products without nuts still give "fits".

**Still needs checking / known limits:**

- The branch "allergen data missing completely (no list)" is not covered by any of the 20 products. It was changed in the fix but not tested.
- Robot tests the check function directly, not the web page. The page was checked by hand only.
- The design change v1.2 was **not** reproduced by a second person (team decision); evidence comes from CI on a fresh runner and our own browser check.
- QS-01 was not reviewed by another team (the peer feedback covered AC-01 only).
- The project plan expected Issue #1 to be "missing data shown as 'fits'". Copilot refused to build that unsafe version (AI log #7), so the real finding was the reason text.
- Only 20 saved products; tag-based nut detection; no barcode format check (see README "Known limitations").

## Appendix: screenshots (team folder)
E1 Robot on v1: 3/4, QS-01 failed (5 Dec) · E2 GitHub Actions run #1 failed (5 Dec) · E3 Robot log before the fix (11 Dec) · E4 Browser before: milk · E5 Copilot attempt 1 · E6 Attempt 1: second branch unchanged · E7 Copilot attempt 2 (+2 −2) · E8 Robot after: 4/4 · E9 PR #2: description and green checks · E10 Reproduction by second team member: Robot 4/4 in her own Codespace · E11 Reproduction: milk in her browser shows the new reason · E12 PR #2: approval and reproduction comment by second team member · E13 Issue #1 closed · E14 GitHub Actions runs #3–#6 green · E15 Release v1.1 · E16 Robot 4/4 on `main` after the design change (v1.2)
