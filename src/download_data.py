"""Refresh the What a Waste file this project uses. A newer file will change the results."""
import datetime
import hashlib
import json
import urllib.request

import worldbank as wb


def main():
    """Download the raw file and record its date and checksum."""
    path = wb.ROOT / "data" / "sources.json"
    source = json.loads(path.read_text(encoding="utf-8"))[0]
    with urllib.request.urlopen(source["url"], timeout=180) as reply:
        body = reply.read()
    if body[:2] != b"PK":
        raise SystemExit("The server did not return an Excel file. Try again later.")
    (wb.ROOT / source["file"]).write_bytes(body)
    source |= {"retrieved": datetime.date.today().isoformat(), "sha256": hashlib.sha256(body).hexdigest()}
    wb.write_json(path, [source])
    print("downloaded; check the last updated date at", source["page"])


if __name__ == "__main__":
    main()
