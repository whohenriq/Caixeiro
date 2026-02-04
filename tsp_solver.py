"""
Solver do problema do Caixeiro Viajante (versao Python).
Implementa busca em profundidade com backtracking para encontrar
um caminho Hamiltoniano de custo minimo entre dois nos.
"""
from __future__ import annotations

import threading
import time
from dataclasses import dataclass, field
from typing import List


@dataclass
class TspResult:
    success: bool = False
    best_distance: int = 10**12
    best_path: List[int] = field(default_factory=list)
    permutations_checked: int = 0
    elapsed_ms: float = 0.0
    message: str = ""


class TspSolver:
    def __init__(self) -> None:
        self._running = threading.Event()
        self._lock = threading.Lock()
        self._result = TspResult()
        self._thread: threading.Thread | None = None

    def is_running(self) -> bool:
        return self._running.is_set()

    def get_permutations_checked(self) -> int:
        with self._lock:
            return self._result.permutations_checked

    def get_result(self) -> TspResult:
        with self._lock:
            return self._result

    def solve(self, matrix: List[List[int]], start_node: int, end_node: int) -> None:
        if self.is_running():
            return
        self._running.set()
        self._thread = threading.Thread(
            target=self._solve_bruteforce,
            args=(matrix, start_node, end_node),
            daemon=True,
        )
        self._thread.start()

    def _solve_bruteforce(self, matrix: List[List[int]], start_node: int, end_node: int) -> None:
        n = len(matrix)
        visited = [False] * n
        visited[start_node] = True
        path = [start_node]

        local_result = TspResult(best_distance=10**12)
        start_time = time.perf_counter()

        self._dfs(
            matrix=matrix,
            current=start_node,
            end=end_node,
            current_cost=0,
            visited=visited,
            path=path,
            count=1,
            local_result=local_result,
        )

        local_result.elapsed_ms = (time.perf_counter() - start_time) * 1000.0
        if local_result.success:
            local_result.message = "Calculo concluido."
        else:
            local_result.message = "Nenhum caminho valido encontrado."

        with self._lock:
            self._result = local_result
        self._running.clear()

    def _dfs(
        self,
        matrix: List[List[int]],
        current: int,
        end: int,
        current_cost: int,
        visited: List[bool],
        path: List[int],
        count: int,
        local_result: TspResult,
    ) -> None:
        n = len(matrix)

        # Poda simples: se ja estamos piores que o melhor, pare
        if current_cost >= local_result.best_distance:
            return

        if count == n:
            if current != end:
                return
            local_result.permutations_checked += 1
            if current_cost < local_result.best_distance:
                local_result.best_distance = current_cost
                local_result.best_path = list(path)
                local_result.success = True
            return

        for nxt in range(n):
            if visited[nxt]:
                continue
            dist = matrix[current][nxt]
            if dist <= 0:
                continue

            visited[nxt] = True
            path.append(nxt)
            self._dfs(
                matrix=matrix,
                current=nxt,
                end=end,
                current_cost=current_cost + dist,
                visited=visited,
                path=path,
                count=count + 1,
                local_result=local_result,
            )
            path.pop()
            visited[nxt] = False
