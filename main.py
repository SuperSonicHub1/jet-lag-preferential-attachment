from functools import lru_cache, cached_property
import random
from dataclasses import dataclass
from collections import defaultdict
from typing import Literal


def parse_graph() -> dict[str, list[str]]:
    graph = defaultdict(list)
    with open("contiguous-usa.dat") as f:
        for line in f:
            l, r = line.strip().split(" ", 1)
            graph[l].append(r)
            graph[r].append(l)
    return graph


type Player = Literal[0] | Literal[1]


@dataclass(frozen=True)
class Summary:
    claims: tuple[int, int]
    winner: Player


class Game:
    graph: dict[str, list[str]]
    claims: dict[Player, list[str]]
    flop: list[str]
    rounds: int

    def __init__(self, rounds: int) -> None:
        self.graph = parse_graph()
        self.claims = defaultdict(list)
        self.flop = []
        self.rounds = 0

    def start(self) -> None:
        # Populate the flop
        self.flop = random.sample(sorted(self.graph), 5)

    def take_turn(self, player: Player) -> None:
        # Pick a state that connects to other states while maximizing degree
        def key(node: str) -> tuple[bool, int]:
            adjacent = any(self._adjacent(node, claim) for claim in self.claims[player])
            degree = self._degree(node)
            return (adjacent, degree)

        # Make claim
        pick = sorted(self.flop, key=key, reverse=True)[0]
        self.claims[player].append(pick)
        self.flop.remove(pick)

        # Add new state to flop
        if len(self.claims[0]) + len(self.claims[1]) + len(self.flop) < len(self.graph):
            new = random.choice(
                seq=sorted(
                    self._node_set
                    - set(self.claims[0])
                    - set(self.claims[1])
                    - set(self.flop)
                )
            )
            self.flop.append(new)

    def play(self) -> None:
        self.start()
        player = 0
        while len(self.claims[0]) + len(self.claims[1]) < len(self.graph):
            self.take_turn(player)
            player = (player + 1) % 2
        assert set(self.claims[0] + self.claims[1]) == self._node_set

    @cached_property
    def summary(self) -> Summary:
        claims_0 = len(self.claims[0])
        claims_1 = len(self.claims[1])
        return Summary(
            (claims_0, claims_1), int(claims_1 >= claims_0)  # ty:ignore[invalid-argument-type]
        )

    @lru_cache
    def _degree(self, node: str) -> int:
        return len(self.graph[node])

    def _adjacent(self, node_u: str, node_v: str) -> int:
        if node_u <= node_v:
            return self._adj_cache(node_u, node_v)
        else:
            return self._adj_cache(node_v, node_u)

    @lru_cache
    def _adj_cache(self, node_u: str, node_v: str) -> int:
        return node_u in self.graph[node_v]

    @cached_property
    def _node_set(self) -> set[str]:
        return set(self.graph)


game = Game(10)
game.play()
print(game.summary, game.claims)
