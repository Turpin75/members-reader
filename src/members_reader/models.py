"""Data model for a single member record."""

from __future__ import annotations

import ipaddress
from dataclasses import asdict, dataclass

#: Columns every members file must contain, in canonical order.
REQUIRED_COLUMNS: tuple[str, ...] = (
    "id",
    "first_name",
    "last_name",
    "email",
    "gender",
    "ip_address",
)


@dataclass(frozen=True, slots=True)
class Member:
    """One row of a members file.

    Instances are immutable and hashable, so they can be used as dict keys
    or stored in sets.

    Attributes:
        id: Numeric identifier, parsed from the ``id`` column.
        first_name: Value of the ``first_name`` column, surrounding whitespace removed.
        last_name: Value of the ``last_name`` column, surrounding whitespace removed.
        email: Value of the ``email`` column. Not validated.
        gender: Value of the ``gender`` column. Free text, not validated.
        ip_address: Value of the ``ip_address`` column, as text. Use :attr:`ip`
            for a parsed :mod:`ipaddress` object.
    """

    id: int
    first_name: str
    last_name: str
    email: str
    gender: str
    ip_address: str

    @property
    def full_name(self) -> str:
        """First and last name joined by a space, e.g. ``"Ada Martin"``.

        If one of the two is empty, only the other is returned, without
        extra spaces.
        """
        return " ".join(part for part in (self.first_name, self.last_name) if part)

    @property
    def ip(self) -> ipaddress.IPv4Address | ipaddress.IPv6Address | None:
        """The ``ip_address`` column parsed as an IPv4 or IPv6 address.

        Returns ``None`` when the column is empty or is not a valid address,
        so reading a file never fails because of a malformed IP.
        """
        try:
            return ipaddress.ip_address(self.ip_address)
        except ValueError:
            return None

    def to_dict(self) -> dict[str, int | str]:
        """Return the record as a plain dict, keyed by column name.

        Handy for JSON serialisation or for building a pandas ``DataFrame``.
        """
        return asdict(self)
