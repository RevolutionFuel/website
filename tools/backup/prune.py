"""Which stored copies to delete (I3). Reads names like 2026-12-18_0217_ab12cd34ef56.tar.gz.gpg, one per line.
Keeps the newest 30, plus the oldest copy of each of the 12 most recent months that have one. Prints the rest."""
import sys

names = sorted(n.strip() for n in sys.stdin if n.strip())
keep = set(names[-30:])
first_of_month = {}
for n in names:
    first_of_month.setdefault(n[:7], n)          # names sort by date, so the first seen is the month's oldest
for month in sorted(first_of_month)[-12:]:
    keep.add(first_of_month[month])
print('\n'.join(n for n in names if n not in keep))
