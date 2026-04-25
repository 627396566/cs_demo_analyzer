"""Unit tests for _is_a_attacking() round-boundary cases."""

import pytest
from cs_demo_analyzer.metrics.team.advantage_conversion import _is_a_attacking


class TestIsAAttacking:
    @pytest.mark.parametrize("round_num,expected", [
        # First half (1-12): A team on CT (defending)
        (1,  False),
        (6,  False),
        (12, False),
        # Second half (13-24): A team on T (attacking)
        (13, True),
        (18, True),
        (24, True),
        # Overtime block 1 (rounds 25-30):  (round_num-1)%6 < 3 -> CT, else T
        # round 25: (24%6)=0 < 3 -> CT(defend) | round 26: (25%6)=1 < 3 -> CT | round 27: (26%6)=2 < 3 -> CT
        # round 28: (27%6)=3 >= 3 -> T | round 29: (28%6)=4 >= 3 -> T | round 30: (29%6)=5 >= 3 -> T
        (25, False),   # OT round 1: CT
        (26, False),   # OT round 2: CT
        (27, False),   # OT round 3: CT
        (28, True),    # OT round 4: T
        (29, True),    # OT round 5: T
        (30, True),    # OT round 6: T

        # Overtime block 2 (rounds 31-36): same pattern repeats
        (31, False),   # (30%6)=0 < 3 -> CT
        (32, False),   # (31%6)=1 < 3 -> CT
        (33, False),   # (32%6)=2 < 3 -> CT
        (34, True),    # (33%6)=3 >= 3 -> T
        (35, True),    # (34%6)=4 >= 3 -> T
        (36, True),    # (35%6)=5 >= 3 -> T
    ])
    def test_round_boundaries(self, round_num, expected):
        assert _is_a_attacking(round_num) == expected

    def test_boundary_12_13(self):
        assert _is_a_attacking(12) is False
        assert _is_a_attacking(13) is True

    def test_boundary_24_25(self):
        assert _is_a_attacking(24) is True
        assert _is_a_attacking(25) is False
