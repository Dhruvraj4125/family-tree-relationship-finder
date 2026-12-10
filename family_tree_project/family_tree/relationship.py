"""RelationshipFinder: Lowest Common Ancestor (LCA) and relationship labels.

Owner: Dhruvraj Gohil
"""
from __future__ import annotations

from typing import Optional

from .models import PersonNode


def _ordinal(n: int) -> str:
    if 10 <= n % 100 <= 20:
        suffix = "th"
    else:
        suffix = {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def _ancestor_name(n: int) -> str:
    return "parent" if n == 1 else "great-" * (n - 2) + "grandparent"


def _descendant_name(n: int) -> str:
    return "child" if n == 1 else "great-" * (n - 2) + "grandchild"


class RelationshipFinder:
    """All methods are static, so you can call them without creating an object."""

    @staticmethod
    def depth(node: PersonNode) -> int:
        return node.depth()

    @staticmethod
    def lca(a: PersonNode, b: PersonNode) -> Optional[PersonNode]:
        """Lowest common ancestor of a and b (a person counts as their own
        ancestor). Returns None if they are not in the same bloodline tree.
        Time O(h), where h is the height of the tree."""
        da, db = a.depth(), b.depth()
        while da > db:
            a, da = a.parent, da - 1
        while db > da:
            b, db = b.parent, db - 1
        while a is not b:
            if a.parent is None or b.parent is None:
                return None
            a, b = a.parent, b.parent
        return a

    @staticmethod
    def generations_below_lca(a: PersonNode, b: PersonNode):
        """Return (dA, dB): how many generations each person is below the LCA,
        or None if there is no common ancestor."""
        anc = RelationshipFinder.lca(a, b)
        if anc is None:
            return None
        base = anc.depth()
        return a.depth() - base, b.depth() - base

    @staticmethod
    def label(a: PersonNode, b: PersonNode) -> str:
        """What `a` is to `b`, e.g. "parent", "sibling", "1st cousin once removed"."""
        if a is b:
            return "same person"
        if a.spouse is b:
            return "spouse"
        gens = RelationshipFinder.generations_below_lca(a, b)
        if gens is None:
            return "no blood relation found in this tree"
        da, db = gens
        if da == 0:
            return _ancestor_name(db)          # a is an ancestor of b
        if db == 0:
            return _descendant_name(da)        # a is a descendant of b
        if da == 1 and db == 1:
            return "sibling"
        if da == 1:                            # a is an aunt/uncle of b
            return "great-" * (db - 2) + "aunt/uncle"
        if db == 1:                            # a is a niece/nephew of b
            return "great-" * (da - 2) + "niece/nephew"
        degree = min(da, db) - 1
        removed = abs(da - db)
        text = f"{_ordinal(degree)} cousin"
        if removed == 1:
            text += " once removed"
        elif removed == 2:
            text += " twice removed"
        elif removed > 2:
            text += f" {removed} times removed"
        return text

    @staticmethod
    def describe(a: PersonNode, b: PersonNode) -> str:
        """Human-readable sentence for the GUI."""
        label = RelationshipFinder.label(a, b)
        if label == "same person":
            return f"{a.name} and {b.name} are the same person"
        if label.startswith("no blood relation"):
            return f"No blood relation found between {a.name} and {b.name}"
        return f"{a.name} is {b.name}'s {label}"
