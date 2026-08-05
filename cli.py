import sys
from core.interactive import (
    list_projects,
    select_and_open_projects,
)
from core.commands import (
    add_project,
    open_projects,
)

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
