# Family Tree & Relationship Finder

Data Structures final project (CMPSC 462). Python 3.9+, no extra packages
(the GUI uses Tkinter, which ships with Python).

## Project layout
```
family_tree/
  models.py        LifeEvent, EventTimeline (linked list), PersonNode (tree node)   <- Dhruvraj (done)
  tree.py          FamilyTree: tree + hash-map index, add/detach/attach              <- Dhruvraj (done)
  relationship.py  RelationshipFinder: LCA + relationship labels                     <- Dhruvraj (done)
  features.py      undo/redo (stacks), generation view (queue), JSON save/load       <- Teammate 2 (done)
  gui.py           Tkinter GUI: run_gui(tree)                                        <- Teammate 1 (done)
demo.py            sample family + example output
tests/test_core.py unit tests for the core
tests/test_features.py unit tests for undo/redo, generations and save/load
sample_family.json  demo family used by the tests and for Load in the GUI
```
Run the demo: `python demo.py`   Run the tests: `python -m unittest discover -s tests -t .`

## Core API cheat sheet
```python
from family_tree import FamilyTree
t = FamilyTree()
t.add_root("gp", "Grandpa", 1940)                 # id, name, birth_year (optional)
t.add_child("gp", "mom", "Mom", 1968)             # parent_id, id, name, birth_year
t.add_spouse("mom", "dad", "Dad", 1966)           # married-in spouse (not a tree node)
t.add_event("mom", 1990, "marriage", "Wed Dad")   # goes into her linked-list timeline

t.get("mom")                  # PersonNode, O(1); KeyError if unknown
t.find("mom")                 # PersonNode or None
t.find_by_name("Mom")         # list of PersonNode
t.walk()                      # iterator over the bloodline tree (pre-order)
p.children()                  # list, oldest first      p.depth()  # generation level
p.spouse                      # PersonNode or None      p.timeline.events()  # list of LifeEvent

t.relationship("you", "cuz2")        # "You is Cuz2's 1st cousin"   (for the GUI label)
t.relationship_label("you", "kid")   # "1st cousin once removed"

node = t.detach("uncle")      # remove person + descendants; returns the subtree
t.attach("gp", node)          # put it back (use this for UNDO of a remove)
```
Notes: person ids must be unique strings. `detach` also removes married-in spouses of
the removed people, and `attach` restores them.

## Plugging in your part
* **Teammate 1 (GUI):** implement `run_gui(tree)` in `family_tree/gui.py`.
  Draw with `tree.walk()` + `person.depth()`; show answers with `tree.relationship(a, b)`.
* **Teammate 2 (features):** fill in the stubs in `family_tree/features.py`
  (`ActionManager`, `generations`, `save_tree`, `load_tree`). Undo an add with
  `tree.detach(id)`; undo a remove with `tree.attach(parent_id, node)`.
* Please do not change function names/signatures in `models.py`, `tree.py` or
  `relationship.py` without telling Dhruvraj - ask for what you need instead.

## Git workflow
1. `git checkout -b feature/<your-part>`   2. commit small and often
3. open a pull request to `main`; one teammate reviews it   4. merge, then `git pull`


## Feature implementation

* `family_tree/features.py` now implements the feature API. Use `ActionManager(tree)` for tracked add/remove operations. `generations(tree)` returns lists of bloodline IDs, excluding married-in spouses. `save_tree(tree, path)` saves data; `load_tree(path)` returns a new tree, so create a new ActionManager after loading. `sample_family.json` contains the existing demo family including its spouse and life events. The Tkinter GUI (`family_tree/gui.py`) is complete: run `python demo.py` to open it with the sample family.