import subprocess
from pathlib import Path
from config.manager import config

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
