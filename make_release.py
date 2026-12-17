#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Do-nothing script for making a release

This idea comes from here:
https://blog.danslimmon.com/2019/07/15/do-nothing-scripting-the-key-to-gradual-automation/

Author: Gertjan van den Burg
Date: 2019-07-23

"""

import abc
import argparse
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import webbrowser

from pathlib import Path

from typing import Any

import colorama

try:
    import tomllib
except ImportError:
    try:
        import tomli as tomllib
    except ImportError:
        tomllib = None

URLS = {
    "RTD": "https://readthedocs.org/projects/clevercsv/builds/",
    "CI": "https://github.com/alan-turing-institute/CleverCSV/actions",
    "dummy": "https://github.com/alan-turing-institute/CleverCSV-pre-commit",
    "releases": "https://github.com/alan-turing-institute/CleverCSV/releases",
}
BRANCH_NAME = "master"
CHANGELOG_FILENAME = "CHANGELOG.md"
MAN_DIRECTORY = "./man"
PACKAGE_NICE_NAME = "CleverCSV"


def color_text(
    msg: str,
    color: str | None = None,
    style: str | None = None,
) -> str:
    colors = {
        "red": colorama.Fore.RED,
        "green": colorama.Fore.GREEN,
        "cyan": colorama.Fore.CYAN,
        "yellow": colorama.Fore.YELLOW,
        "magenta": colorama.Fore.MAGENTA,
        None: "",
    }
    styles = {
        "bright": colorama.Style.BRIGHT,
        "dim": colorama.Style.DIM,
        None: "",
    }
    pre = colors[color] + styles[style]
    post = colorama.Style.RESET_ALL
    return f"{pre}{msg}{post}"


def color_print(
    msg: str, color: str | None = None, style: str | None = None
) -> None:
    print(color_text(msg, color=color, style=style))


def wait_for_enter() -> None:
    input(color_text("\nPress Enter to continue", style="dim"))
    print()


def get_package_name() -> str | None:
    if tomllib is None:
        with open("./pyproject.toml", "r") as fp:
            for line in fp:
                if line.strip().startswith("name = "):
                    return line.split("=")[-1].strip().strip('"').strip("'")
        return None

    with open("./pyproject.toml", "rb") as fp:
        data = tomllib.load(fp)
    return data.get("project", {}).get("name")


def get_package_version(pkgname: str) -> str:
    ctx: dict[str, Any] = {}
    with open(f"{pkgname.lower()}/__version__.py", "r") as fp:
        exec(fp.read(), ctx)
    return ctx["__version__"]


def get_last_release_candidate_tag(version: str) -> str | None:
    result = subprocess.run(
        ["git", "tag", "-l"],
        check=True,
        capture_output=True,
        text=True,
    )
    tags = result.stdout.split()
    pattern = re.compile(rf"^v{re.escape(version)}-rc\.(\d+)$")
    rc_tags: list[tuple[int, str]] = []
    for tag in tags:
        match = pattern.match(tag)
        if match is not None:
            rc_tags.append((int(match.group(1)), tag))
    if not rc_tags:
        return None
    rc_tags.sort(key=lambda item: item[0])
    return rc_tags[-1][1]


def read_changelog_section(context: dict[str, Any]) -> str:
    next_version = context["next_version"]
    section_lines: list[str] = []
    record = False
    with open(CHANGELOG_FILENAME, "r") as fileobj:
        for line in fileobj:
            if line.startswith(f"## Version {next_version}"):
                section_lines.append(line)
                record = True
                continue
            if record and line.startswith("## Version"):
                record = False
                break
            elif record:
                section_lines.append(line)
    section = "".join(section_lines)
    if not section.strip():
        print(
            f"ERROR: Could not find section '## Version {next_version}' "
            f"in {CHANGELOG_FILENAME}.",
            file=sys.stderr,
        )
        raise SystemExit(1)
    return section


def build_release_message(context: dict[str, Any]) -> str:
    message = f"{PACKAGE_NICE_NAME} Release {context['next_version']}"
    message += "\n"
    message += "\n"
    message += read_changelog_section(context)
    return message


class Step(metaclass=abc.ABCMeta):
    def pre(self, context: dict[str, Any]) -> None:
        pass

    def post(self, context: dict[str, Any]) -> None:
        wait_for_enter()

    def run(self, context: dict[str, Any]) -> None:
        try:
            self.pre(context)
            self.action(context)
            self.post(context)
        except KeyboardInterrupt:
            color_print("\nInterrupted.", color="red")
            raise SystemExit(1)

    def instruct(self, msg: str) -> None:
        color_print(msg, color="green")

    def print_command(self, msg: str) -> None:
        color_print("Run:", color="cyan", style="bright")
        color_print("\t" + msg, color="cyan", style="bright")

    def system(self, cmd: str) -> None:
        os.system(cmd)

    def execute(
        self, cmd: str, silent: bool = False, confirm: bool = True
    ) -> str:
        if not silent:
            color_print(f"Running: {cmd}", color="magenta", style="bright")
        if confirm:
            wait_for_enter()
        output = ""
        with subprocess.Popen(
            cmd,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        ) as p:
            assert p.stdout is not None
            for line in p.stdout:
                output += line
                if not silent:
                    print(line, end="")
        if p.returncode:
            if silent:
                print("--- begin output ---")
                print(output)
                print("--- end output ---")
            raise subprocess.CalledProcessError(p.returncode, p.args, output)
        return output.rstrip()

    @abc.abstractmethod
    def action(self, context: dict[str, Any]) -> None:
        """Action to perform for the step"""


class GitToMaster(Step):
    def action(self, context: dict[str, Any]) -> None:
        self.instruct(f"Ensuring that you're on the {BRANCH_NAME} branch")
        branch = self.execute(
            "git rev-parse --abbrev-ref HEAD", silent=True, confirm=False
        )
        if branch != BRANCH_NAME:
            print(f"ERROR: not on {BRANCH_NAME} branch.", file=sys.stderr)
            raise SystemExit(1)

    def post(self, context: dict[str, Any]) -> None:
        print("")


class UpdateChangelog(Step):
    def action(self, context: dict[str, Any]) -> None:
        self.instruct(
            f"Update change log for version {context['next_version']}"
        )
        self.print_command("vi CHANGELOG.md")


class UpdateReadme(Step):
    def action(self, context: dict[str, Any]) -> None:
        self.instruct("Update readme if necessary")
        self.print_command("vi README.md")


class RunCodeQuality(Step):
    def action(self, context: dict[str, Any]) -> None:
        self.instruct("Running code quality checks (pre-commit)")
        self.execute("pre-commit run --all-files")


class RunTests(Step):
    def action(self, context: dict[str, Any]) -> None:
        self.instruct("Running the unit tests and type checks")
        self.execute("make test")


class BumpVersionPackage(Step):
    def action(self, context: dict[str, Any]) -> None:
        self.instruct("Update __version__.py with new version")
        self.system(f"vi {context['pkgname']}/__version__.py")

    def post(self, context: dict[str, Any]) -> None:
        wait_for_enter()
        context["next_version"] = get_package_version(context["pkgname"])


class MakeClean(Step):
    def action(self, context: dict[str, Any]) -> None:
        self.execute("make clean")


class MakeDocs(Step):
    def action(self, context: dict[str, Any]) -> None:
        self.execute("make docs")


class MakeMan(Step):
    def action(self, context: dict[str, Any]) -> None:
        self.execute("make man")


class InstallFromTestPyPI(Step):
    def action(self, context: dict[str, Any]) -> None:
        tmpvenv = tempfile.mkdtemp(prefix="ccsv_venv_")
        venv_path = Path(tmpvenv)
        python_bin = shlex.quote(sys.executable)
        pip_bin = shlex.quote(str(venv_path / "bin" / "pip"))
        venv_arg = shlex.quote(tmpvenv)
        try:
            self.execute(
                f"{python_bin} -m venv {venv_arg} && "
                f"{pip_bin} install --no-cache-dir --index-url "
                "https://test.pypi.org/simple/ --extra-index-url "
                f"https://pypi.org/simple {context['pkgname']}[full]=="
                f"{context['next_version']}"
            )
        except Exception:
            shutil.rmtree(tmpvenv, ignore_errors=True)
            raise
        context["tmpvenv"] = tmpvenv


class TestPackage(Step):
    def action(self, context: dict[str, Any]) -> None:
        self.instruct(
            f"Ensuring that the package has version {context['next_version']}"
        )
        clevercsv_bin = shlex.quote(
            str(Path(context["tmpvenv"]) / "bin" / "clevercsv")
        )
        version = self.execute(
            f"{clevercsv_bin} -V",
            silent=True,
            confirm=False,
        )
        if version != context["next_version"]:
            print(
                "ERROR: version installed from TestPyPI "
                f"({version!r}) doesn't match expected version "
                f"({context['next_version']!r}).",
                file=sys.stderr,
            )
            shutil.rmtree(context["tmpvenv"], ignore_errors=True)
            raise SystemExit(1)

    def post(self, context: dict[str, Any]) -> None:
        print("")


class RemoveVenv(Step):
    def action(self, context: dict[str, Any]) -> None:
        shutil.rmtree(context["tmpvenv"], ignore_errors=True)

    def post(self, context: dict[str, Any]) -> None:
        print("")


class GitTagVersion(Step):
    def action(self, context: dict[str, Any]) -> None:
        tag_message = build_release_message(context)
        self.instruct("Going to tag with the following message:")
        print("--- BEGIN TAG MESSAGE ---")
        print(tag_message)
        print("--- END TAG MESSAGE ---")
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".tmp", delete=False
        ) as fileobj:
            fileobj.write(tag_message)
            tmp_path = fileobj.name
        try:
            self.execute(
                f"git tag -s -F {shlex.quote(tmp_path)} "
                f"v{context['next_version']}"
            )
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)


class GitTagPreRelease(Step):
    def action(self, context: dict[str, Any]) -> None:
        last_rc_tag = get_last_release_candidate_tag(context["next_version"])
        rc_count = (
            1 if last_rc_tag is None else int(last_rc_tag.split(".")[-1]) + 1
        )
        context["rc_count"] = rc_count
        self.instruct("Tagging version as a pre-release")
        self.execute(
            f'git tag -s -m "{PACKAGE_NICE_NAME} Release v'
            f"{context['next_version']} (release candidate {rc_count})\" v"
            f"{context['next_version']}-rc.{rc_count}"
        )


class GitAddVersionAndMan(Step):
    def action(self, context: dict[str, Any]) -> None:
        self.instruct("Add version and man pages to git and commit")
        self.execute(
            f"git add {context['pkgname']}/__version__.py", confirm=False
        )
        self.execute(f"git add {MAN_DIRECTORY}", confirm=False)
        diff = subprocess.run(["git", "diff", "--cached", "--quiet"])
        if diff.returncode == 0:
            color_print(
                "No staged changes to commit; skipping commit.",
                color="yellow",
            )
            return
        self.execute("git commit -m 'bump: update version and manpages'")


class GitAddRelease(Step):
    def action(self, context: dict[str, Any]) -> None:
        self.instruct("Add Changelog, Readme, docs & manpages to git")
        self.execute("git add CHANGELOG.md", confirm=False)
        self.execute("git add README.md", confirm=False)
        self.execute("git add docs/CHANGELOG.rst", confirm=False)
        self.execute("git add docs/README.rst", confirm=False)
        self.execute("git add docs/source/", confirm=False)
        self.execute("git add man/", confirm=False)
        self.instruct("Going to commit with the following message:")

        commit_message = build_release_message(context)
        print("--- BEGIN COMMIT MESSAGE ---")
        print(commit_message)
        print("--- END COMMIT MESSAGE ---")
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".tmp", delete=False
        ) as fileobj:
            fileobj.write(commit_message)
            tmp_path = fileobj.name
        try:
            self.execute(f"git commit --file {shlex.quote(tmp_path)}")
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)


class PushToGitHub(Step):
    def action(self, context: dict[str, Any]) -> None:
        self.execute(f"git push -u --tags origin {BRANCH_NAME}")


class WaitForCI(Step):
    def action(self, context: dict[str, Any]) -> None:
        webbrowser.open(URLS["CI"])
        self.instruct("Wait for CI to complete and verify that its successful")


class WaitForRTD(Step):
    def action(self, context: dict[str, Any]) -> None:
        webbrowser.open(URLS["RTD"])
        self.instruct(
            "Wait for ReadTheDocs to complete and verify that its successful"
        )


class GitHubRelease(Step):
    def action(self, context: dict[str, Any]) -> None:
        webbrowser.open(URLS["releases"])
        self.instruct(
            "Edit the GitHub release created by CI and embed release notes"
        )


class UpdatePreCommitDummy(Step):
    def action(self, context: dict[str, Any]) -> None:
        self.instruct(
            f"Update the pre-commit dummy package ({URLS['dummy']}) "
            "by running ``make release`` there"
        )


def build_procedure() -> list[tuple[str, Step]]:
    return [
        ("gittomaster", GitToMaster()),
        ("clean1", MakeClean()),
        # ("docs1", MakeDocs()),
        ("lint", RunCodeQuality()),
        ("runtests", RunTests()),
        # trigger CI to run tests on all platforms
        ("push1", PushToGitHub()),
        ("ci1", WaitForCI()),
        ("waitrtd", WaitForRTD()),
        ("bumpversion", BumpVersionPackage()),
        ("man1", MakeMan()),
        ("gitadd2", GitAddVersionAndMan()),
        ("gittagpre", GitTagPreRelease()),
        # trigger CI to run tests using cibuildwheel
        ("push2", PushToGitHub()),
        ("ci2", WaitForCI()),
        ("changelog", UpdateChangelog()),
        ("readme", UpdateReadme()),
        ("clean2", MakeClean()),
        ("docs2", MakeDocs()),
        ("man2", MakeMan()),
        ("install", InstallFromTestPyPI()),
        ("testpkg", TestPackage()),
        ("remove_venv", RemoveVenv()),
        ("addrelease", GitAddRelease()),
        ("tagfinal", GitTagVersion()),
        # triggers GitHub Actions to build with cibw and push to PyPI
        ("push3", PushToGitHub()),
        ("ci3", WaitForCI()),
        ("gh_release", GitHubRelease()),
        ("pre-commit", UpdatePreCommitDummy()),
    ]


def parse_args(step_names: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Do-nothing script for making a CleverCSV release."
    )
    parser.add_argument(
        "target",
        nargs="?",
        default=None,
        help="Optional step name to resume from.",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all release steps and exit.",
    )
    args = parser.parse_args()
    if args.target is not None and args.target not in step_names:
        parser.error(
            f"Unknown step {args.target!r}. "
            f"Valid steps: {', '.join(step_names)}"
        )
    return args


def main(target: str | None = None) -> None:
    colorama.init()
    procedure = build_procedure()
    step_names = [name for name, _ in procedure]
    if target is not None and target not in step_names:
        print(
            f"ERROR: Unknown step {target!r}. "
            f"Valid steps: {', '.join(step_names)}",
            file=sys.stderr,
        )
        raise SystemExit(1)

    pkgname = get_package_name()
    if pkgname is None:
        print(
            "ERROR: Could not determine package name from pyproject.toml.",
            file=sys.stderr,
        )
        raise SystemExit(1)

    context: dict[str, Any] = {}
    context["pkgname"] = pkgname
    context["next_version"] = get_package_version(pkgname)
    skip = target is not None
    for name, step in procedure:
        if name != target and skip:
            continue
        skip = False
        step.run(context)
    color_print("\nDone!", color="yellow", style="bright")


if __name__ == "__main__":
    procedure_names = [name for name, _ in build_procedure()]
    parsed = parse_args(procedure_names)
    if parsed.list:
        for step_name in procedure_names:
            print(step_name)
        raise SystemExit(0)
    main(target=parsed.target)
