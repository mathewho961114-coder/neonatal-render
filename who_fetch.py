"""Fetch SDG 3.2.2 observations from the WHO GHO OData API."""
import json
import math
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode, urlparse
from urllib.request import Request, urlopen

COUNTRIES = {"JPN": "日本", "KOR": "南韓", "CHN": "中國", "USA": "美國", "CAN": "加拿大", "GBR": "英國", "FRA": "法國", "DEU": "德國", "ITA": "義大利", "AUS": "澳洲", "IND": "印度", "BRA": "巴西", "NGA": "奈及利亞", "ZAF": "南非", "SWE": "瑞典"}
API = "https://ghoapi.azureedge.net/api/WHOSIS_000003"
DEST = Path(__file__).resolve().parent / "data" / "who_neonatal.json"


def normalize(rows):
    result, seen = [], set()
    for row in rows:
        code, year, value = row.get("SpatialDim"), row.get("TimeDim"), row.get("NumericValue")
        if code not in COUNTRIES or row.get("Dim1") != "SEX_BTSX" or value is None:
            continue
        if not isinstance(year, int) or not isinstance(value, (float, int)) or not math.isfinite(value) or value < 0:
            raise ValueError("Invalid WHO observation")
        key = code, year
        if key in seen:
            raise ValueError(f"Duplicate WHO observation: {key}")
        seen.add(key)
        low, high = row.get("Low"), row.get("High")
        if (low is not None and (not isinstance(low, (float, int)) or not math.isfinite(low) or low < 0 or low > value)) or (high is not None and (not isinstance(high, (float, int)) or not math.isfinite(high) or high < value)):
            raise ValueError(f"Invalid uncertainty bounds: {key}")
        result.append({"country": code, "year": year, "value": value, "lower": low, "upper": high})
    return sorted(result, key=lambda x: (x["country"], x["year"]))


def fetch():
    country_filter = " or ".join("SpatialDim eq '%s'" % c for c in COUNTRIES)
    url = API + "?" + urlencode({"$filter": "(" + country_filter + ") and Dim1 eq 'SEX_BTSX'"})
    rows = []
    while url:
        if urlparse(url).hostname != "ghoapi.azureedge.net" or urlparse(url).scheme != "https":
            raise ValueError("Unexpected API pagination URL")
        with urlopen(Request(url, headers={"Accept": "application/json", "User-Agent": "NeonatalDashboard/1.0"}), timeout=60) as response:
            payload = json.load(response)
        rows.extend(payload["value"])
        url = payload.get("@odata.nextLink")
    observations = normalize(rows)
    missing = set(COUNTRIES) - {row["country"] for row in observations}
    if missing:
        raise ValueError("No observations for: " + ", ".join(sorted(missing)))
    return {"source": "WHO Global Health Observatory", "source_url": API, "indicator": "WHOSIS_000003", "retrieved_at": datetime.now(timezone.utc).isoformat(), "countries": COUNTRIES, "observations": observations}


def main():
    payload = fetch()
    DEST.parent.mkdir(parents=True, exist_ok=True)
    temp_name = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=DEST.parent, delete=False) as handle:
            temp_name = handle.name
            json.dump(payload, handle, ensure_ascii=False, indent=2, allow_nan=False)
        os.replace(temp_name, DEST)
    finally:
        if temp_name and os.path.exists(temp_name):
            os.unlink(temp_name)
    print(f"Saved {len(payload['observations'])} observations across {len(COUNTRIES)} countries to {DEST}")



if __name__ == "__main__":
    main()
