"""
Matrix Operations Tool - GUI Version
--------------------------------------
A Tkinter desktop app for Addition, Subtraction, Multiplication, Transpose,
and Determinant of matrices, with results shown in a dedicated result panel.

Run:  python3 matrix_tool_gui.py
Requires: numpy (pip install numpy)
"""

import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np


class MatrixGrid(ttk.Frame):
    """A labeled frame containing an editable grid of Entry widgets for one matrix."""

    def __init__(self, parent, title, rows=2, cols=2):
        super().__init__(parent, padding=8)
        self.title = title
        self.rows = rows
        self.cols = cols
        self.entries = []

        self.label = ttk.Label(self, text=title, font=("Segoe UI", 11, "bold"))
        self.label.grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 6))

        # Dimension controls
        dim_frame = ttk.Frame(self)
        dim_frame.grid(row=1, column=0, columnspan=4, sticky="w", pady=(0, 6))

        ttk.Label(dim_frame, text="Rows:").pack(side="left")
        self.rows_var = tk.IntVar(value=rows)
        ttk.Spinbox(dim_frame, from_=1, to=8, width=4, textvariable=self.rows_var,
                    command=self.rebuild_grid).pack(side="left", padx=(2, 10))

        ttk.Label(dim_frame, text="Cols:").pack(side="left")
        self.cols_var = tk.IntVar(value=cols)
        ttk.Spinbox(dim_frame, from_=1, to=8, width=4, textvariable=self.cols_var,
                    command=self.rebuild_grid).pack(side="left", padx=(2, 10))

        ttk.Button(dim_frame, text="Apply Size", command=self.rebuild_grid).pack(side="left")

        self.grid_frame = ttk.Frame(self)
        self.grid_frame.grid(row=2, column=0, columnspan=4, sticky="w")

        self.rebuild_grid()

    def rebuild_grid(self):
        for widget in self.grid_frame.winfo_children():
            widget.destroy()

        self.rows = self.rows_var.get()
        self.cols = self.cols_var.get()
        self.entries = []

        for r in range(self.rows):
            row_entries = []
            for c in range(self.cols):
                e = ttk.Entry(self.grid_frame, width=6, justify="center")
                e.insert(0, "0")
                e.grid(row=r, column=c, padx=3, pady=3)
                row_entries.append(e)
            self.entries.append(row_entries)

    def get_matrix(self):
        data = []
        for r in range(self.rows):
            row_vals = []
            for c in range(self.cols):
                raw = self.entries[r][c].get().strip()
                if raw == "":
                    raise ValueError(f"{self.title}: empty cell at row {r+1}, col {c+1}")
                try:
                    row_vals.append(float(raw))
                except ValueError:
                    raise ValueError(
                        f"{self.title}: invalid number '{raw}' at row {r+1}, col {c+1}"
                    )
            data.append(row_vals)
        return np.array(data)


class MatrixApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Matrix Operations Tool")
        self.geometry("950x600")
        self.minsize(850, 550)

        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        self._build_layout()

    # ---------- Layout ----------

    def _build_layout(self):
        header = ttk.Label(
            self, text="Matrix Operations Tool", font=("Segoe UI", 16, "bold")
        )
        header.pack(pady=(12, 4))

        main = ttk.Frame(self)
        main.pack(fill="both", expand=True, padx=12, pady=8)

        # Left: inputs   |   Right: results
        left = ttk.Frame(main)
        left.pack(side="left", fill="y", padx=(0, 12))

        right = ttk.Frame(main)
        right.pack(side="left", fill="both", expand=True)

        # ---- Matrix input panels ----
        self.matrix_a = MatrixGrid(left, "Matrix A")
        self.matrix_a.pack(fill="x", pady=(0, 8))

        self.matrix_b = MatrixGrid(left, "Matrix B")
        self.matrix_b.pack(fill="x", pady=(0, 8))

        # ---- Operation buttons ----
        btn_frame = ttk.LabelFrame(left, text="Operations", padding=10)
        btn_frame.pack(fill="x", pady=(8, 0))

        ops = [
            ("A + B", self.op_add),
            ("A - B", self.op_subtract),
            ("A x B", self.op_multiply),
            ("Transpose A", self.op_transpose_a),
            ("Transpose B", self.op_transpose_b),
            ("Determinant A", self.op_det_a),
            ("Determinant B", self.op_det_b),
        ]
        for i, (label, cmd) in enumerate(ops):
            ttk.Button(btn_frame, text=label, command=cmd).grid(
                row=i // 2, column=i % 2, sticky="ew", padx=4, pady=4
            )
        btn_frame.columnconfigure(0, weight=1)
        btn_frame.columnconfigure(1, weight=1)

        ttk.Button(left, text="Clear Results", command=self.clear_results).pack(
            fill="x", pady=(10, 0)
        )

        # ---- Separate Result Panel (right side) ----
        result_frame = ttk.LabelFrame(right, text="Result Panel", padding=10)
        result_frame.pack(fill="both", expand=True)

        self.result_text = tk.Text(
            result_frame, font=("Consolas", 12), wrap="none",
            bg="#f7f7f7", relief="flat", state="disabled"
        )
        self.result_text.pack(fill="both", expand=True, side="left")

        scrollbar = ttk.Scrollbar(result_frame, command=self.result_text.yview)
        scrollbar.pack(side="right", fill="y")
        self.result_text.configure(yscrollcommand=scrollbar.set)

    # ---------- Result display helpers ----------

    def clear_results(self):
        self.result_text.configure(state="normal")
        self.result_text.delete("1.0", tk.END)
        self.result_text.configure(state="disabled")

    def show_result(self, title, matrix_or_value):
        self.result_text.configure(state="normal")
        self.result_text.insert(tk.END, "=" * 40 + "\n")
        self.result_text.insert(tk.END, f"{title}\n")
        self.result_text.insert(tk.END, "=" * 40 + "\n")

        if isinstance(matrix_or_value, np.ndarray):
            for row in matrix_or_value:
                formatted = "  ".join(f"{val:8.3f}" for val in row)
                self.result_text.insert(tk.END, f"[ {formatted} ]\n")
        else:
            self.result_text.insert(tk.END, f"{matrix_or_value:.4f}\n")

        self.result_text.insert(tk.END, "\n")
        self.result_text.configure(state="disabled")
        self.result_text.see(tk.END)

    # ---------- Operation handlers ----------

    def op_add(self):
        self._binary_op("Addition (A + B)", lambda a, b: self._shape_check_add_sub(a, b, "+"))

    def op_subtract(self):
        self._binary_op("Subtraction (A - B)", lambda a, b: self._shape_check_add_sub(a, b, "-"))

    def op_multiply(self):
        self._binary_op("Multiplication (A x B)", self._shape_check_multiply)

    def _binary_op(self, title, func):
        try:
            a = self.matrix_a.get_matrix()
            b = self.matrix_b.get_matrix()
            result = func(a, b)
            self.show_result(title, result)
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def _shape_check_add_sub(self, a, b, op):
        if a.shape != b.shape:
            raise ValueError(
                f"Matrices must have the same dimensions for "
                f"{'addition' if op == '+' else 'subtraction'} "
                f"(A is {a.shape}, B is {b.shape})."
            )
        return a + b if op == "+" else a - b

    def _shape_check_multiply(self, a, b):
        if a.shape[1] != b.shape[0]:
            raise ValueError(
                f"Cannot multiply {a.shape} matrix with {b.shape} matrix "
                f"(columns of A must equal rows of B)."
            )
        return a @ b

    def op_transpose_a(self):
        try:
            a = self.matrix_a.get_matrix()
            self.show_result("Transpose of A", a.T)
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def op_transpose_b(self):
        try:
            b = self.matrix_b.get_matrix()
            self.show_result("Transpose of B", b.T)
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def op_det_a(self):
        self._determinant(self.matrix_a, "A")

    def op_det_b(self):
        self._determinant(self.matrix_b, "B")

    def _determinant(self, grid, label):
        try:
            m = grid.get_matrix()
            if m.shape[0] != m.shape[1]:
                raise ValueError(f"Determinant requires a square matrix (Matrix {label} is {m.shape}).")
            det = np.linalg.det(m)
            self.show_result(f"Determinant of {label}", det)
        except ValueError as e:
            messagebox.showerror("Error", str(e))


if __name__ == "__main__":
    app = MatrixApp()
    app.mainloop()