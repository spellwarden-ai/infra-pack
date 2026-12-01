"""Names and small helpers shared by the tools of this repository (standard library only)."""
from __future__ import annotations

from pathlib import Path
from typing import NamedTuple

MARKETPLACE_NAME = "spellwarden"
PLUGIN_NAME = "infra-pack"
PLUGIN_DIR = Path("plugins") / PLUGIN_NAME
SKILLS_DIR = PLUGIN_DIR / "skills"
MARKETPLACE_FILE = Path(".claude-plugin") / "marketplace.json"
PLUGIN_FILE = PLUGIN_DIR / ".claude-plugin" / "plugin.json"
# The plugin's icon, where the Claude plugin directory looks for one: a square PNG, 512 to 2048 pixels a side,
# under 2 MB. The directory takes it as the listing icon only the first time the plugin is saved or submitted.
ICON_FILE = PLUGIN_DIR / ".claude-plugin" / "icon.png"
# The VS Code extension: its manifest at the root (the extension root is the repository root, so the nine skills are
# contributed from where they are) and the README the Marketplace shows (packaged with vsce --readme-path).
EXTENSION_FILE = Path("package.json")
EXTENSION_README = Path("vscode") / "README.md"

# The nine skills, in the order a counted run loads them (see MEASUREMENTS.md): the five of 0.9.0 in their order,
# then the four added in 0.10.0.
SKILL_NAMES = (
    "infra-change-safety",
    "terraform-plan-review",
    "kubernetes-incident-triage",
    "iam-least-privilege-review",
    "ci-pipeline-repair",
    "ci-workflow-hardening",
    "container-image-review",
    "postmortem-and-runbook",
    "alert-slo-review",
)

# Directories no tool walks into (the scanner skips the same ones).
SKIPPED_DIRS = frozenset({".git", ".venv", "venv", "node_modules", "__pycache__"})


class Failure(NamedTuple):
    """One failed check, printed as `<path>:<line>: <rule>`."""

    path: str
    line: int
    rule: str

    def __str__(self) -> str:
        return f"{self.path}:{self.line}: {self.rule}"


def has_skills(root: Path) -> bool:
    """True once `plugins/infra-pack/skills` exists. Before that the repository is a skeleton: the
    manifests and the tools are in place and the skills are still to be written, so the checks that
    need the nine skills are skipped. From the moment the directory exists, all nine are required."""
    return (root / SKILLS_DIR).is_dir()


def skill_file(root: Path, name: str) -> Path:
    return root / SKILLS_DIR / name / "SKILL.md"


def repo_root() -> Path:
    """The repository root: the parent of the `tools` directory this file sits in."""
    return Path(__file__).resolve().parents[1]
