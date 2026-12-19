"""Check that test-levels.toml and the CI workflow declare the same commands.

Run me when: you change test-levels.toml, .github/workflows/context.yml or the local gate.
"""

import re
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DECLARATION = ROOT / "test-levels.toml"
WORKFLOW = ROOT / ".github" / "workflows" / "context.yml"
JOB = "context"

PATH_PREFIX = re.compile(r'^PATH="\$\(.*\):\$PATH" ')


def normalize(command):
    """Remove the three known differences between the declaration and the workflow."""
    command = command.strip()
    command = PATH_PREFIX.sub("", command)
    command = command.replace("unittest discover -v ", "unittest discover ")
    command = command.replace(' --report "$RUNNER_TEMP/controls.json"', "")
    return command


def workflow_commands(text):
    """Return the `run:` commands of the job `context`, also from `run: |` blocks."""
    lines = text.splitlines()
    commands = []
    in_job = False
    i = 0
    while i < len(lines):
        line = lines[i]
        if re.match(r"^  \S", line):
            in_job = line.strip() == JOB + ":"
        match = re.match(r"^(\s*)(?:- )?run:\s*(.*)$", line)
        if in_job and match:
            indent = len(match.group(1)) + (2 if line.lstrip().startswith("- ") else 0)
            value = match.group(2).strip()
            if value in ("|", "|-", ">", ">-"):
                i += 1
                while i < len(lines) and (
                    not lines[i].strip() or len(lines[i]) - len(lines[i].lstrip()) > indent
                ):
                    if lines[i].strip():
                        commands.append(lines[i].strip())
                    i += 1
                continue
            if value:
                commands.append(value)
        i += 1
    return commands


def compare(declaration, workflow_text):
    """Return a list of differences. An empty list means the two sides agree."""
    problems = []
    level = declaration["levels"]["full"]
    declared = [normalize(c) for c in level["commands"]]
    ci_only = [p for p in level.get("ci_only", []) if p]
    actual = [normalize(c) for c in workflow_commands(workflow_text)]
    for command in actual:
        if command in declared:
            continue
        if any(command.startswith(prefix) for prefix in ci_only):
            continue
        problems.append("workflow command not declared: " + command)
    for command in declared:
        if command not in actual:
            problems.append("declared command not in workflow: " + command)
    return problems


def load():
    with DECLARATION.open("rb") as handle:
        declaration = tomllib.load(handle)
    return declaration, WORKFLOW.read_text(encoding="utf-8")


class DeclarationShapeTest(unittest.TestCase):
    def test_shape(self):
        declaration, _ = load()
        self.assertEqual(declaration["schema_version"], 1)
        commands = declaration["levels"]["full"]["commands"]
        self.assertIsInstance(commands, list)
        self.assertTrue(commands)
        for command in commands:
            self.assertIsInstance(command, str)
            self.assertTrue(command.strip())

    def test_escalate_rules_have_keys(self):
        declaration, _ = load()
        rules = declaration.get("escalate", [])
        self.assertTrue(rules)
        for rule in rules:
            for key in ("reason", "paths", "level"):
                self.assertIn(key, rule)

    def test_escalate_file_paths_exist(self):
        declaration, _ = load()
        for rule in declaration.get("escalate", []):
            for pattern in rule["paths"]:
                if "*" not in pattern:
                    self.assertTrue((ROOT / pattern).exists(), pattern + " does not exist")


class ParityTest(unittest.TestCase):
    def setUp(self):
        self.declaration, self.workflow = load()

    def changed(self, mutate):
        declaration = tomllib.loads(DECLARATION.read_text(encoding="utf-8"))
        workflow = self.workflow
        declaration, workflow = mutate(declaration, workflow)
        return compare(declaration, workflow)

    def test_real_files_agree(self):
        self.assertEqual(compare(self.declaration, self.workflow), [])

    def test_workflow_command_changed(self):
        def mutate(d, w):
            return d, w.replace("scripts/plan_preflight.py --all", "scripts/plan_preflight.py")

        self.assertTrue(self.changed(mutate))

    def test_workflow_command_added(self):
        def mutate(d, w):
            return d, w.replace(
                "      - name: Plan preflight\n",
                "      - name: Extra\n        run: python3 scripts/extra.py\n"
                "      - name: Plan preflight\n",
            )

        self.assertTrue(self.changed(mutate))

    def test_workflow_command_removed(self):
        def mutate(d, w):
            return d, w.replace("run: python3 scripts/plan_preflight.py --all", "run: true")

        self.assertTrue(self.changed(mutate))

    def test_declared_command_added(self):
        def mutate(d, w):
            d["levels"]["full"]["commands"].append("python3 scripts/extra.py")
            return d, w

        self.assertTrue(self.changed(mutate))

    def test_declared_command_removed(self):
        def mutate(d, w):
            d["levels"]["full"]["commands"].pop(2)
            return d, w

        self.assertTrue(self.changed(mutate))

    def test_declared_command_altered(self):
        def mutate(d, w):
            commands = d["levels"]["full"]["commands"]
            commands[0] = commands[0] + " --extra"
            return d, w

        self.assertTrue(self.changed(mutate))

    def test_ci_only_empty(self):
        def mutate(d, w):
            d["levels"]["full"]["ci_only"] = []
            return d, w

        self.assertTrue(self.changed(mutate))

    def test_workflow_commands_found(self):
        commands = workflow_commands(self.workflow)
        self.assertIn("python3 scripts/plan_preflight.py --all", commands)
        self.assertTrue(any(c.endswith('>> "$GITHUB_PATH"') for c in commands))


if __name__ == "__main__":
    unittest.main()
