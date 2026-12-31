"""Read semicolon-separated members files into typed Python objects.

Quick start::

    from members_reader import load_members

    for member in load_members("members.csv"):
        print(member.full_name)

See https://github.com/Turpin75/members-reader for the full documentation.
"""

from importlib.metadata import PackageNotFoundError, version

from .models import REQUIRED_COLUMNS, Member
from .reader import MembersFormatError, load_members, read_members

try:
    __version__ = version("members-reader")
except PackageNotFoundError:  # running from a source checkout that was not installed
    __version__ = "0.0.0"

__all__ = [
    "REQUIRED_COLUMNS",
    "Member",
    "MembersFormatError",
    "__version__",
    "load_members",
    "read_members",
]
