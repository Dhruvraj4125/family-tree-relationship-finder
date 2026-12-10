"""FamilyTree: the main class your GUI and features talk to.

Owner: Dhruvraj Gohil
"""
from __future__ import annotations

from typing import Dict, Iterator, List, Optional

from .models import LifeEvent, PersonNode
from .relationship import RelationshipFinder


class FamilyTree:
    """Bloodline tree (n-ary, left-child / right-sibling) + hash-map index.

    * `root`  - the oldest known ancestor.
    * `index` - dict mapping person id -> PersonNode (O(1) lookup).
      It also holds "married-in" spouses, who are not part of the bloodline tree
      (they have no parent), so spouses never turn the tree into a graph.
    """

    def __init__(self) -> None:
        self.root: Optional[PersonNode] = None
        self.index: Dict[str, PersonNode] = {}

    # ---- building ----------------------------------------------------------
    def _new_node(self, person_id: str, name: str, birth_year: Optional[int]) -> PersonNode:
        if person_id in self.index:
            raise ValueError(f"id {person_id!r} already exists")
        node = PersonNode(person_id, name, birth_year)
        self.index[person_id] = node
        return node

    def add_root(self, person_id: str, name: str, birth_year: Optional[int] = None) -> PersonNode:
        if self.root is not None:
            raise ValueError("the tree already has a root")
        self.root = self._new_node(person_id, name, birth_year)
        return self.root

    def add_child(self, parent_id: str, person_id: str, name: str,
                  birth_year: Optional[int] = None) -> PersonNode:
        parent = self.get(parent_id)
        node = self._new_node(person_id, name, birth_year)
        parent.add_child(node)
        return node

    def add_spouse(self, person_id: str, spouse_id: str, name: str,
                   birth_year: Optional[int] = None) -> PersonNode:
        """Add a married-in spouse (stored as a reference, not as a tree node)."""
        person = self.get(person_id)
        if person.spouse is not None:
            raise ValueError(f"{person.name} already has a spouse")
        spouse = self._new_node(spouse_id, name, birth_year)
        person.spouse, spouse.spouse = spouse, person
        return spouse

    def set_spouse(self, a_id: str, b_id: str) -> None:
        """Link two people who are both already in the tree."""
        a, b = self.get(a_id), self.get(b_id)
        if a.spouse is not None or b.spouse is not None:
            raise ValueError("one of them already has a spouse")
        a.spouse, b.spouse = b, a

    def add_event(self, person_id: str, year: int, kind: str, note: str = "") -> LifeEvent:
        event = LifeEvent(year, kind, note)
        self.get(person_id).timeline.add_event(event)
        return event

    # ---- lookup ------------------------------------------------------------
    def get(self, person_id: str) -> PersonNode:
        """O(1). Raises KeyError if the id is unknown."""
        try:
            return self.index[person_id]
        except KeyError:
            raise KeyError(f"no person with id {person_id!r}") from None

    def find(self, person_id: str) -> Optional[PersonNode]:
        return self.index.get(person_id)

    def find_by_name(self, name: str) -> List[PersonNode]:
        """Case-insensitive name search. O(n)."""
        key = name.strip().lower()
        return [p for p in self.index.values() if p.name.lower() == key]

    def __contains__(self, person_id: str) -> bool:
        return person_id in self.index

    def __len__(self) -> int:
        return len(self.index)

    # ---- traversal ---------------------------------------------------------
    def walk(self) -> Iterator[PersonNode]:
        """Pre-order walk of the bloodline tree (spouses not included)."""
        if self.root is not None:
            yield from self.root.walk()

    def people(self) -> List[PersonNode]:
        return list(self.walk())

    # ---- removing / re-attaching (used by undo/redo) -----------------------
    def _collect(self, node: PersonNode) -> List[PersonNode]:
        """Subtree of `node` plus the married-in spouses of everyone in it."""
        nodes = list(node.walk())
        seen = {id(n) for n in nodes}
        for n in list(nodes):
            s = n.spouse
            if s is not None and s.parent is None and s is not self.root and id(s) not in seen:
                nodes.append(s)
                seen.add(id(s))
        return nodes

    def detach(self, person_id: str) -> PersonNode:
        """Remove a person AND all their descendants from the tree.
        Returns the removed PersonNode so it can be re-attached later (undo)."""
        node = self.get(person_id)
        if node is not self.root and node.parent is None:
            raise ValueError("this person is a married-in spouse; use remove_spouse()")
        if node is self.root:
            self.root = None
        else:
            node.parent.remove_child(node)
        nodes = self._collect(node)
        removed = {id(n) for n in nodes}
        for n in nodes:
            del self.index[n.id]
            if n.spouse is not None and id(n.spouse) not in removed:
                n.spouse.spouse = None     # spouse stays in the tree, link cleared
                n.spouse = None
        return node

    remove = detach  # friendlier name for the GUI

    def attach(self, parent_id: Optional[str], node: PersonNode) -> None:
        """Put a detached subtree back. parent_id=None re-attaches it as the root."""
        parent = self.get(parent_id) if parent_id is not None else None
        nodes = self._collect(node)
        for n in nodes:
            if n.id in self.index:
                raise ValueError(f"id {n.id!r} already exists")
        if parent is None:
            if self.root is not None:
                raise ValueError("the tree already has a root")
            self.root = node
        else:
            parent.add_child(node)
        for n in nodes:
            self.index[n.id] = n

    def remove_spouse(self, person_id: str) -> PersonNode:
        """Remove a married-in spouse."""
        spouse = self.get(person_id)
        if spouse.parent is not None or spouse is self.root or spouse.spouse is None:
            raise ValueError("not a married-in spouse")
        spouse.spouse.spouse = None
        spouse.spouse = None
        del self.index[person_id]
        return spouse

    # ---- relationships -----------------------------------------------------
    def relationship(self, a_id: str, b_id: str) -> str:
        """Sentence such as "You is Cuz2's 1st cousin"."""
        return RelationshipFinder.describe(self.get(a_id), self.get(b_id))

    def relationship_label(self, a_id: str, b_id: str) -> str:
        """Just the label, e.g. "1st cousin once removed"."""
        return RelationshipFinder.label(self.get(a_id), self.get(b_id))
