"""Tkinter GUI for the Family Tree & Relationship Finder.

Main functions:
    draw_tree()          -> display the family tree by generation
    find_relationship()  -> find relationships between two members
    add_person()         -> add a new family member
    remove_person()      -> remove a member and their descendants
    undo()               -> undo the last operation
    redo()               -> redo the last undone operation
    save()               -> save the family tree to a JSON file
    load()               -> load the family tree from a JSON file
    show_generations()   -> display members by generation
    update_people()      -> update the member selection lists
    on_mousewheel()      -> scroll through the family tree

The GUI also validates birth years and uses ActionManager
to support undo and redo operations.
"""

from __future__ import annotations

from .tree import FamilyTree
import tkinter as tk
from tkinter import ttk, simpledialog, messagebox
from .features import ActionManager, generations, save_tree, load_tree
from tkinter import filedialog
from datetime import date

def run_gui(tree: FamilyTree) -> None:
    manager = ActionManager(tree)
    root = tk.Tk()
    root.title("Family Tree & Relationship Finder")
    root.geometry("1200x700")

    title = tk.Label(root, text="Family Tree & Relationship Finder",
                     font=("Arial", 20))
    title.pack(pady=15)

    main_frame = tk.Frame(root)
    main_frame.pack(fill="both", expand=True, padx=15, pady=10)

    sidebar = tk.Frame(main_frame, width=180, bg="#e4e7eb")
    sidebar.pack(side="left", fill="y", padx=(0, 15))
    sidebar.pack_propagate(False)

    content_frame = tk.Frame(main_frame)
    content_frame.pack(side="left", fill="both", expand=True)

    canvas = tk.Canvas(content_frame, width=950, height=450, bg="white")
    canvas.pack(pady=10)

    def on_mousewheel(event):
        canvas.yview_scroll(int(-event.delta / 120), "units")
    canvas.bind("<MouseWheel>", on_mousewheel)

    def draw_tree():
        canvas.delete("all")

        levels = {}
        positions = {}

        for person in tree.walk():
            depth = person.depth()
            levels.setdefault(depth, []).append(person)

        for depth, people in levels.items():
            spacing = 950 / (len(people) + 1)

            for i, person in enumerate(people):
                x = spacing * (i + 1)
                y = 50 + depth * 100
                positions[person.id] = (x, y)

        for person in tree.walk():
            x, y = positions[person.id]

            if person.parent:
                px, py = positions[person.parent.id]
                canvas.create_line(px, py + 20, x, y - 20)

        for person in tree.walk():
            x, y = positions[person.id]

            canvas.create_rectangle(
                x - 55, y - 20, x + 55, y + 20,
                fill="lightblue", outline="black"
            )
            canvas.create_text(x, y, text=person.name)
            tree_height = max(450, len(levels) * 100 + 30)
            canvas.configure(scrollregion=(0, 0, 950, tree_height))

    draw_tree()

    relationship_frame = tk.Frame(content_frame)
    relationship_frame.pack(pady=10)

    tk.Label(relationship_frame, text="Person 1:").grid(row=0, column=0)
    tk.Label(relationship_frame, text="Person 2:").grid(row=0, column=2)

    people = list(tree.index.keys())

    person1 = tk.StringVar(value=people[0])
    person2 = tk.StringVar(value=people[1])

    combo1 = ttk.Combobox(relationship_frame, textvariable=person1,
                          values=people, state="readonly", width=12)
    combo1.grid(row=0, column=1)

    combo2 = ttk.Combobox(relationship_frame, textvariable=person2,
                          values=people, state="readonly", width=12)
    combo2.grid(row=0, column=3)

    result = tk.Label(content_frame, text="", font=("Arial", 14))
    result.pack(pady=10)

    def find_relationship():
        answer = tree.relationship(person1.get(), person2.get())
        result.config(text=answer)

    tk.Button(relationship_frame, text="Find Relationship",
              command=find_relationship).grid(row=0, column=4, padx=10)

    def update_people():
        people = list(tree.index.keys())
        combo1.config(values=people)
        combo2.config(values=people)

        if person1.get() not in people:
            person1.set(people[0] if people else "")

        if person2.get() not in people:
            person2.set(people[0] if people else "")

        result.config(text="")

    def add_person():
        parent_id = simpledialog.askstring("Add Person", "Enter parent ID:")
        if not parent_id:
            return

        person_id = simpledialog.askstring("Add Person", "Enter new person ID:")
        if not person_id:
            return

        name = simpledialog.askstring("Add Person", "Enter name:")
        if not name:
            return

        birth_year = simpledialog.askinteger(
            "Add Person",
            "Enter birth year:",
            minvalue=1,
            maxvalue=date.today().year
        )

        if birth_year is None:
            return

        parent = tree.find(parent_id)

        if parent is None:
            messagebox.showerror("Error", "Parent ID not found.")
            return

        if parent.birth_year is not None:
            if birth_year <= parent.birth_year:
                messagebox.showerror(
                    "Error",
                    "The child must be younger than the parent."
                )
                return

        try:
            manager.add_person(parent_id, person_id, name, birth_year)
            draw_tree()
            update_people()
            messagebox.showinfo("Success", "Person added successfully.")
        except (KeyError, ValueError) as e:
            messagebox.showerror("Error", str(e))

    def remove_person():
        person_id = simpledialog.askstring(
            "Remove Person", "Enter person ID:"
        )

        if not person_id:
            return

        confirm = messagebox.askyesno(
            "Confirm", "Remove this person and their descendants?"
        )

        if confirm:
            try:
                manager.remove_person(person_id)
                draw_tree()
                update_people()
                messagebox.showinfo("Success", "Person removed successfully.")
            except (KeyError, ValueError) as e:
                messagebox.showerror("Error", str(e))

    def undo():
        if manager.undo():
            draw_tree()
            update_people()
        else:
            messagebox.showinfo("Undo", "Nothing to undo.")

    def redo():
        if manager.redo():
            draw_tree()
            update_people()
        else:
            messagebox.showinfo("Redo", "Nothing to redo.")

    def save():
        path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json")]
        )

        if path:
            try:
                save_tree(tree, path)
                messagebox.showinfo("Success", "Family tree saved.")
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def load():
        nonlocal tree, manager

        path = filedialog.askopenfilename(
            filetypes=[("JSON Files", "*.json")]
        )

        if path:
            try:
                tree = load_tree(path)
                manager = ActionManager(tree)
                draw_tree()
                update_people()
                messagebox.showinfo("Success", "Family tree loaded.")
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def show_generations():
        levels = generations(tree)
        text = ""

        for i, level in enumerate(levels):
            names = [tree.get(pid).name for pid in level]
            text += f"Generation {i + 1}: "
            text += ", ".join(names) + "\n\n"

        messagebox.showinfo("Generation View", text or "Empty tree.")


    # File
    tk.Label(sidebar, text="File", font=("Arial", 12, "bold"),
             bg="#e4e7eb").pack(anchor="w", padx=15, pady=10)

    ttk.Button(sidebar, text="Save", command=save).pack(
        fill="x", padx=15, pady=4)

    ttk.Button(sidebar, text="Load", command=load).pack(
        fill="x", padx=15, pady=4)

    ttk.Separator(sidebar).pack(fill="x", padx=15, pady=15)

    # Edit Family
    tk.Label(sidebar, text="Edit Family", font=("Arial", 12, "bold"),
             bg="#e4e7eb").pack(anchor="w", padx=15, pady=5)

    ttk.Button(sidebar, text="Add Person", command=add_person).pack(
        fill="x", padx=15, pady=4)

    ttk.Button(sidebar, text="Remove Person", command=remove_person).pack(
        fill="x", padx=15, pady=4)

    ttk.Button(sidebar, text="Undo", command=undo).pack(
        fill="x", padx=15, pady=4)

    ttk.Button(sidebar, text="Redo", command=redo).pack(
        fill="x", padx=15, pady=4)

    ttk.Separator(sidebar).pack(fill="x", padx=15, pady=15)

    # View
    tk.Label(sidebar, text="View", font=("Arial", 12, "bold"),
             bg="#e4e7eb").pack(anchor="w", padx=15, pady=5)

    ttk.Button(sidebar, text="Generation View",
               command=show_generations).pack(
        fill="x", padx=15, pady=4)

    root.mainloop()