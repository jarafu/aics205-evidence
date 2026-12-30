# AICS-205 - Final Vulnerability Research and Validation Report

**Student:** JARAFU IJUDIGAL  **Programme:** ICDFA AICS-205  **Date:** 2026-12-30

## Executive summary

The ICDFA synthetic service (`app/training_service.py`) was reviewed and tested in an isolated Linode Ubuntu VM. The service is training-only and fictional, bound to `127.0.0.1:8765`, and reached from the student's workstation only through an SSH local port tunnel.

Two weaknesses were confirmed on the baseline service with the supplied bounded tests. First, `/report?case=2` performed no access check (CWE-862), returning restricted fictional case data with a viewer token and with no token. Second, `/quote?units` accepted arbitrary integers with no range check (CWE-20), so negative, zero, over-limit and large values returned HTTP 200.

Both were remediated in the supplied hardened mode and retested with identical checks: 10/10 API cases matched, all bounded inputs behaved as expected (out-of-range values 400, valid values 200), and the smoke tests passed 3/3. The local ML classifier is a review prompt only: it scored 10/12 on the holdout set with one false positive and one false negative and must not be read as proof or calibrated severity. The main risk is unauthorised disclosure of restricted case data; the hardened service is recommended for continued use.

## Scope and authorisation

Testing was limited to the supplied synthetic service on `127.0.0.1:8765` and the packaged synthetic code snippets, consistent with `worksheets/Scope_and_Authorisation.md`. The lab VM is a Linode Ubuntu server. Isolation: Linode Cloud Firewall allows inbound TCP 22 only from the student's workstation IP and denies all other inbound traffic (including 8765); UFW mirrors this; SSH is key-only with root login disabled; a non-root `labuser` operates the lab; the service binds `127.0.0.1` only.

Connectivity: from the workstation, `ssh -N -L 8765:127.0.0.1:8765 labuser@45.79.62.20`, then `curl http://127.0.0.1:8765/health` returns `{"mode":"baseline","status":"ready","training_only":true}`. Direct access to `45.79.62.20:8765` is blocked by the firewall.

Excluded: public domains, third-party systems, credential attacks, external scanners, destructive or high-volume tests. Limitations: the data and service are synthetic; the sample sizes are small; the identity model uses educational lab tokens, not real credentials.

## AI-assisted triage

Model: scikit-learn pipeline of `TfidfVectorizer` (char_wb, 2–4 grams, `max_features=3000`) and `LogisticRegression` (`class_weight="balanced"`, `max_iter=1000`, `random_state=42`). Corpus: `data/labeled_code_snippets.csv`, 36 train / 12 test across auth, input, sql, exec, deserial and logging categories. Output saved to `results/ai_triage.json`.

Holdout confusion matrix (actual rows, predicted columns): `[[5, 1], [1, 5]]` — 5 true negatives, 1 false positive, 1 false negative, 5 true positives; accuracy 10/12. Model probabilities on the holdout range only about 0.45–0.59, so confidence is weak and not calibrated.

Manual review (details in `worksheets/AI_Review_Log.csv`):

- **TE-01** — predicted vulnerable (0.50) but the snippet includes `if account_id in owned_accounts: return allowed()`. **False positive.**
- **TE-02** — predicted vulnerable (0.53) and returns a private org record without a check. **True positive** (same class as F-01).
- **TE-04** — predicted vulnerable (0.56) with `total = qty * 12 # no lower bound`. **True positive** (same class as F-02).
- **TE-06** — predicted safe (0.49) but concatenates a request id into SQL (`"DELETE FROM t WHERE id=" + req_id`). **False negative.**

Limitations: the dataset is small and synthetic, the classifier relies on character n-gram overlap rather than data flow, margins are narrow, and it cannot distinguish a real access check from similar-looking code. Output is a prioritisation hint for a human reviewer, not a confirmed vulnerability or a risk score.

## Controlled verification

Baseline: `python app/training_service.py --mode baseline --port 8765`, then `python labtools/verify_api.py --mode baseline` and `python labtools/bounded_input_review.py --out results/bounded_inputs_baseline.csv`. Evidence files: `results/api_checks_baseline.json`, `results/bounded_inputs_baseline.csv`, plus captured request output.

- All 10 API cases matched expected baseline behaviour.
- **F-01**: `viewer_restricted` (`/report?case=2` with viewer token) → HTTP 200; `no_token_restricted` → HTTP 200. Expected 403. Requirement: the service must return case data only to an identity permitted for that specific case (CWE-862).
- **F-02**: `quote_negative` (`-3`), `quote_zero` (`0`), `quote_high` (`51`) → HTTP 200; bounded review also accepted `-2`, `0`, `51` and `999`. Expected 400. Requirement: `units` must be an integer in 1–50 (CWE-20).

Figure 1 (results/evidence/hardened_verify_and_unittest.png): hardened verify, bounded inputs and unittest output — 10/10 cases, 8/8 bounded inputs, 3/3 tests.

## Remediation and retest

Hardened mode: `python app/training_service.py --mode hardened --port 8765`, then identical tests: `verify_api.py --mode hardened` and `bounded_input_review.py --out results/bounded_inputs_hardened.csv`.

| Check | Baseline | Hardened | Expected hardened |
|---|---|---|---|
| `/report?case=2`, viewer token | 200 | 403 | 403 |
| `/report?case=2`, no token | 200 | 403 | 403 |
| `/report?case=2`, owner token | 200 | 200 | 200 |
| `/report?case=1`, viewer token | 200 | 200 | 200 |
| `/quote?units=5` | 200 | 200 | 200 |
| `/quote?units=-3` / `0` / `51` | 200 | 400 | 400 |
| `/quote?units=invalid` | 400 | 400 | 400 |
| bounded review `-2, 0, 51, 999` | 200 | 400 | 400 |
| bounded review `1, 2, 50` | 200 | 200 | 200 |

Regression: `python -m unittest discover -s tests -v` — 3 tests (`test_ai_data`, `test_baseline`, `test_hardened`) passed. The hardened run matched 10/10 API cases and 8/8 bounded inputs.

## Risk register

See `worksheets/Findings_Register.csv`.

| Finding | CWE | Description | Impact | Likelihood | Confidence | Remediation | Retest | Owner |
|---|---|---|---|---|---|---|---|---|
| F-01 | CWE-862 | Missing access check on `/report?case=2` | High — restricted case data disclosed | High — unauthenticated read | High — reproduced directly | Enforce per-case authorisation; real authn/authz in production | Hardened: 403/403/200 — PASS | JARAFU IJUDIGAL |
| F-02 | CWE-20 | Missing bounds on `/quote?units` | High — invalid quotes, logic abuse | High | High — reproduced directly | Validate integer 1–50 before calculation | Hardened: 400/400 — PASS | JARAFU IJUDIGAL |

## Reproducibility and academic integrity

Environment: Linode Ubuntu VM, Python 3.12 virtualenv, scikit-learn 1.7.x, OpenSSH 9.x; tested 2026-12-25 (original) and 2026-12-30 (retest). Commands:

```
python labtools/ai_code_triage.py
python app/training_service.py --mode baseline --port 8765
python labtools/verify_api.py --mode baseline
python labtools/bounded_input_review.py --out results/bounded_inputs_baseline.csv
python app/training_service.py --mode hardened --port 8765
python labtools/verify_api.py --mode hardened
python labtools/bounded_input_review.py --out results/bounded_inputs_hardened.csv
python -m unittest discover -s tests -v
```

Run from the package root. Outputs are under `results/`. Git commit: 3d8108a (evidence + worksheets), 65482ad (Linode results). AI assistance disclosure: Claude was used as a study guide for the lab workflow and to help draft this report from the student's executed results; all test outputs were produced by running the supplied scripts, and the student reviewed the findings and conclusions.

## Conclusion and references

The baseline synthetic service allowed unauthorised access to restricted fictional case data and accepted out-of-range quote inputs. Hardened mode closes both and passes the identical regression checks. Recommendation: keep the service on `127.0.0.1` only, never expose it publicly, and in any real deployment replace the educational lab tokens with genuine authentication, authorisation and audit logging.

References: OWASP Web Security Testing Guide (https://wstg.owasp.org/); OWASP ASVS 5.0 (https://asvs.owasp.org/); OWASP Code Review Guide (https://owasp.org/projects/code-review-guide); NIST SP 800-218 SSDF (https://csrc.nist.gov/pubs/sp/800/218/final); MITRE CWE-862 (https://cwe.mitre.org/data/definitions/862); MITRE CWE-20 (https://cwe.mitre.org/data/definitions/20); Bandit documentation (https://bandit.readthedocs.io/en/latest/start.html); scikit-learn classification metrics (https://scikit-learn.org/stable/modules/model_evaluation.html).
