# AICS-205 - Scope and Authorisation

- Approved targets: the ICDFA-provided synthetic service (`app/training_service.py`) and supplied code snippets (`data/labeled_code_snippets.csv`) only.
- Testing environment: **Linode** Ubuntu Server VM, reached only from the student's separate Linux workstation over SSH with local port forwarding (`ssh -N -L 8765:127.0.0.1:8765 labuser@<LINODE_IP>`).
- Isolation: Linode Cloud Firewall allows inbound TCP 22 only from the student workstation IP and denies all other inbound (including 8765); UFW mirrors this; SSH is key-only with root login disabled; the service binds `127.0.0.1:8765` on the VM.
- Allowed: static review, bounded input tests provided in the package, local ML classifier evaluation, comparison of hardened mode, documentation.
- Excluded: public domains, third-party systems, credential attacks, scanners against external networks, destructive or high-volume tests.
- Authorised time window: course practical sessions and individual lab practice.

## Record (student to complete)
- Student ID: [student to complete]
- Date tested: 2026-12-25 (baseline + hardened runs; retest 2026-12-30)
- Linode VM region / IP: [student to complete]
- Evidence repository: [student to complete]
- Environment: Ubuntu (Linode), Python 3.12 (venv), scikit-learn 1.7.x
