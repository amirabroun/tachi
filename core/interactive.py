from InquirerPy import inquirer
from rich.console import Console
from rich.table import Table
from config.manager import config
from core.commands import open_projects

console = Console()

def list_projects():
    data = config()
    if not data:
        console.print("[yellow]📭 No projects found.[/yellow]")
        return

    table = Table(title="📦 Registered Projects", show_lines=True)
    table.add_column("Name", style="cyan", no_wrap=True)
    table.add_column("Path", style="magenta")

    for name, path in data.items():
        table.add_row(f"📁 {name}", path)

    console.print(table)


def select_and_open_projects():
    data = config()
    if not data:
        console.print("[yellow]📭 No projects found.[/yellow]")
        return

    try:
        choices = [
            {"name": f"📁 {name} → {path}", "value": name}
            for name, path in data.items()
        ]

        selected = inquirer.checkbox(
            message="📂 Select projects to open:",
            choices=choices,
            instruction="(Use ↑/↓ to move, Space to select, Enter to confirm)",
        ).execute()

        if selected:
            console.print(f"[green]✅ Opening:[/green] {', '.join(selected)}")
            open_projects(selected)
        else:
            console.print("[yellow]No project selected.[/yellow]")

    except KeyboardInterrupt:
        console.print("\n[yellow]↩️ Exiting...[/yellow]")
        return
