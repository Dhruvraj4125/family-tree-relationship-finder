"""Core node classes: LifeEvent, EventTimeline (linked list) and PersonNode (tree node).

Owner: Dhruvraj Gohil (Core Data Structures & Algorithms Lead)
"""
from __future__ import annotations

from typing import Iterator, List, Optional


class LifeEvent:
    """One node of the singly linked list that stores a person's life events."""

    def __init__(self, year: int, kind: str, note: str = "") -> None:
        self.year = year          # e.g. 1990
        self.kind = kind          # e.g. "birth", "marriage", "move"
        self.note = note          # free text
        self.next: Optional[LifeEvent] = None

    def __repr__(self) -> str:
        return f"LifeEvent({self.year}, {self.kind!r}, {self.note!r})"


class EventTimeline:
    """Singly linked list of LifeEvent nodes kept in chronological order."""

    def __init__(self) -> None:
        self.head: Optional[LifeEvent] = None
        self.size = 0

    def add_event(self, event: LifeEvent) -> None:
        """Insert `event` so the list stays sorted by year (O(n)).
        Events with the same year keep the order they were added in."""
        if self.head is None or event.year < self.head.year:
            event.next = self.head
            self.head = event
        else:
            cur = self.head
            while cur.next is not None and cur.next.year <= event.year:
                cur = cur.next
            event.next = cur.next
            cur.next = event
        self.size += 1

    def __iter__(self) -> Iterator[LifeEvent]:
        cur = self.head
        while cur is not None:
            yield cur
            cur = cur.next

    def __len__(self) -> int:
        return self.size

    def events(self) -> List[LifeEvent]:
        """Return all events, oldest first, as a normal Python list."""
        return list(self)


class PersonNode:
    """A person in the family tree.

    The tree uses the left-child / right-sibling form:
      first_child  -> the oldest child
      next_sibling -> the next younger sibling
    so the children of one parent form a linked list.
    """

    def __init__(self, person_id: str, name: str, birth_year: Optional[int] = None) -> None:
        self.id = person_id
        self.name = name
        self.birth_year = birth_year
        self.spouse: Optional[PersonNode] = None
        self.parent: Optional[PersonNode] = None
        self.first_child: Optional[PersonNode] = None
        self.next_sibling: Optional[PersonNode] = None
        self.timeline = EventTimeline()

    # ---- children (linked list) -------------------------------------------
    def add_child(self, child: "PersonNode") -> None:
        """Link `child` under this person, oldest to youngest by birth_year.
        A child with an unknown birth year is added at the end."""
        if child.parent is not None:
            raise ValueError(f"{child.name} already has a parent")
        child.parent = self
        child.next_sibling = None
        prev, cur = None, self.first_child
        while cur is not None and not (
            child.birth_year is not None
            and cur.birth_year is not None
            and child.birth_year < cur.birth_year
        ):
            prev, cur = cur, cur.next_sibling
        child.next_sibling = cur
        if prev is None:
            self.first_child = child
        else:
            prev.next_sibling = child

    def remove_child(self, child: "PersonNode") -> "PersonNode":
        """Unlink `child` (and its whole subtree stays attached to it)."""
        prev, cur = None, self.first_child
        while cur is not None and cur is not child:
            prev, cur = cur, cur.next_sibling
        if cur is None:
            raise ValueError(f"{child.name} is not a child of {self.name}")
        if prev is None:
            self.first_child = cur.next_sibling
        else:
            prev.next_sibling = cur.next_sibling
        child.parent = None
        child.next_sibling = None
        return child

    def children(self) -> List["PersonNode"]:
        """Children as a Python list, oldest first."""
        out, cur = [], self.first_child
        while cur is not None:
            out.append(cur)
            cur = cur.next_sibling
        return out

    # ---- queries -----------------------------------------------------------
    def depth(self) -> int:
        """Number of generations above this person (root has depth 0). O(h)."""
        d, cur = 0, self.parent
        while cur is not None:
            d += 1
            cur = cur.parent
        return d

    def walk(self) -> Iterator["PersonNode"]:
        """Pre-order walk of this person's bloodline subtree (no recursion)."""
        stack = [self]
        while stack:
            node = stack.pop()
            yield node
            stack.extend(reversed(node.children()))

    def __repr__(self) -> str:
        return f"PersonNode({self.id!r}, {self.name!r})"
