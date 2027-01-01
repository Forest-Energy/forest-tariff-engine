"""
Add the other sizes of Eskom Landrate and Businessrate (1 and 4) to both Eskom
version blocks: 2025/26 (effective 2025-04-01) and 2026/27 (effective 2026-04-01).
Sizes 2 and 3 are already there (add_eskom_landrate.py, add_eskom_businessrate.py)
and are not touched.

Sources, non-local authority, ex VAT column:
  2025/26: Eskom "Schedule of standard prices 2025_26", p25 Table 8 (Businessrate)
           and p37 Table 18 (Landrate). Version 2 of 24 April 2025 prints the same
           two tables as the 1 April 2025 version.
  2026/27: Eskom "Schedule of standard prices for 01 April 2026", p21 Table 5
           (Businessrate) and p43 Table 20 (Landrate).
  Checked against Eskom's tariff booklets: 2025/26 p23 and p38, 2026/27 p22 and p36
  (PDF pages). All agree.

Modelling: the same builders and rules as sizes 2 and 3. What differs by size:
  - Landrate 1 and Businessrate 1: same c/kWh as sizes 2 and 3, lower R/day.
  - Landrate 4: its own, higher energy charge; no service and administration charge.
  - Businessrate 4: its own, higher energy charge; no R/day charge at all.
  - Size 1 is single-phase 16 kVA, dual-phase 32 kVA or three-phase 25 kVA.
    Landrate 4 is single-phase 16 kVA. Businessrate 4 has the supplies of size 1.

Landrate Dx is not added as a tariff. It is one fixed R/POD/day for a supply
without a meter and has no energy rate, and a listed tariff must have a positive
one (1.29.1, test_every_tariff_has_a_positive_energy_rate). Eskom bases it on
Landrate 4, so Landrate 4 shows it in other_charges, which the engine ignores.
"""
import json
from pathlib import Path

from add_eskom_businessrate import businessrate
from add_eskom_landrate import landrate

PATH = Path(__file__).resolve().parent.parent / "tariff_engine" / "tariff_data.json"


def with_dx(tariff: dict, r_day: float) -> dict:
    tariff["other_charges"] = [{
        "label": "Landrate Dx, fixed charge instead of all others",
        "value": r_day,
        "unit": "R/POD/day",
        "note": "Single-phase supply up to 5 kVA without a meter; not used in calculations",
    }]
    return tariff


# effective date -> {tariff name: tariff dict}
ADDITIONS = {
    "2025-04-01": {
        "Eskom Landrate 1": landrate(
            energy=224.93, ancillary=0.41, network_demand=61.66,
            net_capacity_r_day=62.20, service_admin_r_day=24.50, gen_capacity_r_day=2.71,
        ),
        "Eskom Landrate 4": with_dx(landrate(
            energy=369.32, ancillary=0.41, network_demand=61.66,
            net_capacity_r_day=45.92, service_admin_r_day=0.0, gen_capacity_r_day=1.78,
        ), 87.00),
        "Eskom Businessrate 1": businessrate(
            energy=224.93, ancillary=0.41, network_demand=14.54, electrification=4.94,
            net_capacity_r_day=20.34, service_admin_r_day=14.70, gen_capacity_r_day=1.98,
        ),
        "Eskom Businessrate 4": businessrate(
            energy=350.09, ancillary=0.41, network_demand=14.54, electrification=4.94,
            net_capacity_r_day=0.0, service_admin_r_day=0.0, gen_capacity_r_day=0.0,
        ),
    },
    "2026-04-01": {
        "Eskom Landrate 1": landrate(
            energy=242.90, ancillary=0.45, network_demand=67.06,
            net_capacity_r_day=67.65, service_admin_r_day=26.65, gen_capacity_r_day=4.11,
        ),
        "Eskom Landrate 4": with_dx(landrate(
            energy=398.82, ancillary=0.45, network_demand=67.06,
            net_capacity_r_day=49.94, service_admin_r_day=0.0, gen_capacity_r_day=2.70,
        ), 94.62),
        "Eskom Businessrate 1": businessrate(
            energy=242.90, ancillary=0.45, network_demand=15.81, electrification=5.37,
            net_capacity_r_day=22.12, service_admin_r_day=15.99, gen_capacity_r_day=3.00,
        ),
        "Eskom Businessrate 4": businessrate(
            energy=378.06, ancillary=0.45, network_demand=15.81, electrification=5.37,
            net_capacity_r_day=0.0, service_admin_r_day=0.0, gen_capacity_r_day=0.0,
        ),
    },
}


def main() -> None:
    data = json.loads(PATH.read_text(encoding="utf-8"))
    versions = {v["effective"]: v for v in data["eskom"]["versions"]}
    for effective, tariffs in ADDITIONS.items():
        if effective not in versions:
            raise SystemExit(f"No Eskom version block for {effective}; aborting.")
        block = versions[effective]["tariffs"]
        for name in tariffs:
            if name in block:
                raise SystemExit(f"{name} already exists in {effective}; aborting.")
        block.update(tariffs)
        print(f"{effective}: added {', '.join(tariffs)}")
    PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
