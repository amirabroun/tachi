# Tachi

**Tachi** is a simple Command-Line Interface (CLI) tool for launching projects.  
It opens your projects in VS Code and runs their auto-detected commands.  
The most-used projects are automatically sorted to the top of the list.  
All the logic lives in a single `cli.py` file for easy maintenance.



## Installation

1. Clone the repository:

```bash
git clone git@github.com:amirabroun/tachi.git
```

```bash
cd tachi
```

2. Run the installer script:

```bash
./install.sh
```

This script will:

- Find the `__main__.py` file
- Add a `tachi` alias to your shell (`bash` or `zsh`)
- Load the shell configuration so you can use `tachi` immediately

## Usage

After installation, you can run Tachi from anywhere using:

```bash
tachi
```

### Open projects by name

Pass one or more project names to open them and run their commands:

```bash
tachi my-project
tachi project-a project-b project-c
```

### Open projects interactively

Run `tachi` with no arguments to see the list of projects. Navigate with ↑/↓ and press Enter on a project to open it:

```bash
tachi
```


### Other commands

```bash
tachi add <name> <path>   # Register a new project
tachi list                # View all saved projects
```

## Requirements

- Python 3.x
- Bash or Zsh shell
