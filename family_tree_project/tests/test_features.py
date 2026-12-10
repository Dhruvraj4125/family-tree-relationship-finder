
import unittest
import tempfile
from pathlib import Path

from family_tree.tree import FamilyTree
from family_tree.features import (
    ActionManager,
    generations,
    save_tree,
    load_tree
)


class TestFeatures(unittest.TestCase):

    def setUp(self):
        self.tree = FamilyTree()
        self.tree.add_root("gp", "Grandpa", 1945)
        self.manager = ActionManager(self.tree)

    # Test 1: Adding a person
    def test_add_person(self):
        self.manager.add_person("gp", "mom", "Mom", 1972)

        self.assertIn("mom", self.tree.index)
        self.assertEqual(len(self.manager.undo_stack), 1)

    # Test 2: Undo an addition
    def test_undo_add(self):
        self.manager.add_person("gp", "mom", "Mom", 1972)
        self.manager.undo()

        self.assertNotIn("mom", self.tree.index)
        self.assertEqual(len(self.manager.redo_stack), 1)

    # Test 3: Redo an addition
    def test_redo_add(self):
        self.manager.add_person("gp", "mom", "Mom", 1972)
        self.manager.undo()
        self.manager.redo()

        self.assertIn("mom", self.tree.index)
        self.assertEqual(len(self.manager.redo_stack), 0)

    # Test 4: Removing a person
    def test_remove_person(self):
        self.manager.add_person("gp", "mom", "Mom", 1972)
        self.manager.remove_person("mom")

        self.assertNotIn("mom", self.tree.index)

    # Test 5: Undo a removal
    def test_undo_remove(self):
        self.manager.add_person("gp", "mom", "Mom", 1972)
        self.manager.remove_person("mom")
        self.manager.undo()

        self.assertIn("mom", self.tree.index)

    # Test 6: Redo a removal
    def test_redo_remove(self):
        self.manager.add_person("gp", "mom", "Mom", 1972)
        self.manager.remove_person("mom")
        self.manager.undo()
        self.manager.redo()

        self.assertNotIn("mom", self.tree.index)

    # Test 7: Undo with an empty stack
    def test_empty_undo(self):
        self.assertFalse(self.manager.undo())

    # Test 8: Redo with an empty stack
    def test_empty_redo(self):
        self.assertFalse(self.manager.redo())

    # Test 9: New action clears the redo stack
    def test_clear_redo_stack(self):
        self.manager.add_person("gp", "mom", "Mom", 1972)
        self.manager.undo()

        self.manager.add_person("gp", "uncle", "Uncle", 1970)

        self.assertEqual(len(self.manager.redo_stack), 0)

    # Test 10: Generation view using BFS
    def test_generations(self):
        self.manager.add_person("gp", "uncle", "Uncle", 1970)
        self.manager.add_person("gp", "mom", "Mom", 1972)
        self.manager.add_person("mom", "you", "You", 1998)

        expected = [
            ["gp"],
            ["uncle", "mom"],
            ["you"]
        ]

        self.assertEqual(generations(self.tree), expected)

    # Test 11: Generation view of an empty tree
    def test_empty_generations(self):
        empty_tree = FamilyTree()

        self.assertEqual(generations(empty_tree), [])

    # Test 12: Save and load JSON
    def test_save_load(self):
        self.manager.add_person("gp", "mom", "Mom", 1972)
        self.manager.add_person("mom", "you", "You", 1998)

        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / "test_family.json")

            save_tree(self.tree, path)
            loaded_tree = load_tree(path)

            self.assertEqual(
                generations(self.tree),
                generations(loaded_tree)
            )

            self.assertEqual(
                len(self.tree.index),
                len(loaded_tree.index)
            )

    # Test 13: Preserve life events
    def test_save_load_events(self):
        self.tree.add_event(
            "gp", 2010, "Retirement", "Grandpa retired."
        )

        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / "test_events.json")

            save_tree(self.tree, path)
            loaded_tree = load_tree(path)

            events = list(
                loaded_tree.get("gp").timeline.events()
            )

            self.assertEqual(len(events), 1)
            self.assertEqual(events[0].year, 2010)
            self.assertEqual(events[0].kind, "Retirement")
            self.assertEqual(events[0].note, "Grandpa retired.")

    # Test 14: Preserve spouse relationships
    def test_save_load_spouse(self):
        self.manager.add_person("gp", "mom", "Mom", 1972)
        self.tree.add_spouse("mom", "dad", "Dad", 1971)

        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / "test_spouse.json")

            save_tree(self.tree, path)
            loaded_tree = load_tree(path)

            self.assertEqual(
                loaded_tree.get("mom").spouse.id, "dad"
            )

            self.assertEqual(
                loaded_tree.get("dad").spouse.id, "mom"
            )

    # Test 15: Load the sample family data set
    def test_sample_family(self):
        path = (
            Path(__file__).resolve().parent.parent
            / "sample_family.json"
        )

        loaded_tree = load_tree(str(path))

        self.assertEqual(len(loaded_tree.index), 9)

        expected = [
            ["gp"],
            ["uncle", "mom"],
            ["cuz", "cuz2", "you", "sis"],
            ["kid"]
        ]

        self.assertEqual(generations(loaded_tree), expected)


if __name__ == "__main__":
    unittest.main(verbosity=2)
