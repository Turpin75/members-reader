"""Minimal examples of using members_reader as a library.

Run from the repository root after `pip install -e .`:

    python examples/basic_usage.py
"""

from collections import Counter
from pathlib import Path

from members_reader import MembersFormatError, load_members, read_members

EXAMPLE_FILE = Path(__file__).with_name("members.example.csv")

# 1. Load everything into a list.
members = load_members(EXAMPLE_FILE)
print(f"{len(members)} members loaded")

# 2. Stream a big file without holding it in memory.
for member in read_members(EXAMPLE_FILE):
    print(f"#{member.id:>3}  {member.full_name:<20} {member.email}")

# 3. Aggregate.
print(Counter(m.gender for m in members))

# 4. Look members up by id.
by_id = {m.id: m for m in members}
chloe = by_id[3]
if chloe.ip is not None:
    print(f"{chloe.full_name} -> {chloe.ip} (IPv{chloe.ip.version})")

# 5. Handle malformed files.
try:
    load_members(EXAMPLE_FILE, delimiter=",")
except MembersFormatError as error:
    print(f"Could not read file: {error} (line {error.line})")
