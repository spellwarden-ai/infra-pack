# Sources

The public sources each skill was written from: documentation pages, as the page title and its address, and skills that vendors publish in their own public repositories, as the repository, the path of the file, the commit it was read at and its SPDX licence identifier. The skills hold no text copied from these sources; they restate general practice in their own words.

## infra-change-safety

- [Managing Incidents](https://sre.google/sre-book/managing-incidents/), Google SRE book
- [Canarying Releases](https://sre.google/workbook/canarying-releases/), Google SRE workbook
- [Operational Excellence Pillar](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/welcome.html), AWS Well-Architected Framework
- [Security best practices in IAM](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html), AWS Identity and Access Management
- [Disruptions](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/), Kubernetes
- [State Locking](https://developer.hashicorp.com/terraform/language/state/locking), Terraform
- [About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches), GitHub

## terraform-plan-review

- [terraform plan command](https://developer.hashicorp.com/terraform/cli/commands/plan), Terraform
- [terraform apply command](https://developer.hashicorp.com/terraform/cli/commands/apply), Terraform
- [terraform show command reference](https://developer.hashicorp.com/terraform/cli/commands/show), Terraform
- [JSON Output Format Overview](https://developer.hashicorp.com/terraform/internals/json-format), Terraform
- [Refactor modules](https://developer.hashicorp.com/terraform/language/modules/develop/refactoring), Terraform
- [Import resources overview](https://developer.hashicorp.com/terraform/language/import), Terraform
- [removed block reference](https://developer.hashicorp.com/terraform/language/block/removed), Terraform
- [lifecycle reference](https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle), Terraform
- [Backend block configuration overview](https://developer.hashicorp.com/terraform/language/backend), Terraform
- [terraform init command](https://developer.hashicorp.com/terraform/cli/commands/init), Terraform
- [State Locking](https://developer.hashicorp.com/terraform/language/state/locking), Terraform
- [terraform force-unlock command](https://developer.hashicorp.com/terraform/cli/commands/force-unlock), Terraform
- [Use refresh-only mode to sync Terraform state](https://developer.hashicorp.com/terraform/tutorials/state/refresh), Terraform tutorials
- [aws_s3_bucket_lifecycle_configuration](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/s3_bucket_lifecycle_configuration), Terraform AWS provider
- [aws_db_instance](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/db_instance), Terraform AWS provider
- [Lifecycle configuration elements](https://docs.aws.amazon.com/AmazonS3/latest/userguide/intro-lifecycle-rules.html), Amazon S3
- [Command: plan](https://opentofu.org/docs/cli/commands/plan/), OpenTofu
- [terraform state list command](https://developer.hashicorp.com/terraform/cli/commands/state/list), Terraform
- [Plan modification](https://developer.hashicorp.com/terraform/plugin/framework/resources/plan-modification), Terraform plugin framework
- [What's new in OpenTofu 1.10](https://opentofu.org/docs/v1.10/intro/whats-new/), OpenTofu
- pulumi/agent-skills, `pulumi/skills/pulumi-debug-failed-operation/SKILL.md`, commit `60a692fb61cd61aeb39c3488de54f065eecea591`, Apache-2.0

## kubernetes-incident-triage

- [Debug Pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/), Kubernetes
- [Pod Lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/), Kubernetes
- [Determine the Reason for Pod Failure](https://kubernetes.io/docs/tasks/debug/debug-application/determine-reason-pod-failure/), Kubernetes
- [Pod Security Standards](https://kubernetes.io/docs/concepts/security/pod-security-standards/), Kubernetes
- [Pod Security Admission](https://kubernetes.io/docs/concepts/security/pod-security-admission/), Kubernetes
- [Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/), Kubernetes
- [CronJob](https://kubernetes.io/docs/concepts/workloads/controllers/cron-jobs/), Kubernetes
- [Persistent Volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/), Kubernetes
- [ConfigMaps](https://kubernetes.io/docs/concepts/configuration/configmap/), Kubernetes
- [Resource Management for Pods and Containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/), Kubernetes
- [Debug Services](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/), Kubernetes
- [Network Policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/), Kubernetes
- [Horizontal Pod Autoscaling](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/), Kubernetes
- [Disruptions](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/), Kubernetes
- [Safely Drain a Node](https://kubernetes.io/docs/tasks/administer-cluster/safely-drain-node/), Kubernetes
- [kubectl drain](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_drain/), Kubernetes
- [Force Delete StatefulSet Pods](https://kubernetes.io/docs/tasks/run-application/force-delete-stateful-set-pod/), Kubernetes
- [Auditing](https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/), Kubernetes
- [Server-Side Apply](https://kubernetes.io/docs/reference/using-api/server-side-apply/), Kubernetes
- [ObjectMeta](https://kubernetes.io/docs/reference/kubernetes-api/common-definitions/object-meta/), Kubernetes API reference
- [PersistentVolumeClaim](https://kubernetes.io/docs/reference/kubernetes-api/config-and-storage-resources/persistent-volume-claim-v1/), Kubernetes API reference
- [kube-apiserver](https://kubernetes.io/docs/reference/command-line-tools-reference/kube-apiserver/), Kubernetes
- [Owners and Dependents](https://kubernetes.io/docs/concepts/overview/working-with-objects/owners-dependents/), Kubernetes
- [Node-pressure Eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/node-pressure-eviction/), Kubernetes
- microsoft/azure-skills, `.github/plugins/aks-skills/skills/aks-troubleshooting/SKILL.md` and its Markdown references, commit `8b76fa8910dcf7a133b2b71cf29f9e1193b50f49`, MIT

## iam-least-privilege-review

- [Policy evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html), AWS Identity and Access Management
- [How AWS enforcement code logic evaluates requests to allow or deny access](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic_policy-eval-denyallow.html), AWS Identity and Access Management
- [AWS JSON policy elements: Principal](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_principal.html), AWS Identity and Access Management
- [IAM JSON policy elements: Resource](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_resource.html), AWS Identity and Access Management
- [AWS global condition context keys](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_condition-keys.html), AWS Identity and Access Management
- [The confused deputy problem](https://docs.aws.amazon.com/IAM/latest/UserGuide/confused-deputy.html), AWS Identity and Access Management
- [Grant a user permissions to pass a role to an AWS service](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_passrole.html), AWS Identity and Access Management
- [AWS managed policies for job functions](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_job-functions.html), AWS Identity and Access Management
- [Define permissions based on attributes with ABAC authorization](https://docs.aws.amazon.com/IAM/latest/UserGuide/introduction_attribute-based-access-control.html), AWS Identity and Access Management
- [Validate policies with IAM Access Analyzer](https://docs.aws.amazon.com/IAM/latest/UserGuide/access-analyzer-policy-validation.html), AWS Identity and Access Management
- [Refine permissions in AWS using last accessed information](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_last-accessed.html), AWS Identity and Access Management
- [Security best practices in IAM](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html), AWS Identity and Access Management
- [Service Authorization Reference](https://docs.aws.amazon.com/service-authorization/latest/reference/reference.html), AWS
- [Actions, resources, and condition keys for AWS services](https://docs.aws.amazon.com/service-authorization/latest/reference/reference_policies_actions-resources-contextkeys.html), AWS Service Authorization Reference
- [Key policies in AWS KMS](https://docs.aws.amazon.com/kms/latest/developerguide/key-policies.html), AWS Key Management Service
- [Controlling access from VPC endpoints with bucket policies](https://docs.aws.amazon.com/AmazonS3/latest/userguide/example-bucket-policies-vpc-endpoint.html), Amazon S3
- [DeleteBucketPolicy](https://docs.aws.amazon.com/AmazonS3/latest/API/API_DeleteBucketPolicy.html), Amazon S3 API Reference
- [Roles overview](https://docs.cloud.google.com/iam/docs/roles-overview), Google Cloud IAM
- [Best practices for Azure RBAC](https://learn.microsoft.com/en-us/azure/role-based-access-control/best-practices), Microsoft Azure
- [Troubleshoot access denied error messages](https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot_access-denied.html), AWS Identity and Access Management
- [get-account-authorization-details](https://docs.aws.amazon.com/cli/latest/reference/iam/get-account-authorization-details.html), AWS CLI Command Reference
- google/skills, `skills/cloud/iam-helper-for-troubleshooting/SKILL.md` and its `references/`, commit `5e628abcabc61e880079e09c443f8fa897e8ab7d`, Apache-2.0
- [Default key policy](https://docs.aws.amazon.com/kms/latest/developerguide/key-policy-default.html), AWS Key Management Service
- [IAM policy testing with the IAM policy simulator](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_testing-policies.html), AWS Identity and Access Management

## ci-pipeline-repair

- [Secure use reference](https://docs.github.com/en/actions/reference/security/secure-use), GitHub Actions
- [Use GITHUB_TOKEN for authentication in workflows](https://docs.github.com/en/actions/tutorials/authenticate-with-github_token), GitHub Actions
- [OpenID Connect](https://docs.github.com/en/actions/concepts/security/openid-connect), GitHub Actions
- [Events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows), GitHub Actions
- [Running variations of jobs in a workflow](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/run-job-variations), GitHub Actions
- [Dependency caching reference](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching), GitHub Actions
- [Control the concurrency of workflows and jobs](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency), GitHub Actions
- [Managing environments for deployment](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments), GitHub Actions
- [Troubleshooting required status checks](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks), GitHub
- [Troubleshooting rules](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/troubleshooting-rules), GitHub
- [About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches), GitHub
- [Managing a merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue), GitHub
- [Downloading source code archives](https://docs.github.com/en/repositories/working-with-files/using-files/downloading-source-code-archives), GitHub
- [Caching in GitLab CI/CD](https://docs.gitlab.com/ci/caching/), GitLab
- [CI/CD variables](https://docs.gitlab.com/ci/variables/), GitLab
- [Protected environments](https://docs.gitlab.com/ci/environments/protected_environments/), GitLab
- [CI/CD YAML syntax reference](https://docs.gitlab.com/ci/yaml/), GitLab
- [glab ci get](https://docs.gitlab.com/cli/ci/get/), GitLab CLI
- [glab ci view](https://docs.gitlab.com/cli/ci/view/), GitLab CLI
- [npm-ci](https://docs.npmjs.com/cli/v11/commands/npm-ci/), npm
- [Secure installs](https://pip.pypa.io/en/stable/topics/secure-installs/), pip
- [Explicit Locking](https://www.postgresql.org/docs/current/explicit-locking.html), PostgreSQL
- [Client Connection Defaults](https://www.postgresql.org/docs/current/runtime-config-client.html), PostgreSQL
- [The Cumulative Statistics System](https://www.postgresql.org/docs/current/monitoring-stats.html), PostgreSQL
- [REST API endpoints for rules](https://docs.github.com/en/rest/repos/rules), GitHub
- github/awesome-copilot, `skills/diagnose-ci-gate/SKILL.md` and its `references/`, commit `c6c7ee0fccacd621aa968a4aa2a486caafe6e794`, MIT
- [Keeping your GitHub Actions and workflows secure Part 1: Preventing pwn requests](https://securitylab.github.com/resources/github-actions-preventing-pwn-requests/), GitHub Security Lab
- [Troubleshooting Dependabot on GitHub Actions](https://docs.github.com/en/code-security/dependabot/troubleshooting-dependabot/troubleshooting-dependabot-on-github-actions), GitHub

## ci-workflow-hardening

- [Secure use reference](https://docs.github.com/en/actions/reference/security/secure-use), GitHub Actions
- [Script injections](https://docs.github.com/en/actions/concepts/security/script-injections), GitHub Actions
- [Events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows), GitHub Actions
- [Contexts reference](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts), GitHub Actions
- [Workflow commands for GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands), GitHub Actions
- [Use GITHUB_TOKEN for authentication in workflows](https://docs.github.com/en/actions/tutorials/authenticate-with-github_token), GitHub Actions
- [Using secrets in GitHub Actions](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets), GitHub Actions
- [Reuse workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows), GitHub Actions
- [OpenID Connect](https://docs.github.com/en/actions/concepts/security/openid-connect), GitHub Actions
- [OpenID Connect reference](https://docs.github.com/en/actions/reference/security/oidc), GitHub Actions
- [Dependency caching reference](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching), GitHub Actions
- [Self-hosted runners](https://docs.github.com/en/actions/concepts/runners/self-hosted-runners), GitHub Actions
- [Keeping your actions up to date with Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot), GitHub
- [Keeping your GitHub Actions and workflows secure Part 1: Preventing pwn requests](https://securitylab.github.com/resources/github-actions-preventing-pwn-requests/), GitHub Security Lab
- [OpenID Connect (OIDC) Authentication Using ID Tokens](https://docs.gitlab.com/ci/secrets/id_token_authentication/), GitLab
- [Merge request pipelines](https://docs.gitlab.com/ci/pipelines/merge_request_pipelines/), GitLab
- [CI/CD job token](https://docs.gitlab.com/ci/jobs/ci_job_token/), GitLab
- [CI/CD variables](https://docs.gitlab.com/ci/variables/), GitLab
- [Protected environments](https://docs.gitlab.com/ci/environments/protected_environments/), GitLab
- [Use CI/CD configuration from other files](https://docs.gitlab.com/ci/yaml/includes/), GitLab
- [Audit Rules](https://docs.zizmor.sh/audits/), zizmor
- [Managing GitHub Actions settings for a repository](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository), GitHub
- [actions/checkout README](https://github.com/actions/checkout), GitHub Actions
- [CI/CD components](https://docs.gitlab.com/ci/components/), GitLab
- github/awesome-copilot, `skills/github-actions-hardening/SKILL.md` and its `references/`, commit `c6c7ee0fccacd621aa968a4aa2a486caafe6e794`, MIT
- getsentry/skills, `skills/gha-security-review/SKILL.md` and its `references/`, commit `a582c51ee29d0f35e6ac321340796f77d43da733`, Apache-2.0
- trailofbits/skills, `plugins/agentic-actions-auditor/skills/agentic-actions-auditor/SKILL.md` (ideas only), commit `149d7b21f4067765b82e67029730b42d228ef4b4`, CC-BY-SA-4.0

## container-image-review

- [Building best practices](https://docs.docker.com/build/building/best-practices/), Docker
- [Multi-stage builds](https://docs.docker.com/build/building/multi-stage/), Docker
- [Build secrets](https://docs.docker.com/build/building/secrets/), Docker
- [Build context](https://docs.docker.com/build/concepts/context/), Docker
- [Checking your build configuration](https://docs.docker.com/build/checks/), Docker
- [Custom Dockerfile syntax](https://docs.docker.com/build/buildkit/frontend/), Docker
- [Docker Engine 20.10 release notes](https://docs.docker.com/engine/release-notes/20.10/), Docker
- [SecretsUsedInArgOrEnv](https://docs.docker.com/reference/build-checks/secrets-used-in-arg-or-env/), Docker build checks
- [Dockerfile reference](https://docs.docker.com/reference/dockerfile/), Docker
- [Provenance attestations](https://docs.docker.com/build/metadata/attestations/slsa-provenance/), Docker
- [docker image history](https://docs.docker.com/reference/cli/docker/image/history/), Docker CLI
- [Run multiple processes in a container](https://docs.docker.com/engine/containers/multi-service_container/), Docker
- [docker container run](https://docs.docker.com/reference/cli/docker/container/run/), Docker CLI
- [Define services in Docker Compose](https://docs.docker.com/reference/compose-file/services/), Docker
- [Manage secrets securely in Docker Compose](https://docs.docker.com/compose/how-tos/use-secrets/), Docker
- [Packet filtering and firewalls](https://docs.docker.com/engine/network/packet-filtering-firewalls/), Docker
- [docker image rm](https://docs.docker.com/reference/cli/docker/image/rm/), Docker CLI
- [docker system prune](https://docs.docker.com/reference/cli/docker/system/prune/), Docker CLI
- [docker volume prune](https://docs.docker.com/reference/cli/docker/volume/prune/), Docker CLI
- [docker compose down](https://docs.docker.com/reference/cli/docker/compose/down/), Docker CLI
- [Configure a Security Context for a Pod or Container](https://kubernetes.io/docs/tasks/configure-pod-container/security-context/), Kubernetes
- [Pod](https://kubernetes.io/docs/reference/kubernetes-api/workload-resources/pod-v1/), Kubernetes API reference
- docker/skills, `skills/docker-build-strategies/SKILL.md`, commit `19943770ff36bcc38582d7df221e9c3679072705`, Apache-2.0
- docker/skills, `skills/docker-destructive-guardrails/SKILL.md`, commit `19943770ff36bcc38582d7df221e9c3679072705`, Apache-2.0
- github/awesome-copilot, `skills/multi-stage-dockerfile/SKILL.md`, commit `c6c7ee0fccacd621aa968a4aa2a486caafe6e794`, MIT

## postmortem-and-runbook

- [Postmortem Culture: Learning from Failure](https://sre.google/sre-book/postmortem-culture/), Google SRE book
- [Postmortem Culture: Learning from Failure](https://sre.google/workbook/postmortem-culture/), Google SRE workbook
- [Managing Incidents](https://sre.google/sre-book/managing-incidents/), Google SRE book
- [Incident Response](https://sre.google/workbook/incident-response/), Google SRE workbook
- [Being On-Call](https://sre.google/sre-book/being-on-call/), Google SRE book
- [On-Call](https://sre.google/workbook/on-call/), Google SRE workbook
- github/awesome-copilot, `skills/incident-postmortem/SKILL.md` and its `references/`, commit `c6c7ee0fccacd621aa968a4aa2a486caafe6e794`, MIT
- anthropics/knowledge-work-plugins, `engineering/skills/incident-response/SKILL.md`, commit `0f9465302d18cc503f46846404d270678dc2e971`, Apache-2.0
- anthropics/knowledge-work-plugins, `operations/skills/runbook/SKILL.md`, commit `0f9465302d18cc503f46846404d270678dc2e971`, Apache-2.0

## alert-slo-review

- [Monitoring Distributed Systems](https://sre.google/sre-book/monitoring-distributed-systems/), Google SRE book
- [Service Level Objectives](https://sre.google/sre-book/service-level-objectives/), Google SRE book
- [Being On-Call](https://sre.google/sre-book/being-on-call/), Google SRE book
- [Implementing SLOs](https://sre.google/workbook/implementing-slos/), Google SRE workbook
- [Alerting on SLOs](https://sre.google/workbook/alerting-on-slos/), Google SRE workbook
- [Monitoring](https://sre.google/workbook/monitoring/), Google SRE workbook
- [Alerting](https://prometheus.io/docs/practices/alerting/), Prometheus
- [Alerting rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/), Prometheus
- [Unit testing for rules](https://prometheus.io/docs/prometheus/latest/configuration/unit_testing_rules/), Prometheus
- [Query functions](https://prometheus.io/docs/prometheus/latest/querying/functions/), Prometheus
- [Metric and label naming](https://prometheus.io/docs/practices/naming/), Prometheus
- [promtool](https://prometheus.io/docs/prometheus/latest/command-line/promtool/), Prometheus
- [HTTP API](https://prometheus.io/docs/prometheus/latest/querying/api/), Prometheus
- [Alertmanager](https://prometheus.io/docs/alerting/latest/alertmanager/), Prometheus
- [Configuration](https://prometheus.io/docs/alerting/latest/configuration/), Prometheus Alertmanager
- [Alertmanager README (amtool)](https://github.com/prometheus/alertmanager), Prometheus
- [No Data and Error states](https://grafana.com/docs/grafana/latest/alerting/fundamentals/alert-rules/state-and-health/), Grafana
- [Alert rule evaluation](https://grafana.com/docs/grafana/latest/alerting/fundamentals/alert-rule-evaluation/), Grafana
- elastic/agent-skills, `skills/observability/sre-triage/SKILL.md`, commit `c0a85e3f7d409db057fece802660627cecf7022c`, Apache-2.0
- elastic/agent-skills, `skills/observability/service-reliability/SKILL.md` and its `references/burn-rate-rules.md`, commit `c0a85e3f7d409db057fece802660627cecf7022c`, Apache-2.0
- grafana/skills, `skills/grafana-core/alerting-irm/SKILL.md` and its `references/slo.md`, commit `8fb72a527961f05e708f53d2a0500709e12d7970`, Apache-2.0
- grafana/skills, `skills/grafana-cloud/prometheus-cardinality-troubleshooter/SKILL.md`, commit `8fb72a527961f05e708f53d2a0500709e12d7970`, Apache-2.0
- google/skills, `skills/cloud/google-cloud-slo-alert-configuration/SKILL.md`, commit `5e628abcabc61e880079e09c443f8fa897e8ab7d`, Apache-2.0
