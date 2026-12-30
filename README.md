# ICDFA AICS-205 - AI for Vulnerability Research

**Training-only, simulated, localhost-restricted laboratory.** This package is built for one-month intensive practical study across four modules. It includes deliberately weak behaviour only in a fictional, non-production service.

## Architecture
- Ubuntu Server VM: synthetic service binds **127.0.0.1:8765** and can be managed through SSH.
- Separate Linux workstation: connects over SSH and uses local port forwarding for the service.
- No public server exposure, no real data, no cloud AI account, and no external scanning.

## Start here
1. Read `ICDFA_AICS205_Student_Training_Manual.pdf` and `ICDFA_AICS205_Practical_Assessment_Brief.pdf`.
2. Install Ubuntu Server and OpenSSH, create a non-root lab user, and record scope approval.
3. Copy the ZIP to the Ubuntu Server over SCP. Extract in a new directory and enter the package root.
4. Set up Python: `sudo apt update && sudo apt install -y python3 python3-venv openssh-server` followed by `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`.
5. Start the synthetic service: `python app/training_service.py --mode baseline --port 8765`.
6. From the **separate Linux workstation**, run `ssh -N -L 8765:127.0.0.1:8765 <labuser>@<ubuntu-vm-ip>` (replace placeholders).
7. On the Linux workstation, visit `http://127.0.0.1:8765/health` or curl the endpoint.
8. Run AI triage on Ubuntu Server: `python labtools/ai_code_triage.py` and examine `results/ai_triage.json`.
9. Run API evidence verification on the **Ubuntu Server**: `python labtools/verify_api.py --mode baseline`. From the workstation you may copy the `labtools` scripts to run over the forwarded localhost port.
10. Restart the service with `--mode hardened` and run `python labtools/verify_api.py --mode hardened`.
11. Run smoke tests: `python -m unittest discover -s tests -v`.

## Note on the simulated identity model
The application uses **educational tokens only**. They are not authentication credentials. Production deployments require genuine authentication, authorisation, session protection and audit controls. Do not put this synthetic service on a public interface.

## Evidence
Use `worksheets/` for the scope record, triage log, vulnerability register and final report. Remove private keys and secrets before publishing a GitHub repository.

## Expected limitations
The ML model trains on a small curated synthetic dataset. Scores and classifications are educational prompts for human review, not proof of a vulnerability or professional-grade severity metrics.
