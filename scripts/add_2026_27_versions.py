"""
Add 2026/27 versions (effective 2026-07-01) for six providers that only had 2025/26:
Rustenburg, Msunduzi, Midvaal, Buffalo City, City of Mbombela and Ephraim Mogale.
Also renames the Midvaal Miniflex tariff, whose name held a double-encoded en dash, to
"Midvaal Miniflex TOU (200-5000 kVA)" in both versions; rates.py keeps the old
name resolving through _TARIFF_ALIASES.

Each new version starts from a copy of the provider's 2025/26 tariffs (type, TOU
schedule, other charges), then every rate below replaces the 2025/26 value. All
VAT excluded: energy and export c/kWh, basic R/month, demand and capacity
R/kVA/month. None means "no charge" (0) for scalars.

Sources (filed in the 2026-27 tariffs folder unless stated)
-----------------------------------------------------------
Rustenburg: Final MTREF 2026/27, Item 285 (Council 29 May 2026), Annexure B tariff
  book pp88-89, which applies NERSA's 9.01%. NERSA's workbook is loaded: it equals
  the book on 32 of 36 values; the book's Bulk MV 11 kV basic (5 388.84) and
  winter energy (349.67) come from a mistyped 2025/26 base (4 943.44 and 320.77
  against 4 939.44 and 329.77). The book and NERSA also list a legacy
  charge per kWh and a generation capacity charge per kVA, by supply area, as separate
  lines on every bulk and TOU tariff. Both are priced here at NERSA's values (workbook,
  Rustenburg items 8 to 13): the legacy charge is added to every energy rate, as
  rates.py does for Eskom, and the generation capacity charge to capacity_r_kva_month.
    Voltaire and Waterkloof (items 8, 10, 13): 23.02 c/kWh, R7.11/kVA
    Kroondal and Industries (items 9, 11):     24.81 c/kWh, R8.48/kVA
    33 kV, Kroondal and Industries (item 12):  24.53 c/kWh, R8.40/kVA
  The book prints R0.2282, R0.2458 and R0.2453/kWh and R7.04 and R8.40/kVA. It gives
  the generation capacity charge as "R/kVA" with no billing basis; it is priced with
  the network access charge (highest of NMD or 12-month maximum demand), as Eskom's
  is. RATES holds the published rates before both charges. The bulk tariffs exist
  once per supply area: the original names are Voltaire and Waterkloof; the
  "(Kroondal and Industries)" names are new and copy the 2025/26 rates into the
  2025-07-01 version so dates before 1 July 2026 resolve. Rustenburg and NERSA
  publish no TOU hours: the Eskom clock is an assumption.
Msunduzi: Approved Register of Tariffs and Charges 2026/2027 ("As per Nersa
  Approval"), equal to NERSA on every value. Loaded directly: the engine's
  2025/26 values are about 20% above Msunduzi's own 2025/26 register, so they
  were not escalated.
Midvaal: NERSA Decision and Reasons for Decision 2026/27 (+10.00%, decided
  30 April 2026); Council's 28 May 2026 schedule agrees except five 1c roundings.
City of Mbombela: Approved Electricity Tariffs 2026/2027 (Council 29 May 2026,
  NERSA approved under NER326), equal to NERSA on all 45 values. No SSEG tariff.
Buffalo City: BCMM Tariff Book 2026/2027 (Council approved 28 May 2026), a cost
  of supply restructure. NERSA's workbook values are loaded: the book rounds
  energy to whole cents of a rand (e.g. R2,12 for 211.6 c/kWh), under 0.5c off.
  Scales 4A and 4C now have seasonal demand charges: demand_r_kva_month holds the
  12-month weighted average (3 x high + 9 x low) / 12, seasonal rates in
  other_charges. SSEG/LSEG feed-in (1.3.1): 300 c/kWh high-season peak, 190 c/kWh
  for off-peak and standard in both seasons; the low-season peak is not stated,
  190 is loaded as the evident intent.
Ephraim Mogale: NERSA workbook (Limpopo) only; no 2026/27 municipal list is
  online. Commercial 3P-80A uses NERSA "Commercial Conventional 3P-80A"; 150A uses
  "Industrial Conventional 3P-150A" (no commercial 150A line). Feedback tariff
  202.52 c/kWh. Agriculture Three Phase 80A and 150A have no NERSA line: their
  2025/26 energy and basic charges are carried unchanged (flagged in CHANGELOG).

Idempotent: re-running rebuilds the same 2026-07-01 versions.
"""
import copy
import json
from pathlib import Path

JSON_PATH = Path(__file__).resolve().parent.parent / "tariff_engine" / "tariff_data.json"
EFFECTIVE = "2026-07-01"
OLD_MIDVAAL = "Midvaal Miniflex TOU (200" + "".join(map(chr, (0xC3, 0xA2, 0xE2, 0x201A, 0xAC, 0xE2, 0x20AC, 0x153))) + "5000 kVA)"
NEW_MIDVAAL = "Midvaal Miniflex TOU (200-5000 kVA)"
CARRY_2025 = {"Ephraim Mogale Agriculture Three Phase 80A", "Ephraim Mogale Agriculture Three Phase 150A"}
BUFFALO_EXPORT_LD_PEAK = 190.0

RATES = {
    'Rustenburg': {
        'Rustenburg TOU MV 11kV': dict(svc=21926.83, dem=103.41, cap=79.72, energy=((1058.98, 308.99, 184.39), (338.87, 229.23, 166.98)), export=None),
        'Rustenburg TOU HV 33kV': dict(svc=19738.55, dem=90.65, cap=68.85, energy=((952.5, 275.42, 160.67), (302.95, 204.28, 143.46)), export=None),
        'Rustenburg Bulk LV 400V': dict(svc=6084.84, dem=92.71, cap=370.81, energy=((380.65, 380.65, 380.65), (236.19, 236.19, 236.19)), export=None),
        'Rustenburg Bulk LV 400V (Kroondal and Industries)': dict(svc=6084.84, dem=92.71, cap=370.81, energy=((380.65, 380.65, 380.65), (236.19, 236.19, 236.19)), export=None),
        'Rustenburg Bulk MV 11kV': dict(svc=5384.48, dem=91.0, cap=366.3, energy=((359.48, 359.48, 359.48), (228.67, 228.67, 228.67)), export=None),
        'Rustenburg Bulk MV 11kV (Kroondal and Industries)': dict(svc=5384.48, dem=91.0, cap=366.3, energy=((359.48, 359.48, 359.48), (228.67, 228.67, 228.67)), export=None),
    },
    'Msunduzi': {
        'Msunduzi Scale C LV Large Power': dict(svc=1243.93, dem=477.95, cap=0.0, energy=((211.93, 211.93, 211.93), (211.93, 211.93, 211.93)), export=None),
        'Msunduzi Scale T2 TOU LV': dict(svc=1158.32, dem=222.21, cap=99.39, energy=((799.53, 288.35, 186.78), (305.39, 228.81, 170.58)), export=((83.46, 83.46, 83.46), (83.46, 83.46, 83.46))),
        'Msunduzi Scale T1 TOU MV': dict(svc=6219.57, dem=202.0, cap=90.36, energy=((761.44, 274.61, 177.9), (290.81, 219.82, 162.5)), export=((83.46, 83.46, 83.46), (83.46, 83.46, 83.46))),
    },
    'Midvaal': {
        'Midvaal Non-Domestic LV (>=100 kVA)': dict(svc=0, dem=311.97, cap=0, energy=((345.07, 345.07, 345.07), (345.07, 345.07, 345.07)), export=None),
        'Midvaal Non-Domestic MV (>=100 kVA)': dict(svc=0, dem=305.2, cap=0, energy=((347.51, 347.51, 347.51), (347.51, 347.51, 347.51)), export=None),
        'Midvaal Megaflex TOU (>=1 MW)': dict(svc=0, dem=205.03, cap=0, energy=((783.03, 324.23, 196.24), (519.05, 232.91, 183.34)), export=None),
        'Midvaal Miniflex TOU (200-5000 kVA)': dict(svc=0, dem=0, cap=0, energy=((1158.97, 388.63, 208.1), (571.37, 287.55, 180.72)), export=None),
    },
    'Buffalo City': {
        'Buffalo City Scale 3A LV Large Power': dict(svc=5767.8, dem=443.5, cap=None, energy=((211.6, 211.6, 211.6), (211.6, 211.6, 211.6)), export=None),
        'Buffalo City Scale 3B MV Large Power': dict(svc=20991.4, dem=418.7, cap=None, energy=((165.9, 165.9, 165.9), (165.9, 165.9, 165.9)), export=None),
        'Buffalo City Scale 4A TOU LV': dict(svc=4437.1, dem=206.1, cap=None, dem_hd=227.5, energy=((435.9, 370.8, 347.3), (348.8, 312.5, 241.6)), export=((300.0, 190.0, 190.0), (None, 190.0, 190.0))),
        'Buffalo City Scale 4C TOU MV': dict(svc=8993.0, dem=201.0, cap=None, dem_hd=539.3, energy=((541.1, 189.6, 121.6), (298.3, 175.6, 120.6)), export=((300.0, 190.0, 190.0), (None, 190.0, 190.0))),
    },
    'City of Mbombela': {
        'Mbombela Lion (Bulk LV <=400V)': dict(svc=4392.8, dem=164.56, cap=183.36, energy=((267.71, 267.71, 267.71), (267.71, 267.71, 267.71)), export=None),
        'Mbombela Cheetah (Bulk HT >400V)': dict(svc=6138.07, dem=157.68, cap=183.48, energy=((259.77, 259.77, 259.77), (259.77, 259.77, 259.77)), export=None),
        'Mbombela Nyala LT (TOU LV <=400V)': dict(svc=4485.69, dem=132.86, cap=115.7, energy=((981.48, 391.54, 226.99), (419.26, 298.25, 200.76)), export=None),
        'Mbombela Nyala HT (TOU HT >400V)': dict(svc=6269.98, dem=124.23, cap=112.65, energy=((938.54, 372.07, 215.78), (398.3, 283.45, 190.8)), export=None),
        'Mbombela Warthog (Very Large TOU MV)': dict(svc=346065.27, dem=85.63, cap=67.97, energy=((904.49, 290.08, 168.04), (310.62, 220.98, 148.6)), export=None),
    },
    'Ephraim Mogale': {
        'Ephraim Mogale Commercial/Industrial Conventional Three Phase 80A': dict(svc=2908.51, dem=None, cap=None, energy=((286.0, 286.0, 286.0), (286.0, 286.0, 286.0)), export=((202.52, 202.52, 202.52), (202.52, 202.52, 202.52))),
        'Ephraim Mogale Commercial/Industrial Conventional Three Phase 150A': dict(svc=5459.7, dem=None, cap=None, energy=((286.0, 286.0, 286.0), (286.0, 286.0, 286.0)), export=((202.52, 202.52, 202.52), (202.52, 202.52, 202.52))),
        'Ephraim Mogale Bulk Commercial 150A': dict(svc=10789.68, dem=313.4, cap=None, energy=((204.99, 204.99, 204.99), (204.99, 204.99, 204.99)), export=((202.52, 202.52, 202.52), (202.52, 202.52, 202.52))),
        'Ephraim Mogale Industrial Bulk 150A': dict(svc=10628.21, dem=305.45, cap=None, energy=((202.02, 202.02, 202.02), (202.02, 202.02, 202.02)), export=((202.52, 202.52, 202.52), (202.52, 202.52, 202.52))),
        'Ephraim Mogale Agriculture Three Phase 80A': dict(svc=None, dem=None, cap=None, energy=((None, None, None), (None, None, None)), export=((202.52, 202.52, 202.52), (202.52, 202.52, 202.52))),
        'Ephraim Mogale Agriculture Three Phase 150A': dict(svc=None, dem=None, cap=None, energy=((None, None, None), (None, None, None)), export=((202.52, 202.52, 202.52), (202.52, 202.52, 202.52))),
        'Ephraim Mogale Agriculture Bulk': dict(svc=10369.51, dem=276.15, cap=None, energy=((202.05, 202.05, 202.05), (202.05, 202.05, 202.05)), export=((202.52, 202.52, 202.52), (202.52, 202.52, 202.52))),
        'Ephraim Mogale Church/Schools/Charitable Three Phase 80A': dict(svc=808.85, dem=None, cap=None, energy=((297.4, 297.4, 297.4), (297.4, 297.4, 297.4)), export=((202.52, 202.52, 202.52), (202.52, 202.52, 202.52))),
        'Ephraim Mogale Church/Schools/Charitable Single 80A': dict(svc=405.59, dem=None, cap=None, energy=((273.04, 273.04, 273.04), (273.04, 273.04, 273.04)), export=((202.52, 202.52, 202.52), (202.52, 202.52, 202.52))),
    },
}

KROONDAL = " (Kroondal and Industries)"
# name: (supply area, legacy c/kWh, generation capacity R/kVA/month, winter reactive c/kVArh)
RUSTENBURG_ADDED = {
    "Rustenburg TOU MV 11kV": ("Voltaire and Waterkloof", 23.02, 7.11, 51.10),
    "Rustenburg TOU HV 33kV": ("Kroondal and Industries", 24.53, 8.40, 47.05),
    "Rustenburg Bulk LV 400V": ("Voltaire and Waterkloof", 23.02, 7.11, None),
    "Rustenburg Bulk LV 400V" + KROONDAL: ("Kroondal and Industries", 24.81, 8.48, None),
    "Rustenburg Bulk MV 11kV": ("Voltaire and Waterkloof", 23.02, 7.11, None),
    "Rustenburg Bulk MV 11kV" + KROONDAL: ("Kroondal and Industries", 24.81, 8.48, None),
}


def add_rustenburg_charges(name, t):
    """Add the legacy and generation capacity charges to the published rates in t."""
    area, legacy, gen, reactive = RUSTENBURG_ADDED[name]
    access = t["capacity_r_kva_month"]
    t["energy_c_per_kwh"] = {s: {p: round(v + legacy, 2) for p, v in cells.items()}
                             for s, cells in t["energy_c_per_kwh"].items()}
    t["capacity_r_kva_month"] = round(access + gen, 2)
    clock = "" if reactive is None else ". Rustenburg publishes no TOU hours: the Eskom clock is assumed"
    rows = [
        (f"Legacy charge, {area}", legacy, "c/kWh", "Included in every energy rate above" + clock),
        ("Network access charge", access, "R/kVA/month", "Included above in Network capacity"),
        (f"Generation capacity charge, {area}", gen, "R/kVA/month", "Included above in Network capacity"),
    ]
    if reactive is not None:
        rows.append(("Reactive energy charge, high season", reactive, "c/kVArh", "Not used in calculations"))
    t["other_charges"] = [{"label": l, "value": v, "unit": u, "note": n} for l, v, u, n in rows]


def split_rustenburg_2025(tariffs):
    """Add the Kroondal names to the 2025/26 version, each after the tariff it copies."""
    out = {}
    for name, t in tariffs.items():
        if name.endswith(KROONDAL):
            continue
        out[name] = t
        if name + KROONDAL in RUSTENBURG_ADDED:
            out[name + KROONDAL] = copy.deepcopy(t)
    return out


def block(b):
    return {s: dict(zip("PSO", vals)) for s, vals in zip(("HD", "LD"), b)}


def main():
    with open(JSON_PATH, encoding="utf-8") as f:
        data = json.load(f)

    # Midvaal rename, in every version
    for v in data["providers"]["Midvaal"]["versions"]:
        if OLD_MIDVAAL in v["tariffs"]:
            v["tariffs"] = {(NEW_MIDVAAL if k == OLD_MIDVAAL else k): t for k, t in v["tariffs"].items()}
    rates = copy.deepcopy(RATES)

    for provider, table in rates.items():
        prov = data["providers"][provider]
        base = next(v for v in prov["versions"] if v["effective"] == "2025-07-01")
        if provider == "Rustenburg":
            base["tariffs"] = split_rustenburg_2025(base["tariffs"])
        assert set(base["tariffs"]) == set(table), (provider, sorted(set(base["tariffs"]) ^ set(table)))
        tariffs = {}
        for name, r in table.items():
            t = copy.deepcopy(base["tariffs"][name])
            if name in CARRY_2025:
                t["export_c_per_kwh"] = block(r["export"])
                tariffs[name] = t
                continue
            energy = r["energy"]
            export = r["export"]
            if provider == "Buffalo City" and export is not None:
                export = (export[0], (BUFFALO_EXPORT_LD_PEAK if export[1][0] is None else export[1][0],) + tuple(export[1][1:]))
            t["energy_c_per_kwh"] = block(energy)
            t["export_c_per_kwh"] = block(export) if export else None
            t["service_r_month"] = r["svc"] or 0
            t["capacity_r_kva_month"] = r["cap"] or 0
            demand = r["dem"] or 0
            if "dem_hd" in r:
                high, low = r["dem_hd"], r["dem"]
                demand = round((3 * high + 9 * low) / 12, 2)
                note = (f"Seasonal demand charge. demand_r_kva_month holds the 12-month weighted average "
                        f"(3 x {high:.2f} + 9 x {low:.2f}) / 12 = {demand:.2f}")
                t["other_charges"] = [
                    {"label": "Demand charge, high demand season (Jun-Aug)", "value": high, "unit": "R/kVA/month", "note": note},
                    {"label": "Demand charge, low demand season (Sep-May)", "value": low, "unit": "R/kVA/month", "note": note},
                ]
            t["demand_r_kva_month"] = demand
            if name in RUSTENBURG_ADDED:
                add_rustenburg_charges(name, t)
            tariffs[name] = t
        prov["versions"] = [v for v in prov["versions"] if v["effective"] != EFFECTIVE]
        prov["versions"].append({"effective": EFFECTIVE, "tariffs": tariffs})
        prov["versions"].sort(key=lambda v: v["effective"])
        print(f"{provider}: {len(tariffs)} tariffs for {EFFECTIVE}")

    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


if __name__ == "__main__":
    main()
