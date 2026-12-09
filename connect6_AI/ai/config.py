"""Adaptive search settings derived from the user-selected board size.

Branching factor and heuristic cost grow with n^2, so deeper search is only
affordable on small boards; large boards use a shallower search with fewer
candidates per node.
"""

from dataclasses import dataclass

from game.validation import validate_board_size


# Defaults for the two-stone (per-turn) search used by Connect-6.
# A turn places two stones, so the number of turn-moves is roughly the
# square of the single-stone branching factor.  Keeping both limits small is
# essential for plain Minimax.  The candidate *radius* is part of
# ``SearchParams.candidate_radius`` above.
PAIR_MAX_CANDIDATES = 8
PAIR_MAX_PAIRS = 24


@dataclass(frozen=True)
class SearchParams:
    """Search settings for one board size."""

    depth: int
    candidate_radius: int
    max_candidates: int
    time_limit: float


def get_search_params(n):
    """Return :class:`SearchParams` for a validated board size ``n``."""
    validate_board_size(n)

    if n <= 8:
        # Measured: 20 candidates at depth 5 cost ~53 s for plain Minimax on
        # an 8x8 board, so the cap is tightened while keeping the deep search.
        return SearchParams(
            depth=5, candidate_radius=2, max_candidates=10, time_limit=2.0
        )
    if n <= 12:
        return SearchParams(
            depth=4, candidate_radius=2, max_candidates=16, time_limit=2.0
        )
    if n <= 16:
        return SearchParams(
            depth=3, candidate_radius=1, max_candidates=14, time_limit=2.0
        )
    if n <= 22:
        return SearchParams(
            depth=3, candidate_radius=1, max_candidates=12, time_limit=2.0
        )
    return SearchParams(
        depth=2, candidate_radius=1, max_candidates=10, time_limit=2.0
    )


def choose_depth(n):
    """Thin wrapper around :func:`get_search_params` for GUI callers."""
    return get_search_params(n).depth
