from pathlib import Path

import openair
import pytest
from openair.model import convert_raw_airspace

from .conftest import EXAMPLES


@pytest.mark.parametrize("path", sorted(EXAMPLES.iterdir()), ids=lambda p: p.name)
def test_every_example_parses(path: Path) -> None:
    raw = openair.parse_file(path)
    assert raw
    for r in raw:
        convert_raw_airspace(r)
