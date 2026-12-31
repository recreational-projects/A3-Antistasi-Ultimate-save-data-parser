"""Tests for `params` module."""

from itertools import chain
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from msgspec import json as msgspec_json

from a3_antistasi_ultimate_save_data_parser.params import Params

if TYPE_CHECKING:
    from collections.abc import Iterable

    from a3_antistasi_ultimate_save_data_parser.types import _JSONDictNode

_JSON_ADDITIONS_PATH = Path(__file__).parent / "params_extras.json"


class TestParams:
    """Tests for `Params` class."""

    @pytest.fixture
    def source_dict(self, base_sample_dict: _JSONDictNode) -> _JSONDictNode:
        """Return sample data `dict`."""
        return base_sample_dict["params"]

    def test_sample_data_contains_all_members(self, source_dict: _JSONDictNode) -> None:
        """Test that sample data contains keys for all non-derived `Param` fields."""
        # arrange
        _sub_params_types = Params._get_sub_params_types()
        _sub_params_handled_keys = _flattened_set(
            cls_.__struct_fields__ for cls_ in _sub_params_types.values()
        )
        handled_keys = (
            set(Params.__struct_fields__) | _sub_params_handled_keys
        ) - _sub_params_types.keys()
        # act
        # assert
        assert set(source_dict.keys()).issuperset(
            handled_keys - Params.__DERIVED_FIELDS__
        )

    def test_from_dict(self, source_dict: _JSONDictNode) -> None:
        """Test that `Params` can be created from a `dict`."""
        # arrange
        # act
        p = Params._from_dict(source_dict)
        # assert
        assert isinstance(p, Params)
        assert p.A3A_flagGarageBlock == 0
        _sub_params_types = Params._get_sub_params_types()
        for sub_param in _sub_params_types:
            assert isinstance(getattr(p, sub_param), _sub_params_types[sub_param])

        assert p.basic.gameMode == 1

    def test_all_relevant_source_keys_included(
        self, source_dict: _JSONDictNode
    ) -> None:
        """Test that a Params instance includes all relevant source keys."""
        # arrange
        # act
        p = Params._from_dict(source_dict)
        # assert
        _sub_params_types = Params._get_sub_params_types()
        _p_sub_params_relevant_keys = set(
            chain.from_iterable(
                getattr(p, sub_param).__struct_fields__
                for sub_param in _sub_params_types
            )
        )
        my_params_relevant_keys = (
            (set(p.__struct_fields__) | _p_sub_params_relevant_keys)
            - _sub_params_types.keys()
            - Params.__DERIVED_FIELDS__
            - Params._keys_to_ignore(source_dict)
        )
        assert my_params_relevant_keys == source_dict.keys() - Params._keys_to_ignore(
            source_dict
        )

    @pytest.fixture
    def source_dict_with_extras(self, source_dict: _JSONDictNode) -> _JSONDictNode:
        """Return sample data `str`."""
        dict_ = source_dict
        extras = msgspec_json.decode(_JSON_ADDITIONS_PATH.read_text())
        dict_.update(**extras)
        return dict_

    def test_from_dict_with_extras(
        self, source_dict_with_extras: _JSONDictNode
    ) -> None:
        """Test that `Params` can be created from a `dict`."""
        # arrange
        # act
        p = Params._from_dict(source_dict_with_extras)
        # assert
        assert p.extra["extra_key"] == "extra_value"


def _flattened_set(iterable: Iterable[Iterable[object]]) -> set[object]:
    return set(chain.from_iterable(iterable))
