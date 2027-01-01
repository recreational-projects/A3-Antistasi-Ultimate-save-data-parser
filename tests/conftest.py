"""Define package-level fixtures for testing."""

from pathlib import Path
from typing import TYPE_CHECKING

import msgspec
import pytest

if TYPE_CHECKING:
    from a3_antistasi_ultimate_save_data_parser.types import _JSONDictNode


_SAMPLE_DATA_FILES = {
    "v12": "default_game_a3u_v12-4-1.json",
    "v13": "default_game_a3u_v13-6-0.json",
}


@pytest.fixture(params=tuple(_SAMPLE_DATA_FILES.keys()))
def save_data_path(request: pytest.FixtureRequest) -> Path:
    """Return path to a versioned JSON sample."""
    return Path(__file__).parent / _SAMPLE_DATA_FILES[request.param]


@pytest.fixture
def save_data_str(save_data_path: Path) -> str:
    """Return versioned sample data `str`."""
    return save_data_path.read_text()


@pytest.fixture
def save_data_dict(save_data_str: str) -> _JSONDictNode:
    """Return versioned sample data `dict`."""
    return msgspec.json.decode(save_data_str)


@pytest.fixture
def save_data_v12_dict() -> _JSONDictNode:
    """Return v12 sample data `dict` for v12-specific integration tests."""
    path = Path(__file__).parent / _SAMPLE_DATA_FILES["v12"]
    return msgspec.json.decode(path.read_text())
