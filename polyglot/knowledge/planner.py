"""Select a real translation path and expose coverage gaps instead of guessing."""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Iterable


@dataclass(frozen=True)
class TranslationPlan:
    source: str
    target: str
    status: str
    route: tuple[str, ...]
    adapter: str | None
    explanation: str
    needs_review: bool = False

    def to_dict(self) -> dict:
        result = asdict(self)
        result["route"] = list(self.route)
        return result


class TranslationPlanner:
    """Adapter-aware router.

    Each adapter declares the languages it really supports. The planner prefers
    one-hop direct translation; multi-hop routes are considered only when every
    edge is an explicitly registered pair. It never invents a pivot translation.
    """

    def __init__(self, adapters: Iterable[dict]):
        self.adapters = list(adapters)

    def plan(self, source: str, target: str) -> TranslationPlan:
        src = source.lower().split("-")[0]
        tgt = target.lower().split("-")[0]
        if src == tgt:
            return TranslationPlan(src, tgt, "identity", (src,), None, "Source and target are the same language.")
        direct = [a for a in self.adapters if src in a.get("languages", []) and tgt in a.get("languages", [])]
        if direct:
            selected = sorted(direct, key=lambda a: a.get("priority", 100))[0]
            return TranslationPlan(src, tgt, "ready", (src, tgt), selected["id"], "A configured native language engine supports this pair.")

        graph: dict[str, list[tuple[str, str, int]]] = {}
        for adapter in self.adapters:
            for edge in adapter.get("pairs", []):
                if len(edge) != 2:
                    continue
                a, b = edge
                graph.setdefault(a, []).append((b, adapter["id"], adapter.get("priority", 100)))
        queue: list[tuple[str, tuple[str, ...], tuple[str, ...], int]] = [(src, (src,), (), 0)]
        visited = {src}
        while queue:
            node, route, adapter_ids, priority = queue.pop(0)
            for nxt, adapter_id, edge_priority in sorted(graph.get(node, []), key=lambda edge: edge[2]):
                if nxt in visited:
                    continue
                next_route = route + (nxt,)
                next_adapters = adapter_ids + (adapter_id,)
                if nxt == tgt:
                    return TranslationPlan(src, tgt, "ready_via_pivot", next_route, "+".join(next_adapters), "Every hop in this pivot route is explicitly configured.", True)
                visited.add(nxt)
                queue.append((nxt, next_route, next_adapters, priority + edge_priority))
        return TranslationPlan(src, tgt, "unsupported", (src, tgt), None,
                              "No configured language engine covers this pair. Add a validated rule route or complete the target language pack.", True)
