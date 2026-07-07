"""
Jeremy OS — application entry point.

Run with:
    python main.py

Or, once packaged:
    JeremyOS.exe
"""

from __future__ import annotations

import logging
import sys
import traceback

from app.bootstrap import bootstrap


def main() -> int:
    """Bootstrap the application, then launch the CustomTkinter main window."""
    try:
        bootstrap()
    except Exception:
        logging.getLogger("jeremy_os.bootstrap").exception("Fatal error during startup")
        traceback.print_exc()
        return 1

    from app.views.main_window import MainWindow

    app = MainWindow()
    app.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
