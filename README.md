# TerminalDeck

Native macOS dashboard for launching CLI tools with a **built-in terminal** —
no Xcode required.

```
┌────────────────┬─────────────────────────┬─────────────────────────┐
│ TERMINALDECK   │ 🔎 Filter…  [Available] │ ▶ claude                │
│                ├─────────────────────────┤ $ claude                 │
│ INSTALLED (73) │ ● Claude Code    v2.1.278 │ ✓ Memory hooks loaded... │
│ All Tools      │ ● codex         v0.154.0 │ Type, Ctrl-C interrupt,  │
│ AI Coding  16  │ ● openclaw      2026.6.35│ Ctrl-D exit.             │
│ Local LLMs  6  │ ● ollama        v0.34.2  │                         │
│ Your AI     8  │ ● ...                    │                         │
│ Productivity 16│                         │                         │
│ Dev / Build  22│                         │                         │
│ ── Discover ── │                         │                         │
│ Shell        19│                         │                         │
│ Editors       5│                         │                         │
│ ... (83 tools) │                         │                         │
└────────────────┴─────────────────────────┴─────────────────────────┘
```

---

## Get it

**£9** — the built app, in one download:

**[amrree.gumroad.com/l/terminaldeck](https://amrree.gumroad.com/l/terminaldeck)**

[Store page](https://thesolai.github.io/store/terminaldeck/) · [See it running](https://thesolai.github.io/terminaldeck/)

```bash
unzip TerminalDeck-1.0.0-macos-arm64.zip
open TerminalDeck.app
```

No Python, no PySide6, no virtualenv — the bundle is self-contained.

The source is **MIT licensed and free on GitHub**, and the release carries it.
£9 buys the built app, an install that puts it where you want it, and an email
address when it breaks — not access to the code. If you would rather build it
yourself, the next section is how.

---

## Run it from source

```bash
git clone https://github.com/TheSolAI/terminaldeck
cd terminaldeck
python3 -m venv .venv
.venv/bin/pip install -e .
.venv/bin/python run.py
```

Or, once the virtualenv is set up:

```bash
./run.sh
```

## Build the app bundle

```bash
.venv/bin/pip install pyinstaller
.venv/bin/pyinstaller TerminalDeck.spec
# → dist/TerminalDeck.app
```

The spec locates its data files relative to itself, so it builds the same way
on any machine.

## Features

- **Two-pane sidebar**: installed tools + a Discover section with installable-tool categories
- **150+ tools**: the ones you have (auto-detected) plus popular CLIs you might want (click to install)
- **Search bar** with instant filter
- **"Available only"** toggle to hide missing/broken tools
- **Click a tool**:
  - If installed → spawns it in the **built-in PTY terminal**
  - If missing + has install cmd → **runs `brew install …` live** in the terminal
  - If missing + no install cmd → shows status-bar hint
- **ANSI colors** rendered in the terminal pane
- **Real PTY** — Ctrl-C interrupts, Ctrl-D exits, arrows/line-editing work
- **Cmd-R** re-detects versions
- **Cmd-K** clears the terminal
- **Detection**: the whole registry in seconds, parallel, with hard timeouts (no UI freeze)

## Layout

```
terminaldeck/
├── __init__.py        # version
├── tools.py           # registry + version detection
├── terminal.py        # PTYReader + TerminalPane (ANSI + Qt widget)
└── main.py            # MainWindow, Sidebar (installed + discover), ToolList

run.py                 # entry point
run.sh                 # launcher
TerminalDeck.spec      # PyInstaller spec for the .app bundle
setup.py               # py2app config (see Known limitations)
```

## Architecture

- **`tools.py`** —
  - `TOOLS`: the tools that are usually installed, and so are detected
  - `DISCOVER_TOOLS`: popular CLIs the user might want (`brew install X` etc.)
  - `CATEGORIES` / `DISCOVER_CATEGORIES`: section labels
  - Detection runs each `<tool> --version` (or `-v` / `-V`) in a subprocess with 1.5s timeout; bails early if a flag hangs (TUIs)
  - `extract_version()` strips ANSI noise and recovers from "unknown option" / "no such" errors
- **`terminal.py`** — `pty.fork()` to spawn the tool with a pseudo-terminal. A `QThread` reads the PTY master fd via `select()` and emits `data_received`. ANSI codes are parsed into HTML spans. Clean shutdown via `closeEvent`.
- **`main.py`** — Qt window with QSplitter (sidebar | tool list | terminal). Dark theme via stylesheets. Background detection via `QRunnable` + `QThreadPool`.

## How the built-in terminal works

1. User clicks a tool row → `MainWindow._launch(tool)` →
   - If available: `TerminalPane.run_command(command)` → PTY spawn
   - If missing + `tool.install` set: `TerminalPane.run_command(tool.install)` → brew install runs live
   - If missing + no install: status-bar message
2. `pty.fork()` creates a child process with a new pseudo-terminal
3. Child `execvp($SHELL, "-il", "-c", command)` — login shell so PATH/env match
4. Parent reads from PTY master fd in `PTYReader(QThread)`
5. Output decoded UTF-8, rendered with ANSI color spans in QPlainTextEdit
6. Keystrokes forwarded to PTY master fd; arrow keys, Ctrl-C, Ctrl-D, Backspace all work

## Adding a tool

Edit `terminaldeck/tools.py` and append to `TOOLS` (for already-installed) or `DISCOVER_TOOLS` (for "click to install"):

```python
# Already installed
CLITool("my-tool", "My Tool", "my-tool",
        "Short description.",
        "ai-coding", model="Anthropic Claude")

# Discover (with install command)
CLITool("cool-cli", "Cool CLI", "cool",
        "Does cool things.",
        "shell", "—", install="brew install cool-cli")
```

Restart the app — detection picks it up automatically.

## Known limitations

- **The bundle is 97 MB** — PySide6 and the Python runtime ship inside it. That is the trade for "no Python required".
- **`py2app` packaging is broken on Python 3.13** (the `zlib.__file__` issue). The shipped bundle is built with **PyInstaller** instead; `setup.py` is kept for reference only.
- **Tmux-style line buffering** — basic PTY only, no scrollback/search.
- **Discover counts don't auto-update** when tools are installed (Cmd-R refreshes).

## Tested on

- macOS 27.0, Apple Silicon (arm64)
- Python 3.13.10
- PySide6 6.11.2
- ptyprocess 0.7.0

## Licence

MIT — see `LICENSE`.
