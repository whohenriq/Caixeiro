"""
Calcula caminho minimo entre dois nos usando Dijkstra em matriz de adjacencia.
Roda em thread separada para manter a UI responsiva.
"""
from __future__ import annotations

import heapq
import threading
import time
from dataclasses import dataclass, field
from typing import List


@dataclass
class ShortestPathResult:
    success: bool = False
    distance: int = 10**12
    path: List[int] = field(default_factory=list)
    nodes_processed: int = 0
    elapsed_ms: float = 0.0
    message: str = ""


class ShortestPathSolver:
    def __init__(self) -> None:
        self._running = threading.Event()
        self._lock = threading.Lock()
        self._result = ShortestPathResult()
        self._thread: threading.Thread | None = None

    def is_running(self) -> bool:
        return self._running.is_set()

    def get_nodes_processed(self) -> int:
        with self._lock:
            return self._result.nodes_processed

    def get_result(self) -> ShortestPathResult:
        with self._lock:
            return self._result

    def solve(self, matrix: List[List[int]], start_node: int, end_node: int) -> None:
        if self.is_running():
            return
        self._running.set()
        self._thread = threading.Thread(
            target=self._solve_dijkstra,
            args=(matrix, start_node, end_node),
            daemon=True,
        )
        self._thread.start()

    def _solve_dijkstra(self, matrix: List[List[int]], start_node: int, end_node: int) -> None:
        n = len(matrix)
        dist = [10**12] * n
        prev = [-1] * n
        dist[start_node] = 0

        pq: list[tuple[int, int]] = [(0, start_node)]
        nodes_processed = 0

        start_time = time.perf_counter()

        while pq:
            d, u = heapq.heappop(pq)
            if d != dist[u]:
                continue
            nodes_processed += 1
            if u == end_node:
                break
            for v in range(n):
                w = matrix[u][v]
                if w <= 0:
                    continue
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    prev[v] = u
                    heapq.heappush(pq, (nd, v))

        result = ShortestPathResult()
        result.nodes_processed = nodes_processed
        result.elapsed_ms = (time.perf_counter() - start_time) * 1000.0

        if dist[end_node] >= 10**12:
            result.message = "Caminho inexistente."
        else:
            result.success = True
            result.distance = dist[end_node]
            result.path = self._reconstruct_path(prev, end_node)
            result.message = "Calculo concluido."

        with self._lock:
            self._result = result
        self._running.clear()

    def _reconstruct_path(self, prev: List[int], end: int) -> List[int]:
        path: List[int] = []
        cur = end
        while cur != -1:
            path.append(cur)
            cur = prev[cur]
        path.reverse()
        return path
