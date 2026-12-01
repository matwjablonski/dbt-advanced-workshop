"""Save or restore a local workshop database together with its dbt source files."""

import argparse
import json
import re
import shutil
from pathlib import Path

import duckdb


PROJECT = Path(__file__).resolve().parents[1]
CHECKPOINTS = PROJECT / ".checkpoints"
PARTS = (
    "dbt_project.yml",
    "packages.yml",
    "package-lock.yml",
    "models",
    "macros",
    "tests",
    "snapshots",
    "seeds",
    "retail.duckdb",
)


def copy_part(source: Path, destination: Path) -> None:
    if source.is_dir():
        shutil.copytree(source, destination)
    else:
        shutil.copy2(source, destination)


def save(name: str) -> None:
    database = PROJECT / "retail.duckdb"
    if not database.is_file():
        raise SystemExit("No retail.duckdb database; finish the first data setup before saving.")
    target = CHECKPOINTS / name
    if target.exists():
        raise SystemExit(f"Checkpoint already exists: {name}")

    # Flush DuckDB's write-ahead log before copying the database file.
    with duckdb.connect(str(database)) as connection:
        connection.execute("CHECKPOINT")

    staging = CHECKPOINTS / f".{name}.incomplete"
    if staging.exists():
        raise SystemExit(f"Incomplete save already exists: {staging}")
    staging.mkdir(parents=True, exist_ok=False)
    try:
        copied = []
        for part in PARTS:
            source = PROJECT / part
            if source.exists():
                copy_part(source, staging / part)
                copied.append(part)
        (staging / "checkpoint.json").write_text(
            json.dumps({"name": name, "parts": copied}, indent=2) + "\n",
            encoding="utf-8",
        )
        staging.rename(target)
    except Exception:
        shutil.rmtree(staging)
        raise
    print(f"Saved {name}: {', '.join(copied)}")


def restore(name: str, force: bool) -> None:
    if not force:
        raise SystemExit("Restore replaces local dbt files and database; pass --force to continue.")
    source = CHECKPOINTS / name
    manifest_path = source / "checkpoint.json"
    if not manifest_path.is_file():
        raise SystemExit(f"Checkpoint does not exist: {name}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    parts = manifest.get("parts")
    if (
        manifest.get("name") != name
        or not isinstance(parts, list)
        or not all(isinstance(part, str) for part in parts)
        or len(parts) != len(set(parts))
        or not set(parts).issubset(PARTS)
        or "retail.duckdb" not in parts
    ):
        raise SystemExit("Invalid checkpoint manifest")

    for part in parts:
        item = source / part
        expected_dir = part in {"models", "macros", "tests", "snapshots", "seeds"}
        if item.is_symlink() or (not item.is_dir() if expected_dir else not item.is_file()):
            raise SystemExit(f"Incomplete checkpoint; missing or invalid {part}")

    # Refuse to restore while another process has the database open.
    database = PROJECT / "retail.duckdb"
    if database.exists():
        with duckdb.connect(str(database)) as connection:
            connection.execute("CHECKPOINT")

    staging = CHECKPOINTS / f".{name}.restore-staging"
    backup = CHECKPOINTS / f".{name}.restore-backup"
    if staging.exists() or backup.exists():
        raise SystemExit("A previous restore needs attention; inspect .checkpoints first")
    staging.mkdir()
    backup.mkdir()
    moved_current = []
    installed = []
    try:
        # Copy everything before replacing any working file.
        for part in parts:
            copy_part(source / part, staging / part)
        for part in PARTS:
            destination = PROJECT / part
            if destination.exists() or destination.is_symlink():
                destination.rename(backup / part)
                moved_current.append(part)
            if part in parts:
                (staging / part).rename(destination)
                installed.append(part)
    except Exception:
        for part in reversed(installed):
            destination = PROJECT / part
            if destination.is_dir():
                shutil.rmtree(destination)
            else:
                destination.unlink()
        for part in reversed(moved_current):
            (backup / part).rename(PROJECT / part)
        shutil.rmtree(backup)
        raise
    finally:
        shutil.rmtree(staging)
    shutil.rmtree(backup)
    print(f"Restored {name}. Run dbt parse --no-partial-parse --profiles-dir . before continuing.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("save", "restore"))
    parser.add_argument("name", help="Local label, for example after-4c")
    parser.add_argument("--force", action="store_true", help="Required for restore")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,40}", args.name):
        parser.error("Name must contain lowercase letters, digits, or hyphens")
    if args.action == "save":
        save(args.name)
    else:
        restore(args.name, args.force)


if __name__ == "__main__":
    main()
