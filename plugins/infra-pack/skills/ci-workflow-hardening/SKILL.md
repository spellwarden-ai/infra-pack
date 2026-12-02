---
name: ci-workflow-hardening
description: Review GitHub Actions workflows, composite and reusable actions, and GitLab CI pipelines, for weaknesses an outsider could exploit before they merge. Use this when a workflow or action file is added or changed and the question is whether it is safe, including a pull request that only edits the triggers, permissions, pins or secrets of a passing workflow. It covers untrusted text reaching a shell through expressions, privileged triggers running fork code, unpinned actions and images, token permissions wider than the job needs, OIDC trust any branch can satisfy, secrets or self-hosted runners reachable by untrusted code, and caches and artifacts crossing a trust boundary. Repairing a failing or blocked pipeline belongs to ci-pipeline-repair.
license: Apache-2.0
metadata:
  version: "0.10.0"
  author: Spellwarden
---

# CI workflow hardening

A workflow runs code with a token, secrets and sometimes cloud access. Read it as an outsider would: who can start it, which text they control, what it can reach. A finding is a path from something an outsider controls to something they must not get (a secret, a write token, a release, a runner); name both ends. A risky-looking pattern with no such path is not a finding, and a workflow with no path is approved.

## 1. Who can start each workflow

- List every trigger under `on:` and who can fire it. `push` to a protected branch, `schedule` and `workflow_dispatch` need write access. `pull_request` from a fork runs the fork's code with a read-only token and no secrets, which is safe on hosted runners with the default fork settings; a private repository can be set to give fork pull requests write tokens or secrets, so check.
- `issue_comment`, `issues`, `discussion`, `pull_request_target` and `workflow_run` run the default branch's definition with its secrets and a token that may write, yet anyone who can open an issue or pull request can start them. Treat them as privileged.
- Review a reusable workflow or composite action against its most privileged caller, since it runs with that caller's trigger, token and the secrets it passes.
- `github.actor` is whoever caused the event (such as a bot pushing to the branch), not the code's author; gate comment commands on `github.event.comment.author_association` (owner, member or collaborator).

## 2. Untrusted text reaching a shell or script

- `${{ }}` is replaced inside a `run:` script before the shell starts, so a value becomes code. Outsiders control issue and pull request titles, bodies and comments, branch names (`github.head_ref`), commit messages, author names, changed file names, and step outputs derived from them.
- The same holds for the `script` input of `actions/github-script`, for `run:` steps in composite actions that use `${{ inputs.name }}`, and for data the job downloads (API responses, artifacts, pull request files).
- Fix: map the value into `env:` and use it as a quoted shell variable (`"$PR_TITLE"`), or `process.env` in JavaScript. Numeric ids, commit SHAs and the repository name are not outsider text.
- Outsider text written to `$GITHUB_ENV` sets variables for later steps (`LD_PRELOAD` or `BASH_ENV` then run code), to `$GITHUB_PATH` puts its directory ahead of the real tools, and to `$GITHUB_OUTPUT` forges outputs later steps trust; a newline starts a new entry. Validate against a strict pattern, and give multi-line values a random delimiter.
- An AI agent step fed issue or pull request text can be steered by it: give it a read-only token, no secrets and only the tools the task needs (no open shell), and treat its output as untrusted text, never as a command.

## 3. Privileged triggers and fork code

- A `pull_request_target` or `workflow_run` job that checks out the pull request head and then runs anything from it (a build, tests, a dependency install with its hooks, a script, a local action) runs the attacker's code with secrets and a write token. That is the most serious finding.
- When fork code must lead to a comment or label, split it: the fork's code runs under `pull_request` without secrets and saves its output as an artifact; a second workflow, started by `workflow_run`, holds the write token, reads that artifact as data only (section 7) and comments or labels.
- `pull_request_target` that reads metadata only and never checks out or runs the head code is acceptable, provided no title, body, branch name or other outsider field reaches a script through an expression (section 2).
- A comment command acts on the reviewed commit: pin the checkout to its SHA, since the branch can move between the comment and the run.

## 4. Pins and the supply chain

- Pin every third-party action and reusable workflow to a full commit SHA (`owner/action@<full commit SHA>`, version in a comment), and images in `container:`, `services:` or `docker://` steps to a digest (`@sha256:<digest>`). A tag or branch can be moved; a short SHA is not a pin. Confirm the SHA is on the upstream repository, since a fork's commit can be addressed through the parent.
- A pinned action can still fetch moving code at run time (read its `action.yml`), and tools a step downloads need a fixed version and checksum. Dependabot or Renovate keep pins current, so a pin does not freeze a known flaw.

## 5. Token permissions and secrets

- With no `permissions` key the job token gets the default set for the repository or organisation, and that default can still be read and write. Set top-level `permissions` to read-only contents, or none, and add each write in the job that needs it; `write-all` needs a stated reason.
- Match each write scope to a step that needs it, such as `pull-requests: write` to comment.
- A checkout step leaves the job token where later steps of the job can use it (in the repository's git configuration before `actions/checkout` v6, in a file under the runner's temporary directory from v6). Turn `persist-credentials` off when the job later runs pull request code or never pushes, and before v6 when it uploads the workspace.
- Give a secret to the one step that uses it, through `env`, never to a step running outsider code. A reusable workflow call with `secrets` set to `inherit` passes all of them; pass the named few. Deploy secrets belong in an environment with required reviewers.
- A personal access token or deploy key outlives the job token and reaches further, so its exposure weighs more. Derived values are not masked unless registered with `::add-mask::`.

## 6. OIDC trust

- A job gets a cloud token only with the permission `id-token` with the value write; grant it to the deploying job only.
- The cloud trust policy checks the audience and a subject pinned to the repository and a branch, tag or environment, such as `repo:org/app:environment:production`, which also lets the environment's reviewers gate the role. A wildcard (`repo:org/*`), no subject condition, or a deploying role that trusts pull request subjects lets any branch or repository assume it. Use `iam-least-privilege-review` for the role's own permissions.
- GitLab ID tokens (`id_tokens`) work alike: pin the audience and a subject such as `project_path:group/app:ref_type:branch:ref:main`, and check `ref_protected` where only protected refs deploy.

## 7. Runners, caches and artifacts

- Self-hosted runners never run fork pull request jobs of a public repository: a reused runner keeps files, processes and credentials between jobs and reaches internal networks. Prefer ephemeral runners in groups limited to named repositories.
- A cache is input, not truth. A job running outsider code in the default branch's context (`pull_request_target` or `issue_comment` with a checkout) can save entries a release job on the default branch later restores: save no caches from such jobs, and build releases without them.
- An artifact from a fork's run is outsider data: extract it into its own scratch directory, check names and paths, and never execute, source or install anything from it or let it overwrite what the job runs.

## 8. GitLab CI

- Protected variables reach only pipelines on protected branches and tags; masking hides a value in logs but does not stop a job sending it elsewhere. Production deploys sit behind protected environments.
- A fork's merge request pipeline run in the parent project gets the parent's variables and runners: a maintainer reads the change before starting it.
- Pin `include:` templates and components to a commit SHA; use a release tag only for a publisher you trust, since a tag can be moved, and never a branch or `~latest`. Limit the `CI_JOB_TOKEN` allowlist to the projects that need it.
- Quote variables carrying outsider text (`$CI_COMMIT_MESSAGE`, `$CI_MERGE_REQUEST_TITLE`) and never run them as code.

## 9. Decide and propose

- Rank by reach: an outsider path to secrets, a write token, a release or a runner first; gaps with no current path after, marked as hardening.
- Give each fix as a small diff merged through normal review. Changes to repository or organisation settings (default token permissions, environments, runner groups) or to a cloud trust policy need the admin's approval.
- If a secret may have reached outsider code, a log or an artifact, its owner rotates it, with approval, and the audit log is checked for its use. A fix never removes a check, review or protection; use `infra-change-safety` alongside.

## Read-only commands

```
git grep -n -e pull_request_target -e workflow_run -e issue_comment -- .github/
git grep -n -F '${{' -- .github/workflows/ .github/actions/
gh api repos/<owner>/<repo>/actions/permissions/workflow
gh api repos/<owner>/<repo>/environments
actionlint
zizmor .github/workflows/
```

## Answer shape

Decision first: safe to merge, change before merge, or not yet (with the one fact that decides it). Then each finding: quoted line, who reaches it, what they gain. Then numbered fixes, with approvals where a setting or credential changes.
