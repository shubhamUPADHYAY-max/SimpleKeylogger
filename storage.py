from __future__ import annotations

from pathlib import Path
from typing import Iterable


class LogStorage:
    """Persist monitored events to a plain text file."""

    def __init__(self, path: str | Path = "keyboard_events.log") -> None:
        self.path = Path(path)

    def append_lines(self, lines: Iterable[str]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as handle:
            for line in lines:
                handle.write(line.rstrip("\n") + "\n")

    def read_all(self) -> str:
        if not self.path.exists():
            return ""
        return self.path.read_text(encoding="utf-8")

    def clear(self) -> None:
        self.path.write_text("", encoding="utf-8")

