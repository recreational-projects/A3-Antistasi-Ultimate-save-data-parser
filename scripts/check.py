"""Run with e.g.:
```
uv run scripts/check.py tests/base_sample.json
```

Uses the editable version of the package so that dev changes are reflected.
"""  # noqa: D205, D400, D415
# /// script
# dependencies = [
#     "a3-antistasi-ultimate-save-data-parser",
#     "rich>=15.0.0",
# ]
# [tool.uv.sources]
# a3-antistasi-ultimate-save-data-parser = { path = ".." , editable = true }
# ///

from argparse import ArgumentParser
from dataclasses import dataclass
from itertools import chain
from pathlib import Path
from typing import TYPE_CHECKING, Self

from msgspec import ValidationError, structs
from msgspec import json as msgspec_json

# pyrefly: ignore[missing-import]
from rich.pretty import pprint

from a3_antistasi_ultimate_save_data_parser.params import (
    Params,
    _is_non_data_key,
    _sub_params_fields,
)
from a3_antistasi_ultimate_save_data_parser.player_data import (
    _SOURCE_PLAYER_FIELDS_PREFIX,
    _steam_id_64_from_player_data_key,
)
from a3_antistasi_ultimate_save_data_parser.save_data import SaveData

if TYPE_CHECKING:
    from collections.abc import Iterable

    from a3_antistasi_ultimate_save_data_parser.types import _JSONDictNode

PROJECT_ROOT = Path(__file__).parent.parent
_INDENT = 4 * " "


@dataclass(kw_only=True)
class CheckResult:
    """Result of checking a save data file."""

    a3u_version: str
    missing_root_keys: set[str]
    extra_root_keys: set[str]
    player_keys: set[str]
    missing_params_keys: set[str]
    extra_params_keys: set[str]

    @classmethod
    def from_dict(cls, dict_: _JSONDictNode) -> Self:
        """Construct an instance from a JSON `dict`."""
        missing_root_keys = (
            set(SaveData.__struct_fields__)
            - SaveData.__DERIVED_FIELDS__
            - set(dict_.keys())
        )
        player_keys = {
            key
            for key in dict_
            if key.startswith(_SOURCE_PLAYER_FIELDS_PREFIX)
            and _steam_id_64_from_player_data_key(key)
        }
        extra_root_keys = (
            set(dict_.keys()) - set(SaveData.__struct_fields__) - player_keys
        )
        _sub_params_keys = {f.name for f in _sub_params_fields()}
        params_handled_keys = (
            set(Params.__struct_fields__)
            | Params._keys_to_ignore(dict_)
            | _sub_params_keys
        )
        missing_params_keys = {
            field.name
            for field in structs.fields(Params)
            if field.name not in dict_["params"]
            and field.name not in Params.__DERIVED_FIELDS__
        }
        extra_params_keys = {
            k
            for k in set(dict_["params"].keys() - params_handled_keys - player_keys)
            if not _is_non_data_key(k)
        }

        return cls(
            a3u_version=dict_["version"],
            missing_root_keys=missing_root_keys,
            extra_root_keys=extra_root_keys,
            player_keys=player_keys,
            missing_params_keys=missing_params_keys,
            extra_params_keys=extra_params_keys,
        )

    def _strs(self) -> list[str]:
        return [
            f"A3U version: {self.a3u_version}",
            f"missing_root_keys={self.missing_root_keys}",
            f"extra_root_keys={self.extra_root_keys}",
            f"Player keys in input root: {self.player_keys}",
            f"missing_params_keys={self.missing_params_keys}",
            f"extra_params_keys={self.extra_params_keys}",
        ]

    def __str__(self) -> str:
        return "\n".join(self._strs())


def main() -> None:
    """Check that the input JSON file contains all the required fields."""
    path = _parse_input_path()
    if not path.is_file():
        err_msg = f"Input path '{path}' is not a file."
        raise ValueError(err_msg)

    input_str = path.read_text()
    input_dict = msgspec_json.decode(input_str)
    result = CheckResult.from_dict(input_dict)
    print(result)

    print("\nAttempting to structure input dict `params` as `Params`:")
    try:
        Params._from_dict(input_dict["params"])
        print("OK")
    except TypeError as e:
        pprint(e)

    print("\nAttempting to decode input JSON `str` to `SaveData`:")
    try:
        SaveData.from_json_str(input_str)
        print("OK")
    except TypeError as e:
        pprint(e)
    except ValidationError as e:
        pprint(e)


def _parse_input_path() -> Path:
    arg_parser = ArgumentParser()
    arg_parser.add_argument("path", type=Path, help="Path to a JSON save data file")
    args = arg_parser.parse_args()
    return args.path


def _print_iterable(iterable: Iterable[str]) -> None:
    pprint(sorted(iterable))


def _flattened_set(iterable: Iterable[Iterable[object]]) -> set[object]:
    return set(chain.from_iterable(iterable))


if __name__ == "__main__":
    main()
