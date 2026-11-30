"""
Add eThekwini Business Net Billing to eThekwini Business Scale 1, 2026/27.

Business Net Billing is "only available as an addition to the Scale 1 Tariff
Structure". Sources (ex VAT), both agree:
  - eThekwini "tariff-rates-2026-2027.pdf" p13, Business Net Billing Tariff.
  - eThekwini final 2026/2027 tariff tables, printed pp227-228, "Proposed
    business embedded generation" (the table's EXPORT/IMPORT labels are
    swapped: the 122.60 "IMPORT" row is energy the customer puts onto the grid).

  - Feed-in energy rate: 122.60 c/kWh, all seasons and periods (single rate).
  - Ancillary network charge: R161.58/kVA/month on the inverter/generator size,
    all seasons, charged monthly while on net billing. One value for any
    supply voltage, so it is stored as a number (not a per-voltage table).

Scale 1 import energy (415.47 high / 400.89 low c/kWh) and the R528.16/month
service charge are unchanged. 2025/26 is not changed.
"""
import json
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "tariff_engine" / "tariff_data.json"

PROVIDER = "eThekwini"
EFFECTIVE = "2026-07-01"
TARIFF = "eThekwini Business Scale 1"
FEED_IN = 122.60
NETWORK_CHARGE = 161.58


def main() -> None:
    data = json.loads(PATH.read_text(encoding="utf-8"))
    versions = {v["effective"]: v for v in data["providers"][PROVIDER]["versions"]}
    if EFFECTIVE not in versions or TARIFF not in versions[EFFECTIVE]["tariffs"]:
        raise SystemExit(f"{TARIFF} not found in {EFFECTIVE}; aborting.")
    t = versions[EFFECTIVE]["tariffs"][TARIFF]
    flat = {"P": FEED_IN, "S": FEED_IN, "O": FEED_IN}
    t["export_c_per_kwh"] = {"HD": dict(flat), "LD": dict(flat)}
    t["export_network_charge_r_kva_month"] = NETWORK_CHARGE
    print(f"{EFFECTIVE}: {TARIFF} Business Net Billing set")
    PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
