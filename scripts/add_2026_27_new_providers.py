"""
Add four providers with 2026/27 business tariffs (effective 2026-07-01): George,
Breede Valley, Steve Tshwete and Swartland. Only 2026/27 is loaded, so earlier dates
fall back to these rates (engine rule: the earliest version covers earlier dates).
All VAT excluded: energy and export c/kWh, basic R/month, demand and capacity
R/kVA/month. Every value was checked against NERSA's "Capturing of approved tariffs
4 August 2026" workbook; where they differ, the municipality's approved document is
loaded and the reason is given below.

George (George Municipality Tariff Listing 2026/27 v2, "Approved Tariff 2026/2027",
pp20-22, Council 28 May 2026)
  * NERSA rows 1301-1303 repeat the LV high-season energy for MV (3.B) and rows
    1308-1309 swap 3.C demand and access: capture errors, the listing is loaded.
    3.B high-season peak 702.89 equals the 3.C peak: as published, confirm with George.
  * 2.B and 2.C carry a capacity charge of R11.61 per ampere per phase. As for Bitou,
    the tariffs are priced at a 100 A three phase breaker (basic + 11.61 x 100 x 3);
    the per-ampere rate is in other_charges to rescale.
  * SSEG feed-in 3.D, 103.00 c/kWh, applies to TOU customers (2.C and 3.x), credit
    capped at the rand value bought in the financial year. 2.B has no feed-in.
  * Reactive energy 32.63 c/kVArh on 3.x is shown, not priced.
  * TOU hours: George prints only part of each day; what is printed matches Eskom,
    so the Eskom clock is used. George bills weekday public holidays as weekends.

Breede Valley (WC025 Approved Budget 2026-2027 MTREF, Property Rates and Service
Tariffs List, electricity 1.2.2; equals NERSA on all values)
  * The municipal website sits behind a bot check and NERSA's Reasons for Decision
    could not be downloaded, so the folder list is the source.
  * LPU2 (TOU, NMD > 1 MVA) prints its service charge as R808.70 per day (NERSA row
    597 also R/day): loaded as 808.70 x 365 / 12 per month. Confirm on a bill.
  * LPU2 high-season peak: NERSA 1030.60, the list prints R10.31 (rounded): 1030.60.
  * LPU2 uses Breede Valley's own clock, the same as Stellenbosch's
    ("stellenbosch-2025"; TOU Periods Audit 2026-27, list p6).
  * SSEG (1.2.2.8, approved commercial and non-residential connections): export
    97.69 c/kWh, credit limited to purchases, units expire 30 June.
  * Not loaded: SPU1 (prepaid), SPU5 (bulk residential with sub-meters only), minimum
    demand charges.

Steve Tshwete (Schedule 1 Final Tariffs 2026-2027, "NERSA approval 11.7%" column,
pp17-19; same values in Annual Budget 2026/27 Part 1)
  * LV TOU low-season off-peak: Steve Tshwete prints 181.67, NERSA row 999 has 182.21
    (the high-season off-peak repeated): 181.67 is loaded.
  * No SSEG feed-in tariff is published: export is null. Reactive energy shown only.
  * TOU hours are not printed: Eskom clock assumed.

Swartland (WC015 2026-27 Final Tariff Summary, pp4-7; equals NERSA, Swartland 11.44%
block, rows 3461-3582)
  * Tariffs 13, 14 and 15 are the net-metering versions of Tariffs 3, 2 and 10 for
    approved SSEG: the same charges plus R41.29 per month, export 107.05 c/kWh flat,
    capped at the month's import.
  * Tariff 14's top band prints "41 - 500 kVA"; NERSA and Tariff 2 have 40-50 kVA
    at the same R2 670.17. Loaded as 40-50 kVA; confirm before pricing 50-500 kVA.
  * TOU hours follow Eskom's (Tariffs 15 and 16 say so), except that Swartland lists
    no Sunday standard time. Eskom clock used.

Idempotent: re-running replaces these four providers in place.
"""
import json
from pathlib import Path

JSON_PATH = Path(__file__).resolve().parent.parent / "tariff_engine" / "tariff_data.json"
EFFECTIVE = "2026-07-01"


def six(hd, ld=None):
    hd = hd if isinstance(hd, tuple) else (hd,) * 3
    ld = hd if ld is None else (ld if isinstance(ld, tuple) else (ld,) * 3)
    return {"HD": dict(zip("PSO", hd)), "LD": dict(zip("PSO", ld))}


def tariff(energy, basic, demand=0, capacity=0, export=None, tou=False, schedule=None, other=None):
    t = {
        "type": "municipal_tou" if tou else "municipal_flat",
        "energy_c_per_kwh": energy,
        "export_c_per_kwh": export,
        "service_r_month": basic,
        "capacity_r_kva_month": capacity,
        "demand_r_kva_month": demand,
    }
    if schedule:
        t["tou_schedule"] = schedule
    if other:
        t["other_charges"] = [{"label": l, "value": v, "unit": u, "note": n} for l, v, u, n in other]
    return t


# ---------------------------------------------------------------- George
G_AMP = 11.61
G_FEED = six(103.00)
G_REACTIVE = ("Reactive energy charge", 32.63, "c/kVArh", "Not used in calculations")


def g_amp(basic):
    return round(basic + G_AMP * 100 * 3, 2)


G_PER_AMP = ("Capacity charge per ampere per phase", G_AMP, "R/A/phase/month",
             "service_r_month includes this for a 100 A three phase breaker; rescale for other breakers")
GEORGE = {
    "George 2.B General Consumers Three Phase 100A": tariff(
        six(362.80), g_amp(105.80),
        other=[("Basic charge", 105.80, "R/month", "Before the per-ampere capacity charge"), G_PER_AMP]),
    "George 2.C Commercial Flex TOU Three Phase 100A": tariff(
        six((791.68, 295.81, 197.32), (328.53, 233.74, 157.26)), g_amp(430.92), export=G_FEED, tou=True,
        other=[("Basic charge", 430.92, "R/month", "Before the per-ampere capacity charge"), G_PER_AMP]),
    "George 3.1 Bulk TOU LV (400/230 V)": tariff(
        six((806.37, 305.89, 206.32), (322.57, 249.53, 190.62)), 895.23, 205.28, 97.77, G_FEED, True,
        other=[G_REACTIVE]),
    "George 3.B Bulk TOU MV (11 kV)": tariff(
        six((702.89, 281.40, 192.40), (288.65, 221.43, 178.60)), 4398.55, 148.81, 102.11, G_FEED, True,
        other=[G_REACTIVE]),
    "George 3.C Bulk TOU MV at HV/MV Substation": tariff(
        six((702.89, 265.53, 180.45), (272.89, 208.75, 167.25)), 7551.73, 118.81, 85.82, G_FEED, True,
        other=[G_REACTIVE]),
}

# ---------------------------------------------------------- Breede Valley
BV_SSEG = six(97.69)
BV_LPU2_DAY = 808.70
BREEDE = {
    "Breede Valley SPU2 Conventional Three Phase (100 A)": tariff(six(368.84), 978.26, export=BV_SSEG),
    "Breede Valley SPU3 Three Phase (NMD 100 kVA, 400 V)": tariff(six(340.97), 0, 52.17, export=BV_SSEG),
    "Breede Valley SPU4 Three Phase (NMD >70 kVA, restricted classes)": tariff(
        six(315.87), 835.43, 82.96, export=BV_SSEG),  # schools, churches, welfare, bulk rural only
    "Breede Valley LPU1 LV 400 V (NMD >100 kVA)": tariff(six(280.48), 1455.65, 350.43, export=BV_SSEG),
    "Breede Valley LPU1 MV 11 kV (NMD >100 kVA)": tariff(six(280.48), 1455.65, 319.13, export=BV_SSEG),
    "Breede Valley LPU2 TOU MV 11 kV (NMD >1 MVA)": tariff(
        six((1030.60, 307.84, 172.80), (330.53, 231.32, 151.27)), round(BV_LPU2_DAY * 365 / 12, 2),
        96.52, 76.52, BV_SSEG, True, "stellenbosch-2025",
        other=[("Service charge per day", BV_LPU2_DAY, "R/day", "Printed per day; service_r_month = x 365 / 12"),
               ("Reactive energy charge", 43.81, "c/kVArh", "Not used in calculations")]),
}

# ---------------------------------------------------------- Steve Tshwete
STEVE = {
    "Steve Tshwete Business Single Phase (up to 80 A)": tariff(six(273.89), 42.18),
    "Steve Tshwete Business Three Phase (up to 80 A)": tariff(six(273.89), 126.59),
    "Steve Tshwete Bulk LV TOU (>80 A)": tariff(
        six((891.24, 340.93, 182.21), (423.97, 259.61, 181.67)), 4911.93, 117.70, 61.84, tou=True,
        other=[("Reactive energy charge", 56.39, "c/kVArh", "Not used in calculations")]),
    "Steve Tshwete Bulk MV TOU (11 kV)": tariff(
        six((769.89, 317.47, 169.85), (350.53, 216.33, 150.44)), 8195.34, 112.14, 59.25, tou=True,
        other=[("Reactive energy charge", 53.73, "c/kVArh", "Not used in calculations")]),
}

# --------------------------------------------------------------- Swartland
SW_EXPORT = six(107.05)
SW_SSEG = 41.29
SW_COM = 367.99
SW_TOU = six((763.88, 231.39, 125.63), (249.18, 171.46, 108.74))
SW_BANDS = (("<20 kVA", 1112.27), ("20-40 kVA", 1463.04), ("40-50 kVA", 2670.17))
SW_NET = ("SSEG net metering basic charge", SW_SSEG, "R/month", "Included in service_r_month")
SWARTLAND = {}
for band, basic in SW_BANDS:
    SWARTLAND[f"Swartland Tariff 2 Commercial {band}"] = tariff(six(SW_COM), basic)
SWARTLAND["Swartland Tariff 3 Bulk Maximum Demand"] = tariff(six(144.40), 3023.03, 581.57)
SWARTLAND["Swartland Tariff 10 Bulk TOU"] = tariff(SW_TOU, 3023.03, 390.06, tou=True)
for band, basic in SW_BANDS:
    SWARTLAND[f"Swartland Tariff 14 Commercial Net Metering {band}"] = tariff(
        six(SW_COM), round(basic + SW_SSEG, 2), export=SW_EXPORT, other=[SW_NET])
SWARTLAND["Swartland Tariff 13 Industrial Net Metering"] = tariff(
    six(144.40), round(3023.03 + SW_SSEG, 2), 581.57, export=SW_EXPORT, other=[SW_NET])
SWARTLAND["Swartland Tariff 15 Bulk TOU Net Metering (<1 MVA)"] = tariff(
    SW_TOU, round(3023.03 + SW_SSEG, 2), 390.06, export=SW_EXPORT, tou=True, other=[SW_NET])

PROVIDERS = {"George": GEORGE, "Breede Valley": BREEDE, "Steve Tshwete": STEVE, "Swartland": SWARTLAND}


def main():
    with open(JSON_PATH, encoding="utf-8") as f:
        data = json.load(f)
    existing = {n for p in data["providers"].values() for v in p["versions"] for n in v["tariffs"]}
    for provider, tariffs in PROVIDERS.items():
        mine = {n for v in data["providers"].get(provider, {}).get("versions", []) for n in v["tariffs"]}
        clash = (set(tariffs) & existing) - mine
        assert not clash, clash
        data["providers"][provider] = {"escalation_month": 7, "escalation_day": 1,
                                       "versions": [{"effective": EFFECTIVE, "tariffs": tariffs}]}
        print(f"{provider}: {len(tariffs)} tariffs for {EFFECTIVE}")
    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


if __name__ == "__main__":
    main()
