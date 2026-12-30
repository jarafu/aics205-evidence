# AICS-205 - Scope and Authorisation

- Approved targets: the ICDFA-provided synthetic service on the student's own Ubuntu VM and supplied code snippets.
- Testing workstation: student's separate Linux machine through an SSH tunnel.
- Allowed: static review, bounded input tests provided in the package, local ML classifier evaluation, comparison of hardened mode, documentation.
- Excluded: public domains, third-party systems, credential attacks, scanners against external networks, destructive or high-volume tests.
- Authorised time window: course practical sessions and individual lab practice.
- Record student ID, date, server VM IP, and evidence repository (no passwords or personal data).

## Record
- Student: JARAFU IJUDIGAL
- Date tested: 2026-12-30
- Linode VM IP: 45.79.62.20
- Evidence repository: https://github.com/jarafu/aics205-evidence
- Environment: Linode Ubuntu VM, Python 3.12 virtualenv, scikit-learn 1.7.x; SSH tunnel to 127.0.0.1:8765
