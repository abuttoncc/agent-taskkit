"""Terminal adapter for TaskKit's existing portable skill scripts (Python 3.9+)."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

# A wheel carries both directories. Source and editable installs use the checkout.
PACKAGE = Path(__file__).resolve().parent
SKILLS = PACKAGE / "skills"
if not SKILLS.is_dir():
    SKILLS = PACKAGE.parents[1] / "skills"
CORE = SKILLS / "task-harness"
FINANCE = SKILLS / "finance-research"
CLIENTS = {"codex": ".agents/skills", "claude": ".claude/skills"}


def catalog(skill):
    return json.loads((skill / "catalog.json").read_text(encoding="utf-8"))


def parser():
    common = argparse.ArgumentParser(add_help=False, argument_default=argparse.SUPPRESS)
    common.add_argument("--json", action="store_true", help="return machine-readable output")
    common.add_argument("--root", type=Path, help="workspace (default: nearest initialized parent or cwd)")
    cli = argparse.ArgumentParser(
        prog="taskkit", parents=[common],
        description="Keep tasks, handoffs and delivered files in a local workspace.",
        epilog="Start: taskkit init  →  taskkit new weekly  →  taskkit checkpoint weekly",
    )
    cli.add_argument("-V", "--version", action="version", version="%(prog)s " + catalog(CORE)["version"])
    sub = cli.add_subparsers(dest="action", required=True)

    def add(name, help_text):
        return sub.add_parser(name, parents=[common], help=help_text, description=help_text)

    init = add("init", "Initialize a workspace without replacing existing project rules.")
    init.add_argument("directory", nargs="?", type=Path)
    init.add_argument("--tasks-dir", help="relative task directory, e.g. work/tasks")
    create = add("new", "Create a task. Fill in its brief before starting work.")
    create.add_argument("topic", help="short identifier in kebab-case")
    create.add_argument("-q", "--question", help="goal (defaults to the topic)")
    create.add_argument("--template", choices=("general", "team", "verify", "research"), default="general")
    create.add_argument("--playbook", type=Path, help="snapshot a local Markdown method in a general task")
    create.add_argument("--scene", help="for research: company, earnings, peers")
    add("list", "Show tasks and next steps in the current workspace.")
    add("templates", "Show available templates, including the optional finance workflow.")
    for name, description in (("resume", "Read the latest handoff, task location and next step."),
                              ("history", "Read all saved checkpoints, oldest first.")):
        add(name, description).add_argument("topic")
    save = add("checkpoint", "Save progress, a blocker, or a reviewed delivery.")
    save.add_argument("topic", nargs="?", help="defaults to the only task in the workspace")
    save.add_argument("--status", choices=("active", "blocked", "done"), default="active")
    save.add_argument("-s", "--summary")
    save.add_argument("-n", "--next", dest="next_step", help="required for unfinished work")
    save.add_argument("--blocker", help="what is missing and when to resume")
    save.add_argument("-d", "--deliverable", action="append", default=[], help="task-relative path, repeatable")
    save.add_argument("--review", help="checks actually performed on a delivery")
    save.add_argument("--report", help="task-relative verification or research report")
    save.add_argument("--overwritten", action="append", default=[], help="explicitly record a lost original")
    save.add_argument("--reason", help="why the original could not be restored")
    research = add("research", "Calculate, check or replay an existing finance research task.")
    research.add_argument("operation", choices=("calculate", "check", "replay"))
    research.add_argument("topic")
    research.add_argument("--input", help="task-relative input for calculate")
    research.add_argument("--out", help="new task-relative output file under outputs/")
    research.add_argument("--report", help="saved review for replay")
    verify = add("verify", "Freeze, check, compare or replay an API verification task.")
    verify.add_argument("operation", choices=("freeze", "check", "compare", "replay"))
    verify.add_argument("topic")
    verify.add_argument("--observations")
    verify.add_argument("--out")
    verify.add_argument("--report")
    add("doctor", "Check local task records, file fingerprints and verification contracts.")
    install = add("install", "Copy bundled skills to the selected client's personal skills directory.")
    install.add_argument("client", choices=(*CLIENTS, "all"))
    install.add_argument("--with-finance", action="store_true", help="also install finance-research")
    install.add_argument("--update", action="store_true", help="update managed copies without overwriting edits")
    return cli


def run_script(script, *args):
    """Keep the standalone scripts' module names and host settings out of the CLI."""
    env = os.environ.copy()
    env["TASK_HARNESS_HOME"] = str(CORE)
    proc = subprocess.run([sys.executable, "-B", "-X", "utf8", str(script), *map(str, args)],
                          capture_output=True, env=env, encoding="utf-8")
    if proc.returncode not in (0, 1) or not proc.stdout.strip():
        raise ValueError(proc.stderr.strip().removeprefix("ERROR: ") or f"{script.name} failed")
    return json.loads(proc.stdout), proc.returncode


def install_skills(args):
    clients = list(CLIENTS) if args.client == "all" else [args.client]
    skills = [CORE, FINANCE] if args.with_finance else [CORE]
    targets = []
    for client in clients:
        for source in skills:
            dest = Path.home() / CLIENTS[client] / source.name
            flags = ["--source", source, "--dest", dest]
            if args.update:
                flags.append("--update")
            targets.append((client, flags))
    installer = CORE / "scripts/install.py"
    if len(targets) > 1:
        # Detect managed-copy conflicts before changing the first client.
        for _, flags in targets:
            run_script(installer, "ensure", *flags, "--check-only")
    done = []
    for client, flags in targets:
        result, _ = run_script(installer, "ensure", *flags)
        done.append({"client": client, **result})
    return {"skills": done}, 0


def ask(value, label, interactive):
    if value:
        return value
    if interactive:
        return input(label + ": ").strip()
    return ""


def execute(args):
    action = args.action
    if action == "install":
        return install_skills(args)
    if action == "templates":
        return {"version": catalog(CORE)["version"], "templates": [
            {"name": t["name"], "scenes": t["scenes"], "skill": skill.name}
            for skill in (CORE, FINANCE) for t in catalog(skill)["templates"]
        ]}, 0
    root = getattr(args, "root", None)
    if action == "init":
        if root and args.directory:
            raise ValueError("Use either a directory or --root, not both.")
        root = root or args.directory or Path.cwd()
    elif not root:
        cwd = Path.cwd()
        root = next((p for p in (cwd, *cwd.parents) if (p / ".task-harness.json").is_file()), cwd)
    root = root.expanduser().resolve()
    if action not in ("init", "new") and not (root / ".task-harness.json").is_file():
        raise ValueError("No TaskKit workspace found. Run taskkit init or specify --root.")

    def core(cmd, *opts):
        return run_script(CORE / "scripts/harness.py", cmd, "--root", root, *opts)

    if action == "init":
        return core("init", *(["--tasks-dir", args.tasks_dir] if args.tasks_dir else []))
    if action == "new":
        options = ["--topic", args.topic, "--question", args.question or args.topic]
        if args.playbook:
            if args.template != "general":
                raise ValueError("--playbook is for general tasks only")
            options.extend(["--playbook", args.playbook.expanduser().resolve()])
        if args.scene:
            options.extend(["--scene", args.scene])
        if args.template == "research":
            return run_script(FINANCE / "scripts/research.py", "new", "--root", root, *options)
        return core("new", "--template", args.template, *options)
    if action == "list":
        return core("tasks")
    if action == "doctor":
        return core("doctor")
    if action in ("resume", "history"):
        return core(action, "--topic", args.topic)

    if action in ("verify", "research"):
        entry, _ = core("resume", "--topic", args.topic)
        if entry["template"] != action:
            raise ValueError(f"Expected a {action} task; found {entry['template']}")
        flags = ["--root", entry["task"]]
        for name in ("input", "observations", "out", "report"):
            if getattr(args, name, None):
                flags.extend(["--" + name, getattr(args, name)])
        if action == "verify":
            return run_script(CORE / "scripts/contract.py", args.operation, *flags)
        if args.operation == "calculate":
            return run_script(FINANCE / "scripts/finance.py", *flags)
        return run_script(FINANCE / "scripts/research.py", args.operation, *flags)

    topic = args.topic
    if not topic:
        workspace, _ = core("tasks")
        if len(workspace["tasks"]) != 1:
            raise ValueError("Specify a topic: taskkit checkpoint TOPIC. See taskkit list.")
        topic = workspace["tasks"][0]["topic"]
    interactive = sys.stdin.isatty() and not getattr(args, "json", False)
    summary = ask(args.summary, "Summary", interactive)
    if not summary:
        raise ValueError("Use --summary to describe the work.")
    opts = ["--topic", topic, "--status", args.status, "--summary", summary]
    if args.status != "done":
        args.next_step = ask(args.next_step, "Next step", interactive)
        if not args.next_step:
            raise ValueError("Use --next for unfinished work.")
    for key in ("next_step", "blocker", "review", "report", "reason", "deliverable", "overwritten"):
        value = getattr(args, key)
        for item in (value if isinstance(value, list) else [value]):
            if item:
                opts.extend(["--next" if key == "next_step" else "--" + key, item])
    return core("checkpoint", *opts)


def display(action, data):
    if action == "install":
        for skill in data["skills"]:
            print(f"{skill['client']}  {skill['action']}  {skill['version']}  {skill['package']}")
    elif action == "templates":
        for template in data["templates"]:
            print(f"{template['name']:10} {template['skill']:18} {', '.join(template['scenes'])}")
    elif action == "init":
        print(f"Workspace: {data['workspace']}   Tasks: {data['tasks_dir']}")
    elif action == "new":
        print(f"DRAFT  {data['task']}")
        print("Next: read README.md and complete the task definition.")
    elif action in ("list", "doctor"):
        for row in data["tasks"]:
            status = row.get("recorded_status") or "DRAFT"
            if row.get("state") == "NEEDS_ATTENTION":
                status = row["state"]
            print(f"{row['topic']}  [{status}]  {row.get('next_step') or row.get('summary') or row.get('question') or ''}")
            if action == "doctor" or status == "NEEDS_ATTENTION":
                for problem in row.get("issues", []):
                    print("  !", problem)
        if not data["tasks"]:
            print("No tasks yet. Run taskkit new TOPIC.")
        for error in data.get("errors", []):
            print("!", error)
    elif action in ("verify", "research"):
        print(json.dumps(data, ensure_ascii=False, indent=2))
    elif action == "history":
        print(data["task"])
        for row in data["history"]:
            print(f"{row['checkpoint']}  {row['created_at']}  [{row['status']}]  {row['summary']}")
            if row["next_step"]:
                print("  Next:", row["next_step"])
            for file in row["deliverables"]:
                print("  File:", file)
        if not data["history"]:
            print("No saved checkpoints yet.")
    else:
        status = data.get("recorded_status") or "DRAFT"
        if data.get("state") == "NEEDS_ATTENTION":
            status = data["state"]
        print(data.get("task", data.get("handoff", "")), f"[{status}]")
        for key, label in (("question", "Goal"), ("summary", "Summary"), ("blocker", "Blocked"),
                           ("next_step", "Next"), ("assessment", "Assessment")):
            if data.get(key):
                print(f"{label}: {data[key]}")
        for file in data.get("deliverables", []):
            print("File:", file)
        for item in data.get("changed_since_checkpoint", []):
            print("Changed:", item)
        for problem in data.get("issues", []):
            print("!", problem)


def main():
    args = parser().parse_args()
    try:
        data, code = execute(args)
    except (OSError, ValueError, KeyError, EOFError) as exc:
        if getattr(args, "json", False):
            print(json.dumps({"error": str(exc)}, ensure_ascii=False))
        else:
            print(f"taskkit: {exc}", file=sys.stderr)
        return 2
    if getattr(args, "json", False):
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        display(args.action, data)
    return code
