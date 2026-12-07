#!/usr/bin/env python3
"""Instantiate a template repo by replacing double-brace tokens with real values.

Usage:
    python init.py [NAME] [--module PATH] [--package NAME] [--app-name NAME]
                   [--github-user USER] [--copyright HOLDER] [--year YYYY]
                   [--root DIR] [--dry-run] [--force] [--no-input]

Run it with no arguments for an interactive walkthrough; press Enter to accept
each default. Pass values as arguments (or pipe stdin) for non-interactive use.

Tokens are built at runtime (never written literally in this script) so the
script itself stays valid after instantiation. Directories can carry tokens
too; a token that expands to a path (such as the package path) is expanded
into nested directories automatically.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import os
import re
import sys
from pathlib import Path

TOKEN_NAMES = (
    "PROJECT_NAME",
    "MODULE_PATH",
    "PACKAGE_NAME",
    "PACKAGE_PATH",
    "NAMESPACE",
    "APP_NAME",
    "GITHUB_USER",
    "COPYRIGHT_HOLDER",
    "YEAR",
)

SKIP_DIRS = {
    ".git", ".github", ".dart_tool", ".gradle", ".idea", ".kotlin",
    "build", "dist", "target", "out", "node_modules", ".venv", "__pycache__",
}
SKIP_FILES = {".DS_Store", "Thumbs.db", "init.py", "init.pyc"}
BINARY_SUFFIXES = {
    ".png", ".jpg", ".jpeg", ".gif", ".ico", ".webp", ".pdf", ".zip",
    ".jar", ".class", ".so", ".dll", ".exe", ".woff", ".woff2", ".ttf",
    ".lock", ".iml",
}

PATTERNS = {
    "name": (r"^[a-z][a-z0-9_]*$", "lowercase letters, digits and underscores; start with a letter"),
    "module": (r"^[A-Za-z0-9._~/-]+$", "no spaces or shell metacharacters"),
    "package": (r"^[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+$", "dot-separated lowercase segments, e.g. com.example.myapp"),
    "app name": (r"^[^\r\n]+$", "a single non-empty line"),
    "github user": (r"^[A-Za-z0-9-]+$", "letters, digits and hyphens"),
    "year": (r"^\d{4}$", "four digits"),
}


def tokens(*names: str) -> dict[str, str]:
    """Build the double-brace token strings for the given token names."""
    return {name: "{{" + name + "}}" for name in names}


def fail(message: str) -> "NoReturn":
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def is_valid(label: str, value: str | None) -> bool:
    if not value:
        return False
    if label not in PATTERNS:
        return True
    pattern, _ = PATTERNS[label]
    return re.match(pattern, value) is not None


def validate(args: argparse.Namespace) -> None:
    values = (
        ("name", args.name),
        ("module", args.module),
        ("package", args.package),
        ("app name", args.app_name),
        ("github user", args.github_user),
        ("year", args.year),
    )
    for label, value in values:
        if not is_valid(label, value):
            _, hint = PATTERNS[label]
            fail(f"invalid {label} {value!r} (expected {hint})")


def ask(label: str, default: str) -> str:
    """Prompt until the answer (or the default) passes validation."""
    while True:
        suffix = f" [{default}]" if default else ""
        try:
            answer = input(f"{label}{suffix}: ").strip()
        except EOFError:
            return default
        value = answer or default
        if is_valid(label, value):
            return value
        _, hint = PATTERNS[label]
        print(f"  invalid — expected {hint}")


def confirm(question: str) -> bool:
    try:
        answer = input(f"{question} [Y/n]: ").strip().lower()
    except EOFError:
        return True
    return answer in ("", "y", "yes")


def derive_package(module: str) -> str:
    """Derive a Java-style package from a module path like github.com/user/foo.

    The host is reversed (github.com -> com.github) and the remaining path
    segments are appended, giving com.github.user.foo by default.
    """
    parts = [p for p in re.split(r"[/:]", module) if p]
    if len(parts) < 2 or "." not in parts[0]:
        fail("cannot derive a package from --module; pass --package explicitly")
    segments = parts[0].split(".")[::-1] + parts[1:]
    cleaned = []
    for part in segments:
        part = re.sub(r"[^A-Za-z0-9_]", "_", part.replace("-", "_"))
        if not part:
            continue
        if part[0].isdigit():
            part = "p" + part
        cleaned.append(part.lower())
    if len(cleaned) < 2:
        fail("cannot derive a package from --module; pass --package explicitly")
    return ".".join(cleaned)


def build_values(args: argparse.Namespace) -> dict[str, str]:
    return {
        "PROJECT_NAME": args.name,
        "MODULE_PATH": args.module,
        "PACKAGE_NAME": args.package,
        "PACKAGE_PATH": args.package.replace(".", "/"),
        "NAMESPACE": args.package,
        "APP_NAME": args.app_name,
        "GITHUB_USER": args.github_user,
        "COPYRIGHT_HOLDER": args.copyright,
        "YEAR": args.year,
    }


def walk(root: Path):
    """Yield (path, is_dir) for everything under root, deepest paths first."""
    collected = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for d in dirnames:
            collected.append((Path(dirpath) / d, True))
        for f in sorted(filenames):
            if f in SKIP_FILES:
                continue
            collected.append((Path(dirpath) / f, False))
    collected.sort(key=lambda item: (-len(item[0].parts), str(item[0])))
    return collected


def substitute(text: str, replacements: dict[str, str]) -> str:
    for token, value in replacements.items():
        text = text.replace(token, value)
    return text


def interactive(args: argparse.Namespace) -> None:
    """Prompt for every value, using CLI/default values as suggestions."""
    print("Instantiate template — press Enter to accept the default.")
    args.github_user = ask("github user", args.github_user)
    args.name = ask("project name", args.name or "my_app")
    args.module = ask("module path", args.module or f"github.com/{args.github_user}/{args.name}")
    args.package = ask("package", args.package or derive_package(args.module))
    args.app_name = ask("app name", args.app_name or args.name.replace("_", " ").title())
    args.copyright = ask("copyright holder", args.copyright or args.github_user)
    args.year = ask("year", args.year)

    print("\nSummary")
    print(f"  name:    {args.name}")
    print(f"  module:  {args.module}")
    print(f"  package: {args.package}")
    print(f"  app:     {args.app_name}")
    print(f"  license: {args.year} {args.copyright}")
    if not confirm("Apply these values?"):
        raise SystemExit(0)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("name", nargs="?", help="new project name (lowercase slug)")
    parser.add_argument("--module", help="module path, e.g. github.com/user/myapp")
    parser.add_argument("--package", help="Kotlin/Java package, e.g. com.example.myapp")
    parser.add_argument("--app-name", help="human-readable application name")
    parser.add_argument("--github-user", default="ngbcoder", help="GitHub username")
    parser.add_argument("--copyright", dest="copyright", help="copyright holder")
    parser.add_argument("--year", default=str(_dt.date.today().year), help="copyright year")
    parser.add_argument("--root", default=".", help="template root directory")
    parser.add_argument("--dry-run", action="store_true", help="show changes without applying")
    parser.add_argument("--force", action="store_true", help="allow re-running on an initialized tree")
    parser.add_argument("--no-input", action="store_true", help="never prompt, even on a terminal")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.is_dir():
        fail(f"root is not a directory: {root}")

    if not args.copyright:
        args.copyright = args.github_user
    if not args.module and args.name:
        args.module = f"github.com/{args.github_user}/{args.name}"
    if not args.app_name and args.name:
        args.app_name = args.name.replace("_", " ").title()
    if not args.package and args.module:
        args.package = derive_package(args.module)

    if not args.no_input and sys.stdin.isatty():
        interactive(args)
    else:
        validate(args)

    values = build_values(args)
    replacements = tokens(*TOKEN_NAMES)
    mapping = {replacements[k]: v for k, v in values.items()}

    entries = walk(root)
    token_strings = tuple(mapping)
    matching_dirs = [p for p, is_dir in entries if is_dir and any(t in str(p) for t in token_strings)]
    matching_file_paths = [p for p, is_dir in entries if not is_dir and any(t in str(p) for t in token_strings)]
    matching_files = []
    for path, is_dir in entries:
        if is_dir or path.suffix.lower() in BINARY_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        if any(t in text for t in token_strings):
            matching_files.append(path)

    if not matching_dirs and not matching_file_paths and not matching_files and not args.force:
        fail("no tokens found — this tree looks already instantiated (use --force to override)")

    if args.dry_run:
        print(f"Dry run in {root}")
        for path in matching_dirs + matching_file_paths:
            print(f"  rename {path.relative_to(root)} -> {substitute(str(path.relative_to(root)), mapping)}")
        for path in matching_files:
            print(f"  edit   {path.relative_to(root)}")
        print(f"  {len(matching_dirs) + len(matching_file_paths)} path(s), {len(matching_files)} file(s) would change")
        return 0

    # Rename directories first (deepest first), merging into an existing target
    # when a token expands to a nested path such as com/example/foo.
    for path in sorted(matching_dirs, key=lambda p: -len(p.parts)):
        target = root / substitute(str(path.relative_to(root)), mapping)
        if target == path:
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            for child in path.iterdir():
                child.rename(target / child.name)
            path.rmdir()
        else:
            path.rename(target)

    # Files whose own name/path contains a token may still need renaming.
    for path, is_dir in walk(root):
        if is_dir or not any(t in str(path) for t in token_strings):
            continue
        target = root / substitute(str(path.relative_to(root)), mapping)
        target.parent.mkdir(parents=True, exist_ok=True)
        path.rename(target)

    # Finally substitute tokens in text file contents.
    changed = 0
    for path, is_dir in walk(root):
        if is_dir or path.suffix.lower() in BINARY_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        updated = substitute(text, mapping)
        if updated != text:
            path.write_text(updated, encoding="utf-8")
            changed += 1

    print(f"Instantiated {root.name} as {values['PROJECT_NAME']} ({values['MODULE_PATH']}); {changed} file(s) edited")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
