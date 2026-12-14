"""
Correct the Hessequa 2026/27 tariffs (effective 2026-07-01) to Hessequa's final tariff list.

Source: Hessequa Municipality "FINAL ELECTRICITY TARIFFS 2026/2027", Annexure A
2026/2027 Tariffs (Final) English, 27 May 2026, p6 section 3.3 "TARIFF - BULK
CONSUMERS" and p7 section 3.7 "SSEG TARIFF: Buy-back". VAT excluded column.
https://www.hessequa.gov.za/wp-content/uploads/2026/06/Annexure-A_20262027-TARIFFS-Final-English-27-May-2026_compressed.pdf
Agrees with NERSA's Decision and Reasons for Decision for Hessequa (FY2026/27)
and the NERSA "Capturing of approved tariffs 4 August 2026" workbook, Western
Cape rows 1540-1548 (energy 175.91 c/kWh; the March draft's 175.92 is superseded).

Why: the 2026-07-01 version held Breede Valley's rates under the Hessequa names
(basic R1 455.65, energy 280.48 c/kWh, demand R350.43 / R319.13 per kVA).

Mapping
-------
* Basic charge per month -> service_r_month.
* "Bulk ... per kVA" (R/kVA per month) -> demand_r_kva_month. No separate
  network access charge, so capacity_r_kva_month stays 0.
* Energy consumption (R/kWh x 100) -> one c/kWh value in all six cells.
* SSEG buy-back "Feed-in rate" R1.24/kWh is a single municipality-wide rate
  -> export_c_per_kwh 124.00 in all six cells.

The 2025-07-01 version is not touched (see CHANGELOG 1.37.0 notes).
Idempotent: re-running sets the same values.
"""
import json
from pathlib import Path

JSON_PATH = Path(__file__).resolve().parent.parent / "tariff_engine" / "tariff_data.json"
PROVIDER = "Hessequa"
EFFECTIVE = "2026-07-01"

ENERGY = 175.91   # R1.7591/kWh, EL11 / EL13
EXPORT = 124.00   # R1.24/kWh SSEG buy-back
# name: (basic R/month, demand R/kVA/month)
RATES = {
    "Hessequa Bulk 71 to 500 kVA": (6566.09, 405.12),          # BE07, EL12
    "Hessequa Bulk Greater than 500 kVA": (14466.46, 405.12),  # BEH001, EL14
}


def six(v):
    return {"HD": {"P": v, "S": v, "O": v}, "LD": {"P": v, "S": v, "O": v}}


def main():
    with open(JSON_PATH, encoding="utf-8") as f:
        data = json.load(f)

    version = next(v for v in data["providers"][PROVIDER]["versions"] if v["effective"] == EFFECTIVE)
    assert set(version["tariffs"]) == set(RATES), sorted(version["tariffs"])
    for name, (basic, demand) in RATES.items():
        t = version["tariffs"][name]
        t["energy_c_per_kwh"] = six(ENERGY)
        t["export_c_per_kwh"] = six(EXPORT)
        t["service_r_month"] = basic
        t["capacity_r_kva_month"] = 0
        t["demand_r_kva_month"] = demand

    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"{PROVIDER} {EFFECTIVE}: {len(RATES)} tariffs set from the final 2026/27 list")


if __name__ == "__main__":
    main()
