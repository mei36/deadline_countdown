# SPDX-FileCopyrightText: 2026 Meina Fukazawa
# SPDX-License-Identifier: BSD-3-Clause
"""Deadline handling that does not depend on ROS."""

import datetime

import yaml


def parse_date(value):
    """Convert a YAML value (date or 'YYYY-MM-DD' string) to a date."""
    if isinstance(value, datetime.datetime):
        raise ValueError(f'date must be YYYY-MM-DD without time: {value}')
    if isinstance(value, datetime.date):
        return value
    if isinstance(value, str):
        return datetime.date.fromisoformat(value)
    raise ValueError(f'date must be YYYY-MM-DD: {value!r}')


def parse_deadlines(text):
    """Parse YAML text into a list of (name, date)."""
    data = yaml.safe_load(text)
    if not isinstance(data, dict) or not isinstance(data.get('deadlines'), list):
        raise ValueError('the file needs a "deadlines:" list')
    deadlines = []
    for item in data['deadlines']:
        if not isinstance(item, dict) or not item.get('name') or 'date' not in item:
            raise ValueError(f'each deadline needs "name" and "date": {item!r}')
        deadlines.append((str(item['name']), parse_date(item['date'])))
    return deadlines


def next_deadline(deadlines, today):
    """Return (name, days_left) of the nearest deadline not yet passed, or None."""
    upcoming = [(date, name) for name, date in deadlines if date >= today]
    if not upcoming:
        return None
    date, name = min(upcoming, key=lambda x: x[0])
    return name, (date - today).days


def make_message(result, warn_days):
    """Make the text to publish from the result of next_deadline()."""
    if result is None:
        return '残っている締め切りはありません'
    name, days = result
    body = f'{name}: 今日が締め切りです' if days == 0 else f'{name}: あと{days}日'
    return f'[注意] {body}' if days <= warn_days else body
