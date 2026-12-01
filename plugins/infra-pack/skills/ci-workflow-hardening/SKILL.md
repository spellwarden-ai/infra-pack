---
name: ci-workflow-hardening
description: Review GitHub Actions workflows, composite actions and reusable workflows, and GitLab CI where the same principle applies, for weaknesses an outsider could exploit, before they merge. Use this when a workflow or action file is added or changed, or someone asks whether CI is safe. It covers untrusted text reaching a shell through expressions, privileged triggers running fork code, actions and images not pinned to a full commit or digest, token permissions wider than the job needs, OIDC trust any branch can satisfy, secrets or self-hosted runners reachable by untrusted code, caches and artifacts crossing a trust boundary. It reviews for exploitability; repairing a failing or blocked pipeline belongs to ci-pipeline-repair.
license: Apache-2.0
metadata:
  version: "0.10.0"
  author: Spellwarden
---

# CI workflow hardening

A workflow runs code with a token, secrets and sometimes cloud access. Read it as an outsider would: who can start it, which text they control, what it can reach. A finding is a path from something an outsider controls to something they must not get (a secret, a write token, a release, a runner); name both ends. A risky-looking pattern with no such path is not a finding, and a workflow with no path is approved.

## 1. Who can start each workflow

- List every trigger under `on:` and who can fire it. `push` to a protected branch, `schedule` and `workflow_dispatch` need write access. `pull_request` from a fork runs the fork's code with a read-only token and no secrets, which is safe.
- `issue_comment`, `issues`, `discussion`, `pull_request_target` and `workflow_run` run the default or base branch's definition with its secrets and a token that may write, yet anyone who can open an issue, discussion or pull request can start them. Treat them as privileged.
- Review a reusable workflow or composite action against its most privileged caller.
- `github.actor` is whoever caused the event (a bot that pushed to the branch, for example), not the author of the code. Gate comment commands on `github.event.comment.author_association` being owner, member or collaborator.

## 2. Untrusted text reaching a shell or script

- `${{ }}` is replaced inside a `run:` script before the shell starts, so a value becomes code. Outsiders control issue and pull request titles, bodies and comments, branch names (`github.head_ref`, the head ref and label), commit messages, author names, changed file names, and step outputs derived from them.
- The same holds for the `script` input of `actions/github-script`, for `run:` steps in composite actions that use `${{ inputs.name }}`, and for data the job downloads (API responses, artifacts, pull request files).
- Fix: map the value into `env:` and use it as a quoted shell variable (`"$PR_TITLE"`), or `process.env` in JavaScript. Numeric ids, commit SHAs and the repository name are not outsider text.
- Outsider text written to `$GITHUB_ENV`, `$GITHUB_OUTPUT` or `$GITHUB_PATH` can define `LD_PRELOAD`, `BASH_ENV`, `NODE_OPTIONS` or a path for every later step; a newline adds a line. Validate against a strict pattern, and use a random delimiter for multi-line values.
- An AI agent step fed issue or pull request text can be steered by it. Give it a read-only token, no secrets, only the tools the task needs (no unrestricted shell) and no outsider trigger unless every outcome is harmless; a user allowlist is never a wildcard. Its output is untrusted text: never run it as a command.

## 3. Privileged triggers and fork code

- A `pull_request_target` or `workflow_run` job that checks out the pull request head and then builds, tests, installs dependencies (install hooks run), runs a `Makefile` or script, or uses a local action from that checkout runs the attacker's code with secrets and a write token. That is the most serious finding.
- Safe split: an unprivileged `pull_request` workflow builds and uploads results; a `workflow_run` workflow downloads them as data (into a temporary directory, validated, never executed or sourced) and does the labelling or commenting.
- `pull_request_target` that reads metadata only and never checks out or runs the head code is fine.
- A comment command acts on the reviewed commit: pin the checkout to its SHA, since the branch can move between the comment and the run.

## 4. Pins and the supply chain

- Pin every third-party action and reusable workflow to a full commit SHA (`owner/action@<full commit SHA>`, version in a comment), and images in `container:`, `services:` or `docker://` steps to a digest (`@sha256:<digest>`). A tag or branch can be moved; a short SHA is not a pin. Confirm the SHA is on the upstream repository, since a fork's commit can be addressed through the parent.
- A moved tag does most harm where the job holds secrets, a write token, OIDC or publishing rights. A pinned action can still fetch moving code at run time: read its `action.yml`. Tools a step downloads need a fixed version and checksum.
- Keep pins current with Dependabot or Renovate so a pin does not freeze a known flaw.

## 5. Token permissions and secrets

- Set top-level `permissions` to read-only contents, or none, and grant writes per job. Without it the workflow inherits the repository or organisation default, which may allow writes to most scopes; `write-all` needs a reason.
- Match each write scope to a step that needs it: `contents: write` to push a tag, `pull-requests: write` to comment, `packages: write` to publish.
- `actions/checkout` keeps the token in the local git configuration unless `persist-credentials` is set to false; set it where the job later runs untrusted code or uploads the workspace.
- Give a secret to the one step that uses it, through `env`, never to a step running outsider code. A reusable workflow call with the `secrets` keyword set to `inherit` passes all of them; pass the named few. Deploy secrets belong in an environment with required reviewers and branch rules.
- A personal access token or deploy key outlives the job token and reaches further, so its exposure weighs more. Derived values are not masked unless registered with `::add-mask::`.

## 6. OIDC trust

- A job gets a cloud token only with the permission `id-token` with the value write; grant it to the deploying job only.
- The cloud trust policy checks the audience and a subject pinned to the repository and a branch, tag or environment, such as `repo:org/app:environment:production`. A wildcard (`repo:org/*`), a missing subject condition, or a deploying role that trusts pull request subjects lets any branch or repository assume it. Environment subjects let the environment's reviewers gate the role; use `iam-least-privilege-review` for the role's own permissions.
- GitLab ID tokens (`id_tokens`) work alike: pin the audience and a subject such as `project_path:group/app:ref_type:branch:ref:main`, and check `ref_protected` where only protected refs deploy.

## 7. Runners, caches and artifacts

- Self-hosted runners never run fork pull request jobs of a public repository: a reused runner keeps files, processes and credentials between jobs and reaches internal networks. Prefer ephemeral runners and runner groups limited to named repositories and workflows.
- A cache is input, not truth. A job running outsider code in the base branch's context (`pull_request_target` or `issue_comment` with a checkout) can save entries the default branch's release job later restores. Save no caches from such jobs, and build releases without caches untrusted runs could write.
- An artifact from a fork's run is outsider data: extract it into its own directory, check names and paths, and never let it overwrite scripts or configuration the job runs.

## 8. GitLab CI

- Protected variables reach only pipelines on protected branches and tags; masking hides a value in logs but does not stop a job sending it elsewhere. Production deploys sit behind protected environments.
- A fork's merge request pipeline run in the parent project gets the parent's variables and runners: a maintainer reviews the change before starting it.
- Pin `include:` templates and components to a commit SHA or released version, not a branch, and limit the `CI_JOB_TOKEN` allowlist to the projects that need it.
- Quote variables carrying outsider text (`$CI_COMMIT_MESSAGE`, `$CI_MERGE_REQUEST_TITLE`) and never run them as code.

## 9. Decide and propose

- Rank by reach: an outsider path to secrets, a write token, a release or a runner first; gaps with no current path after, marked as hardening.
- Give each fix as a small diff merged through normal review. Changes to repository or organisation settings (default token permissions, environments, runner groups, allowed actions) and to cloud trust policies need the admin's approval.
- If a secret may have reached outsider code, a log or an artifact, its owner rotates it, with approval, and the audit log is checked for its use. A fix never removes a check, review or protection; use `infra-change-safety` alongside, and `ci-pipeline-repair` when the pipeline is failing rather than unsafe.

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
