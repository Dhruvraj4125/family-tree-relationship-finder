import unittest

from demo import sample_family
from family_tree import FamilyTree, LifeEvent, RelationshipFinder


class TestTimeline(unittest.TestCase):
    def test_events_sorted(self):
        t = FamilyTree()
        t.add_root("a", "A")
        t.add_event("a", 2000, "move")
        t.add_event("a", 1990, "birth")
        t.add_event("a", 1995, "school")
        self.assertEqual([e.year for e in t.get("a").timeline.events()], [1990, 1995, 2000])
        self.assertEqual(len(t.get("a").timeline), 3)


class TestTree(unittest.TestCase):
    def setUp(self):
        self.t = sample_family()

    def test_siblings_ordered_by_birth_year(self):
        self.assertEqual([c.id for c in self.t.get("gp").children()], ["uncle", "mom"])

    def test_depth_and_lookup(self):
        self.assertEqual(self.t.get("kid").depth(), 3)
        self.assertIsNone(self.t.find("nobody"))
        with self.assertRaises(KeyError):
            self.t.get("nobody")

    def test_duplicate_id(self):
        with self.assertRaises(ValueError):
            self.t.add_child("gp", "mom", "Other")

    def test_detach_and_attach_roundtrip(self):
        size = len(self.t)
        node = self.t.detach("uncle")
        self.assertNotIn("cuz2", self.t)
        self.assertNotIn("kid", self.t)
        self.t.attach("gp", node)
        self.assertEqual(len(self.t), size)
        self.assertEqual(self.t.relationship_label("you", "cuz2"), "1st cousin")

    def test_detach_clears_outside_spouse_link(self):
        node = self.t.detach("mom")
        self.assertNotIn("dad", self.t)       # married-in spouse removed with her
        self.t.attach("gp", node)
        self.assertIn("dad", self.t)
        self.assertEqual(self.t.get("mom").spouse.id, "dad")

    def test_find_by_name(self):
        self.assertEqual([p.id for p in self.t.find_by_name("mom")], ["mom"])


class TestRelationships(unittest.TestCase):
    def setUp(self):
        self.t = sample_family()

    def check(self, a, b, expected):
        self.assertEqual(self.t.relationship_label(a, b), expected)

    def test_parent_child(self):
        self.check("mom", "you", "parent")
        self.check("you", "mom", "child")

    def test_grandparents(self):
        self.check("gp", "you", "grandparent")
        self.check("gp", "kid", "great-grandparent")
        self.check("kid", "gp", "great-grandchild")

    def test_siblings(self):
        self.check("you", "sis", "sibling")

    def test_aunt_niece(self):
        self.check("uncle", "you", "aunt/uncle")
        self.check("you", "uncle", "niece/nephew")

    def test_cousins(self):
        self.check("you", "cuz2", "1st cousin")
        self.check("you", "kid", "1st cousin once removed")

    def test_spouse_and_same(self):
        self.check("mom", "dad", "spouse")
        self.check("you", "you", "same person")

    def test_no_relation_for_in_law(self):
        self.check("dad", "you", "no blood relation found in this tree")

    def test_lca_and_generations(self):
        a, b = self.t.get("you"), self.t.get("cuz2")
        self.assertEqual(RelationshipFinder.lca(a, b).id, "gp")
        self.assertEqual(RelationshipFinder.generations_below_lca(a, b), (2, 2))

    def test_sentence(self):
        self.assertEqual(self.t.relationship("you", "sis"), "You is Sis's sibling")


if __name__ == "__main__":
    unittest.main()
