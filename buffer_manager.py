from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from typing import Deque, List


@dataclass
class EventBuffer:
    """Keep recent keyboard events in memory before writing them to disk."""

    max_items: int = 200
    _items: Deque[str] = field(default_factory=deque, init=False)

    def add(self, event_text: str) -> None:
        stamped = f"{datetime.now().isoformat(timespec='seconds')} | {event_text}"
        self._items.append(stamped)
        while len(self._items) > self.max_items:
            self._items.popleft()

    def snapshot(self) -> List[str]:
        return list(self._items)

    def clear(self) -> None:
        self._items.clear()

    def __len__(self) -> int:
        return len(self._items)

