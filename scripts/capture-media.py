#!/usr/bin/env python3
"""Capture real screenshots of TerminalDeck for the showcase.

The app is driven offscreen: the window is built, the real widgets are
used, and each state is grabbed with `QWidget.grab()`, which renders the
widget tree itself rather than reading the screen. That means no screen
recording permission is needed, and what comes out is the real interface.

The terminal is given invented output to show. Nothing here reads the
user's files, and the working directory is a temporary one so that no real
path can leak into a frame.
"""

from __future__ import annotations

import os
import sys
import tempfile

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

from PySide6.QtCore import QTimer, QEventLoop  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

WIDTH, HEIGHT = 1440, 900


def wait(ms: int, app: QApplication) -> None:
    """Let the event loop run for a while, so the app can settle."""
    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()


def shot(widget, path: str) -> None:
    pixmap = widget.grab()
    ok = pixmap.save(path, "PNG")
    print(f"  {os.path.basename(path)}: {ok} {pixmap.width()}x{pixmap.height()}")


def main() -> int:
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "docs/media"
    os.makedirs(out_dir, exist_ok=True)

    app = QApplication(sys.argv)
    from terminaldeck.main import MainWindow

    window = MainWindow()
    window.resize(WIDTH, HEIGHT)
    window.show()

    # The tool detection runs in the background; wait for it to finish so
    # the screenshots show the finished list rather than a progress bar.
    wait(9000, app)

    # 1. The whole window, with the tool list detected.
    shot(window, os.path.join(out_dir, "01-main.png"))

    # 2. The filter box with something typed in, so the list narrows.
    window.filter.setText("git")
    wait(700, app)
    shot(window, os.path.join(out_dir, "02-filter.png"))
    window.filter.setText("")
    wait(400, app)

    # 3. A Discover section in the sidebar — the tools you might want.
    #    The rows are the sidebar's own list items, so the real selection
    #    path is used rather than the state being faked.
    sidebar_list = getattr(window.sidebar, "list", None)
    if sidebar_list is not None:
        for row in range(sidebar_list.count()):
            item = sidebar_list.item(row)
            if item is None:
                continue
            text = item.text()
            if text.startswith("── Discover"):
                continue
            # A Discover row: it sits after the separator.
            if "Shell & Productivity" in text:
                sidebar_list.setCurrentRow(row)
                break
        wait(900, app)
        shot(window, os.path.join(out_dir, "03-discover.png"))
    else:
        print("  (no sidebar list)")

    # 4. The built-in terminal, running a command with invented output.
    #    The command prints made-up lines, so nothing real is on screen.
    #    The working directory is a temporary one and the tab is given a
    #    plain name, so no real path can appear in the tab title either.
    demo_dir = tempfile.mkdtemp(prefix="td-demo-")
    script = os.path.join(demo_dir, "demo.sh")
    with open(script, "w", encoding="utf-8") as handle:
        handle.write(
            "#!/bin/sh\n"
            "echo 'building the thing...'\n"
            "sleep 0.3\n"
            "echo '  [1/4] resolving dependencies'\n"
            "sleep 0.3\n"
            "echo '  [2/4] compiling 42 modules'\n"
            "sleep 0.3\n"
            "echo '  [3/4] running 118 tests'\n"
            "sleep 0.3\n"
            "echo '  [4/4] packaging'\n"
            "sleep 0.2\n"
            "echo 'done - 118 passed, 0 failed in 3.2s'\n"
        )
    os.chmod(script, 0o755)

    term = window.terminal.new_tab(name="build")
    wait(400, app)
    # Clear the pane first: a login shell prints its own start-up lines,
    # which are not part of what is being shown here.
    term.clear()
    wait(200, app)
    term.run(script, demo_dir)
    wait(3200, app)
    shot(window, os.path.join(out_dir, "04-terminal.png"))

    # 5. The preferences dialog, which is a real dialog with real settings.
    #    It is opened with exec(), which runs its own event loop, so the
    #    grab is scheduled before it is opened and fires inside that loop.
    from PySide6.QtWidgets import QDialog

    def grab_prefs() -> None:
        for widget in QApplication.topLevelWidgets():
            if isinstance(widget, QDialog) and widget.isVisible():
                shot(widget, os.path.join(out_dir, "05-preferences.png"))
                widget.accept()
                return
        print("  (preferences dialog not found)")

    QTimer.singleShot(1500, grab_prefs)
    window._show_preferences()
    wait(400, app)

    print(f"wrote screenshots to {out_dir}")
    return 0


def capture_animation(out_dir: str) -> int:
    """Capture the terminal filling with output, frame by frame.

    The frames are the real window being re-grabbed while the real
    command runs, so the animation shows the terminal as it fills.
    """
    frames_dir = os.path.join(out_dir, "frames")
    os.makedirs(frames_dir, exist_ok=True)
    for old in os.listdir(frames_dir):
        if old.endswith(".png"):
            os.unlink(os.path.join(frames_dir, old))

    app = QApplication(sys.argv)
    from terminaldeck.main import MainWindow

    window = MainWindow()
    window.resize(WIDTH, HEIGHT)
    window.show()
    wait(8000, app)

    demo_dir = tempfile.mkdtemp(prefix="td-demo-")
    script = os.path.join(demo_dir, "demo.sh")
    with open(script, "w", encoding="utf-8") as handle:
        handle.write(
            "#!/bin/sh\n"
            "echo 'building the thing...'\n"
            "sleep 0.35\n"
            "echo '  [1/4] resolving dependencies'\n"
            "sleep 0.35\n"
            "echo '  [2/4] compiling 42 modules'\n"
            "sleep 0.35\n"
            "echo '  [3/4] running 118 tests'\n"
            "sleep 0.35\n"
            "echo '  [4/4] packaging'\n"
            "sleep 0.35\n"
            "echo 'done - 118 passed, 0 failed in 3.2s'\n"
            "sleep 0.6\n"
        )
    os.chmod(script, 0o755)

    term = window.terminal.new_tab(name="build")
    wait(400, app)
    term.clear()
    wait(200, app)

    index = 0
    # A timer grabs the window every 120ms while the command runs.
    timer = None
    def grab() -> None:
        nonlocal index
        window.grab().save(os.path.join(frames_dir, f"frame{index:04d}.png"), "PNG")
        index += 1

    timer = QTimer()
    timer.timeout.connect(grab)
    timer.start(120)
    term.run(script, demo_dir)
    wait(4500, app)
    timer.stop()

    print(f"wrote {index} frames to {frames_dir}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--animation":
        raise SystemExit(capture_animation(sys.argv[2] if len(sys.argv) > 2 else "docs/media"))
    raise SystemExit(main())
