"""Synthetic inputs only. Do not read responses or estimate any other human statistics."""
from fractions import Fraction
import pytest
from tools.score_r1_stop75 import kappa, read_answers


def test_first_positions_ignore_csv_sort(tmp_path):
    file = tmp_path / "example.csv"
    order = ["2", "3", "1"]
    file.write_text("item,label\n1,\n2,other\n3,object not visible\n")
    assert read_answers(file, order, 2) == ({"2": 8, "3": 9}, True)
    file.write_text("item,label\n1,red\n2,\n3,other\n")
    assert not read_answers(file, order, 2)[1]
    file.write_text("item,label\n1,red\n1,\n3,other\n")
    with pytest.raises(ValueError, match="duplicate"):
        read_answers(file, order, 2)


def test_threshold_inclusive_and_ten_labels():
    assert kappa([(8, 8)] * 5 + [(9, 9)] * 4 + [(9, 8)]) == Fraction(4, 5)
    assert kappa([(i, i) for i in range(10)]) == 1
