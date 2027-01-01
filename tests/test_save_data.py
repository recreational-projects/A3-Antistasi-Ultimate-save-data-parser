"""Tests for `save_data` module."""

import datetime as dt
import importlib.metadata
import json
from pathlib import Path
from typing import TYPE_CHECKING
from uuid import UUID

import pytest
from msgspec import json as msgspec_json

from a3_antistasi_ultimate_save_data_parser._utils import required_fields
from a3_antistasi_ultimate_save_data_parser.params import Params
from a3_antistasi_ultimate_save_data_parser.player_data import PlayerData
from a3_antistasi_ultimate_save_data_parser.position import Position, Position2D
from a3_antistasi_ultimate_save_data_parser.save_data import PosHQ, SaveData

if TYPE_CHECKING:
    from a3_antistasi_ultimate_save_data_parser.types import _JSONDictNode

_PACKAGE_VERSION = importlib.metadata.version("a3_antistasi_ultimate_save_data_parser")
_JSON_OVERRIDES_PATH = Path(__file__).parent / "overrides.json"


class TestSaveData:
    """Tests for `SaveData` class."""

    def test_sample_data_root_contains_all_expected_members(
        self,
        save_data_dict: _JSONDictNode,
    ) -> None:
        """Test that sample data root contains keys for all expected `SaveData` fields.

        Does not recurse.
        """
        # arrange
        expected_keys = required_fields(SaveData)
        # act
        # assert
        assert expected_keys - save_data_dict.keys() == set()

    # def test_convert_saveTime(self, complex_sample_str: str) -> None:
    #     pass
    #
    # def test_convert_dateX(self, complex_sample_str: str) -> None:
    #     pass
    #
    # def _convert_traderPosition(self, complex_sample_str: str) -> None:
    #     pass
    #
    # def _convert_iterable_str_to_int(self, complex_sample_str: str) -> None:
    #     pass

    def test_from_json_str(self, save_data_str: str) -> None:
        """Test that `SaveData` can be created from a JSON `str`."""
        # arrange
        # act
        sd = SaveData.from_json_str(save_data_str)
        # assert
        assert isinstance(sd, SaveData)
        assert sd.__a3_antistasi_ultimate_save_data_parser_version__ == _PACKAGE_VERSION
        assert isinstance(sd.saveTime, dt.datetime)
        assert sd.saveTime.tzinfo == dt.UTC
        assert isinstance(sd.campaignID, UUID)
        assert isinstance(sd.membersX[0], int)
        assert isinstance(sd.savedPlayers[0], int)
        assert isinstance(sd.players[12345678901234567], PlayerData)
        assert isinstance(sd.dateX, dt.datetime)
        assert sd.dateX.tzinfo is None
        assert isinstance(sd.posHQ, PosHQ)
        assert sd.aggressionOccupants == [1, []]
        assert _A3A_fuelAmountleftArray_conforms_to_type(sd.A3A_fuelAmountleftArray)
        assert sd.traderPosition is None
        assert isinstance(sd.params, Params)

    @pytest.fixture
    def complex_sample_str(self, save_data_v12_dict: _JSONDictNode) -> str:
        """Return sample data `str`."""
        dict_ = save_data_v12_dict.copy()
        overrides = msgspec_json.decode(_JSON_OVERRIDES_PATH.read_text())
        dict_.update(**overrides)
        return json.dumps(dict_)

    def test_complex_case(self, complex_sample_str: str) -> None:
        """Test that `SaveData` can be created from a more complex JSON `str`."""
        sd = SaveData.from_json_str(complex_sample_str)
        assert sd.DLC == ["CSLA", "VN"]
        assert sd.HQKnowledge == [0.205547, 0, [], []]
        assert sd.aggressionOccupants == [1, [[19.2, -0.2], [-4.25, 0.25]]]
        assert _A3A_fuelAmountleftArray_conforms_to_type(sd.A3A_fuelAmountleftArray)
        assert sd.traderPosition == Position2D(x=1977.09, y=412.31)
        # minesX
        # aapostsFIA
        # atpostsFIA
        # hmgpostsFIA
        # garrison
        # wurzelGarrison

    def test_from_json_file(self, save_data_path: Path) -> None:
        """Test that `SaveData` can be created from a JSON file."""
        # arrange
        # act
        sd = SaveData.from_json_file(save_data_path)
        # assert
        assert isinstance(sd, SaveData)


def _A3A_fuelAmountleftArray_conforms_to_type(
    value: list[tuple[Position, float]],
) -> bool:
    return all(
        (
            isinstance(value, list),
            all(isinstance(item, tuple) for item in value),
            all(isinstance(item[0], Position) for item in value),
            all(isinstance(item[1], float) for item in value),
        )
    )
