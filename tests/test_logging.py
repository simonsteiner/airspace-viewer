import io
import logging

from flask.testing import FlaskClient


def test_skipped_airspace_is_logged_by_app_handler(client: FlaskClient) -> None:
    # One point is not a shape, so openair.geojson skips the airspace and warns
    data = b"AC R\nAN Lonely Point\nAL GND\nAH 1000ft MSL\nDP 46:00:00 N 008:00:00 E\n"
    handler = logging.getLogger("airspace_viewer").handlers[0]
    assert isinstance(handler, logging.StreamHandler)
    stream = io.StringIO()
    previous = handler.setStream(stream)
    try:
        client.post(
            "/upload",
            data={"file": (io.BytesIO(data), "lonely.txt")},
            content_type="multipart/form-data",
        )
    finally:
        handler.setStream(previous)
    assert "[WARNING] [openair.geojson] Skipping airspace 'Lonely Point'" in (
        stream.getvalue()
    )
