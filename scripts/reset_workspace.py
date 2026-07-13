#!/usr/bin/env python3
from __future__ import annotations

import argparse
import shutil
from datetime import datetime
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


WORKSPACE_SUBDIRS = ("input", "notes", "sql", "artifacts")


def iter_workspace_items(workspace_dir: Path, archive_path: Path):
    for path in sorted(workspace_dir.iterdir()):
        if path.resolve() == archive_path.resolve():
            continue
        yield path


def ensure_workspace_layout(workspace_dir: Path) -> None:
    workspace_dir.mkdir(parents=True, exist_ok=True)
    for name in WORKSPACE_SUBDIRS:
        target_dir = workspace_dir / name
        target_dir.mkdir(parents=True, exist_ok=True)
        gitkeep = target_dir / ".gitkeep"
        gitkeep.touch(exist_ok=True)


def build_archive(workspace_dir: Path, archive_path: Path) -> int:
    archived_count = 0
    with ZipFile(archive_path, "w", compression=ZIP_DEFLATED) as zip_file:
        for item in iter_workspace_items(workspace_dir, archive_path):
            if item.is_dir():
                for nested in sorted(item.rglob("*")):
                    if nested.is_file():
                        zip_file.write(nested, nested.relative_to(workspace_dir))
                        archived_count += 1
            elif item.is_file():
                zip_file.write(item, item.relative_to(workspace_dir))
                archived_count += 1
    return archived_count


def cleanup_workspace(workspace_dir: Path, archive_path: Path, dry_run: bool) -> list[Path]:
    removed: list[Path] = []
    for item in iter_workspace_items(workspace_dir, archive_path):
        removed.append(item)
        if dry_run:
            continue
        if item.is_dir():
            shutil.rmtree(item)
        else:
            item.unlink()
    return removed


def default_archive_name() -> str:
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    return f"workspace-backup-{timestamp}.zip"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Archive the current workspace contents and reset the workspace layout."
    )
    parser.add_argument(
        "--workspace",
        default="workspace",
        help="Workspace directory to archive and reset",
    )
    parser.add_argument(
        "--archive-name",
        default=None,
        help="Optional zip filename to create inside the workspace root",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be archived and removed without changing files",
    )
    args = parser.parse_args()

    workspace_dir = Path(args.workspace).expanduser().resolve()
    ensure_workspace_layout(workspace_dir)

    archive_name = args.archive_name or default_archive_name()
    archive_path = workspace_dir / archive_name

    if archive_path.exists():
        raise SystemExit(f"Archive already exists: {archive_path}")

    items_to_process = list(iter_workspace_items(workspace_dir, archive_path))
    if not items_to_process:
        print(f"No existing workspace contents to archive in {workspace_dir}")
        return

    if args.dry_run:
        print(f"Would create archive: {archive_path}")
        for item in items_to_process:
            print(f"Would archive and remove: {item.relative_to(workspace_dir)}")
        return

    archived_count = build_archive(workspace_dir, archive_path)
    removed = cleanup_workspace(workspace_dir, archive_path, dry_run=False)
    ensure_workspace_layout(workspace_dir)

    print(f"Created archive: {archive_path}")
    print(f"Archived files: {archived_count}")
    print(f"Removed entries: {len(removed)}")


if __name__ == "__main__":
    main()
