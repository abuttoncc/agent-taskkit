#!/usr/bin/env python3
"""Install/update a local skill package; never traverse or modify task instances."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile

RECEIPT = ".installed.json"
PACKAGES = {"task-harness": "ablemind.task-harness/v1", "finance-research": "ablemind.finance-research/v1"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def files(root):
    result = {}
    for path in sorted(root.rglob("*")):
        require(not path.is_symlink(), f"symlink in package: {path.relative_to(root)}")
        if not path.is_file():
            continue
        name = path.relative_to(root).as_posix()
        if name == RECEIPT or "__pycache__" in path.parts or path.suffix == ".pyc":
            continue
        require(not any(part.startswith(".") for part in Path(name).parts), f"hidden file in package: {name}")
        result[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def install(source, dest, update=False):
    require(not dest.is_symlink(), "installation destination cannot be a symlink")
    source, dest = source.resolve(), dest.resolve()
    require(source.is_dir(), "source package does not exist")
    require(source != dest and source not in dest.parents and dest not in source.parents, "source/destination overlap")
    hashes = files(source)
    for name in ("SKILL.md", "catalog.json"):
        require(name in hashes, f"incomplete package: {name}")
    info = json.loads((source / "catalog.json").read_text(encoding="utf-8"))
    require(PACKAGES.get(info.get("name")) == info.get("schema"), "wrong package")
    require(dest.name == info["name"], f"install into a directory named {info['name']} so runtimes and companions can find it")
    require(isinstance(info.get("version"), str) and info["version"], "package version missing")
    # A catalog entry must not advertise resources absent from the delivered package.
    references = list(info.get("shared", {}).values())
    for template in info.get("templates", []):
        references.append(template["reference"])
        references.extend(template.get("scene_resources", {}).values())
        for field in ("assets", "scripts", "methods"):
            references.extend(template.get(field, []))
    references.extend(info.get("files", []))
    for ref in references:
        require(isinstance(ref, str) and ref in hashes, f"catalog resource missing: {ref}")
    if update:
        require((dest / RECEIPT).is_file(), "update requires an installation created by this installer")
        receipt = json.loads((dest / RECEIPT).read_text(encoding="utf-8"))
        require(receipt.get("files") == files(dest), "central package has local changes; preserve them before updating")
    else:
        require(not dest.exists(), "installation destination already exists")
    dest.parent.mkdir(parents=True, exist_ok=True)
    # Stage a complete package beside the destination, then switch directories.
    with tempfile.TemporaryDirectory(prefix=".task-harness-", dir=dest.parent) as temporary:
        stage, backup = Path(temporary) / "new", Path(temporary) / "old"
        stage.mkdir()
        for name in hashes:
            target = stage / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / name, target)
        require(files(stage) == hashes, "source changed while copying")
        (stage / RECEIPT).write_text(json.dumps({"version": info["version"], "files": hashes}, indent=2) + "\n", encoding="utf-8")
        if update:
            dest.rename(backup)
        try:
            stage.rename(dest)
        except OSError:
            if update:
                backup.rename(dest)
            raise
    return {"package": str(dest), "version": info["version"], "action": "updated" if update else "installed",
            "instances": "not accessed"}


def ensure(source, dest, update=False, check_only=False):
    """A repeatable install; a different managed copy requires explicit --update."""
    require(not dest.is_symlink(), "installation destination cannot be a symlink")
    if not dest.exists():
        if check_only:
            return {"action": "would install"}
        return install(source, dest)
    receipt_path = dest / RECEIPT
    require(receipt_path.is_file() and not receipt_path.is_symlink(),
            f"{dest} is not a managed installation; no files changed")
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    require(receipt.get("files") == files(dest), f"{dest} has local changes; preserve them before updating")
    if receipt["files"] == files(source):
        return {"package": str(dest.resolve()), "version": receipt["version"], "action": "unchanged",
                "instances": "not accessed"}
    require(update, f"{dest} is already installed; use --update to replace this managed copy")
    if check_only:
        return {"action": "would update"}
    return install(source, dest, update=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("install", "update", "ensure"))
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--dest", type=Path, required=True)
    parser.add_argument("--update", action="store_true", help="allow ensure to replace a managed copy")
    parser.add_argument("--check-only", action="store_true", help="check destination conflicts without writing")
    args = parser.parse_args()
    if (args.update or args.check_only) and args.action != "ensure":
        parser.error("--update and --check-only are only valid with ensure")
    if args.action == "ensure":
        result = ensure(args.source, args.dest, args.update, args.check_only)
    else:
        result = install(args.source, args.dest, args.action == "update")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(2)
