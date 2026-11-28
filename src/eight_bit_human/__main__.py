from __future__ import annotations

import sys


def main() -> int:
    try:
        from .app import main as run_app
    except ModuleNotFoundError as e:
        if e.name == "textual" or (e.name and e.name.startswith("textual.")):
            print(
                "Missing dependency: textual\n\n"
                "Install dependencies and run with:\n"
                "  python -m pip install -e .\n"
                "  8-bit-human\n\n"
                "Or for local dev:\n"
                "  python -m pip install textual\n"
                "  PYTHONPATH=src python3 -m eight_bit_human",
                file=sys.stderr,
            )
            return 1
        raise
    return run_app()


if __name__ == "__main__":
    raise SystemExit(main())
