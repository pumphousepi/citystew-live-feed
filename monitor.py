
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

WEBSITE = "https://citystew.com"
DATA = Path("data")
DATA.mkdir(exist_ok=True)

history_file = DATA / "history.json"

history = (
    json.loads(history_file.read_text())
    if history_file.exists()
    else []
)

start = time.perf_counter()
status_code = None

try:
    request = Request(
        WEBSITE,
        headers={"User-Agent": "CityStew-Cloud-Monitor/1.0"}
    )

    with urlopen(request, timeout=10) as response:
        status_code = response.status

except HTTPError as error:
    status_code = error.code

except Exception:
    pass

response_time = round(
    (time.perf_counter() - start) * 1000, 2
)

status = (
    "ONLINE"
    if status_code is not None and 200 <= status_code < 300
    else "OFFLINE"
)

timestamp = datetime.now(timezone.utc).isoformat()

record = {
    "timestamp": timestamp,
    "status": status,
    "status_code": status_code,
    "response_time": response_time
}

history.append(record)
history = history[-2016:]

online = [
    row for row in history
    if row["status"] == "ONLINE"
]

stats = {
    "website": WEBSITE,
    "availability": round(
        len(online) / len(history) * 100, 2
    ),
    "average_response_ms": round(
        sum(row["response_time"] for row in online)
        / len(online), 2
    ) if online else None,
    "total_checks": len(history),
    "status": status,
    "last_recorded_status": status,
    "http_status": status_code,
    "latest_response_ms": response_time,
    "last_checked": timestamp,
    "monitoring_interval_seconds": 300
}

history_file.write_text(json.dumps(history, indent=2))

(DATA / "stats.json").write_text(
    json.dumps(stats, indent=2)
)

print(json.dumps(stats, indent=2))
