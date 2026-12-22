"""
Update City of Ekurhuleni 2026/27 (effective 2026-07-01) to the NERSA-aligned Schedule 2.

Source: CoE "Schedule 2: Supply of Electricity Tariffs for the 2026/2027 Financial
Year", version 2026.07.30, signed. Cover page: "Tariffs based on NERSA's approved
tariffs - 23 May 2026. Noted and adopted by Council per resolution A-ENG BU
(06-2026) on 30 July 2026." VAT excluded. Start date 01 July 2026.
https://www.ekurhuleni.gov.za/wp-content/uploads/2026/07/Schedule-2-of-Electricity-Tariffs-2026-27-aligned-with-NERSA-rates-approved-on-23-May-2026-v.26.07.30-signed.pdf
It supersedes version 2026.04.15 (Council 20 April 2026), which the 2026-07-01
version followed (built from the March draft by scripts/add_coe_2026.py). Every
value below also equals the NERSA "Capturing of approved tariffs 4 August 2026"
workbook, Gauteng rows 80-298, to the cent.

Mapping (unchanged from add_coe_2026.py)
----------------------------------------
* Basic charge -> service_r_month; network access charge (NAC, R/kVA) ->
  capacity_r_kva_month; demand charge (R/kVA) -> demand_r_kva_month.
  Tariff B capacity is R/Ampere, as before.
* Engine "CoE Tariff D1 LV TOU (NAC<1MVA)" holds Tariff E at 230/400 V. The
  name is kept so saved designs keep resolving.
* Export credits are unchanged (C/D/E/J 152.85 / 104.53, B 114.61) and are
  asserted, not rewritten.

Judgement calls (see CHANGELOG 1.37.0)
--------------------------------------
* Season labels. The schedule prints Tariff B energy as R3.35/kWh under "High
  Demand Season" and R4.23 under "Low Demand Season" (p10), and Tariff C demand
  as 267.87 high / 321.46 low (p12). NERSA's workbook has both the other way
  round, and high season is the dearer season everywhere else in both documents.
  NERSA's reading is loaded: B energy HD 423.00 / LD 335.00.
* Tariff C seasonal demand. The engine has one demand rate per tariff, so
  demand_r_kva_month holds the 12-month weighted average
  (3 high-season months x high + 9 low-season months x low) / 12. The seasonal
  rates are kept in other_charges for display.
* D4 (above 11 kV) basic charge R940.51 is loaded as published (both the City
  and NERSA print it), although it is far below the R6 154.69 at lower voltages.

Idempotent: re-running sets the same values.
"""
import json
from pathlib import Path

JSON_PATH = Path(__file__).resolve().parent.parent / "tariff_engine" / "tariff_data.json"
PROVIDER = "City of Ekurhuleni"
EFFECTIVE = "2026-07-01"

XHD, XLD = 152.85, 104.53

# Tariff C seasonal demand (R/kVA/month): (high Jun-Aug, low Sep-May), NERSA reading
C_DEMAND = {
    "CoE Tariff C LV (230/400V)": (321.46, 267.87),               # C.2.x.1
    "CoE Tariff C LV Direct from Substation": (315.69, 263.12),   # C.2.x.2
    "CoE Tariff C MV (>230/400V & <=11kV)": (309.93, 258.28),     # C.2.x.3
}


def c_avg(name):
    hd, ld = C_DEMAND[name]
    return round((3 * hd + 9 * ld) / 12, 2)


# name: (basic R/month, demand R/kVA, capacity, HD (P, S, O), LD (P, S, O), export)
# flat tariffs give one c/kWh per season. Page refs are to the July schedule.
RATES = {
    "CoE Tariff B Mixed Three Phase":                         # p10
        (82.92, 0, 27.97, 423.00, 335.00, (114.61, 114.61)),
    "CoE Tariff C LV (230/400V)":                             # p12-13
        (4338.39, c_avg("CoE Tariff C LV (230/400V)"), 93.21, 503.00, 247.00, (XHD, XLD)),
    "CoE Tariff C LV Direct from Substation":
        (4338.39, c_avg("CoE Tariff C LV Direct from Substation"), 91.56, 493.44, 240.01, (XHD, XLD)),
    "CoE Tariff C MV (>230/400V & <=11kV)":
        (6157.36, c_avg("CoE Tariff C MV (>230/400V & <=11kV)"), 89.90, 485.33, 234.59, (XHD, XLD)),
    "CoE Tariff D1 LV TOU (NAC<1MVA)":                        # p20, Tariff E 230/400 V
        (3345.78, 172.38, 115.40, (1184.71, 346.37, 214.05), (388.18, 255.37, 194.90), (XHD, XLD)),
    "CoE Tariff D2 LV TOU Direct (NAC>=1MVA)":                # p15-17, D.x.1
        (6154.69, 151.93, 91.15, (956.48, 329.73, 195.89), (355.59, 229.22, 178.20), (XHD, XLD)),
    "CoE Tariff D3 MV TOU (NAC>=1MVA)":                       # D.x.2
        (6154.68, 149.18, 89.51, (908.69, 319.68, 192.36), (338.03, 221.70, 174.80), (XHD, XLD)),
    "CoE Tariff D4 HV TOU (NAC>=1MVA)":                       # D.x.3
        (940.51, 138.15, 82.83, (842.22, 294.41, 178.18), (312.98, 205.48, 161.80), (XHD, XLD)),
    "CoE Tariff E LV TOU Direct (NAC<1MVA)":                  # p20
        (3901.68, 163.92, 100.74, (1258.86, 359.80, 212.02), (383.06, 251.51, 188.80), (XHD, XLD)),
    "CoE Tariff E MV TOU (NAC<1MVA)":
        (6195.35, 160.74, 98.80, (1236.39, 354.10, 208.10), (375.91, 246.78, 185.19), (XHD, XLD)),
    "CoE Tariff E HV TOU (NAC<1MVA)":
        (6195.35, 148.89, 91.45, (1144.71, 327.72, 192.73), (348.05, 228.53, 171.50), (XHD, XLD)),
    "CoE Tariff J MV/HV Close-Coupled (NAC>=1MVA)":           # p29
        (12858.09, 92.78, 63.63, (918.72, 292.09, 177.04), (335.00, 231.67, 159.66), (XHD, XLD)),
}


def energy(hd, ld):
    hd = hd if isinstance(hd, tuple) else (hd,) * 3
    ld = ld if isinstance(ld, tuple) else (ld,) * 3
    return {"HD": dict(zip("PSO", hd)), "LD": dict(zip("PSO", ld))}


def c_demand_note(name):
    hd, ld = C_DEMAND[name]
    note = ("Seasonal demand charge. demand_r_kva_month holds the 12-month weighted average "
            f"(3 x {hd:.2f} + 9 x {ld:.2f}) / 12 = {c_avg(name):.2f}. Season labels follow NERSA; "
            "the City's schedule (v2026.07.30 p12) prints them the other way round")
    return [
        {"label": "Demand charge, high demand season (Jun-Aug)", "value": hd, "unit": "R/kVA/month", "note": note},
        {"label": "Demand charge, low demand season (Sep-May)", "value": ld, "unit": "R/kVA/month", "note": note},
    ]


def main():
    with open(JSON_PATH, encoding="utf-8") as f:
        data = json.load(f)

    version = next(v for v in data["providers"][PROVIDER]["versions"] if v["effective"] == EFFECTIVE)
    assert set(version["tariffs"]) == set(RATES), sorted(version["tariffs"])
    for name, (basic, demand, capacity, hd, ld, (xhd, xld)) in RATES.items():
        t = version["tariffs"][name]
        exp = t["export_c_per_kwh"]
        assert all(exp["HD"][k] == xhd and exp["LD"][k] == xld for k in "PSO"), (name, exp)
        t["energy_c_per_kwh"] = energy(hd, ld)
        t["service_r_month"] = basic
        t["capacity_r_kva_month"] = capacity
        t["demand_r_kva_month"] = demand
        if name in C_DEMAND:
            t["other_charges"] = c_demand_note(name)

    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"{PROVIDER} {EFFECTIVE}: {len(RATES)} tariffs set from Schedule 2 v2026.07.30")
    for name in C_DEMAND:
        print(f"  {name}: demand average {c_avg(name)}")


if __name__ == "__main__":
    main()
