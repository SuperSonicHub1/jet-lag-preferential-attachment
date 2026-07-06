# jet-lag-preferential-attachment

A light exploration of the game theory of _Jet Lag_ Season 18.

Source for graph: https://www-cs-faculty.stanford.edu/~knuth/contiguous-usa.dat

## Discussion

Lightly edited Discord transcript.

I just realized why Sam and Amy are getting their asses kicked this season of *Jet Lag*: the game is (well-modelled by) a [preferential attachment process](https://en.wikipedia.org/wiki/Preferential_attachment).
The more states you have, the more likely a new state is to border one you've already claimed.
I'm thinking about making a mathematical game where two players claim states on [the contiguous USA graph](https://mathworld.wolfram.com/ContiguousUSAGraph.html) and seeing what the score distribution looks like.

---

The game I coded up is basically a facsimile of the show: two players take turns picking from a state from the "flop" to claim, which is then randomly replaced from the remaining states. One's score is the size of the largest connected component in the subgraph induced by their claims.
Both players adhere to an identical greedy strategy. They pick a state from the flop that connects to other states they've claimed, and otherwise prioritize states with higher degrees.
Perhaps I coded it bad, but the game seems to have an *extreme* second mover's advantage.
Player 1 (I zero-index) has a win rate of about 86%, and ties happen about 4.5% of the time.

Future additions could include:
- visualizing games to confirm preferential attachment is indeed responsible
- accounting for distance between states by giving both players a "budget" that increases slightly after every round, and that gets subtracted every time they claim a state according to its distance from the last one they claimed
