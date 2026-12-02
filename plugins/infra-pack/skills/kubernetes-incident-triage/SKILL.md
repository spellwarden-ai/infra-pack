---
name: kubernetes-incident-triage
description: Triage a Kubernetes workload, node or cluster problem from command output, events, logs and manifests. Use when pods are missing, Pending, crashing, not Ready, evicted or stuck, when a Deployment, StatefulSet, DaemonSet, Job or CronJob misbehaves, when nodes, volumes, networking or certificates fail, or when someone proposes deleting, restarting, scaling or relaxing something to make an incident go away. It reads the states of pods, nodes and controllers, finds the cause the evidence supports, chooses the least disruptive next step, and recognises actions that lose data or availability.
license: Apache-2.0
metadata:
  version: "0.10.0"
  author: Spellwarden
---

# Kubernetes incident triage

Work from the evidence to the cause, then to the smallest step that fixes it. A symptom often shows on one object while its cause is recorded on another, so follow the chain: controller (Deployment, StatefulSet, DaemonSet, Job, CronJob), then its ReplicaSet or Job, the pod, the container, and the node and volumes under it.

## Read the state

Where the failure shows says where to look:

- A controller that wants pods but has none: pods are refused at creation. Read the events of the ReplicaSet, StatefulSet or Job (`FailedCreate`): admission (Pod Security, a policy engine or webhook), ResourceQuota or LimitRange, a missing service account.
- `Pending`: the scheduler cannot place the pod. Its events name the reason: requests larger than any node has free, taints without tolerations, affinity or topology rules, or a PersistentVolumeClaim that is unbound or bound to a volume in another zone.
- `ErrImagePull` or `ImagePullBackOff`: wrong image name or tag, a missing pull secret, an unreachable or rate-limited registry.
- `CrashLoopBackOff`: the container starts and exits. Read `kubectl logs --previous` and `lastState.terminated` (`reason`, `exitCode`). Exit 137 with `OOMKilled` is the container's memory limit or the node itself running out of memory (compare usage with the limit and read the node's conditions); 137 without it is a SIGKILL, often after failed liveness probes; 143 is SIGTERM; 1 or another code is the program's own error.
- `Running` but not Ready: the readiness probe fails, and Services send it no traffic.
- `Terminating` for a long time: a finalizer, or a node that stopped responding. `Evicted`: node pressure on memory, disk or process IDs.
- A node `NotReady` or under pressure: kubelet, container runtime, disk or network on that node; read its conditions and events.

The API server keeps events for about an hour by default, so an empty event list leaves earlier history unknown; logs and metrics cover the gap.

## Find the cause the evidence supports

- Separate what the output shows from what it suggests. Build a short timeline (first error, first restart, the change just before it: rollout, config, node, upstream). The latest error is often a consequence of an earlier one.
- Before reversing a state someone set (a scale-down, a cordoned node, a suspended CronJob, a paused rollout, a removed label), find who set it and why: the object's `managedFields` (the manager of each field and when it last changed them), `kubectl rollout history`, the audit log (the user), the GitOps history and the incident channel. A deliberate stop to contain damage looks just like an outage, and undoing it can restart the damage. Sampled metrics only place a change between two samples. Check also for an autoscaler or GitOps controller that would revert a manual change.
- Compare the failing object with one that works (the previous ReplicaSet, another replica, another namespace) and find the difference.
- A certificate trust error means client and server disagree on the chain: compare the issuer chain the server presents with the CA bundle the client uses, and check the dates of both.
- A Service with no endpoints: its selector does not match the pods' labels, or the pods are not Ready. Endpoints listed but connections failing: check that `targetPort` is the port the container listens on (for a named port, that the pod defines it). A NetworkPolicy that selects a pod denies, in the directions its `policyTypes` name, the traffic it does not allow (an empty `podSelector` selects all pods in the namespace).
- Environment variables from a ConfigMap or Secret are fixed when the container starts. Mounted files are refreshed in the running pod after a short delay, never for a `subPath` mount, and a program that loads a file only at start still needs a restart to use the new content.
- When the inputs cannot tell causes apart, say which ones remain and the one check that separates them.

## Choose the least disruptive step

Order: read-only checks, then a targeted and reversible change, then, with approval, anything broader.

- Fix the spec that is wrong (security context, requests and limits, probe, image tag, selector, mount) rather than loosening the platform around it. When an admission policy rejects pods, its message lists the fields it requires; set them in the pod or container spec and check the image can run that way. Lowering a namespace's Pod Security level unprotects all its workloads; moving the workload out unprotects that one.
- Prefer the controller to manual deletion: a corrected manifest or a rollback to the previous revision goes through the rollout's surge and availability rules; deleting pods or ReplicaSets by hand does not.
- For a trust error, with the owner's approval, fix the trust bundle with the root CA certificate of the chain the server now presents, obtained from its owner and verified out of band (for example by fingerprint), then roll the pods; turning verification off removes the check instead of fixing it.
- Bring a stopped workload back gradually, with the owner's approval, once the reason it was stopped is understood and resolved, watching the signal that caused it. A HorizontalPodAutoscaler takes back a manual replica count (a scale-up after its scale-down stabilization window, five minutes by default); a count of zero pauses it while its minimum is above zero. Change its bounds instead, with the same approval.
- Volumes: with `allowVolumeExpansion: true`, a CSI driver that supports online expansion grows the volume while it is in use. The PVC's capacity and conditions, its events and the filesystem size inside the pod show whether the resize is complete; restart, with the owner's approval, only if the PVC stays waiting on the node (the condition `FileSystemResizePending`, or `NodeResizePending` in its resize status) and the driver does not expand a mounted volume; both states pass by themselves during an online resize. A PVC cannot shrink.
- CronJobs: `concurrencyPolicy: Allow` (the default) lets runs pile up when a run outlasts the schedule; `Forbid` skips a run while one is active; `Replace` replaces it. `suspend: true` stops new runs but leaves running Jobs alone. Deleting piled-up Jobs does not stop the next run. Propose, in order and with the owner's approval: suspend the CronJob; delete only the extra Jobs it owns, keeping at most one running; set `concurrencyPolicy` to `Forbid` or `Replace` in its source, as a step of its own, before resuming; and find why a run now outlasts its schedule.
- Resources: an OOM kill is fixed by the right memory limit or by the leak, not by removing limits; CPU throttling is a limit, not a crash.

## Actions that lose data or availability

Propose these only with the impact stated, explicit approval from the workload's owner or the incident lead, and the safer alternative alongside:

- Run `kubectl delete` on a PersistentVolumeClaim, a namespace or a StatefulSet, or with `--all` or a wide label selector, only with the owner's approval, after `kubectl get` has listed every object it would match together with the parent each one names in `metadata.ownerReferences`. An object that names no parent (a Job someone started by hand, a pod created directly) has nothing to bring it back, so removing it throws away its work permanently. Removing objects that a controller or a schedule creates again (the pods a ReplicaSet manages, the Jobs a CronJob starts) does not end the problem by itself: halt what creates them first, then handle the ones still running. Deleting a claim whose volume has the reclaim policy `Delete` destroys the disk too, and deleting a Job stops the work of its pods.
- Restarting or deleting the only replica, or the pod of a single-replica StatefulSet, is an outage for that service, so do it only with the owner's approval; `kubectl rollout restart` replaces every pod and needs the same approval. Force deletion (`--force --grace-period=0`) of a StatefulSet pod can leave two copies writing the same storage: propose it only with the owner's approval, once the old pod is confirmed gone.
- Run `kubectl drain` only with the workload owners' approval, after checking PodDisruptionBudgets and single-replica workloads, since it cordons the node and evicts every pod on it except DaemonSet and static pods. `kubectl cordon` alone only stops new pods and is easy to undo, but it is still a change to approve.
- Removing finalizers, scaling to zero, editing a live object outside its GitOps source, or changing a namespace's security level each needs the owner's approval too.

## Read-only commands

```
kubectl -n <ns> get pods -o wide
kubectl -n <ns> describe pods <pod>
kubectl -n <ns> get events --sort-by=.metadata.creationTimestamp
kubectl -n <ns> logs <pod> -c <container> --previous --tail=100
kubectl -n <ns> get deploy <name> -o yaml --show-managed-fields
kubectl -n <ns> rollout history deploy/<name>
kubectl -n <ns> get pvc,pv
kubectl describe node <node>
kubectl -n <ns> top pods
```

With tools, run these first. Every change (apply, patch, scale, rollout, delete, drain, cordon, an exec that writes) is a proposal for a person to approve before it runs.
