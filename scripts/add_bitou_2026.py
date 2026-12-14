"""
Add Bitou Local Municipality (Plettenberg Bay): 2025/26 and 2026/27 business tariffs.

Sources (ex VAT, rand values stored as c/kWh):
* 2025-07-01: Bitou "Annexure D - Final Tariffs 2025-2028", COST OF SUPPLY section,
  "Budget Year 2025-2026" column: p19 (1.4.4 Commercial SSEG three phase), p21
  (2.3.8 commercial three phase 30A-100A, 3.1 Normal Bulk LV/HV), p22 (bulk HV),
  p23 (3.2 TOU LV/HV). The PDF also has a parallel NON-COST OF SUPPLY schedule
  (pp3-14). The cost of supply schedule is the one NERSA built 2026/27 on: every
  approved 2026/27 basic, demand, access and reactive charge is exactly this
  column x 1.06.
* 2026-07-01: NERSA "Capturing of approved tariffs 4 August 2026", sheet "Western
  Cape", section "Bitou Municipality - 12.12%" (rows 306-526). The PDF's own
  2026/27 column (+9.90% CoS, +3.94% non-CoS) is an outer-year projection and was
  NOT what NERSA approved; it is not used.

Mapping: Network Demand Charge (monthly max demand) -> demand_r_kva_month;
Network Access Charge (higher of NMD, min 60 kVA, or 12-month max demand) ->
capacity_r_kva_month; Basic Charge -> service_r_month. TOU follows the Eskom
Megaflex clock (HD June-August), so tou_schedule is the default "eskom".

Corrections and assumptions
---------------------------
* p23 2025/26 TOU HV Low Demand row is misaligned in the PDF (Peak 1.11946 <
  Standard 2.07336). Stored as Peak 2.07336, Standard 1.47337 and Off-Peak
  0.98929 R/kWh (= LV 1.04136 x 0.95, the 5% LV/HV step the schedule states).
  NERSA's 2026/27 HV LD rates are exactly 1.35 / 1.25 / 1.25 x these values.
* Commercial three phase tariffs carry the 100A basic charge (per-amp rate in
  other_charges so smaller breakers can be rescaled).
* No export credit is published for Bulk or TOU customers; export is null.
  SSEG export (credit only, annual net consumer, plant < 1 MW) is on the
  commercial SSEG three phase tariff only.

Idempotent: re-running replaces the provider in place.
"""
import json
from pathlib import Path

JSON_PATH = Path(__file__).resolve().parent.parent / "tariff_engine" / "tariff_data.json"
PROVIDER = "Bitou Local Municipality"

BULK_LV, BULK_HV = "Bitou Bulk LV (<500 V)", "Bitou Bulk HV (500 V to 66 kV)"
TOU_LV, TOU_HV = "Bitou TOU LV (<500 V)", "Bitou TOU HV (500 V to 66 kV)"
COM_3P, SSEG_3P = "Bitou Commercial Three Phase 100A", "Bitou Commercial SSEG Three Phase 100A"


def c(rand):
    """R/kWh -> c/kWh."""
    return round(rand * 100, 4)


def energy(hd, ld):
    """hd, ld are (peak, standard, off-peak) in c/kWh."""
    return {"HD": dict(zip("PSO", hd)), "LD": dict(zip("PSO", ld))}


def flat(rate):
    return energy((rate,) * 3, (rate,) * 3)


def bulk(rate, basic, demand, access):
    return {"type": "municipal_flat", "energy_c_per_kwh": flat(rate), "export_c_per_kwh": None,
            "service_r_month": basic, "capacity_r_kva_month": access, "demand_r_kva_month": demand}


def tou(hd, ld, basic, demand, access, reactive_c):
    return {"type": "municipal_tou", "energy_c_per_kwh": energy(hd, ld), "export_c_per_kwh": None,
            "service_r_month": basic, "capacity_r_kva_month": access, "demand_r_kva_month": demand,
            "other_charges": [{"label": "Reactive energy charge", "value": reactive_c, "unit": "c/kVArh",
                               "note": "kVArh above 30% of kWh in peak and standard, high-demand season only"}]}


def commercial(rate, per_amp, export=None, basic=None):
    return {"type": "municipal_flat", "energy_c_per_kwh": flat(rate),
            "export_c_per_kwh": flat(export) if export is not None else None,
            "service_r_month": basic if basic is not None else round(per_amp * 100, 2),
            "capacity_r_kva_month": 0, "demand_r_kva_month": 0,
            "other_charges": [{"label": "Basic charge per ampere", "value": per_amp, "unit": "R/A/month",
                               "note": "service_r_month is the 100A breaker; scale for smaller breakers"}]}


V2025 = {  # PDF cost of supply schedule, Budget Year 2025-2026 column
    BULK_LV: bulk(c(1.32854), 1797.51, 380.26055, 95.59523),
    BULK_HV: bulk(c(1.26204), 1797.51, 361.11182, 90.77556),
    TOU_LV: tou((c(6.36605), c(2.03793), c(1.17835)), (c(2.18253), c(1.55072), c(1.04136)),
                1797.51, 104.67, 84.02, c(0.30867)),
    TOU_HV: tou((c(6.04773), c(1.93599), c(1.11946)), (c(2.07336), c(1.47337), c(1.04136 * 0.95)),
                1797.51, 113.94, 91.47, c(0.26931)),
    COM_3P: commercial(c(2.87272), 73.91959),
    SSEG_3P: commercial(c(2.87272), 73.91959, export=c(1.28729)),
}

V2026 = {  # NERSA approved, Capturing of approved tariffs 4 August 2026 (c/kWh as published)
    BULK_LV: bulk(199.29, 1905.36, 403.07, 101.33),
    BULK_HV: bulk(189.31, 1905.36, 382.78, 96.23),
    TOU_LV: tou((732.17, 229.28, 147.30), (317.25, 209.90, 161.79), 1905.36, 110.95, 89.06, 32.72),
    TOU_HV: tou((665.31, 217.82, 131.54), (279.93, 184.19, 123.66), 1905.36, 120.78, 96.99, 31.65),
    COM_3P: commercial(330.39, 78.36, basic=7836.00),
    SSEG_3P: commercial(416.57, 78.3548, export=149.78, basic=7835.48),
}

if __name__ == "__main__":
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    data["providers"][PROVIDER] = {
        "escalation_month": 7, "escalation_day": 1,
        "versions": [{"effective": "2025-07-01", "tariffs": V2025},
                     {"effective": "2026-07-01", "tariffs": V2026}]}
    JSON_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{PROVIDER}: {len(V2025)} tariffs x 2 versions")
