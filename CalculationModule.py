# -*- coding: utf-8 -*-
"""
Created on Thu Feb 19 10:08:13 2026
@author: Rosie
"""
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from collections import deque
import json
import os

dev = False
HISTORY_FILE = "anvil_history.json"

class AnvilProcess:
    def __init__(self, initial, final, ruleset):
        self.initial = initial
        self.final = final
        self.ruleset = ruleset
        self.operations = {
            "HARD_HIT": -9,
            "MEDIUM_HIT": -6,
            "LIGHT_HIT": -3,
            "DRAW": -15,
            "SHRINK": +16,
            "UPSET": +13,
            "PUNCH": +2,
            "BEND": +7
        }

    def generateSequence(self):
        current = self.initial
        target = self.final
        for op in self.ruleset:
            target -= self.operations[op]

        queue = deque([(current, [])])
        visited = {current}

        while queue:
            value, path = queue.popleft()

            if value == target:
                path.append(self.ruleset)
                flat = [x for item in path for x in (item if isinstance(item, list) else [item])]
                return flat, target

            for op, dif in self.operations.items():
                next_val = value + dif
                if next_val < 0 or next_val > 146:
                    continue
                if next_val not in visited:
                    visited.add(next_val)
                    queue.append((next_val, path + [op]))

        return [], target


def compress_steps(steps):
    if not steps:
        return []
    compressed = []
    current_op = steps[0]
    count = 1
    for op in steps[1:]:
        if op == current_op:
            count += 1
        else:
            compressed.append(f"{current_op} x{count}" if count > 1 else current_op)
            current_op = op
            count = 1
    compressed.append(f"{current_op} x{count}" if count > 1 else current_op)
    return compressed


def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r") as f:
            return json.load(f)
    return {}


def save_history(history):
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=2)


class App(tk.Tk):
    OPERATIONS = ["HARD_HIT", "MEDIUM_HIT", "LIGHT_HIT", "DRAW", "SHRINK", "UPSET", "PUNCH", "BEND"]

    def __init__(self):
        super().__init__()
        self.title("aR's TFG Anvil v2")
        self.geometry("790x300")
        
        #self.attributes("-topmost", True)

        self.history = load_history()

        hist_frame = tk.Frame(self)
        hist_frame.pack(pady=(10, 0), fill="x", padx=10)

        tk.Label(hist_frame, text="Saved:").pack(side="left")

        self.history_var = tk.StringVar()
        self.history_combo = ttk.Combobox(
            hist_frame,
            textvariable=self.history_var,
            values=list(self.history.keys()),
            state="readonly",
            width=28
        )
        self.history_combo.pack(side="left", padx=6)

        tk.Button(hist_frame, text="Load", command=self.load_entry).pack(side="left", padx=2)
        tk.Button(hist_frame, text="Save Current", command=self.save_entry).pack(side="left", padx=2)
        tk.Button(hist_frame, text="Delete", command=self.delete_entry).pack(side="left", padx=2)

        tk.Label(self, text="Choose The Rules (up to 3):").pack(pady=(10, 0))

        frame = tk.Frame(self)
        frame.pack(pady=4)

        self.ruleset_vars = []
        for i in range(3):
            self.ruleset_vars.append(tk.StringVar())

        for col, idx in enumerate([2, 1, 0]):
            tk.Label(frame, text=f"Rule {idx + 1}").grid(row=0, column=col, padx=10)
            combo = ttk.Combobox(
                frame,
                textvariable=self.ruleset_vars[idx],
                values=["(none)"] + self.OPERATIONS,
                state="readonly",
                width=16
            )
            combo.current(0)
            combo.grid(row=1, column=col, padx=10)

        tk.Label(self, text="What's the target value? (0–146)").pack(pady=(10, 0))
        self.final_var = tk.StringVar()
        self.final_entry = tk.Entry(self, textvariable=self.final_var, width=22)
        self.final_entry.insert(0, "105")
        self.final_entry.pack(pady=5)

        tk.Button(self, text="Generate Sequence", command=self.run).pack(pady=6)

        self.output = tk.Text(self, height=6, state="disabled")
        self.output.pack(pady=5, fill="x", padx=10)



    def save_entry(self):
        ruleset = [v.get() for v in self.ruleset_vars if v.get() != "(none)"]
        if not ruleset:
            messagebox.showerror("Error", "Please select at least one rule before saving.")
            return
        try:
            final = int(self.final_var.get())
            if not (0 <= final <= 146):
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Target value must be a whole number between 0 and 146.")
            return

        name = simpledialog.askstring(
            "Save Entry",
            "Enter a name for this configuration:",
            initialvalue="Double Bronze Ingot"
        )
        if not name:
            return
        if name in self.history:
            if not messagebox.askyesno("Overwrite?", f'"{name}" already exists. Overwrite?'):
                return

        self.history[name] = {
            "ruleset": [v.get() for v in self.ruleset_vars],
            "final": self.final_var.get()
        }
        save_history(self.history)
        self.history_combo["values"] = list(self.history.keys())
        self.history_var.set(name)
        messagebox.showinfo("Saved", f'"{name}" saved successfully.')

    def load_entry(self):
        name = self.history_var.get()
        if not name:
            messagebox.showerror("Error", "Please select an entry to load.")
            return

        entry = self.history[name]
        slots = entry["ruleset"]

        for i, var in enumerate(self.ruleset_vars):
            var.set(slots[i] if i < len(slots) else "(none)")

        self.final_var.set(entry["final"])
        self.run()

    def delete_entry(self):
        name = self.history_var.get()
        if not name:
            messagebox.showerror("Error", "Please select an entry to delete.")
            return
        if not messagebox.askyesno("Delete?", f'Delete "{name}"?'):
            return

        del self.history[name]
        save_history(self.history)
        self.history_combo["values"] = list(self.history.keys())
        self.history_var.set("")
        
    def run(self):
        ruleset = [v.get() for v in self.ruleset_vars if v.get() != "(none)"]

        if not ruleset:
            messagebox.showerror("Error", "Please select at least one rule.")
            return

        try:
            final = int(self.final_var.get())
            if not (0 <= final <= 146):
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Target value must be a whole number between 0 and 146.")
            return

        process = AnvilProcess(initial=0, final=final, ruleset=ruleset)
        result, target = process.generateSequence()

        if not result:
            messagebox.showinfo("No Result", "No sequence found for these settings.")
            return

        compressed = compress_steps(result)
        steps_str = " | ".join(compressed)
        output_text = f"Steps:  {steps_str}\n"

        if dev:
            values_str = " | ".join(str(process.operations.get(s, "?")) for s in result)
            output_text += f"Values: {values_str}\n"
            output_text += f"Target: {target}  |  Final: {process.final}"

        self.output.config(state="normal")
        self.output.delete("1.0", tk.END)
        self.output.insert(tk.END, output_text)
        self.output.config(state="disabled")


if __name__ == "__main__":
    App().mainloop()
