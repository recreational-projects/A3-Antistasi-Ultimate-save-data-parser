"""Implements `SaveData`."""

import datetime as dt
import importlib.metadata
from collections.abc import Sequence
from pathlib import Path  # noqa: TC003 pdoc needs this for `SaveData.from_json_file()`
from typing import TYPE_CHECKING, ClassVar, Literal, Self
from uuid import UUID

import msgspec

from .params import Params
from .player_data import PlayerData
from .position import Position, Position2D
from .types import SteamId64

if TYPE_CHECKING:
    from collections.abc import Iterable


_PACKAGE_VERSION = importlib.metadata.version("a3_antistasi_ultimate_save_data_parser")


type _RawPosition = Sequence[float | int]


class SaveData(msgspec.Struct, kw_only=True):
    """Provides an interface for Antistasi Ultimate JSON save data.

    Adds structure and context.

    All field names correspond to source JSON keys (unless noted),
    so don't conform to conventional Python 'PEP8' naming patterns.

    Descriptors: https://github.com/Antistasi-Ultimate-Community/A3-Antistasi-Ultimate/blob/unstable/A3A/addons/core/functions/init/fn_initServer.sqf
    """

    @classmethod
    def from_json_file(cls, path: Path) -> Self:
        """Create a `SaveData` instance from a JSON file."""
        with path.open() as file:
            return cls.from_json_str(file.read())

    @classmethod
    def from_json_str(cls, json_str: str) -> Self:
        """Create a `SaveData` instance from a JSON string."""
        raw = msgspec.json.decode(json_str)  # naive conversion to Python builtins
        raw.update(
            {
                "__a3_antistasi_ultimate_save_data_parser_version__": _PACKAGE_VERSION,
                "saveTime": _convert_saveTime(raw["saveTime"]),
                "dateX": _convert_dateX(raw["dateX"]),
                "membersX": _convert_iterable_str_to_int(raw["membersX"]),
                "savedPlayers": _convert_iterable_str_to_int(raw["savedPlayers"]),
                "traderPosition": _convert_traderPosition(raw["traderPosition"]),
                "posHQ": msgspec.convert(raw["posHQ"], type=PosHQ),
                "players": PlayerData._dict_from_raw_dict(raw),
                "params": Params._from_dict(raw["params"]),
            },  # members that require explicit conversion
        )
        return msgspec.convert(raw, type=cls)
        # conversion to final form; this does re-convert/validate some data

    __DERIVED_FIELDS__: ClassVar[set[str]] = {
        "__a3_antistasi_ultimate_save_data_parser_version__",
        "players",
    }
    """@public Fields that are derived during parsing, so will never be in input.

    Does not correspond to a source JSON key."""

    __a3_antistasi_ultimate_save_data_parser_version__: str
    """@public The version of this library used to parse the JSON data.

    Does not correspond to a source JSON key.
    """

    # Key metadata:
    name: str  # including empty ""
    saveTime: dt.datetime
    """UTC timestamp of the save, with millisecond precision."""
    serverID: str | Literal[False]
    campaignID: UUID
    version: str
    params: Params
    """Mission parameters as a `.params.Params` instance."""
    factions: list[str]
    membersX: list[SteamId64]
    """`list` of `.types.SteamId64`s."""
    savedPlayers: list[SteamId64]
    """`list` of `.types.SteamId64`s."""
    players: dict[SteamId64, PlayerData] = {}
    """`dict` mapping `.types.SteamId64` to `.player_data.PlayerData` instances.

    Does not correspond directly to a source JSON key;
    is compiled from multiple keys like
    'player_12345678901234567_moneyX', 'player_12345678901234567_personalGarage'.
    """

    # World:
    map: str  # e.g. "Altis"
    dateX: dt.datetime
    """Geographic time within the mission, with minutes precision. No timezone."""
    weather: list[object]

    # Zones:
    revealedZones: list[str]
    """List of 'airport', 'control', 'factory', 'milbase', 'outpost', 'resource',
    'seaport' mission markers
    and `hill` and town locations.
    Does not appear to intersect with `mrkCSAT`.
    Towns might only appear here if `self.params.ai.hideEnemyMarkers` is `False`?`
    """
    mrkCSAT: list[str]
    """List of 'airport', 'factory', 'milbase', 'outpost', 'resource', 'seaport'
    mission markers held by Invaders."""
    mrkSDK: list[str]  # marker names inc. "SyndHQ"
    """List of 'SyndHQ', 'factory', 'outpost', 'resource' [, 'seaport' ?]
    mission markers
    and town locations held by Rebels.

    Key 'SyndHQ' appears to be the default Rebel HQ."""
    # Rebel faction:
    hr: int
    resourcesFIA: int
    skillFIA: int
    randomizeRebelLoadoutUniforms: bool
    petrosPosition: Position
    unlockedVehicleTypes: list[str]  # e.g. ["Unarmed Cars", "Armed Cars"]
    posHQ: PosHQ
    """`Position` and heading of HQ objects as a `PosHQ` instance."""
    watchpostsFIA: list[
        tuple[
            Position,
            list[str],
        ]
    ]
    """Rebel watchposts."""
    roadblocksFIA: list[
        tuple[
            Position,
            list[str],
        ]
    ]
    """Rebel roadblocks."""
    hmgpostsFIA: list[
        tuple[
            Position,
            list[str],
            tuple[Position, float],
        ]
    ]
    """Rebel HMG emplacements.

    The third value of each tuple is probably
    the `Position` and heading of the weapon."""
    atpostsFIA: list[
        tuple[
            Position,
            list[str],
            tuple[Position, float],
        ]
    ]
    """Rebel AT emplacements.

    The third value of the tuple is probably
    the `Position` and heading of the weapon."""
    aapostsFIA: list[
        tuple[
            Position,
            list[str],
            tuple[Position, float],
        ]
    ]
    """Rebel AA emplacements.

    The third value of the tuple is probably
    the `Position` and heading of the weapon."""
    constructionsX: list[Position]
    rebelLoadouts: dict[str, object]

    # Rival faction:
    isRivalsDiscoveryQuestAssigned: bool
    areRivalsDiscovered: bool
    areRivalsDefeated: bool
    rivalsLocationsMap: dict[str, bool]  # Town names
    rivalsExcludedLocations: dict[str, object]  # including empty {}
    nextRivalsLocationReveal: float
    controlsSDK: list[str]
    """List of marker/town names."""
    inactivityRivals: tuple[int, list[list[float]]]

    # Occupants and Invaders:
    areOccupantsDefeated: bool
    areInvadersDefeated: bool
    occupantsRadioKeys: int
    invaderRadioKeys: int
    aggressionOccupants: list[object]  # observed patterns:  [1,[]]
    enemyResources: tuple[float, float, float, float]
    prestigeOPFOR: list[float]  # variable length

    # Neutral entities:
    minesX: list[
        tuple[
            str,
            Position,
            tuple[int],
            int,
        ]
    ]
    destroyedBuildings: list[Position]
    destroyedMilAdmins: list[Position]
    destroyedSites: list[Position]
    antennas: list[Position]
    """Destroyed antennas."""
    A3A_fuelAmountleftArray: list[
        tuple[
            Position,
            float,
        ]
    ]

    # Trader:
    isTraderQuestCompleted: bool
    traderPosition: Position2D | None
    traderDiscount: int

    # Garrison:
    garrison: list[
        tuple[
            str,
            list[str],
            float,
            float,
            float,
        ]
    ]
    """First element of each tuple is
    an 'airport', 'factory', 'milbase', 'outpost', 'resource', 'seaport', 'SyndHQ'
    mission marker or town name."""
    usesWurzelGarrison: bool
    wurzelGarrison: list[
        tuple[
            str,
            list[tuple[object, object, object]],
            list[tuple[object, object, object]],
            list[object],
        ]
    ]
    """First element of each tuple is
    an 'airport', 'factory', 'milbase', 'outpost', 'resource', 'seaport', 'SyndHQ'
    mission marker or town name."""

    # Other / TODO:
    DLC: list[str] = []
    HQKnowledge: list[object]  # observed pattern: [float, float, [], []]
    tasks: list[object]
    bombRuns: int
    supportPoints: int
    killZones: list[list[str | list[object]]]
    """Where `str` is a marker name."""
    gameMode: int
    distanceSPWN: int
    chopForest: bool
    HR_Garage: list[object]
    jna_dataList: list[list[object]]
    staticsX: list[list[object]]
    prestigeBLUFOR: list[float]
    aggressionInvaders: list[object]
    testingTimerIsActive: bool
    addonVics: list[object]

    saveDataPlugins: dict[object, object] | None = None
    """Removed in AU 13.6.0. Optional for backward compatibility."""


class PosHQ(msgspec.Struct, array_like=True, kw_only=True, forbid_unknown_fields=True):
    """`Position` and heading of Rebel HQ objects.

    Corresponds to source JSON `posHQ` field.
    """

    posHQ: Position
    """Position of HQ marker (to be confirmed)."""
    boxX: tuple[float, Position]
    """Where `float` is a heading."""
    mapX: tuple[float, Position]
    """Where `float` is a heading."""
    flagX: Position
    vehicleBox: tuple[float, Position]
    """Where `float` is a heading."""


def _convert_saveTime(
    value: tuple[int, int, int, int, int, int, int],
) -> dt.datetime:
    """Convert `saveTime` field value."""
    y, m, d, h, mn, s, ms = value
    return dt.datetime(y, m, d, h, mn, s, ms * 1000, tzinfo=dt.UTC)


def _convert_dateX(value: tuple[int, int, int, int, int]) -> dt.datetime:
    """Convert `dateX` field value. Resulting datetime is not in a timezone."""
    y, m, d, h, mn = value
    return dt.datetime(y, m, d, h, mn, tzinfo=None)


def _convert_traderPosition(value: Sequence[float]) -> Position2D | None:
    if not value:
        return None

    if _is_raw_position2D(value):
        return Position2D._from_raw_position_seq(value)

    err_msg = (
        f"Can't convert `traderPosition` value: "
        f"'{value}' of type '{type(value)}'. "
        f"Expected `{_RawPosition}`."
    )
    raise TypeError(err_msg)


def _convert_iterable_str_to_int(value: Iterable[str]) -> list[int]:
    """Convert an iterable of `str`s to list of `int`s`."""
    return [int(x) for x in value]


def _is_raw_position2D(value: object) -> bool:
    return (
        isinstance(value, Sequence)
        and len(value) == 2  # noqa: PLR2004
        and all(isinstance(x, float | int) for x in value)
    )
