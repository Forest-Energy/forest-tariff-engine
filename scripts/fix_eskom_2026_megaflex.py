"""
Complete Eskom Megaflex 2026/27 (non-local authority, effective 2026-04-01).

Source: Eskom "Schedule of standard prices for Eskom tariffs 1 April 2026 to
31 March 2027", Table 1 Megaflex non-local authority tariff, and the matching
workbook Eskom-tariffs-1-April-2026-Public.xlsm, sheet "Megaflex NLA" (2026-27
tariffs folder, Eskom). VAT excluded.

Before this fix Megaflex carried only the distribution network capacity charge,
no network demand charge and the Miniflex <=100 kVA service charge (CHANGELOG
1.9.0 and 1.10.0 "Known gaps"). Energy, legacy, ancillary, electrification and
affordability charges were already right (116 values checked against the
workbook, 0 differences) and are not touched.

What is set
-----------
* generation_capacity_r_kva_month: generation capacity charge, per voltage,
  the same in every zone (5.29 / 12.27 / 9.28 / 10.65).
* network_capacity_r_kva_month: transmission network charge (per zone and
  voltage) + distribution network capacity charge (per voltage) + urban low
  voltage subsidy charge (>= 66 kV only). Same build-up as Miniflex, whose
  network capacity equals Megaflex transmission + distribution capacity.
* capacity_r_kva_month: generation + network, as for Miniflex and Ruraflex.
* demand_charge_kva: distribution network demand charge, R/kVA/month by
  voltage (52.65 / 26.29 / 10.36 / 0). Eskom bills it on chargeable demand in
  peak and standard periods; the engine applies it to monthly maximum demand.
* service_charge_tiers: Megaflex has two categories only, > 1 MVA
  (R215.91 service + R21.07 admin per POD per day) and key customers
  (R1 216.44 + R21.07). service_charge_pa = 215.91 x 365.

Not modelled: reactive energy charge (34.49 c/kVArh, high season).
Idempotent: re-running sets the same values.
"""
import json
from pathlib import Path

JSON_PATH = Path(__file__).resolve().parent.parent / "tariff_engine" / "tariff_data.json"
EFFECTIVE = "2026-04-01"
NAME = "Eskom Megaflex"

VOLTS = ["<500V", ">=500V<66kV", ">=66kV<=132kV", ">132kV"]
GEN = dict(zip(VOLTS, [5.29, 12.27, 9.28, 10.65]))
DX_CAPACITY = dict(zip(VOLTS, [42.66, 39.13, 14.16, 0.0]))
DX_DEMAND = dict(zip(VOLTS, [52.65, 26.29, 10.36, 0.0]))
ULV_SUBSIDY = dict(zip(VOLTS, [0.0, 0.0, 11.09, 11.09]))
TX = {
    "<=300km": dict(zip(VOLTS, [11.56, 11.15, 10.17, 17.77])),
    ">300-600km": dict(zip(VOLTS, [11.68, 11.26, 10.28, 17.96])),
    ">600-900km": dict(zip(VOLTS, [11.80, 11.37, 10.38, 18.12])),
    ">900km": dict(zip(VOLTS, [11.92, 11.47, 10.47, 18.30])),
}
SERVICE_TIERS = {
    "_note": ("Service + admin charge by customer category, R/POD/day ex VAT. Megaflex has only "
              "the > 1 MVA category (one open bracket) and key customers."),
    "nmd_brackets": [{"max_kva": None, "service_r_per_pod_per_day": 215.91, "admin_r_per_pod_per_day": 21.07}],
    "key_customer": {"service_r_per_pod_per_day": 1216.44, "admin_r_per_pod_per_day": 21.07},
}


def main():
    with open(JSON_PATH, encoding="utf-8") as f:
        data = json.load(f)
    version = next(v for v in data["eskom"]["versions"] if v["effective"] == EFFECTIVE)
    t = version["tariffs"][NAME]
    assert t["zones"] == list(TX) and t["voltages"] == VOLTS, (t["zones"], t["voltages"])
    old_cap = t["capacity_r_kva_month"]
    assert all(abs(old_cap[z][v] - DX_CAPACITY[v]) < 1e-9 or "network_capacity_r_kva_month" in t
               for z in TX for v in VOLTS), "unexpected Megaflex capacity: not the bare distribution charge"

    network = {z: {v: round(TX[z][v] + DX_CAPACITY[v] + ULV_SUBSIDY[v], 2) for v in VOLTS} for z in TX}
    gen = {z: dict(GEN) for z in TX}
    t["generation_capacity_r_kva_month"] = gen
    t["network_capacity_r_kva_month"] = network
    t["capacity_r_kva_month"] = {z: {v: round(gen[z][v] + network[z][v], 2) for v in VOLTS} for z in TX}
    t["demand_charge_kva"] = dict(DX_DEMAND)
    t["service_charge_tiers"] = SERVICE_TIERS
    t["service_charge_pa"] = round(215.91 * 365, 2)

    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"{NAME} {EFFECTIVE}: capacity split, network demand and service tiers set")
    print("  >900km capacity:", t["capacity_r_kva_month"][">900km"])


if __name__ == "__main__":
    main()
