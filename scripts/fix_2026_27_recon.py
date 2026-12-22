"""
Correct 2026/27 (effective 2026-07-01) values that the December 2026 reconciliation
found wrong or rounded: Stellenbosch, JB Marks, Newcastle, Sol Plaatje, Tshwane and
Saldanha Bay. Only the 2026-07-01 versions are edited.

Every change names the value it replaces. A field must hold either that old value
or the new one, otherwise the script stops, so it cannot silently overwrite data it
was not written for. Idempotent: re-running sets the same values.

Sources (all filed in the 2026-27 tariffs folder; VAT excluded)
---------------------------------------------------------------
Stellenbosch: NERSA Decision and Reasons for Decision, Stellenbosch FY2026/27,
  p25 IND1.1, p31 TOU1.1, p33 TOU2.1 export charges. RfD p31 prints TOU1.1 LD peak
  export 233.88, but its own +11% on 201.00 gives 223.88, and TOU2.1 and NERSA's
  workbook give 223.88: loaded 223.88. Confirmed later by the post-NERSA Mayoral
  Committee item of 17 Jun 2026 (item 7.6.1, Annexure B NERSA letter of 28 May 2026
  and Annexure C corrected tariffs), which lists 223.88 / 150.00 / 99.50.
  The engine held the application's avoided-cost credits (269.63 / 162.00 / 122.51).
JB Marks: Tariff Schedules 2026/2027, Special Council SPC1 23 June 2026, Part 3,
  pp38-39 (NERSA-approved 11%). The engine held the 13% application values.
Newcastle: Final Medium-Term Budget 2026/27, Annexure E "2026 2027 Final Tariff of
  Charges", pp124-126 (Council CM 43, 27 May 2026). Basic charges +6%; the engine
  held the draft +9% (Notice CS 9/2026).
Sol Plaatje: Final Budget 2026/27 ("after elec change"), Section 2 tariffs
  1.16.4, pp227-229 (Council 23 June 2026). The engine had no basic charges.
  Council applied 5.5% instead of NERSA's 8% to domestic and indigent tariffs:
  the billed (Council) values are loaded for the three domestic tariffs.
Tshwane: Local Authority Notice 634 of 2026 (Notice 214), Gauteng Provincial Gazette
  No. 186, 17 June 2026, Schedule 2. Equals NERSA's workbook; the engine held a
  2025/26 x 1.088 projection, 1c off on 8 values.
Saldanha Bay: NERSA Decision and Reasons for Decision FY2026/27, pp19-21. The
  municipal NERSA-approved list (13 July 2026) prints whole rands only.
Ekurhuleni: display note only, no rate changes. NERSA's workbook lists Tariff B
  energy B.BR.3 335.00 as low and B.BR.4 423.00 as high demand season; the City's
  Schedule 2 v2026.07.30 (p10) prints the same amounts the other way round. NERSA's
  order is loaded (+21.4% and +18.0% on 2025/26; the City's order would be -3.9% and
  +49.0%). Unconfirmed until a bill from July 2026 or later shows which one is billed.
"""
import json
from pathlib import Path

JSON_PATH = Path(__file__).resolve().parent.parent / "tariff_engine" / "tariff_data.json"
EFFECTIVE = "2026-07-01"
PSO = ("P", "S", "O")


def six(hd, ld):
    hd = hd if isinstance(hd, tuple) else (hd,) * 3
    ld = ld if isinstance(ld, tuple) else (ld,) * 3
    return {"HD": dict(zip(PSO, hd)), "LD": dict(zip(PSO, ld))}


def close(a, b):
    return a is not None and b is not None and abs(a - b) < 1e-9


class Editor:
    def __init__(self, data):
        self.data = data
        self.changed = 0

    def tariffs(self, provider):
        prov = self.data["providers"][provider]
        return next(v for v in prov["versions"] if v["effective"] == EFFECTIVE)["tariffs"]

    def scalar(self, t, key, old, new, where):
        cur = t.get(key)
        if not (close(cur, old) or close(cur, new)):
            raise SystemExit(f"{where} {key}: found {cur}, expected {old} or {new}")
        if not close(cur, new):
            t[key] = new
            self.changed += 1

    def block(self, t, key, old, new, where):
        cur = t.get(key)
        for s in ("HD", "LD"):
            for p in PSO:
                c, o, n = cur[s][p], old[s][p], new[s][p]
                if not (close(c, o) or close(c, n)):
                    raise SystemExit(f"{where} {key} {s}{p}: found {c}, expected {o} or {n}")
                if not close(c, n):
                    cur[s][p] = n
                    self.changed += 1

    def other(self, t, label, old, new, where):
        oc = next((c for c in t.get("other_charges") or [] if c["label"] == label), None)
        if oc is None:
            raise SystemExit(f"{where}: other_charges {label!r} not found")
        if not (close(oc["value"], old) or close(oc["value"], new)):
            raise SystemExit(f"{where} {label}: found {oc['value']}, expected {old} or {new}")
        if not close(oc["value"], new):
            oc["value"] = new
            self.changed += 1
        return oc


def stellenbosch(ed):
    t = ed.tariffs("Stellenbosch")
    old = six((616.24, 171.86, 122.51), (269.63, 162.00, 122.51))
    tou = six((616.24, 171.86, 111.75), (223.88, 150.00, 99.50))
    ind = six((616.24, 171.86, 122.51), (221.10, 150.00, 96.80))
    ed.block(t["Stellenbosch TOU LV"], "export_c_per_kwh", old, tou, "Stellenbosch TOU LV")
    ed.block(t["Stellenbosch TOU MV"], "export_c_per_kwh", old, tou, "Stellenbosch TOU MV")
    ed.block(t["Stellenbosch Large Power LV >80A (IND1)"], "export_c_per_kwh", old, ind, "Stellenbosch IND1")


def jb_marks(ed):
    t = ed.tariffs("JB Marks Local Municipality")
    rows = {
        # name: (old (svc, dem, cap, HD, LD), new (svc, dem, cap, HD, LD))
        "JB Marks Tariff D LV (230/400 V)": (
            (868.15, 149.04, 97.73, (927.01, 351.10, 206.29), (374.72, 243.28, 179.52)),
            (852.78, 146.40, 96.00, (910.60, 344.89, 202.64), (368.09, 238.97, 176.35))),
        "JB Marks Tariff D MV (>400 V to 11 kV)": (
            (869.77, 146.48, 93.33, (879.65, 336.82, 194.42), (352.35, 222.02, 171.79)),
            (854.38, 143.89, 91.67, (864.08, 330.86, 190.98), (346.11, 218.09, 168.75))),
    }
    for name, (o, n) in rows.items():
        tt = t[name]
        ed.scalar(tt, "service_r_month", o[0], n[0], name)
        ed.scalar(tt, "demand_r_kva_month", o[1], n[1], name)
        ed.scalar(tt, "capacity_r_kva_month", o[2], n[2], name)
        ed.block(tt, "energy_c_per_kwh", six(o[3], o[4]), six(n[3], n[4]), name)
        ed.other(tt, "Fixed charge, Automated Meter Reading (AMR)", 4083.54, 4011.26, name)


def newcastle(ed):
    t = ed.tariffs("Newcastle")
    basics = {
        "Newcastle Scale 3 Small Business LV": (1272.73, 1237.70),
        "Newcastle Scale 3T Small Business LV TOU": (1272.73, 1237.70),
        "Newcastle Scale 4S Medium Business LV": (2737.57, 2662.22),
        "Newcastle Scale 4T Medium Business TOU Demand": (2737.57, 2662.22),
        "Newcastle Scale 5S Large Business MV": (5376.89, 5228.91),
        "Newcastle Scale 5T Large Business MV TOU": (5376.89, 5228.91),
    }
    for name, (old, new) in basics.items():
        ed.scalar(t[name], "service_r_month", old, new, name)
        if any(c["label"] == "Basic charge, vacant stand" for c in t[name].get("other_charges") or []):
            ed.other(t[name], "Basic charge, vacant stand", 1269.59, 1234.65, name)


def sol_plaatje(ed):
    t = ed.tariffs("Sol Plaatje Local Municipality")
    basics = {  # Final Budget pp228-229, R/month
        "Sol Plaatje Bulk Consumer TOU LV <200 kVA": 1542.52,
        "Sol Plaatje Bulk Consumer TOU LV 200-500 kVA": 2680.4158,
        "Sol Plaatje Bulk Consumer TOU MV": 4425.5131,
        "Sol Plaatje TOU NPO/NGO/Schools LV <200 kVA": 1286.9718,
        "Sol Plaatje TOU NPO/NGO/Schools LV 200-500 kVA": 2520.7001,
        "Sol Plaatje TOU NPO/NGO/Schools MV": 3159.568,
        "Sol Plaatje Small Consumer TOU <70 kVA": 367.38,
        "Sol Plaatje Business Small Power": 367.3788,
        "Sol Plaatje Public Benefit and Schools": 332.2376,
    }
    for name, new in basics.items():
        ed.scalar(t[name], "service_r_month", 0, new, name)

    small = t["Sol Plaatje Small Consumer TOU <70 kVA"]
    label = "Basic charge, domestic customers"
    if not any(c["label"] == label for c in small.get("other_charges") or []):
        small.setdefault("other_charges", []).append({
            "label": label, "value": 97.87, "unit": "R/month",
            "note": "Domestic customers on this tariff pay this instead of the R367.38 commercial basic charge used in calculations"})
        ed.changed += 1

    # Domestic: Council's 5.5% (billed) instead of NERSA's approved 8%
    note = "Council applied 5.5%, below the 8% NERSA approved"
    k20 = t["Sol Plaatje Domestic Kimlite 20A"]
    ed.block(k20, "energy_c_per_kwh", six(296.28, 296.28), six(289.43, 289.43), "Kimlite 20A")
    ed.other(k20, "Block 1 (0-350 kWh)", 2.9628, 2.8943, "Kimlite 20A")
    ed.other(k20, "Block 2 (>350 kWh)", 3.7465, 3.6598, "Kimlite 20A")

    kbig = t["Sol Plaatje Domestic Kimlite >20A"]
    ed.scalar(kbig, "service_r_month", 0, 95.6013, "Kimlite >20A")
    ed.block(kbig, "energy_c_per_kwh", six(276.42, 276.42), six(270.02, 270.02), "Kimlite >20A")
    ed.other(kbig, "Capacity charge", 4.5099, 4.4054, "Kimlite >20A")
    ed.other(kbig, "Block 1 (0-350 kWh)", 2.7642, 2.7002, "Kimlite >20A")
    ed.other(kbig, "Block 2 (>350 kWh)", 3.1302, 3.0577, "Kimlite >20A")

    kp = t["Sol Plaatje Domestic Kim Power Indigent Prepaid 20A"]
    ed.block(kp, "energy_c_per_kwh", six(277.77, 277.77), six(271.33, 271.33), "Kim Power")
    ed.other(kp, "Block 1 (0-50 kWh)", 2.7777, 2.7133, "Kim Power")
    ed.other(kp, "Block 2 (51-350 kWh)", 2.7777, 2.7133, "Kim Power")
    ed.other(kp, "Block 3 (>350 kWh)", 3.8757, 3.7860, "Kim Power")
    for tt in (k20, kbig, kp):
        for c in tt.get("other_charges") or []:
            if c["label"].startswith("Block") and note not in c.get("note", ""):
                c["note"] = (c.get("note", "") + ". " + note).lstrip(". ")


def tshwane(ed):
    t = ed.tariffs("City of Tshwane")

    def energy(name, s, p, old, new):
        cur = t[name]["energy_c_per_kwh"][s][p]
        if not (close(cur, old) or close(cur, new)):
            raise SystemExit(f"{name} energy {s}{p}: found {cur}, expected {old} or {new}")
        if not close(cur, new):
            t[name]["energy_c_per_kwh"][s][p] = new
            ed.changed += 1

    energy("Tshwane LV TOU", "LD", "P", 320.95, 320.94)
    ed.scalar(t["Tshwane MV TOU (11kV)"], "service_r_month", 4701.93, 4701.94, "Tshwane MV TOU")
    energy("Tshwane MV TOU (11kV)", "HD", "S", 285.03, 285.04)
    energy("Tshwane MV TOU (11kV)", "LD", "P", 298.94, 298.93)
    energy("Tshwane MV TOU (11kV)", "LD", "S", 184.66, 184.65)
    ed.scalar(t["Tshwane HV TOU (132kV)"], "demand_r_kva_month", 258.90, 258.91, "Tshwane HV TOU")
    energy("Tshwane HV TOU (132kV)", "LD", "P", 285.03, 285.04)
    ed.scalar(t["Tshwane MV Demand (Legacy)"], "demand_r_kva_month", 381.02, 381.01, "Tshwane MV Demand")


def saldanha(ed):
    t = ed.tariffs("Saldanha Bay")
    basics = {
        "Saldanha Bay Bulk LV up to 70 kVA": (4895.0, 4895.04),
        "Saldanha Bay Bulk LV 71 to 500 kVA": (4895.0, 4895.04),
        "Saldanha Bay Bulk LV 501 to 630 kVA": (36816.0, 36816.06),
        "Saldanha Bay Bulk MV 71 to 500 kVA": (4895.0, 4895.04),
        "Saldanha Bay Bulk MV 501 to 1000 kVA": (46510.0, 46510.02),
        "Saldanha Bay Bulk MV Above 1000 kVA": (72030.0, 72029.58),
    }
    for name, (old, new) in basics.items():
        ed.scalar(t[name], "service_r_month", old, new, name)
        ed.scalar(t[name], "demand_r_kva_month", 533.0, 533.09, name)


def ekurhuleni_season_note(ed):
    t = ed.tariffs("City of Ekurhuleni")["CoE Tariff B Mixed Three Phase"]
    if t["energy_c_per_kwh"] != six(423.0, 335.0):
        raise SystemExit(f"CoE Tariff B energy is not 423.00 / 335.00: {t['energy_c_per_kwh']}")
    note = ("Used in calculations. Season labels follow NERSA; the City's schedule (v2026.07.30 p10) "
            "prints them the other way round. Not yet confirmed by a bill")
    rows = [{"label": label, "value": value, "unit": "c/kWh", "note": note} for label, value in (
        ("Energy charge, high demand season (Jun-Aug)", 423.0),
        ("Energy charge, low demand season (Sep-May)", 335.0))]
    if t.get("other_charges") != rows:
        t["other_charges"] = rows
        ed.changed += 1


def main():
    with open(JSON_PATH, encoding="utf-8") as f:
        data = json.load(f)
    ed = Editor(data)
    for fn in (stellenbosch, jb_marks, newcastle, sol_plaatje, tshwane, saldanha, ekurhuleni_season_note):
        before = ed.changed
        fn(ed)
        print(f"{fn.__name__}: {ed.changed - before} values changed")
    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


if __name__ == "__main__":
    main()
