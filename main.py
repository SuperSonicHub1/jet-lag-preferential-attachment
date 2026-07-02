"""
TODO:
- Incorporate distance and cost.
- "Render" the game so we can see preferential attachment in action.
"""

from tkinter import NO

from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache, cached_property
import random
from typing import Literal

from tqdm import tqdm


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
    winner: Player | None


class Game:
    graph: dict[str, list[str]]
    claims: dict[Player, list[str]]
    flop: list[str]
    rounds: int

    def __init__(self, rounds: int) -> None:
        self.graph = parse_graph()
        self.claims = defaultdict(list)
        self.flop = []
        assert 0 <= rounds <= len(self.graph)
        self.rounds = rounds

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
        for _ in range(self.rounds):
            self.take_turn(player)
            player = (player + 1) % 2

    @cached_property
    def summary(self) -> Summary:
        claims_0 = self.count_largest_component(0)
        claims_1 = self.count_largest_component(1)
        return Summary(
            (claims_0, claims_1),
            (
                int(claims_1 > claims_0)
                if claims_0 != claims_1
                else None  # ty:ignore[invalid-argument-type]
            ),
        )

    def count_largest_component(self, player: Player) -> int:
        seen = set()
        # Searching for the largest component in the subgraph induced by self.claims[player]
        largest = 0
        claims_mut = list(self.claims[player])
        while len(claims_mut) > 0:
            # Explore the connected component of the node off the claims stack w/ DFS
            count = 0
            stack = [claims_mut.pop()]
            while len(stack) > 0:
                current = stack.pop()
                seen.add(current)
                count += 1
                stack += [
                    node
                    for node in self.graph[current]
                    if node in self.claims[0] and node not in seen and node not in stack
                ]
            largest = max(largest, count)

        return largest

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


total_games = 30000
wins_1 = 0
ties = 0

for _ in tqdm(range(total_games)):
    random.seed()
    game = Game(20)
    game.play()
    # print(game.summary, game.claims)

    if game.summary.winner is not None:
        wins_1 += game.summary.winner
    else:
        ties += 1

print("Win frequency of player 1:", wins_1 / total_games)
print("Tie frequency:", ties / total_games)
