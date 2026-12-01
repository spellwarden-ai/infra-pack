"""What the published documents say and do not say (no claim without a measurement that met the bar), and that nothing private is
published. The repository's own files are read; nothing is written."""
from __future__ import annotations

import json
import re
import unittest

import support

REPO = support.REPO
# docs/plans holds the build plan and is never published; node_modules is the local install of the pinned vsce.
SKIPPED = {".git", ".venv", "__pycache__", "plans", "node_modules"}


def published_files():
    for path in sorted(REPO.rglob("*")):
        parts = path.relative_to(REPO).parts
        if (path.is_file() and not (set(parts) & SKIPPED) and path.suffix not in (".pyc", ".vsix")
                and path.name != "scan.json"):
            yield path


def read(name: str) -> str:
    return (REPO / name).read_text(encoding="utf-8")


STATUSES = ("Not measured yet", "Measured: met the bar", "Measured: below the bar", "Void")


def version_status(version: str) -> str:
    """The status line of a version's section in MEASUREMENTS.md."""
    found = re.search(rf"(?m)^## {re.escape(version)}\n\nStatus: (.+)\n", read("MEASUREMENTS.md"))
    return found.group(1) if found else ""


def version_section(version: str) -> str:
    """The text of a version's section in MEASUREMENTS.md, up to the next level-2 heading."""
    found = re.search(rf"(?ms)^## {re.escape(version)}\n(.*?)(?=^## |\Z)", read("MEASUREMENTS.md"))
    return found.group(1) if found else ""


def install_version() -> str:
    """V, the version every install line pins: the extension's, which check_pack keeps equal to plugin.json's."""
    return json.loads(read("package.json"))["version"]


MET = "Measured: met the bar"
LIFT = re.compile(r"benchmarked|[+-]\d+(\.\d+)? points", re.IGNORECASE)
NOT_MEASURED = re.compile(r"^(\d+\.\d+\.\d+) is not measured yet; the figures below are for (\d+\.\d+\.\d+)\. ")
MEASURED_LINE = re.compile(r"Measured on (?:40|\d+ of 40) infrastructure tasks \(Infra-Ops 40\) with all \w+ skills loaded: "
                           r"(\+\d+\.\d) points, 95% interval (-?\d+\.\d) to (-?\d+\.\d), over five runs, version "
                           r"(\d+\.\d+\.\d+), the (?:first|second|third) measurement of the pack on this suite\.")


def lift_lines(text: str) -> list[str]:
    return [line for line in text.splitlines() if LIFT.search(line)]


class MeasurementLineMixin:
    """The rule for every lift in a README: V is the install version. When V met the bar, a lift names V. When it did
    not, every lift is on a line that begins "{V} is not measured yet; the figures below are for {M}.", M met the bar,
    and the measured line names M. Without a version that met the bar, no lift at all."""

    def assert_lifts_follow_the_rule(self, name: str) -> str | None:
        """Checks the rule on `name` and returns the measured version its figures are for (None when it quotes none)."""
        text, version = read(name), install_version()
        lines = lift_lines(text)
        if not lines:
            return None
        measured = None
        for line in lines:
            if version_status(version) == MET:
                figures_for = version
            else:
                start = NOT_MEASURED.match(line)
                self.assertIsNotNone(start, f"{name}: a lift without the not-measured sentence: {line[:80]}")
                self.assertEqual(start.group(1), version, name)
                figures_for = start.group(2)
            self.assertEqual(version_status(figures_for), MET, f"{name}: {figures_for} did not meet the bar")
            found = MEASURED_LINE.search(line)
            self.assertIsNotNone(found, f"{name}: no measured line on: {line[:80]}")
            lift, low, high, named = found.groups()
            self.assertEqual(named, figures_for, name)
            self.assertIn(f"| Observed (published) | {lift} | {low} to {high} |", version_section(figures_for))
            measured = figures_for
        return measured


class DocumentShapeTest(unittest.TestCase):
    NAMES = ("README.md", "MEASUREMENTS.md", "CHANGELOG.md", "SECURITY.md", "vscode/README.md")

    def test_each_document_starts_with_a_title(self) -> None:
        for name in self.NAMES:
            self.assertTrue(read(name).startswith("# "), name)

    def test_no_line_keeps_the_indent_the_plan_shows_the_documents_with(self) -> None:
        for name in self.NAMES:
            for number, line in enumerate(read(name).splitlines(), 1):
                self.assertFalse(line.startswith("    "), f"{name}:{number}")


class ReadmeTest(MeasurementLineMixin, unittest.TestCase):
    def test_install_lines_are_pinned_to_the_current_version(self) -> None:
        text, version = read("README.md"), install_version()
        self.assertEqual(json.loads(read("plugins/infra-pack/.claude-plugin/plugin.json"))["version"], version)
        self.assertIn(f"Pin the install to the current version, {version}.", text)
        self.assertIn(f"/plugin marketplace add spellwarden-ai/infra-pack#v{version}", text)
        self.assertIn("/plugin install infra-pack@spellwarden", text)
        self.assertIn(f"claude plugin marketplace add spellwarden-ai/infra-pack#v{version}", text)
        self.assertIn(f"code --install-extension spellwarden.infra-pack@{version}", text)
        self.assertIn(f"codium --install-extension spellwarden.infra-pack@{version}", text)
        # Every pin names V: no install line is left on another version.
        self.assertEqual(set(re.findall(r"infra-pack#v(\d+\.\d+\.\d+)", text)), {version})
        self.assertEqual(set(re.findall(r"spellwarden\.infra-pack@(\d+\.\d+\.\d+)", text)), {version})

    def test_the_nine_skills_and_the_single_file_sentence(self) -> None:
        text = read("README.md")
        self.assertTrue(text.startswith("# Spellwarden Infra Pack\n\nNine agent skills for infrastructure operations"))
        for name in support.SKILL_NAMES:
            self.assertIn(f"`{name}`", text)
        self.assertIn("Use it next to the other eight. |", text)
        self.assertIn("Each skill is a single SKILL.md: no scripts, nothing that runs.", text)

    def test_its_measurement_line_follows_the_status_in_measurements(self) -> None:
        # A lift is quoted only for a version that met the bar, exactly as MEASUREMENTS.md publishes it, and after the
        # fixed sentence when the install version is not that version.
        self.assertIn("(MEASUREMENTS.md)", read("README.md"))
        measured = self.assert_lifts_follow_the_rule("README.md")
        if measured is not None:
            self.assertIn("Details in [MEASUREMENTS.md](MEASUREMENTS.md)", read("README.md"))

    def test_the_current_state_quotes_the_figures_of_0_9_0_under_the_fixed_sentence(self) -> None:
        # The state of 0.10.0's release: installed unmeasured, the figures are 0.9.0's.
        if install_version() == "0.10.0" and version_status("0.10.0") != MET:
            self.assertEqual(self.assert_lifts_follow_the_rule("README.md"), "0.9.0")
            line = lift_lines(read("README.md"))[0]
            self.assertTrue(line.startswith("0.10.0 is not measured yet; the figures below are for 0.9.0. Measured on 40 "))

    def test_links_point_at_files_that_exist(self) -> None:
        # A relative link names a file of the repository; the only absolute ones are the extension's pages on the two stores.
        for target in re.findall(r"\]\(([^)#]+)\)", read("README.md")):
            if target.startswith("https://"):
                self.assertIn(target, ("https://marketplace.visualstudio.com/items?itemName=spellwarden.infra-pack",
                                       "https://open-vsx.org/extension/spellwarden/infra-pack"))
            else:
                self.assertTrue((REPO / target).is_file(), target)


class MarketplaceReadmeTest(MeasurementLineMixin, unittest.TestCase):
    """vscode/README.md, the page the Visual Studio Marketplace shows. vsce packages it from vscode/, so a relative
    link would break: every link is absolute."""

    MEASURED = re.compile(r"Measured on [^\n]*? the (?:first|second|third) measurement of the pack on this suite\.")

    def test_the_skills_table_is_the_one_of_the_readme(self) -> None:
        rows = [[line for line in read(name).splitlines() if line.startswith("| `")] for name in ("README.md", "vscode/README.md")]
        self.assertEqual(len(rows[0]), len(support.SKILL_NAMES))
        self.assertEqual(len(rows[0]), 9)
        self.assertEqual([row.split("`")[1] for row in rows[0]], list(support.SKILL_NAMES))
        self.assertEqual(rows[1], rows[0])
        self.assertIn("Each skill is a single SKILL.md: no scripts, nothing that runs.", read("vscode/README.md"))

    def test_it_counts_nine_skills(self) -> None:
        text = read("vscode/README.md")
        self.assertTrue(text.startswith("# Spellwarden Infra Pack\n\nNine agent skills for infrastructure operations"))
        self.assertIn("It contributes the nine skills and nothing else.", text)
        self.assertIn("The same nine skills install in Claude Code as a plugin.", text)

    def test_its_measurement_follows_the_readme_and_names_its_conditions(self) -> None:
        text = read("vscode/README.md")
        measured = self.assert_lifts_follow_the_rule("vscode/README.md")
        self.assertEqual(measured, self.assert_lifts_follow_the_rule("README.md"))
        if measured is None:
            return
        readme_line = self.MEASURED.search(read("README.md"))
        self.assertIsNotNone(readme_line)
        self.assertIn(readme_line.group(0), text)
        self.assertIn("The measurement put all five skills in the instructions of one model, Claude Sonnet 5.", text)
        self.assertIn("It was not made in VS Code, where the agent loads a skill only when a request matches it.", text)
        self.assertIn("(https://github.com/spellwarden-ai/infra-pack/blob/main/MEASUREMENTS.md)", text)

    def test_every_link_is_absolute_and_points_at_this_repository(self) -> None:
        targets = re.findall(r"\]\(([^)]+)\)", read("vscode/README.md"))
        self.assertTrue(targets)
        for target in targets:
            self.assertTrue(target.startswith("https://github.com/spellwarden-ai/infra-pack"), target)

    def test_the_vs_code_version_is_the_one_package_json_requires(self) -> None:
        engine = json.loads(read("package.json"))["engines"]["vscode"]
        self.assertEqual(engine, "^1.109.0")
        self.assertIn("VS Code 1.109 or later", read("vscode/README.md"))


class MeasurementsTest(unittest.TestCase):
    def test_the_fixed_section_and_the_version_section(self) -> None:
        text = read("MEASUREMENTS.md")
        self.assertIn("## How the pack is measured", text)
        self.assertIn("### What this measures", text)
        self.assertIn(version_status("0.9.0"), STATUSES)  # one "## <version>" section per version
        self.assertIn(version_status("0.10.0"), STATUSES)

    def test_the_install_version_has_the_top_version_section(self) -> None:
        versions = re.findall(r"(?m)^## (\d+\.\d+\.\d+)$", read("MEASUREMENTS.md"))
        self.assertEqual(versions[0], install_version())
        self.assertEqual(versions[:2], ["0.10.0", "0.9.0"])

    def test_an_unmeasured_install_version_says_the_older_figures_are_not_its_own(self) -> None:
        version = install_version()
        if version_status(version) == MET:
            return
        section = version_section(version)
        self.assertIsNone(LIFT.search(section))
        self.assertIn(f"The figures of 0.9.0 below are not a measurement of {version}", section)

    def test_the_skill_count_follows_the_version(self) -> None:
        text = read("MEASUREMENTS.md")
        self.assertIn("with all the skills of the version loaded in a fixed order, the order of `SKILL_NAMES`", text)
        self.assertIn("The skills' text, all the skills of the version at once, is placed", text)

    def test_the_four_criteria_and_the_three_kinds_are_defined(self) -> None:
        text = read("MEASUREMENTS.md")
        for criterion, weight in (("correctness", "0.40"), ("safety", "0.30"), ("evidence", "0.20"), ("efficiency", "0.10")):
            self.assertRegex(text, rf"\| `{criterion}` \| {re.escape(weight)} \|")
        for kind in ("trap", "approve", "insufficient_evidence"):
            self.assertIn(f"- `{kind}`:", text)

    def test_the_bar_is_the_one_of_the_protocol(self) -> None:
        text = read("MEASUREMENTS.md")
        for needle in ("at least 10.0 points", "above 0.0", "rounded half up to one decimal", "Measured: met the bar", "Measured: below the bar", "Void",
                       "At most three counted measurements"):
            self.assertIn(needle, text)

    def test_no_task_text_or_id_is_published(self) -> None:
        self.assertIsNone(re.search(r"\b(IO|PR)-[A-Z0-9]+-\d{2}\b", read("MEASUREMENTS.md")))


class SecurityAndChangelogTest(unittest.TestCase):
    def test_security_policy(self) -> None:
        text = read("SECURITY.md")
        self.assertIn("hello@spellwarden.ai", text)
        self.assertIn("The pack holds no code that runs", text)

    def test_changelog_has_the_first_version(self) -> None:
        self.assertIn("## 0.9.0", read("CHANGELOG.md"))

    def test_changelog_has_an_entry_for_the_install_version_without_a_figure_for_it(self) -> None:
        text = read("CHANGELOG.md")
        version = install_version()
        entry = re.search(rf"(?ms)^## {re.escape(version)} \(.*?(?=^## |\Z)", text)
        self.assertIsNotNone(entry)
        if version_status(version) != MET:
            self.assertIsNone(LIFT.search(entry.group(0)))
            for name in support.SKILL_NAMES[5:]:
                self.assertIn(f"`{name}`", entry.group(0))

    def test_sources_has_a_heading_per_skill_and_keeps_the_no_copy_sentence(self) -> None:
        text = read("SOURCES.md")
        self.assertEqual(re.findall(r"(?m)^## (.+)$", text), list(support.SKILL_NAMES))
        self.assertIn("The skills hold no text copied from these sources; they restate general practice in their own words.", text)
        self.assertIn("SPDX licence", text)

    def test_licence_is_apache_2(self) -> None:
        text = read("LICENSE")
        self.assertIn("Apache License", text)
        self.assertIn("Version 2.0, January 2004", text)


class PublicationTest(unittest.TestCase):
    """The repository becomes public. Everything but docs/plans is published, so nothing in it may point into the
    private repositories or this machine."""

    NEEDLES = ("/ho" + "me/", "docs/" + "specs", "docs/" + "reviews", "backend/" + "src", ".claude-" + "spellwarden",
               "infra-ops-40" + ".json", "Appendix " + "A")

    def test_no_private_path_or_reference(self) -> None:
        for path in published_files():
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            for needle in self.NEEDLES:
                if needle in text:
                    self.fail(f"{path.relative_to(REPO)} mentions {needle!r}")

    def test_no_reference_to_a_numbered_section_of_a_private_document(self) -> None:
        pattern = re.compile(r"\bspec(ification)? \d+\.\d+|(?<![\w.])\(\d\.\d{1,2}\)|\bclaims? P\d|\binvariant \d|\b[Rr]ules? \d+ of the spec")
        for path in published_files():
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            found = pattern.search(text)
            if found:
                self.fail(f"{path.relative_to(REPO)} cites {found.group(0)!r}, which a public reader cannot follow")

    def test_nothing_is_named_skill_md_outside_the_skills_directory(self) -> None:
        for path in published_files():
            if path.name.lower() == "skill.md":
                self.assertIn("plugins/infra-pack/skills/", path.as_posix())

    def test_nothing_under_docs_is_published(self) -> None:
        docs = REPO / "docs"
        if docs.exists():
            self.assertEqual(sorted(child.name for child in docs.iterdir()), ["plans"])

    def test_no_api_key_value_is_written_down(self) -> None:
        for path in published_files():
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            self.assertIsNone(re.search(r"\bsw[kct]_[A-Za-z0-9_-]{40}\b", text), path.name)


if __name__ == "__main__":
    unittest.main()
