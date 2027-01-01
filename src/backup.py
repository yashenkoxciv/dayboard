"""Versioned portable JSON envelope for the complete database archive."""
import base64
import json
from datetime import datetime, timezone


class InvalidBackup(ValueError):
    pass


def encode_backup(archive: bytes) -> bytes:
    return json.dumps({
        "application": "dayboard", "version": 1,
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "encoding": "base64", "archive": base64.b64encode(archive).decode("ascii"),
    }, indent=2).encode("utf-8")


def decode_backup(data: bytes) -> bytes:
    try:
        obj = json.loads(data.decode("utf-8"))
        if not isinstance(obj, dict) or obj.get("application") != "dayboard" or obj.get("version") != 1 or obj.get("encoding") != "base64":
            raise ValueError()
        return base64.b64decode(obj["archive"], validate=True)
    except (ValueError, KeyError, TypeError, UnicodeError) as exc:
        raise InvalidBackup("Choose a valid Dayboard JSON backup. Nothing was changed.") from exc
