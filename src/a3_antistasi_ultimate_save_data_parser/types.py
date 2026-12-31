"""Simple types for internal use."""

import math
from typing import Any, NewType, TypeIs

type SteamId64 = int
"""A 17 digit `int` representing a Steam ID."""

type Heading = float
"""A `float` representing a heading in degrees."""


def _is_steam_id_64(value: int) -> TypeIs[SteamId64]:
    return isinstance(value, int) and _digits(value) == 17  # noqa: PLR2004


def _digits(value: int) -> int:
    """Return the number of digits in `value`."""
    return int(math.log10(value)) + 1


_JSONDictNode = NewType("_JSONDictNode", dict[str, Any])
"""For type checking. Effectively a subtype of `dict[str, Any]`."""
