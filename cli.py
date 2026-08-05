import json
import subprocess
import sys
from pathlib import Path

from InquirerPy.base.complex import FakeDocument
from InquirerPy.prompts.checkbox import CheckboxPrompt
from prompt_toolkit.validation import ValidationError
from rich.console import Console
from rich.table import Table

CONFIG_FILE = Path(__file__).parent / "tachi.json"
USAGE_FILE = Path(__file__).parent / "tachi_usage.json"

console = Console()


# ---------- Config ----------

def config(key=None, value=None, delete=False):
    if not CONFIG_FILE.exists():
        CONFIG_FILE.write_text(json.dumps({}, indent=2))
    try:
        data = json.loads(CONFIG_FILE.read_text())
    except json.JSONDecodeError:
        data = {}

    if delete and key:
        if key in data:
            del data[key]
            CONFIG_FILE.write_text(json.dumps(data, indent=2))
            print(f"🗑️  Removed project '{key}' successfully.")
        else:
            print(f"❌ Project '{key}' not found.")
        return

    if key is None and value is None:
        return data

    if value is None:
        return data.get(key)

    data[key] = value
    CONFIG_FILE.write_text(json.dumps(data, indent=2))
    return value


# ---------- Usage tracking ----------

def _load_usage():
    if not USAGE_FILE.exists():
        return {}
    try:
        return json.loads(USAGE_FILE.read_text())
    except json.JSONDecodeError:
        return {}


def _save_usage(data):
    USAGE_FILE.write_text(json.dumps(data, indent=2))


def increment(name):
    data = _load_usage()
    data[name] = data.get(name, 0) + 1
    _save_usage(data)


def sort_by_usage(projects):
    """Sort a {name: path} dict by usage count (most used first)."""
    counts = _load_usage()
    return dict(
        sorted(
            projects.items(),
            key=lambda item: counts.get(item[0], 0),
            reverse=True,
        )
    )


# ---------- Project commands ----------

def add_project(name, path):
    if not name or not path:
        print("Usage: tachi add <name> <path>")
        return
    config(name, str(Path(path).resolve()))
    print(f"✅ Added project '{name}' at '{path}'")


def detect_auto_commands(path: Path):
    commands = []

    if (path / "package.json").exists() and (path / "vue.config.js").exists():
        return []

    if (path / "package.json").exists() and (
        (path / "next.config.js").exists()
        or (path / "next.config.mjs").exists()
        or (path / "nuxt.config.ts").exists()
    ):
        return []

    if (path / "docker-compose.override.yml").exists():
        commands += ["docker-compose -f docker-compose.override.yml up -d"]
    elif (path / "docker-compose.yml").exists():
        commands += ["docker-compose up -d"]

    return commands


def open_projects(names):
    subprocess.run("colima start", shell=True, check=False)

    for name in names:
        open_project(name)


def open_project(name):
    path_str = config(key=name)
    if not path_str:
        print(f"❌ {name}")
        return

    path = Path(path_str)
    print(f"📂 {name}")

    increment(name)

    subprocess.run(
        ["/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code", path],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    for cmd in detect_auto_commands(path):
        subprocess.run(
            cmd,
            shell=True,
            cwd=path,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )


# ---------- Interactive ----------

def list_projects():
    data = sort_by_usage(config())
    if not data:
        console.print("[yellow]📭 No projects found.[/yellow]")
        return

    table = Table(title="📦 Registered Projects", show_lines=True)
    table.add_column("Name", style="cyan", no_wrap=True)
    table.add_column("Path", style="magenta")

    for name, path in data.items():
        table.add_row(f"📁 {name}", path)

    console.print(table)


class CheckboxOpenOnEnter(CheckboxPrompt):
    """Checkbox that opens the highlighted item on Enter when nothing is selected.

    With space you can select multiple projects; pressing Enter opens them all.
    If nothing is selected, pressing Enter opens the currently highlighted project.
    """

    def _handle_enter(self, event):
        try:
            fake_document = FakeDocument(self.result_value)
            self._validator.validate(fake_document)
        except ValidationError as e:
            self._set_error(str(e))
        else:
            self.status["answered"] = True
            if not self.selected_choices:
                self.status["result"] = [self.content_control.selection["name"]]
                event.app.exit(result=[self.content_control.selection["value"]])
            else:
                self.status["result"] = self.result_name
                event.app.exit(result=self.result_value)


def select_and_open_projects():
    data = sort_by_usage(config())
    if not data:
        console.print("[yellow]📭 No projects found.[/yellow]")
        return

    try:
        choices = [
            {"name": f"📁 {name} → {path}", "value": name}
            for name, path in data.items()
        ]

        selected = CheckboxOpenOnEnter(
            message="📂 Select projects to open:",
            choices=choices,
            instruction="(Use ↑/↓ to move, Space to select, Enter to open)",
        ).execute()

        if selected:
            console.print(f"[green]✅ Opening:[/green] {', '.join(selected)}")
            open_projects(selected)
        else:
            console.print("[yellow]No project selected.[/yellow]")

    except KeyboardInterrupt:
        console.print("\n[yellow]↩️ Exiting...[/yellow]")
        return



# ---------- Entry point ----------

def main():
    args = sys.argv[1:]

    if not args:
        select_and_open_projects()
        return

    command = args[0]

    if command == "add" and len(args) >= 3:
        name, path = args[1], args[2]
        return add_project(name, path)

    elif command == "list":
        return list_projects()

    else:
        return open_projects(args)
