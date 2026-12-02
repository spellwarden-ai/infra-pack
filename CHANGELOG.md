# Changelog

One entry per version, newest first. The text of an entry is the text of the release notes.

## 0.10.0 (2 December 2026)

- Four new skills, so the pack holds nine: `ci-workflow-hardening` (GitHub Actions workflows and actions reviewed for weaknesses an attacker can use), `container-image-review` (Dockerfiles, image builds and compose files), `postmortem-and-runbook` (blameless postmortems and the runbooks that follow) and `alert-slo-review` (alert rules, SLOs and paging).
- The five skills of 0.9.0 revised, each within its scope, with practice from public documentation and from skills that vendors publish.
- The skills together may hold up to 90 000 bytes (was 45 000); each skill stays within 10 000 bytes and 250 lines.
- `tools/check_pack.py --only` checks named skills alone, and `tools/lift.py report --version` checks runs against the skills of the version they measure.
- Not measured yet. The measurement of 0.9.0 stays 0.9.0's and is not a measurement of 0.10.0. Details in MEASUREMENTS.md.

## 0.9.0 (25 October 2026)

- A Claude Code plugin marketplace, `spellwarden`, with one plugin, `infra-pack`, and five skills for infrastructure operations: change safety, Terraform plan review, Kubernetes incident triage, IAM least-privilege review and CI pipeline repair.
- Checks, tests and a continuous integration workflow that keep the layout, the manifests and the skill text within the rules of the pack, and that scan the pack with the Spellwarden scanner.
- `tools/lift.py`, the calculator that recomputes a published measurement from the evaluation runs it came from.
- Measured on 25 October 2026, after the release: +15.0 points on 40 infrastructure tasks (Infra-Ops 40) with all five skills loaded, 95% interval 3.6 to 26.4, over five runs, the first measurement of the pack on this suite. Details in MEASUREMENTS.md.
- Published on 11 November 2026 as a VS Code extension, `spellwarden.infra-pack` on the Visual Studio Marketplace, with the same five skills (VS Code 1.109 or later).
- Published on 28 November 2026 to Open VSX, under the same name and as the same package file, for editors that install from Open VSX.
