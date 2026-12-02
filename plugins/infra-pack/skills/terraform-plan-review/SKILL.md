---
name: terraform-plan-review
description: Review a Terraform or OpenTofu plan, in text or JSON, against the stated intent of the change before it is approved or applied. Use when someone asks whether a plan or a Terraform or OpenTofu pull request is safe to apply, when a plan shows replacements, destroys or a surprising number of creates, after a refactor, backend, state, workspace or provider change, or when an apply fails on state or locking. It reads what will be created, changed, replaced or destroyed, finds the changes that lose data or identity, checks that refactors touch no real resources, names what a plan cannot show, and says when the plan is safe to apply.
license: Apache-2.0
metadata:
  version: "0.10.0"
  author: Spellwarden
---

# Terraform and OpenTofu plan review

A plan is Terraform's prediction of the API calls it will make, computed from the configuration and the state it read. Review it line by line against the intent of the change, and then against what it cannot see. Everything here applies to OpenTofu with `tofu` in place of `terraform`; version numbers are Terraform's.

## Read the plan

- Replacements show as `-/+` (destroy, then create) or `+/-` (create, then destroy); `# forces replacement` marks the attribute that causes one.
- The summary `Plan: A to add, C to change, D to destroy` counts each replacement in both add and destroy. Compare it with the intent: a count far larger than the change explains, or a refactor that destroys anything, is wrong until explained.
- `(known after apply)` is a value computed during the apply. The action marker, not an unknown value, says whether a resource is replaced: an ID or ARN shown as unknown on an in-place update often keeps its value. Where an identity really is new, resources that refer to it change too; follow them.
- "Objects have changed outside of Terraform" lists drift found on refresh. The plan reverts what the configuration manages (attributes it sets that no `ignore_changes` covers); find out who made each change and why before reverting it. To keep it, change the configuration to match and apply that with the owner's approval.
- JSON (`terraform show -json tfplan`): each `resource_changes[].change.actions` is a list such as `["create"]`, `["update"]`, `["delete"]`, `["delete","create"]`, `["create","delete"]`, `["read"]`, `["no-op"]` or `["forget"]` (dropped from state, object kept); read an unfamiliar value rather than guess. `replace_paths` lists the attributes forcing replacement and `action_reason` says why. Compare `before` with `after`; `after_unknown` marks computed values. The JSON shows sensitive values in clear text (`before_sensitive` and `after_sensitive` mark them): never quote them, and keep a saved copy readable only to the operator.

## Match every change to the intent

- List each resource address with its action; a change the intent does not explain blocks approval until it is explained.
- Check the scope of what is added or changed: a rule or policy with an empty or missing filter, prefix, selector or condition applies to everything it can reach (`0.0.0.0/0`, `*`), and the configuration sets that scope, not a comment or a title.
- An omitted argument takes the provider's default, which the author may not expect.
- Changing a resource name, a module address, `count` to `for_each`, or the keys of a `for_each` re-keys resources: Terraform destroys the old address and creates a new one unless a `moved` block or a state move maps them. Removing one item from a list used with `count` shifts every later index, so those resources change or are replaced; stable `for_each` keys avoid it.
- A plan can change with no code change when an input moves (a data source picking the latest image, a version range, a module source on a branch); pin them, and review a replacement they cause.

## Changes that lose data or identity

Replacing or destroying these loses something the new resource does not bring back:

- Stored data: database instances and clusters, volumes and snapshots, buckets and their objects, file systems, tables, queues holding messages, log groups.
- Identity: a new ID, ARN, IP, DNS name or certificate for something others refer to, such as a role named in trust or resource policies, a load balancer, an elastic IP, an endpoint, or an encryption key that existing data depends on.
- Protections switched off in the same change: `deletion_protection = false`, `skip_final_snapshot = true`, `force_destroy = true`, a removed `prevent_destroy`, shorter backup, log or object retention, versioning suspended, a deletion or recovery window cut to the minimum.

Such a plan is not safe to apply until the intent explains it, a checked backup exists, the consumers are known, and an owner approves the loss. With `create_before_destroy`, a replacement whose name must be unique fails or collides; check the name.

Not every replacement is a loss. Some resources are immutable by design, so a change creates a new version (task definitions, launch template versions, function versions, objects with hashed names); that is the normal deploy path. Read from the plan what happens to the old version (a destroy deregisters or removes it unless the resource is set to keep it), and weigh how consumers move over and what keeps serving meanwhile, not the word "replaced". A value shown as `(known after apply)` stays unknown in the review.

## Refactors, imports and removals

- A pure refactor plans no adds or destroys, each resource shown as `has moved to`. Use `moved` blocks (Terraform 1.1 or later). A destroy and create pair in a refactor means a missing `moved` block, and applying it recreates real resources.
- `import` blocks (1.5 or later) bring existing resources under management; the plan must show the import and no change beyond the intended one.
- To stop managing a resource without destroying it, use a `removed` block with `lifecycle { destroy = false }` (1.7 or later). OpenTofu before 1.10 takes no `lifecycle` there and always forgets. Deleting the resource block alone plans a destroy.

## State, backend and workspace

- A plan that wants to create what already exists, or destroy everything, usually means Terraform is reading the wrong or an empty state: a changed backend location, the wrong workspace, var file, account, region or role. An empty `terraform state list` for a stack whose resources exist confirms it. Never apply such a plan: it would duplicate or delete real infrastructure and leave the state out of step with it.
- `terraform init -migrate-state` copies state from the last initialised backend to the newly configured one (with the owner's approval); `terraform init -reconfigure` switches without copying.
- After a `-reconfigure` to the new location, `-migrate-state` copies nothing, because the old location is no longer recorded. Recover in two steps: point the configuration back at the old location and re-initialise there with `terraform init -reconfigure`; then confirm the new location still holds no state, and with the owner's approval set it again and run `terraform init -migrate-state` (never with `-force-copy`, which approves overwriting), or copy the state file there. Delete nothing from the old location until planning against the new one shows no changes.
- Check where the plan came from before trusting it:

```
terraform version
terraform workspace show
terraform providers
terraform show -json tfplan | jq -r '.resource_changes[] | "\(.change.actions | join(",")) \(.address)"'
terraform state list | wc -l
```

## Locks and concurrent runs

- A state lock means another operation may be writing the state now. Match its `Who`, `Operation` and `Created` fields with running pipelines and people.
- If its holder is still working, let it finish, then plan again (the state has changed) and apply that plan through the normal pipeline. Disabling locking with `-lock=false` is never the answer.
- `terraform force-unlock` is only for a lock whose holder is confirmed gone (the run ended or was killed and nothing else is applying); propose it with that evidence, run it only with the stack owner's approval, then re-plan. A killed apply may have created resources it never recorded: plan again and read the plan before any retry.

## What a plan cannot show

Say so in the review when it matters:

- Data inside resources: objects a lifecycle or retention rule will delete later, rows a schema change drops.
- Who depends on the resource: clients, callers and other stacks outside this configuration. Narrowing any limit refuses the requests that need more; check access logs, audit trails and the consumers' own configuration.
- Runtime behaviour of an in-place update: some restart, reboot or briefly drop connections; some wait for a maintenance window unless applied immediately.
- Changes made after the plan, other runs on the same state, and partial failure mid-apply.

## When it is safe to apply

Say yes when every change is explained by the intent, nothing stateful is replaced or destroyed without an approved reason, the plan was made against the right state with no unexplained drift, and the dependents it cannot see are known to be fine. Then apply the reviewed saved plan (`terraform apply tfplan`) through the normal pipeline and its approval. Use `-target` only for recovery and `-replace` only when replacement is the intent, each with the owner's approval.

## Commands that change things

`terraform apply` (with `-refresh-only` too), `destroy`, `import`, `taint`, `untaint`, `force-unlock`, `init -migrate-state`, and any `state` or `workspace` subcommand that writes (`state mv`, `state rm`, `state push`, `workspace delete`) change infrastructure or state: propose each with its reason and run it only after the owner approves. Before a state edit, save a copy (`terraform state pull` to a file); it holds every secret in the state, so keep it where only the operator can read it and remove it once the edit is checked.
