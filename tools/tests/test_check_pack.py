"""Layout, manifests and configuration rules of check_pack.py."""
from __future__ import annotations

import contextlib
import io
import json
import unittest
import zlib

import support
from support import TreeTestCase

import check_pack

MARKET = ".claude-plugin/marketplace.json"
PLUGIN = "plugins/infra-pack/.claude-plugin/plugin.json"
ICON = "plugins/infra-pack/.claude-plugin/icon.png"
SKILLS = "plugins/infra-pack/skills"
EXTENSION = "package.json"
FIRST_SKILL = f"{SKILLS}/infra-change-safety/SKILL.md"


class RepositoryTest(unittest.TestCase):
    def test_this_repository_passes(self) -> None:
        self.assertEqual([str(item) for item in check_pack.check_repo(support.REPO, {})], [])

    def test_this_repository_has_the_plugin_icon(self) -> None:
        # Without it the Claude plugin directory warns ICON_MISSING.
        self.assertTrue((support.REPO / ICON).is_file())


def png(width: int, height: int, *, pad: int = 0) -> bytes:
    """A PNG signature and IHDR chunk of the given size; the icon rule reads no further."""
    body = b"IHDR" + width.to_bytes(4, "big") + height.to_bytes(4, "big") + bytes([8, 6, 0, 0, 0])
    chunk = len(body[4:]).to_bytes(4, "big") + body + zlib.crc32(body).to_bytes(4, "big")
    return b"\x89PNG\r\n\x1a\n" + chunk + bytes(pad)


class IconTest(TreeTestCase):
    def write_icon(self, data: bytes) -> None:
        self.build(with_skills=True)
        (self.root / ICON).write_bytes(data)

    def test_tree_without_an_icon_is_clean(self) -> None:
        self.build(with_skills=True)
        self.assertClean()

    def test_square_png_icons_within_the_limits_are_clean(self) -> None:
        for side in (512, 1024, 2048):
            with self.subTest(side=side):
                self.write_icon(png(side, side))
                self.assertClean()

    def test_icon_is_allowed_by_the_layout_rule(self) -> None:
        self.write_icon(png(512, 512))
        self.assertNotIn("layout", " ".join(self.failures()))

    def test_icon_that_is_not_a_png(self) -> None:
        for data in (b"<svg xmlns='http://www.w3.org/2000/svg'/>", b"RIFF\x00\x00\x00\x00WEBPVP8 ", b""):
            with self.subTest(data=data[:8]):
                self.write_icon(data)
                self.assertRuleFailed("icon: not a PNG", ICON)

    def test_icon_that_is_not_square(self) -> None:
        self.write_icon(png(1024, 512))
        self.assertRuleFailed("icon: must be square", ICON)

    def test_icon_too_small_or_too_large(self) -> None:
        for side in (256, 511, 2049, 4096):
            with self.subTest(side=side):
                self.write_icon(png(side, side))
                self.assertRuleFailed("icon: sides must be 512 to 2048 pixels", ICON)

    def test_icon_of_2_mb_or_more(self) -> None:
        self.write_icon(png(512, 512, pad=2 * 1024 * 1024))
        self.assertRuleFailed("icon: must be under 2 MB", ICON)

    def test_other_files_beside_the_manifest_are_still_unexpected(self) -> None:
        self.build(changes={"plugins/infra-pack/.claude-plugin/icon.svg": "<svg/>\n"})
        self.assertRuleFailed("layout: unexpected file under plugins/", "plugins/infra-pack/.claude-plugin/icon.svg")


class LayoutTest(TreeTestCase):
    def test_skeleton_tree_is_clean(self) -> None:
        self.build(with_skills=False)
        self.assertClean()

    def test_full_tree_is_clean(self) -> None:
        self.build(with_skills=True)
        self.assertClean()

    def test_missing_required_file(self) -> None:
        self.build(with_skills=False, changes={"LICENSE": None})
        self.assertRuleFailed("layout", "LICENSE")

    def test_extra_file_under_plugins(self) -> None:
        self.build(with_skills=False, changes={"plugins/infra-pack/extra.md": "x\n"})
        self.assertRuleFailed("layout", "plugins/infra-pack/extra.md")

    def test_extra_file_inside_a_skill_directory(self) -> None:
        self.build(changes={f"{SKILLS}/infra-change-safety/notes.md": "x\n"})
        self.assertRuleFailed("layout", f"{SKILLS}/infra-change-safety/notes.md")

    def test_file_in_a_directory_the_scanner_skips_is_still_unexpected(self) -> None:
        # F1: node_modules, venv, .venv and __pycache__ are invisible to the scanner, never to the layout rule.
        for rel in (
            "plugins/infra-pack/node_modules/x.js",
            f"{SKILLS}/infra-change-safety/venv/y",
            "plugins/infra-pack/.venv/z",
            "plugins/infra-pack/__pycache__/w.pyc",
        ):
            with self.subTest(rel=rel):
                self.build(changes={rel: "x\n"})
                self.assertRuleFailed("layout: unexpected file under plugins/", rel)

    def test_symlinked_directory_under_plugins_is_unexpected(self) -> None:
        self.build(with_skills=False)
        link = self.root / "plugins/infra-pack/linked"
        link.symlink_to(self.root / "tools", target_is_directory=True)
        self.assertRuleFailed("layout: unexpected file under plugins/", "plugins/infra-pack/linked")

    def test_unknown_skill_directory(self) -> None:
        self.build(changes={f"{SKILLS}/other-skill/SKILL.md": support.skill_text("other-skill")})
        self.assertRuleFailed("layout", f"{SKILLS}/other-skill/SKILL.md")

    def test_skills_directory_present_but_one_skill_missing(self) -> None:
        self.build(changes={f"{SKILLS}/ci-pipeline-repair/SKILL.md": None})
        self.assertRuleFailed("layout", f"{SKILLS}/ci-pipeline-repair/SKILL.md")

    def test_file_named_skill_md_outside_the_skills(self) -> None:
        self.build(with_skills=False, changes={"tools/tests/fixture/SKILL.md": "x\n"})
        self.assertRuleFailed("layout", "tools/tests/fixture/SKILL.md")

    def test_lowercase_skill_md_is_caught_too(self) -> None:
        self.build(with_skills=False, changes={"docs/skill.md": "x\n"})
        self.assertRuleFailed("layout", "docs/skill.md")


class ManifestTest(TreeTestCase):
    def test_wrong_marketplace_name(self) -> None:
        data = support.marketplace()
        data["name"] = "other"
        self.build(with_skills=False, changes={MARKET: support.dump(data)})
        self.assertRuleFailed("manifest", MARKET)

    def test_extra_marketplace_key_is_named(self) -> None:
        data = support.marketplace()
        data["plugins"][0]["version"] = "0.9.0"
        self.build(with_skills=False, changes={MARKET: support.dump(data)})
        self.assertTrue(any("plugins" in line and "differs" in line for line in self.failures()))

    def test_changed_plugin_description(self) -> None:
        data = support.plugin()
        data["description"] = "Something else."
        self.build(with_skills=False, changes={PLUGIN: support.dump(data)})
        self.assertRuleFailed("manifest", PLUGIN)

    def test_plugin_urls_are_accepted(self) -> None:
        self.build(with_skills=False)
        self.assertIn("https://github.com/spellwarden-ai/infra-pack", (self.root / PLUGIN).read_text())
        self.assertClean()

    def test_version_must_be_x_y_z(self) -> None:
        for bad in ("1.0", "v0.9.0", "0.9.0-rc1"):
            with self.subTest(version=bad):
                self.build(with_skills=False, changes={PLUGIN: support.dump(support.plugin(bad))})
                self.assertRuleFailed("manifest", PLUGIN)

    def test_version_may_change_without_failing_the_manifest_rule(self) -> None:
        self.build(with_skills=False, changes={PLUGIN: support.dump(support.plugin("1.2.3")),
                                               EXTENSION: support.dump(support.extension("1.2.3"))})
        self.assertClean()


class ExtensionManifestTest(TreeTestCase):
    """The VS Code extension's package.json."""

    def test_the_valid_manifest_is_clean(self) -> None:
        self.build(with_skills=False)
        self.assertClean()

    def test_it_is_required(self) -> None:
        self.build(with_skills=False, changes={EXTENSION: None})
        self.assertRuleFailed("layout", EXTENSION)

    def test_the_vscodeignore_file_is_required(self) -> None:
        self.build(with_skills=False, changes={".vscodeignore": None})
        self.assertRuleFailed("layout", ".vscodeignore")

    def test_the_marketplace_readme_is_required_and_follows_the_prose_rules(self) -> None:
        self.build(with_skills=False, changes={"vscode/README.md": None})
        self.assertRuleFailed("layout", "vscode/README.md")
        self.build(with_skills=False, changes={"vscode/README.md": "# Title\n\nGreat news!\n"})
        self.assertRuleFailed("docs", "vscode/README.md")

    def test_version_must_equal_plugin_json(self) -> None:
        self.build(with_skills=False, changes={EXTENSION: support.dump(support.extension("0.9.1"))})
        self.assertRuleFailed("version", EXTENSION)

    def test_version_must_be_x_y_z(self) -> None:
        self.build(with_skills=False, changes={EXTENSION: support.dump(support.extension("0.9"))})
        self.assertRuleFailed("manifest", EXTENSION)

    def test_another_publisher_fails(self) -> None:
        data = support.extension()
        data["publisher"] = "someone-else"
        self.build(with_skills=False, changes={EXTENSION: support.dump(data)})
        self.assertRuleFailed("manifest", EXTENSION)

    def test_the_skills_are_the_nine_in_their_order(self) -> None:
        data = support.extension()
        skills = data["contributes"]["chatSkills"]
        self.assertEqual([entry["path"] for entry in skills],
                         [f"./{SKILLS}/{name}/SKILL.md" for name in support.SKILL_NAMES])
        self.assertEqual(len(skills), 9)
        for changed in (skills[:-1], skills[:5], [skills[1], skills[0], *skills[2:]],
                        [*skills[:5], skills[6], skills[5], *skills[7:]], [*skills, {"path": "./other/SKILL.md"}]):
            with self.subTest(skills=changed):
                self.build(with_skills=False, changes={EXTENSION: support.dump({**data, "contributes": {"chatSkills": changed}})})
                self.assertRuleFailed("manifest", EXTENSION)

    def test_a_script_or_an_entry_point_is_not_allowed(self) -> None:
        for key, value in (("main", "./extension.js"), ("scripts", {"postinstall": "node x.js"}),
                           ("activationEvents", ["*"])):
            with self.subTest(key=key):
                self.build(with_skills=False, changes={EXTENSION: support.dump({**support.extension(), key: value})})
                self.assertRuleFailed("manifest", EXTENSION)

    def test_this_repository_matches_the_plugin(self) -> None:
        data = json.loads((support.REPO / EXTENSION).read_text(encoding="utf-8"))
        plugin = json.loads((support.REPO / PLUGIN).read_text(encoding="utf-8"))
        self.assertEqual(data["version"], plugin["version"])
        self.assertEqual(data["description"], plugin["description"])

    def test_invalid_json(self) -> None:
        self.build(with_skills=False, changes={MARKET: '{"name": \n'})
        self.assertRuleFailed("manifest", MARKET)

    def test_missing_final_newline(self) -> None:
        self.build(with_skills=False, changes={PLUGIN: support.dump(support.plugin()).rstrip("\n")})
        self.assertRuleFailed("manifest", PLUGIN)

    def test_odd_indentation(self) -> None:
        self.build(with_skills=False, changes={PLUGIN: json.dumps(support.plugin(), indent=3) + "\n"})
        self.assertRuleFailed("manifest", PLUGIN)

    def test_four_space_indentation(self) -> None:
        self.build(with_skills=False, changes={MARKET: json.dumps(support.marketplace(), indent=4) + "\n"})
        self.assertRuleFailed("manifest: indent two spaces per level", MARKET)

    def test_objects_kept_on_one_line_as_the_spec_writes_them(self) -> None:
        real = (support.REPO / MARKET).read_text(encoding="utf-8")
        self.assertIn('  "owner": {"name": "Spellwarden"', real)  # the repository's manifest keeps owner on one line
        self.build(with_skills=False, changes={MARKET: real})
        self.assertClean()

    def test_a_difference_names_the_line_of_the_nested_key(self) -> None:
        data = support.marketplace()
        data["owner"]["name"] = "Someone else"
        text = support.dump(data)
        self.build(with_skills=False, changes={MARKET: text})
        line = text.split("\n").index('    "name": "Someone else",') + 1
        self.assertIn(f"{MARKET}:{line}: manifest: owner.name differs from the expected manifest", self.failures())

    def test_tab_indentation(self) -> None:
        self.build(with_skills=False, changes={PLUGIN: json.dumps(support.plugin(), indent="\t") + "\n"})
        self.assertRuleFailed("manifest", PLUGIN)

    def test_document_must_be_an_object(self) -> None:
        self.build(with_skills=False, changes={PLUGIN: "[]\n"})
        self.assertRuleFailed("manifest", PLUGIN)


class OnlyTest(TreeTestCase):
    """`--only NAME ...`: a writer checks its own skills while the others are still being written."""

    FIVE = support.SKILL_NAMES[:5]
    NEW = "ci-workflow-hardening"

    def five_only(self, changes: dict[str, str | None] | None = None) -> None:
        """A tree with the five skills of 0.9.0 and none of the four new ones."""
        missing = {f"{SKILLS}/{name}/SKILL.md": None for name in support.SKILL_NAMES[5:]}
        self.build(changes={**missing, **(changes or {})})

    def only(self, *names: str, env: dict[str, str] | None = None) -> list[str]:
        return [str(item) for item in check_pack.check_repo(self.root, env or {}, names)]

    def run_main(self, *argv: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = check_pack.main(["--root", str(self.root), *argv], {})
        return code, out.getvalue(), err.getvalue()

    def test_the_full_check_needs_all_nine_and_only_checks_the_named(self) -> None:
        self.five_only()
        self.assertEqual(sorted(line for line in self.failures() if "skill file is missing" in line),
                         [f"{SKILLS}/{name}/SKILL.md:1: layout: skill file is missing" for name in sorted(support.SKILL_NAMES[5:])])
        self.assertEqual(self.only(*self.FIVE), [])
        self.assertEqual(self.only("infra-change-safety"), [])

    def test_a_named_skill_that_is_missing_fails(self) -> None:
        self.five_only()
        self.assertEqual(self.only(self.NEW), [f"{SKILLS}/{self.NEW}/SKILL.md:1: layout: skill file is missing"])
        self.build(with_skills=False)
        self.assertEqual(self.only(self.NEW), [f"{SKILLS}/{self.NEW}/SKILL.md:1: layout: skill file is missing"])

    def test_the_four_new_skills_alone(self) -> None:
        self.build(changes={f"{SKILLS}/{name}/SKILL.md": None for name in self.FIVE})
        self.assertEqual(self.only(*support.SKILL_NAMES[5:]), [])

    def test_the_rules_of_the_named_skill_are_checked(self) -> None:
        cases = (
            (support.skill_text(version="0.9.1"), "version: metadata.version 0.9.1 differs from plugin.json 0.9.0"),
            (support.skill_text(body="A \u2014 B.\n"), "chars: an em dash"),
            (support.skill_text(body="x" * 10_001 + "\n"), "size:"),
            (support.skill_text(name="other-name"), "frontmatter: name must equal"),
            (support.skill_text(body="Read https://example.com first.\n"), "url:"),
        )
        for text, rule in cases:
            with self.subTest(rule=rule):
                self.five_only({FIRST_SKILL: text})
                found = self.only("infra-change-safety")
                self.assertTrue(found and all(line.startswith(f"{FIRST_SKILL}:") for line in found), found)
                self.assertTrue(any(rule in line for line in found), found)

    def test_another_skill_is_not_checked(self) -> None:
        self.five_only({FIRST_SKILL: support.skill_text(body="A \u2014 B.\n")})
        self.assertEqual(self.only("terraform-plan-review"), [])

    def test_an_extra_file_in_a_named_skill_directory_fails_and_in_another_does_not(self) -> None:
        self.five_only({f"{SKILLS}/infra-change-safety/notes.md": "x\n"})
        self.assertEqual(self.only("infra-change-safety"),
                         [f"{SKILLS}/infra-change-safety/notes.md:1: layout: unexpected file under plugins/"])
        self.assertEqual(self.only("terraform-plan-review"), [])

    def test_the_pack_total_manifests_extension_documents_and_tag_are_skipped(self) -> None:
        data = support.marketplace()
        data["plugins"][0]["description"] = "Something else."
        # The eight others are over their own limit and over the pack's together; the named skill is within both.
        big = {f"{SKILLS}/{name}/SKILL.md": support.skill_text(name, body="x" * 11_500 + "\n")
               for name in support.SKILL_NAMES[1:]}
        self.build(changes={**big, MARKET: support.dump(data), "README.md": "# Title\n\nGreat news!\n",
                            EXTENSION: support.dump(support.extension("0.9.1")), ".spellwarden/config.yml": "telemetry: true\n"})
        full = self.failures({"GITHUB_REF": "refs/tags/v0.9.1"})
        for rule in ("size: the skills total", "manifest", "docs", "version: 0.9.1 differs", "config", "tag"):
            self.assertTrue(any(rule in line for line in full), (rule, full))
        self.assertEqual(self.only("infra-change-safety", env={"GITHUB_REF": "refs/tags/v0.9.1"}), [])

    def test_order_and_repetition_of_the_names_do_not_matter(self) -> None:
        self.five_only({FIRST_SKILL: support.skill_text(body="A \u2014 B.\n")})
        self.assertEqual(self.only("terraform-plan-review", "infra-change-safety", "infra-change-safety"),
                         self.only("infra-change-safety"))

    def test_an_unknown_name_is_refused(self) -> None:
        self.five_only()
        with self.assertRaises(ValueError):
            check_pack.check_repo(self.root, {}, ("infra-change-safety", "not-a-skill"))
        code, out, err = self.run_main("--only", "infra-change-safety", "not-a-skill")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("not one: not-a-skill", err)

    def test_main_with_only(self) -> None:
        self.five_only()
        self.assertEqual(self.run_main("--only", "infra-change-safety")[:2], (0, ""))
        self.assertIn("were not checked", self.run_main("--only", "infra-change-safety")[2])
        code, out, _ = self.run_main("--only", self.NEW)
        self.assertEqual((code, out), (1, f"{SKILLS}/{self.NEW}/SKILL.md:1: layout: skill file is missing\n"))
        self.assertEqual(self.run_main()[0], 1)


class ConfigTest(TreeTestCase):
    CONFIG = ".spellwarden/config.yml"

    def test_telemetry_must_be_off(self) -> None:
        self.build(with_skills=False, changes={self.CONFIG: "version: 1\ntelemetry: true\n"})
        self.assertRuleFailed("config", self.CONFIG)

    def test_version_is_required(self) -> None:
        self.build(with_skills=False, changes={self.CONFIG: "telemetry: false\n"})
        self.assertRuleFailed("config", self.CONFIG)

    def test_not_yaml(self) -> None:
        self.build(with_skills=False, changes={self.CONFIG: "version: [1\n"})
        self.assertRuleFailed("config", self.CONFIG)


class MainTest(TreeTestCase):
    def run_main(self) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = check_pack.main(["--root", str(self.root)], {})
        return code, out.getvalue()

    def test_exit_zero_and_silent_stdout_when_clean(self) -> None:
        self.build(with_skills=False)
        self.assertEqual(self.run_main(), (0, ""))

    def test_exit_one_and_one_line_per_failure(self) -> None:
        self.build(with_skills=False, changes={"LICENSE": None})
        code, out = self.run_main()
        self.assertEqual(code, 1)
        self.assertEqual(out.splitlines(), ["LICENSE:1: layout: required file is missing"])


if __name__ == "__main__":
    unittest.main()
