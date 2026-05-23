#!/usr/bin/env python3
"""Lightweight repository auditor for optimization readiness."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

SOURCE_EXTENSIONS = {
    ".py", ".js", ".ts", ".tsx", ".jsx", ".go", ".rs", ".java", ".kt", ".cpp", ".c", ".h"
}
SKIP_DIRS = {".git", "node_modules", "dist", "build", ".venv", "venv", "__pycache__"}
PRIMARY_SOURCE_DIRS = {"src", "app", "lib", "server", "client", "backend", "frontend"}
TEST_HINTS = {"pytest.ini", "pyproject.toml", "package.json", "go.mod", "Cargo.toml"}


@dataclass
class AuditResult:
    source_count: int
    test_or_build_files: list[str]

    @property
    def ready_for_optimization(self) -> bool:
        return self.source_count > 0


def should_skip(path: Path) -> bool:
    return any(part in SKIP_DIRS for part in path.parts)


def is_project_source(path: Path, root: Path) -> bool:
    if path.suffix not in SOURCE_EXTENSIONS:
        return False

    rel_parts = path.relative_to(root).parts
    if not rel_parts:
        return False

    return rel_parts[0] in PRIMARY_SOURCE_DIRS


def run_audit(root: Path) -> AuditResult:
    source_count = 0
    found_hints: list[str] = []

    for path in root.rglob("*"):
        if should_skip(path) or not path.is_file():
            continue

        if is_project_source(path, root):
            source_count += 1

        if path.name in TEST_HINTS:
            found_hints.append(str(path.relative_to(root)))

    return AuditResult(source_count=source_count, test_or_build_files=sorted(found_hints))


def main() -> None:
    root = Path.cwd()
    result = run_audit(root)

    print("Repository audit")
    print("-" * 16)
    print(f"Primary source files: {result.source_count}")
    if result.test_or_build_files:
        print("Detected project hints:")
        for item in result.test_or_build_files:
            print(f"  - {item}")
    else:
        print("Detected project hints: none")

    if result.ready_for_optimization:
        print("Status: READY")
        print("Next: Run profiling + static analysis + test baseline.")
    else:
        print("Status: BLOCKED")
        print("Next: Add source code under src/app/lib/etc before optimization.")


if __name__ == "__main__":
    main()
