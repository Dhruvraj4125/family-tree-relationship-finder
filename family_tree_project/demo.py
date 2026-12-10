"""Run:  python demo.py   - builds a sample family and prints some relationships."""
from family_tree import FamilyTree


def sample_family() -> FamilyTree:
    t = FamilyTree()
    t.add_root("gp", "Grandpa", 1940)
    t.add_child("gp", "mom", "Mom", 1968)
    t.add_child("gp", "uncle", "Uncle", 1965)
    t.add_child("mom", "you", "You", 1995)
    t.add_child("mom", "sis", "Sis", 1998)
    t.add_child("uncle", "cuz", "Cuz", 1992)
    t.add_child("uncle", "cuz2", "Cuz2", 1996)
    t.add_child("cuz2", "kid", "Kid", 2022)
    t.add_spouse("mom", "dad", "Dad", 1966)
    t.add_event("you", 1995, "birth", "Born in Altoona")
    t.add_event("you", 2023, "graduation", "Finished college")
    return t


if __name__ == "__main__":
    tree = sample_family()
    for a, b in [("you", "sis"), ("you", "cuz2"), ("mom", "you"), ("gp", "kid"),
                 ("you", "kid"), ("uncle", "you"), ("mom", "dad")]:
        print(tree.relationship(a, b))
    print("People in tree:", [p.name for p in tree.walk()])

    from family_tree.gui import run_gui
    run_gui(tree)
