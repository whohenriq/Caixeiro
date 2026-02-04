"""
Responsavel por desenhar o grafo em um Canvas do Tkinter.
Reutiliza os layouts fixos usados na versao C++ para os grafos de 5 e 18 nos.
"""
from __future__ import annotations

from typing import Dict, List, Tuple
import math
import tkinter as tk


class GraphRenderer:
    def __init__(self) -> None:
        self._matrix: List[List[int]] | None = None
        self._edges: List[Tuple[int, int, int]] = []
        self._positions: Dict[int, tuple[float, float]] = {}
        self._highlight: List[int] = []

    def load_graph(self, matrix: List[List[int]], width: int, height: int) -> None:
        self._matrix = matrix
        self._highlight = []
        self._build_edges()
        self._calculate_positions(width, height)

    def set_highlight_path(self, path: List[int]) -> None:
        self._highlight = path

    def draw(self, canvas: tk.Canvas) -> None:
        if not self._matrix or not self._positions:
            return
        canvas.delete("all")

        # Arestas
        for i, j, w in self._edges:
            x1, y1 = self._positions[i]
            x2, y2 = self._positions[j]
            canvas.create_line(x1, y1, x2, y2, fill="#b0b0b0")
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            canvas.create_rectangle(mx - 10, my - 8, mx + 10, my + 8, fill="white", outline="")
            canvas.create_text(mx, my, text=str(w), fill="blue", font=("Arial", 10, "bold"))

        # Caminho destacado
        if len(self._highlight) > 1:
            coords = []
            for node in self._highlight:
                coords.extend(self._positions[node])
            canvas.create_line(*coords, fill="#007bff", width=3, smooth=False)

        # Nos
        radius = 20
        for node, (x, y) in self._positions.items():
            canvas.create_oval(
                x - radius,
                y - radius,
                x + radius,
                y + radius,
                fill="#d32f2f",
                outline="#800000",
                width=2,
            )
            canvas.create_text(x, y, text=str(node + 1), fill="white", font=("Arial", 14, "bold"))

    # Internos -------------------------------------------------------------
    def _build_edges(self) -> None:
        if not self._matrix:
            return
        self._edges.clear()
        n = len(self._matrix)
        for i in range(n):
            for j in range(i + 1, n):
                w = self._matrix[i][j]
                if w > 0:
                    self._edges.append((i, j, w))

    def _calculate_positions(self, width: int, height: int) -> None:
        if not self._matrix:
            return
        n = len(self._matrix)
        self._positions.clear()

        if n == 5:
            self._positions[0] = (width * 0.5, height * 0.2)
            self._positions[1] = (width * 0.2, height * 0.4)
            self._positions[2] = (width * 0.8, height * 0.4)
            self._positions[3] = (width * 0.3, height * 0.8)
            self._positions[4] = (width * 0.7, height * 0.8)
            return

        if n == 18:
            p = 80.0
            w = width - (p * 2)
            h = height - (p * 2)
            self._positions[0] = (p + w * 0.05, h * 0.50)
            self._positions[1] = (p + w * 0.20, h * 0.15)
            self._positions[2] = (p + w * 0.35, h * 0.05)
            self._positions[3] = (p + w * 0.50, h * 0.15)
            self._positions[4] = (p + w * 0.70, h * 0.20)
            self._positions[5] = (p + w * 0.80, h * 0.10)
            self._positions[6] = (p + w * 0.95, h * 0.10)
            self._positions[7] = (p + w * 0.25, h * 0.40)
            self._positions[8] = (p + w * 0.45, h * 0.35)
            self._positions[9] = (p + w * 0.60, h * 0.40)
            self._positions[10] = (p + w * 0.85, h * 0.35)
            self._positions[11] = (p + w * 0.15, h * 0.80)
            self._positions[12] = (p + w * 0.35, h * 0.70)
            self._positions[13] = (p + w * 0.55, h * 0.65)
            self._positions[14] = (p + w * 0.75, h * 0.75)
            self._positions[15] = (p + w * 0.45, h * 0.95)
            self._positions[16] = (p + w * 0.70, h * 0.90)
            self._positions[17] = (p + w * 0.90, h * 0.85)
            return

        # Fallback: distribui em circulo
        cx, cy = width / 2, height / 2
        radius = min(width, height) * 0.35
        for i in range(n):
            ang = (2 * math.pi * i) / n
            self._positions[i] = (
                cx + radius * math.cos(ang),
                cy + radius * math.sin(ang),
            )
