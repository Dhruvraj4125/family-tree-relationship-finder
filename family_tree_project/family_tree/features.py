
"""TEAMMATE 2 - plug your code in here (Features, Persistence & Testing Lead).

Everything below is a stub with the exact signature the rest of the project
expects. Replace each `raise NotImplementedError` with your implementation.
You only need the public FamilyTree methods (see README.md):
    tree.add_child / tree.add_spouse / tree.detach / tree.attach / tree.walk ...
"""
from __future__ import annotations

from collections import deque
import json
from typing import List

from .tree import FamilyTree


class Action:
    """One undoable edit. Suggested fields: kind ("add" | "remove"),
    node (PersonNode), parent_id (str | None)."""

    def __init__(self, kind: str, node, parent_id) -> None:
        self.kind = kind
        self.node = node
        self.parent_id = parent_id

    def undo(self, tree: FamilyTree) -> None:
        """Hint: undo an "add" with tree.detach(node.id);
        undo a "remove" with tree.attach(parent_id, node)."""
        if self.kind == "add":
            self.node = tree.detach(self.node.id)
        elif self.kind == "remove":
            tree.attach(self.parent_id, self.node)

    def redo(self, tree: FamilyTree) -> None:
        if self.kind == "add":
            tree.attach(self.parent_id, self.node)
        elif self.kind == "remove":
            self.node = tree.detach(self.node.id)


class ActionManager:
    """Undo/redo with two stacks (use Python lists as stacks)."""

    def __init__(self, tree: FamilyTree) -> None:
        self.tree = tree
        self.undo_stack: List[Action] = []
        self.redo_stack: List[Action] = []

    def add_person(self, parent_id, person_id, name, birth_year=None):
        """Call tree.add_child(...), then push an Action on the undo stack."""
        if parent_id is None:
            node = self.tree.add_root(person_id, name, birth_year)
        else:
            node = self.tree.add_child(parent_id, person_id, name, birth_year)
        self.undo_stack.append(Action('add', node, parent_id))
        self.redo_stack.clear()
        return node

    def remove_person(self, person_id):
        """Call tree.detach(person_id), remember its parent id, push an Action."""
        node = self.tree.get(person_id)
        parent_id = node.parent.id if node.parent else None
        node = self.tree.detach(person_id)
        action = Action("remove", node, parent_id)
        self.undo_stack.append(action)
        self.redo_stack.clear()
        return node

    def undo(self) -> bool:
        if not self.undo_stack:
            return False
        self.undo_stack[-1].undo(self.tree)
        self.redo_stack.append(self.undo_stack.pop())
        return True

    def redo(self) -> bool:
        if not self.redo_stack:
            return False
        self.redo_stack[-1].redo(self.tree)
        self.undo_stack.append(self.redo_stack.pop())
        return True


def generations(tree: FamilyTree) -> List[List[str]]:
    """Level-by-level view using a queue (collections.deque).
    Example result: [["gp"], ["mom", "uncle"], ["you", "sis", "cuz"]]
    Hint: for each person, use person.children()."""
    if tree.root is None:
        return []
    queue = deque([tree.root])
    result = []
    while queue:
        level = []
        for _ in range(len(queue)):
            person = queue.popleft()
            level.append(person.id)
            queue.extend(person.children())
        result.append(level)
    return result


def save_tree(tree: FamilyTree, path: str) -> None:
    """Write the tree to a JSON file.
    Hint: for p in tree.index.values() save id, name, birth_year,
    parent id, spouse id and p.timeline.events()."""
    people = []
    for p in tree.index.values():
        people.append(dict(id=p.id, name=p.name, birth_year=p.birth_year,
                           parent_id=p.parent.id if p.parent else None,
                           spouse_id=p.spouse.id if p.spouse else None,
                           events=[dict(year=e.year, kind=e.kind, note=e.note)
                                   for e in p.timeline.events()]))
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(dict(root_id=tree.root.id if tree.root else None, people=people), f, indent=4)


def load_tree(path: str) -> FamilyTree:
    """Rebuild a FamilyTree from a JSON file made by save_tree().
    Hint: use tree.add_root / add_child / add_spouse / add_event."""
    with open(path, encoding='utf-8') as f:
        data = json.load(f)
    records = {p['id']: p for p in data['people']}
    if len(records) != len(data['people']):
        raise ValueError('Duplicate person ID')
    tree = FamilyTree()
    root = data['root_id']
    if root is None:
        if records:
            raise ValueError('Missing root')
        return tree
    r = records[root]
    if r['parent_id'] is not None:
        raise ValueError('Root has a parent')
    tree.add_root(root, r['name'], r['birth_year'])
    children = {}
    for p in records.values():
        if p['parent_id'] is not None:
            children.setdefault(p['parent_id'], []).append(p)
        s = p['spouse_id']
        if s is not None and (s == p['id'] or s not in records or records[s]['spouse_id'] != p['id']):
            raise ValueError('Invalid spouse link')
    queue = deque([root])
    while queue:
        parent = queue.popleft()
        for p in children.get(parent, []):
            tree.add_child(parent, p['id'], p['name'], p['birth_year'])
            queue.append(p['id'])
    for p in records.values():
        if p['id'] not in tree:
            if p['parent_id'] is not None or p['spouse_id'] not in tree:
                raise ValueError('Disconnected person')
            tree.add_spouse(p['spouse_id'], p['id'], p['name'], p['birth_year'])
    for p in records.values():
        s = p['spouse_id']
        if s is not None and tree.get(p['id']).spouse is None:
            tree.set_spouse(p['id'], s)
        for e in p['events']:
            tree.add_event(p['id'], e['year'], e['kind'], e['note'])
    return tree