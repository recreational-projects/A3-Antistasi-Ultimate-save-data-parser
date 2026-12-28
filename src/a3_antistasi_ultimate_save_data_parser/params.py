"""Implements `Params`.

All field names correspond to source JSON keys (unless noted),
so don't conform to conventional Python 'PEP8' naming patterns.
"""

from typing import TYPE_CHECKING, ClassVar, Self

import msgspec

if TYPE_CHECKING:
    from a3_antistasi_ultimate_save_data_parser.types import _JSONDictNode


class Params(msgspec.Struct, kw_only=True, forbid_unknown_fields=True):
    """Mission parameters.

    Ref: https://github.com/Antistasi-Ultimate-Community/A3-Antistasi-Ultimate/blob/unstable/A3A/addons/core/Params.hpp
    """

    __DERIVED_FIELDS__: ClassVar[set[str]] = {"extra"}
    """@public Fields that are derived during parsing, so will never be in input."""

    _NON_DATA_KEYS: ClassVar[frozenset[str]] = frozenset(
        {
            "AllParams",
            # basic:
            "BasicParams",
            "ScenarioParams",
            "MemberParams",
            "ScriptParams",
            "TimerParams",
            # ai and balance:
            "AIParams",
            "RebelBalanceParams",
            "AIBalanceParams",
            "MiscBalanceParams",
            # bm:
            "BMParams",
            # builder:
            "BuilderParams",
            # loot:
            "LootParams",
            "CrateParams",
            "VehicleLootParams",
            "MiscLootParams",
            # extender:
            "ExtenderParams",
            # experimental:
            "ExperimentalParams",
            # development:
            "DevelopmentParams",
            # deprecated:
            "DeprecatedParams",
        }
    )
    _NON_DATA_KEY_SUFFIX_PATTERNS: ClassVar[tuple[str, ...]] = ("Spacer", "Spacer2")
    """"Artifacts of in-game UI."""
    _IGNORED_KEYS: ClassVar[frozenset[str]] = frozenset(
        {
            # removed:
            "A3A_showGroupBar",
            # Removed in A3U 12.3.0.0
            # May appear in new exports made from A3U >= 12.2.0.0 saves,
            # but not supported by this library.
            "YourExtenderNameParams",
            "A3UE_YourExtenderName_ParamName",
            # Explicitly discard these placeholders, probably from in-dev extender
        }
    )

    basic: BasicParams
    """Contains Basic mission parameters as a `BasicParams` instance.

    Doesn't directly correspond to a source JSON key,
    but reflects AU source code structure.
    """
    ai: AIParams
    """Contains AI and Balance mission parameters as an `AIParams` instance.

    Doesn't directly correspond to a source JSON key,
    but reflects AU source code structure.
    """
    bm: BMParams
    """Contains BlackMarket mission parameters as a `BMParams` instance.

    Doesn't directly correspond to a source JSON key,
    but reflects AU source code structure.
    """
    builder: BuilderParams
    """Contains Builder mission parameters as a `BuilderParams` instance.

    Doesn't directly correspond to a source JSON key,
    but reflects AU source code structure.
    """
    loot: LootParams
    """Contains Loot mission parameters as a `LootParams` instance.

    Doesn't directly correspond to a source JSON key,
    but reflects AU source code structure.
    """
    extender: ExtenderParams
    """Contains Extender mission parameters as an `ExtenderParams` instance.

    Doesn't directly correspond to a source JSON key,
    but reflects AU source code structure.
    """
    experimental: ExperimentalParams
    """Contains Experimental mission parameters as an `ExperimentalParams` instance.

    Doesn't directly correspond to a source JSON key,
    but reflects AU source code structure.
    """
    deprecated: DeprecatedParams
    """Contains Deprecated mission parameters as a `DeprecatedParams` instance.

    Doesn't directly correspond to a source JSON key,
    but reflects AU source code structure.
    """
    development: DevelopmentParams
    """Contains Development mission parameters as a `DevelopmentParams` instance.

    Doesn't directly correspond to a source JSON key,
    but reflects AU source code structure.
    """
    A3A_flagGarageBlock: int
    extra: dict = {}
    """Contains aditional mission parameters, e.g. from extender mods, as a `dict`.

    Doesn't directly correspond to a source JSON key.
    """

    @classmethod
    def _from_dict(cls, dict_: _JSONDictNode) -> Self:
        """Construct a type-validated instance from a `dict` JSON conversion."""
        sub_params_dict, consumed_keys = cls._extract_sub_params(dict_)
        keys_to_handle = dict_.keys() - consumed_keys - cls._keys_to_ignore(dict_)
        fields = set(cls.__struct_fields__)
        params_dict = {k: dict_[k] for k in keys_to_handle & fields}
        extras_dict = {k: dict_[k] for k in keys_to_handle - fields}

        try:
            return msgspec.convert(
                {**params_dict, **sub_params_dict, "extra": extras_dict}, type=cls
            )
        except msgspec.ValidationError as e:
            err_msg = f"Failed to create `{cls.__name__}` instance: {e.__class__}: {e}"
            raise ValueError(err_msg) from e

    @classmethod
    def _extract_sub_params(
        cls, dict_: _JSONDictNode
    ) -> tuple[dict[str, ParamsCategory], set[str]]:
        """Extract and convert all categorized sub-parameters from input mapping."""
        sub_params: dict[str, ParamsCategory] = {}
        consumed_keys: set[str] = set()

        for param_field_name, sub_param_type in cls._get_sub_params_types().items():
            field_names = sub_param_type.__struct_fields__
            sub_param_data = {f: dict_.get(f) for f in field_names}
            sub_params[param_field_name] = msgspec.convert(
                sub_param_data, sub_param_type
            )
            consumed_keys.update(field_names)

        return sub_params, consumed_keys

    @classmethod
    def _get_sub_params_types(cls) -> dict[str, type[ParamsCategory]]:
        """Get a `dict` mapping sub parameter names to types, via introspection."""
        return {
            m.name: m.type
            for m in msgspec.structs.fields(cls)
            if issubclass(m.type, ParamsCategory)
        }

    @classmethod
    def _keys_to_ignore(cls, dict_: _JSONDictNode) -> set[str]:
        """Get a `set` of keys to ignore when creating a `Params` instance."""
        return {k for k in dict_ if cls._is_ignored_key(k)}

    @classmethod
    def _is_ignored_key(cls, key: str) -> bool:
        """Check if a specific key should be excluded from parameter construction."""
        return (
            key in cls._NON_DATA_KEYS
            or key in cls._IGNORED_KEYS
            or key.endswith(cls._NON_DATA_KEY_SUFFIX_PATTERNS)
        )


class ParamsCategory(msgspec.Struct, kw_only=True, forbid_unknown_fields=True):
    """Base class for mission parameter categories."""


class BasicParams(ParamsCategory, kw_only=True):
    """Basic mission parameters."""

    ### ScenarioParams
    gameMode: int
    areRivalsEnabled: bool
    rivalsDifficulty: int
    victoryCondition: int
    lossCondition: int
    areRandomEventsEnabled: bool
    createAmbientSounds: bool

    ### MemberParams
    membershipEnabled: bool
    A3A_guestCommander: bool
    tkPunish: bool

    ### ScriptParams
    magRepack: bool
    RRTurretMagazines: bool
    newCarTowing: bool

    ### TimerParams
    autoSave: bool
    autoSaveInterval: int
    A3A_idleTimeout: int
    A3A_isUAVAFK: bool
    A3A_isZeusAFK: bool
    A3A_GCThreshold: int
    settingsTimeMultiplier: int


class AIParams(ParamsCategory, kw_only=True):
    """AI and Balance mission parameters."""

    distanceSPWN: int
    enemyNearDistance: int
    A3A_roadBlocksBaseChance: int
    globalCivilianMax: int
    maxCiviliansPerTown: int
    civTraffic: int
    allowCivDialog: bool
    zombiesUncapped: bool
    plusGarrison: bool
    radiomanSupport: bool
    playerRecruitAI: int
    recruitToPlayerSquad: bool
    aiControlTime: int
    unconsciousPossessAi: bool
    loadoutsToGenerate: int
    AIrevivesOutsideSquad: int

    # RebelBalanceParams
    initialPlayerMoney: int
    initialFactionMoney: int
    deathPenalty: int
    initialHr: int
    limitHR: int
    overallHRGain: int
    loseHROnDeath: int
    maxSupportPoints: int
    pistolStart: bool
    startWithLongRangeRadio: bool
    aceFood: bool
    enableSpectrumDevice: bool
    reviveKitsEnabled: bool
    A3A_reviveTime: int
    A3A_selfReviveMethods: bool
    useDownedNotification: bool
    rallyPointSpawnCount: int
    staminaEnabled: bool
    fatigueEnabled: bool
    swayEnabled: int
    A3A_removeRestore: bool
    limitedFT: int
    fastTravelEnemyCheck: bool
    unflipPersonCount: int
    A3A_rebelGarrisonLimit: int
    A3A_rebelGarrisonGroupSize: int

    # AIBalanceParams
    A3A_enemyBalanceMul: int
    A3A_enemyAttackMul: int
    A3A_invaderBalanceMul: int
    enablePunishments: int
    townSkirmishChance: int
    A3A_enemyResponseTime: int
    A3A_attackHQProximityMul: int
    A3A_enemySkillMul: int
    A3A_rebelSkillMul: int
    aiAccuracyCeiling: int
    unconChanceEny: int
    unconChanceReb: int
    napalmEnabled: bool
    allowUnfairSupports: bool
    allowFuturisticSupports: bool
    allowFuturisticUnfairSupports: bool
    A3U_disablePATCOMMortars: bool
    A3U_disableMortars: bool
    A3A_UAVSpawnChance: int
    distanceMission: int
    A3U_enableVehiclesForAI: bool

    # MiscBalanceParams
    playerMarkersEnabled: bool
    hideEnemyMarkers: bool
    hideEnemyMarkersReconPlaneDistance: int
    playerIcons: bool
    loadoutArsenalDefaultOverride: bool
    limitWeaponsByUnitType: bool
    A3A_diameterExtendedCaptureArea: int
    A3A_ultimate_allowLockpickKits: bool
    A3A_ultimate_lockpickKitBreakChance: int


class BMParams(ParamsCategory, kw_only=True):
    """BlackMarket mission parameters."""

    disableTrader: bool
    A3A_ultimate_disableBazaar: bool | None = None
    # Added in AU 12.4.0.0. Not structurally part of BMParams, but an addon.
    # Ref: https://github.com/Antistasi-Ultimate-Community/A3-Antistasi-Ultimate/blob/unstable/A3A/addons/bazaar/Params.hpp
    # Optional for compatibility.
    A3A_ultimate_trader_selling_sellPriceMultiplier: int
    vanillaArmsDealer: bool
    blackMarketIgnoreRequirements: bool
    A3U_blackMarketDiscountVehicle: int
    A3U_blackMarketDiscountWeapon: int


class BuilderParams(ParamsCategory, kw_only=True):
    """Builder mission parameters."""

    A3A_builderPermissions: int
    A3A_builderLimit: int
    A3A_builderBuildTime: int
    A3A_builderAllowRoads: bool
    A3U_HelipadTerrainSmoothing: bool
    saveZeusBuildings: bool
    maxConstructions: int


class LootParams(ParamsCategory, kw_only=True):
    """Loot mission parameters."""

    ### UnlockParams
    UnlockParams: int
    minWeaps: int
    A3A_guestItemLimit: int
    unlockedUnlimitedAmmo: int
    allowGuidedLaunchers: int
    allowUnlockedExplosives: int
    allowUnlockedTNVG: int
    cosmeticsEnabled: bool

    ### CrateParams
    lootCratesEnabled: bool
    lootCrateDistance: int
    lootCratePrice: int
    lootCrateUnlockedItems: bool
    crateWepTypeMax: int
    crateWepNumMax: int
    crateItemTypeMax: int
    crateItemNumMax: int
    crateAmmoTypeMax: int
    crateAmmoNumMax: int
    crateExplosiveTypeMax: int
    crateExplosiveNumMax: int
    crateAttachmentTypeMax: int
    crateAttachmentNumMax: int
    crateBackpackTypeMax: int
    crateBackpackNumMax: int
    crateVestTypeMax: int
    crateVestNumMax: int
    crateHelmetTypeMax: int
    crateHelmetNumMax: int
    crateDeviceTypeMax: int
    crateDeviceNumMax: int

    ### VehicleLootParams
    enableVehicleAutoLock: bool
    enableVehicleAutoLockCiv: bool
    vehicleLockpickTime: int

    ### MiscLootParams
    helmetLossChance: int
    helmetLossSound: bool


class ExtenderParams(ParamsCategory, kw_only=True):
    """Extender mission parameters.

    No members at present.
    """

    # A3UE_YourExtenderName_ParamName: object | None = None
    # Probably came from placeholder code in an in-development extender?
    # Describes expected format.


class ExperimentalParams(ParamsCategory, kw_only=True):
    """Experimental mission parameters.

    No members at present.
    """


class DevelopmentParams(ParamsCategory, kw_only=True):
    """Development mission parameters."""

    LogLevel: int
    A3A_logDebugConsole: int


class DeprecatedParams(ParamsCategory, kw_only=True):
    """Deprecated mission parameters.

    No members at present.
    """
