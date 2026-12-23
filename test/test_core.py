# SPDX-FileCopyrightText: 2026 Meina Fukazawa
# SPDX-License-Identifier: BSD-3-Clause
from datetime import date

from deadline_countdown.core import make_message, next_deadline, parse_deadlines
import pytest

TODAY = date(2027, 1, 10)


def test_parse_accepts_quoted_and_unquoted_dates():
    text = 'deadlines:\n- {name: a, date: 2027-01-15}\n- {name: b, date: "2027-02-01"}\n'
    assert parse_deadlines(text) == [('a', date(2027, 1, 15)), ('b', date(2027, 2, 1))]


@pytest.mark.parametrize('text', [
    '',
    'deadlines: 3',
    'deadlines:\n- {name: a}',
    'deadlines:\n- {date: 2027-01-15}',
    'deadlines:\n- {name: a, date: tomorrow}',
    'deadlines:\n- {name: a, date: 2027-01-15 12:00:00}',
])
def test_parse_rejects_bad_input(text):
    with pytest.raises(ValueError):
        parse_deadlines(text)


def test_nearest_deadline_skips_passed_ones():
    deadlines = [('old', date(2027, 1, 9)), ('far', date(2027, 3, 1)),
                 ('near', date(2027, 1, 15))]
    assert next_deadline(deadlines, TODAY) == ('near', 5)


def test_today_is_still_upcoming():
    assert next_deadline([('a', TODAY)], TODAY) == ('a', 0)


def test_nothing_left():
    assert next_deadline([('old', date(2027, 1, 9))], TODAY) is None
    assert next_deadline([], TODAY) is None


@pytest.mark.parametrize('result, expected', [
    (None, '残っている締め切りはありません'),
    (('a', 0), '[注意] a: 今日が締め切りです'),
    (('a', 7), '[注意] a: あと7日'),
    (('a', 8), 'a: あと8日'),
])
def test_message(result, expected):
    assert make_message(result, 7) == expected
