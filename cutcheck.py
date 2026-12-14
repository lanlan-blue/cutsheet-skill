"""Run the same CutSheet validator as the standalone skill."""

from skills.cutsheet.scripts.cutcheck import main, validate

__all__ = ["main", "validate"]

if __name__ == "__main__":
    raise SystemExit(main())
