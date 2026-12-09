import pytest

from ai.config import choose_depth as config_choose_depth
from interface.game_screen import choose_depth


@pytest.mark.parametrize(
    "n, expected",
    [
        (6, 5),
        (10, 4),
        (11, 4),
        (15, 3),
        (16, 3),
        (19, 3),
    ],
)
def test_choose_depth(n, expected):
    # Intentional change: depth now follows the adaptive get_search_params
    # policy instead of the old GUI-only 10/15 breakpoint table.
    assert choose_depth(n) == expected
    assert choose_depth(n) == config_choose_depth(n)
