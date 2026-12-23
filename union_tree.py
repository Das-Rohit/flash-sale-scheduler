
"""
Balanced interval-union index.

Maintains canonical disjoint union intervals in a sorted array.
This is a practical union-of-intervals index, not a literal
implementation of Brass Section 4.3's transfer-pointer structure.
"""

from bisect import bisect_right
from datetime import datetime


class UnionTree:

    def __init__(self):
        self.intervals = []

    def rebuild(self, campaigns):
        ordered = sorted(
            (c["start"], c["end"])
            for c in campaigns
        )

        merged = []

        for start, end in ordered:
            if not merged or start > merged[-1][1]:
                merged.append([start, end])
            else:
                merged[-1][1] = max(merged[-1][1], end)

        self.intervals = [tuple(x) for x in merged]

    def contains(self, t):
        i = bisect_right(self.intervals, (t, "\uffff")) - 1

        return (
            i >= 0
            and self.intervals[i][0] <= t < self.intervals[i][1]
        )

    def gaps(self, month_start, month_end):

        # Convert campaign timestamps into datetime objects
        # so they can be compared with month_start/month_end.

        gaps = []
        cursor = month_start

        for start, end in self.intervals:

            if isinstance(start, str):
                start = datetime.fromisoformat(start)

            if isinstance(end, str):
                end = datetime.fromisoformat(end)

            if end <= month_start or start >= month_end:
                continue

            start = max(start, month_start)
            end = min(end, month_end)

            if cursor < start:
                gaps.append((cursor, start))

            cursor = max(cursor, end)

        if cursor < month_end:
            gaps.append((cursor, month_end))

        return gaps
