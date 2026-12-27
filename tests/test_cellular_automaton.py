import pytest

from ovos_mark1.faceplate.cellular_automaton import LangtonsAntDotTransporter


@pytest.mark.parametrize("x, y, reverse_x, below", [
    (12, 3, 13, 4),
    (31, 3, 0, 4),
    (31, 7, 0, 0),
])
def test_dot_transporter_wraps_at_the_edge(x, y, reverse_x, below):
    animation = LangtonsAntDotTransporter(x=x, y=y, bus=object())
    assert animation.grid[y - 1][x] == 1
    assert animation.grid[below][reverse_x] == 1

    # The ants start side by side and swap places on the first step.
    assert [ant.x for ant in animation.ants] == [x, reverse_x]
    animation.animate()
    assert [ant.x for ant in animation.ants] == [reverse_x, x]
