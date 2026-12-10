from game.validation import validate_board_size


class SearchParams:
    def __init__(self, depth, candidate_radius, max_candidates, time_limit):
        self.depth = depth
        self.candidate_radius = candidate_radius
        self.max_candidates = max_candidates
        self.time_limit = time_limit


def get_search_params(n):
    validate_board_size(n)

    # bigger board = less depth and fewer candidates
    if n <= 8:
        return SearchParams(depth=5, candidate_radius=2, max_candidates=10, time_limit=2.0)
    if n <= 12:
        return SearchParams(depth=4, candidate_radius=2, max_candidates=16, time_limit=2.0)
    if n <= 16:
        return SearchParams(depth=3, candidate_radius=1, max_candidates=14, time_limit=2.0)
    if n <= 22:
        return SearchParams(depth=3, candidate_radius=1, max_candidates=12, time_limit=2.0)
    return SearchParams(depth=2, candidate_radius=1, max_candidates=10, time_limit=2.0)


def choose_depth(n):
    return get_search_params(n).depth