from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import List

from graph_renderer import GraphRenderer
from dijkstra import ShortestPathResult, ShortestPathSolver
from matrices import matrix5, matrix18
from tsp_solver import TspSolver, TspResult


def format_number(n: int) -> str:
    return f"{n:,}".replace(",", ".")


class App:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Caixeiro Viajante - Python")

        self.solver = TspSolver()
        self.shortest_solver = ShortestPathSolver()
        self.renderer = GraphRenderer()

        self.current_matrix: List[List[int]] = matrix18
        self.calculation_requested = False
        self._last_mode = "tsp"

        self._init_style()
        self._build_ui()
        self._load_graph(self.current_matrix)
        self._poll_solver()

    def _init_style(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")

        bg = "#f6f7fb"
        fg = "#1f2933"
        accent = "#0a84ff"
        muted = "#5f6b7a"
        self.root.configure(background=bg)

        base_font = ("Segoe UI", 10)
        style.configure(
            "TFrame",
            background=bg,
        )
        style.configure(
            "Card.TFrame",
            background="white",
            borderwidth=1,
            relief="solid",
        )
        style.configure(
            "TLabel",
            background=bg,
            foreground=fg,
            font=base_font,
        )
        style.configure(
            "Muted.TLabel",
            background=bg,
            foreground=muted,
            font=base_font,
        )
        style.configure(
            "Accent.TLabel",
            background=bg,
            foreground=accent,
            font=base_font,
        )
        style.configure(
            "TRadiobutton",
            background=bg,
            foreground=fg,
            font=base_font,
        )
        style.configure(
            "TCombobox",
            fieldbackground="white",
            background="white",
            foreground=fg,
            padding=4,
            font=base_font,
        )
        style.configure(
            "Accent.TButton",
            background=accent,
            foreground="white",
            font=("Segoe UI", 10, "bold"),
            padding=(12, 6),
            borderwidth=0,
        )
        style.map("Accent.TButton", background=[("active", "#0069d9")])

    def _build_ui(self) -> None:
        wrapper = ttk.Frame(self.root, padding=16)
        wrapper.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        control_frame = ttk.Frame(wrapper, padding=14, style="Card.TFrame")
        control_frame.pack(side=tk.TOP, fill=tk.X)

        # Grafos
        ttk.Label(control_frame, text="Grafo:").pack(side=tk.LEFT)
        self.graph_var = tk.IntVar(value=1)
        ttk.Radiobutton(
            control_frame, text="5 nos", variable=self.graph_var, value=0, command=self._on_graph_change
        ).pack(side=tk.LEFT, padx=(5, 0))
        ttk.Radiobutton(
            control_frame, text="18 nos", variable=self.graph_var, value=1, command=self._on_graph_change
        ).pack(side=tk.LEFT, padx=(5, 15))

        # Nos
        self.start_var = tk.IntVar(value=1)
        self.end_var = tk.IntVar(value=len(self.current_matrix))

        ttk.Label(control_frame, text="No Inicial:").pack(side=tk.LEFT)
        self.start_combo = ttk.Combobox(control_frame, width=5, textvariable=self.start_var, state="readonly")
        self.start_combo.pack(side=tk.LEFT, padx=(5, 10))

        ttk.Label(control_frame, text="No Final:").pack(side=tk.LEFT)
        self.end_combo = ttk.Combobox(control_frame, width=5, textvariable=self.end_var, state="readonly")
        self.end_combo.pack(side=tk.LEFT, padx=(5, 15))

        ttk.Label(control_frame, text="Modo:").pack(side=tk.LEFT, padx=(0, 5))
        self.mode_var = tk.StringVar(value="tsp")
        ttk.Radiobutton(control_frame, text="TSP", variable=self.mode_var, value="tsp").pack(side=tk.LEFT)
        ttk.Radiobutton(
            control_frame, text="Caminho minimo", variable=self.mode_var, value="shortest"
        ).pack(side=tk.LEFT, padx=(5, 15))

        self.run_button = ttk.Button(
            control_frame,
            text="Calcular Melhor Caminho",
            command=self._on_run,
            style="Accent.TButton",
        )
        self.run_button.pack(side=tk.LEFT)

        # Status
        status_frame = ttk.Frame(wrapper, padding=(0, 10, 0, 0))
        status_frame.pack(side=tk.TOP, fill=tk.X)
        self.status_var = tk.StringVar(value="Pronto para calcular.")
        self.result_var = tk.StringVar(value="")
        ttk.Label(status_frame, textvariable=self.status_var, style="Accent.TLabel").pack(anchor="w")
        ttk.Label(status_frame, textvariable=self.result_var, wraplength=900, style="Muted.TLabel").pack(anchor="w")

        # Canvas
        self.canvas = tk.Canvas(wrapper, width=1000, height=700, bg="#f9fafc", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        self.canvas.bind("<Configure>", self._on_canvas_resize)

        self._refresh_node_choices()

    # Eventos -------------------------------------------------------------
    def _on_graph_change(self) -> None:
        self.current_matrix = matrix5 if self.graph_var.get() == 0 else matrix18
        self.start_var.set(1)
        self.end_var.set(len(self.current_matrix))
        self._refresh_node_choices()
        self._load_graph(self.current_matrix)
        self.renderer.set_highlight_path([])
        self.renderer.draw(self.canvas)
        self.status_var.set("Pronto para calcular.")
        self.result_var.set("")

    def _on_run(self) -> None:
        mode = self.mode_var.get()
        if mode == "tsp" and self.solver.is_running():
            return
        if mode == "shortest" and self.shortest_solver.is_running():
            return
        start_idx = max(1, min(self.start_var.get(), len(self.current_matrix))) - 1
        end_idx = max(1, min(self.end_var.get(), len(self.current_matrix))) - 1
        self.start_var.set(start_idx + 1)
        self.end_var.set(end_idx + 1)

        self._last_mode = mode
        self.calculation_requested = True
        self.status_var.set("Calculando...")
        self.result_var.set("")
        self.renderer.set_highlight_path([])
        self.renderer.draw(self.canvas)

        self.run_button.state(["disabled"])
        self.start_combo.state(["disabled"])
        self.end_combo.state(["disabled"])

        if mode == "tsp":
            self.solver.solve(self.current_matrix, start_idx, end_idx)
        else:
            self.shortest_solver.solve(self.current_matrix, start_idx, end_idx)

    def _on_canvas_resize(self, event: tk.Event) -> None:
        # Recalcula posicoes quando o canvas muda de tamanho
        self.renderer.load_graph(self.current_matrix, event.width, event.height)
        self.renderer.draw(self.canvas)

    # Utilidades ----------------------------------------------------------
    def _refresh_node_choices(self) -> None:
        nodes = [i + 1 for i in range(len(self.current_matrix))]
        values = [str(n) for n in nodes]
        self.start_combo["values"] = values
        self.end_combo["values"] = values

    def _load_graph(self, matrix: List[List[int]]) -> None:
        width = int(self.canvas.winfo_width() or 1000)
        height = int(self.canvas.winfo_height() or 700)
        self.renderer.load_graph(matrix, width, height)
        self.renderer.draw(self.canvas)

    def _poll_solver(self) -> None:
        if self.solver.is_running():
            perms = self.solver.get_permutations_checked()
            self.status_var.set(f"Calculando... {format_number(perms)} permutacoes")
        elif self.shortest_solver.is_running():
            nodes = self.shortest_solver.get_nodes_processed()
            self.status_var.set(f"Calculando... explorando {format_number(nodes)} nos")
        elif self.calculation_requested:
            self.calculation_requested = False
            if self._last_mode == "tsp":
                result = self.solver.get_result()
                self._handle_tsp_result(result)
            else:
                result = self.shortest_solver.get_result()
                self._handle_shortest_result(result)
            self.run_button.state(["!disabled"])
            self.start_combo.state(["!disabled"])
            self.end_combo.state(["!disabled"])
        self.root.after(150, self._poll_solver)

    def _handle_tsp_result(self, result: TspResult) -> None:
        if result.success:
            path_text = " -> ".join(str(n + 1) for n in result.best_path)
            self.status_var.set(
                f"Concluido em {result.elapsed_ms/1000:.2f}s"
            )
            self.result_var.set(
                f"Melhor Caminho: {path_text} | Distancia: {result.best_distance} | Permutacoes: {format_number(result.permutations_checked)}"
            )
            self.renderer.set_highlight_path(result.best_path)
        else:
            self.status_var.set("Erro: " + result.message)
            self.result_var.set("")
        self.renderer.draw(self.canvas)

    def _handle_shortest_result(self, result: ShortestPathResult) -> None:
        if result.success:
            path_text = " -> ".join(str(n + 1) for n in result.path)
            self.status_var.set(f"Concluido em {result.elapsed_ms/1000:.2f}s")
            self.result_var.set(
                f"Caminho minimo: {path_text} | Distancia: {result.distance} | Nos explorados: {format_number(result.nodes_processed)}"
            )
            self.renderer.set_highlight_path(result.path)
        else:
            self.status_var.set("Erro: " + result.message)
            self.result_var.set("")
        self.renderer.draw(self.canvas)


if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()
