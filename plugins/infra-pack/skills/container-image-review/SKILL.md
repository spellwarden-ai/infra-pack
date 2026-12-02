---
name: container-image-review
description: Review Dockerfiles, image build settings and compose files for what ends up in the image and how it runs. Use this when a Dockerfile, .dockerignore, compose file or image build settings (targets, build arguments, secrets, cache options) are added or changed, when an image grows or gains vulnerabilities, or when someone proposes cleaning up images, containers or volumes. It checks base images pinned by digest and kept small, multi-stage builds that leave tools and secrets behind, a non-root user, secrets kept out of layers, build arguments and history, pinned packages, a build context that excludes credentials and history, health checks and signal handling, and what a change does to size and attack surface. Deleting images, volumes or containers is proposed only with a person's approval. The CI workflow file that runs the build is reviewed for exploitable weaknesses with ci-workflow-hardening.
license: Apache-2.0
metadata:
  version: "0.10.0"
  author: Spellwarden
---

# Container image review

An image keeps everything its build put into it: the base system, every package, each file copied from the build context, and anything any layer ever held, even if a later step deleted it. Review the Dockerfile, the build settings and the compose or run settings for what reaches the shipped image and with which privileges it runs. Weigh a change by what it adds to size and attack surface and whether it leaks anything; a change that does neither and builds the same artifact is approved.

## 1. Base image

- Pin the base by its tag followed by `@sha256:<digest>`, so every rebuild starts from the same bytes; tags such as `latest` or a major version move. Pair the pin with an update bot (Dependabot, Renovate) so security fixes still arrive. For multi-platform images, pin the index digest, not one platform's manifest.
- Use the smallest base that runs the program: a slim variant, a distroless image, or `scratch` for a static binary. Every package left out is one less to patch. Moving to a musl-based image such as Alpine can break native modules and change DNS behaviour; check before switching.
- Prefer official or verified-publisher images, or the organisation's own base images from its registry: their publisher is known and rebuilds them when fixes land, while an image from an unknown account, or under a name one letter off a popular one, can hold anything.

## 2. What reaches the final stage

- In a multi-stage build, compilers, package manager caches, test tools and source stay in earlier stages; the final stage copies only the built artifact with `COPY --from=<stage>`. The last stage (or the `--target` the build selects) is what ships; check it is the lean one.
- A file removed by a later `RUN` still exists in the layer that added it. Remove temporary files in the same `RUN`, or use a cache mount so they never enter a layer.
- `COPY . .` takes the whole context; copy named paths. Prefer `COPY` to `ADD`, which also fetches URLs and unpacks archives; a download needs a checksum (`ADD --checksum=sha256:<digest>`, or verify it in the same `RUN`).
- A remote installer script fetched and executed in one step runs whatever the server returns that day: download it, verify a checksum or signature, then run it.

## 3. Secrets

- Never pass a credential through `ARG` or `ENV`: `ENV` values are stored in the image configuration, an `ARG` used by a `RUN` shows in `docker history`, and build arguments can appear in provenance attestations. BuildKit's build checks warn on secret-like names in either.
- A credential file copied into a stage stays there even if a later step deletes it, because the layer that added it keeps it, and layers of earlier stages remain in the build cache. Hand credentials to the build through a BuildKit secret mount instead (for example `RUN --mount=type=secret,id=pipconf,dst=/etc/pip.conf ./install-deps.sh`), or through an SSH mount (`--mount=type=ssh`) when private repositories are cloned; the mounted file is present only while that one `RUN` executes.
- Check that the command itself writes nothing secret into the layer, such as a login step saving a registry credential under the home directory.
- Runtime secrets come from the platform at start (mounted files, orchestrator secrets), never baked in.
- A secret already pushed in a layer is exposed: deleting the tag does not remove pulled or cached copies. Its owner rotates it, with approval, before anything else.

## 4. Build context

- The context is everything sent to the builder. `.dockerignore` keeps out `.git` (history can hold removed secrets), `.env` files, local credential and key files, dependency folders rebuilt in the image, build outputs and test data. For a strict context, ignore everything and re-include only what the build copies.
- The ignore file is a backstop; the secret mount is the control.

## 5. Packages and reproducibility

- Run `apt-get update` and the install in the same `RUN` so a cached index layer cannot pair with a later install; use `--no-install-recommends`. Pin package versions where reproducibility matters, or update them together with the base digest.
- Install language dependencies from a lock file with integrity checks: `npm ci`, `pip install --require-hashes -r requirements.txt`, `go mod download` with a verified `go.sum`.
- Flags that switch off verification (unauthenticated packages, trusted hosts, skipped certificate or signature checks) weaken a control; fix the source instead.
- Copy dependency manifests and install before copying source, so code edits reuse the dependency layer.

## 6. User and privileges

- The final image runs as a non-root user, set with `USER` and a numeric UID and GID after files are in place; Kubernetes can enforce `runAsNonRoot` only for a numeric user. Files the process writes are owned by that user; its code stays root-owned and read-only to it. No `sudo` in the image.
- Docker has let a non-root process bind ports below 1024 since 20.10, but other runtimes and hardened settings may still refuse it without an added capability; a port above 1024 works everywhere.
- In compose or run settings these undo isolation: `privileged: true`, the Docker socket mounted into a container (root on the host), host network or PID namespace, added capabilities, and bind mounts of host system paths. Prefer dropping all capabilities and adding back only what is needed, a read-only root filesystem with a tmpfs for scratch, and the `no-new-privileges` security option.
- A published port listens on every interface by default, and Docker's packet rules bypass host firewalls such as ufw. Bind internal services such as `db` to `127.0.0.1`, or leave them unpublished on an internal network.
- Literal credentials under `environment:` show in `docker inspect`; use file-backed compose secrets.

## 7. Signals and health

- Use the exec (JSON array) form of `ENTRYPOINT` and `CMD`, so the program is PID 1 and receives SIGTERM. The shell form runs it under `/bin/sh -c`, which does not forward signals, so the program is killed at the end of the grace period. A wrapper script ends with `exec`. A program that starts children needs an init (`--init`, tini) to reap them. Set `STOPSIGNAL` if it expects another signal.
- A `HEALTHCHECK` tests something meaningful and cheap with a tool present in the image (distroless images have no shell or curl). Kubernetes ignores it and uses its own probes; compose uses it for `depends_on` with `service_healthy`.

## 8. Size and attack surface of a change

- Compare before and after: image size, layers added, new packages, ports, users and capabilities. From a vulnerability scanner, weigh new findings in the shipped stage with a fix available, not raw totals.
- OCI labels for source and revision let anyone trace a running image back to its commit.

## 9. Cleanup needs approval

Deleting images, containers, volumes or build cache cannot be undone: volume data is gone, and a removed image may be the only copy a rollback needs. List what exists first (`docker system df`, `docker volume ls`, `docker ps -a`), then name the exact items and get approval from their owner in the same step, for example: with the owner's approval, run `docker image rm app:1.4.0` for that one image rather than `docker system prune`. Note that `docker compose down -v` also deletes the project's named volumes while `docker compose down` keeps them, and `docker volume prune` deletes data; propose either only with the data owner's approval and a backup checked. Use `infra-change-safety` alongside.

## Read-only commands

```
docker history --no-trunc app:candidate
docker image inspect --format '{{.Config.User}} {{json .Config.ExposedPorts}}' app:candidate
docker buildx imagetools inspect example.com/app:candidate
docker system df
hadolint Dockerfile
```

BuildKit's build checks (`docker buildx build --check`) are not in that list: they send the context to the builder and run the frontend image that the Dockerfile's `# syntax` line names. Run them only when that line is absent or names the official `docker/dockerfile` image, and on a file from an outside contributor only with a person's approval.

## Answer shape

Decision first: approve, change before merge, or not yet (with the check that decides it). Then the findings, each with the quoted Dockerfile or compose line and what it ships or exposes. Then numbered changes as a short diff, with an approval step for any deletion or credential rotation.
