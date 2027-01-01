"""Tests for `params` module."""

from pathlib import Path
from typing import TYPE_CHECKING

from msgspec import NODEFAULT

from a3_antistasi_ultimate_save_data_parser._utils import required_fields
from a3_antistasi_ultimate_save_data_parser.params import Params, _sub_params_fields

if TYPE_CHECKING:
    from a3_antistasi_ultimate_save_data_parser.types import _JSONDictNode

_JSON_ADDITIONS_PATH = Path(__file__).parent / "params_extras.json"


class TestParams:
    """Tests for `Params` class."""

    def test_sample_data_contains_all_expected_members(
        self,
        save_data_dict: _JSONDictNode,
    ) -> None:
        """Test that sample data contains keys for all expected `Param` fields."""
        # arrange
        sample_data_keys = set(save_data_dict["params"].keys())
        root_expected_keys = required_fields(Params)
        sub_params_expected_keys = {
            f.name for f in _sub_params_fields() if f.default is NODEFAULT
        }
        expected_keys = root_expected_keys | sub_params_expected_keys
        # act
        # assert
        assert expected_keys - sample_data_keys == set()

    def test_from_dict(self, save_data_dict: _JSONDictNode) -> None:
        """Test that `Params` can be created from a `dict`."""
        # arrange
        # act
        p = Params._from_dict(save_data_dict["params"])
        # assert
        assert isinstance(p, Params)
        assert p.A3A_flagGarageBlock == 0
        _sub_params_types = Params._get_sub_params_types()
        for sub_param in _sub_params_types:
            assert isinstance(getattr(p, sub_param), _sub_params_types[sub_param])
