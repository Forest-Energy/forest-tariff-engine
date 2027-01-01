# Changelog

## [1.39.0] - 2027-01-01

### Added
- tariffs: **Eskom Landrate 1 and 4, Businessrate 1 and 4** (non-local authority), for 2025/26 (effective 2025-04-01) and 2026/27 (effective 2026-04-01). Sizes 2 and 3 were already there. Built by `scripts/add_eskom_landrate_businessrate_sizes.py` with the same builders and rules as sizes 2 and 3.
  - All-in energy, c/kWh ex VAT (2025/26, 2026/27): Landrate 1 287.00, 310.41 (as sizes 2 and 3); Landrate 4 431.39, 466.33; Businessrate 1 244.82, 264.53 (as sizes 2 and 3); Businessrate 4 369.98, 399.69.
  - Fixed charges, R/POD/day ex VAT (2025/26, 2026/27): Landrate 1 89.41, 98.41; Landrate 4 47.70, 52.64; Businessrate 1 37.02, 41.11; Businessrate 4 none.
- tests: `TestEskomFlatSizes`, every size in both years against the published tables. Sizes 2 and 3 had no test.

### Sources
- 2025/26: Eskom Schedule of Standard Prices 2025/26, p25 Table 8 and p37 Table 18. Version 2 (24 April 2025) prints the same two tables as the 1 April 2025 version.
- 2026/27: Eskom Schedule of Standard Prices 1 April 2026, p21 Table 5 and p43 Table 20.
- Every value agrees with Eskom's tariff booklets for 2025/26 and 2026/27.

### Notes
- **Size 4 has its own energy rate** in both families, about 50% above sizes 1 to 3, in return for a lower fixed charge (Landrate 4) or none (Businessrate 4). Code that takes the energy rate to be the same for every size is wrong for size 4.
- **Landrate Dx is not a tariff here.** It is one fixed charge (R87.00 and R94.62 per day) for a supply of up to 5 kVA without a meter. It has no energy rate, and a listed tariff must have one (1.29.1). `Eskom Landrate 4`, on which Eskom bases it, shows it in `other_charges` (display only).
- All other tariffs and rates unchanged from 1.38.0. Total tariff count 166 -> 170.

## [1.38.0] - 2026-12-20

### Added
- tariffs: **2026/27 versions (effective 2026-07-01) for six providers that only had 2025/26**: Rustenburg (6 tariffs), Msunduzi (3), Midvaal (4), Buffalo City (4), City of Mbombela (5) and Ephraim Mogale (9). Until now every 2026/27 date priced these on 2025/26 rates. Built by `scripts/add_2026_27_versions.py`. Each version copies the 2025/26 tariff (type, TOU schedule) and sets every rate from the approved 2026/27 source.
  - Buffalo City Scales 4A and 4C now have seasonal demand charges (cost of supply restructure). `demand_r_kva_month` holds the weighted average (3 x high + 9 x low) / 12, as for Ekurhuleni; the seasonal rates are in `other_charges`. Scales 4A and 4C gain an SSEG feed-in credit (300 c/kWh high-season peak, 190 c/kWh otherwise).
  - Msunduzi T1 and T2 gain an export credit of 83.46 c/kWh; Ephraim Mogale gains the NERSA feedback tariff 202.52 c/kWh on all tariffs.
  - Rustenburg: the **legacy charge and generation capacity charge are priced**, at NERSA's values. NERSA and the tariff book both list them as separate lines on every bulk and TOU tariff. The legacy charge is added to every energy rate (as for Eskom) and the generation capacity charge to `capacity_r_kva_month`; `other_charges` lists the parts.
    - Voltaire and Waterkloof: 23.02 c/kWh and R7.11/kVA. Kroondal and Industries: 24.81 c/kWh and R8.48/kVA. 33 kV: 24.53 c/kWh and R8.40/kVA.
    - All-in energy, winter / summer c/kWh: Bulk LV 403.67 / 259.21 (Kroondal 405.46 / 261.00); Bulk MV 382.50 / 251.69 (Kroondal 384.29 / 253.48).
    - Two new names, `Rustenburg Bulk LV 400V (Kroondal and Industries)` and `Rustenburg Bulk MV 11kV (Kroondal and Industries)`. The original names hold the Voltaire and Waterkloof rates.
  - City of Ekurhuleni Tariff B: `other_charges` now notes that the City prints the two seasons the other way round. No rate change.
- tariffs: **four new providers, 2026/27 only (effective 2026-07-01)**, 25 tariffs. Built by `scripts/add_2026_27_new_providers.py`. Dates before 1 July 2026 fall back to these rates.
  - George (5): 2.B General Consumers, 2.C Commercial Flex TOU, 3.1 Bulk TOU LV, 3.B Bulk TOU MV, 3.C Bulk TOU MV at HV/MV substation. SSEG feed-in 103.00 c/kWh on the TOU tariffs.
  - Breede Valley (6): SPU2, SPU3, SPU4, LPU1 LV and MV, LPU2 TOU MV. SSEG export 97.69 c/kWh. LPU2 uses Breede Valley's own clock (`stellenbosch-2025`).
  - Steve Tshwete (4): business single and three phase up to 80 A, Bulk LV TOU, Bulk MV TOU.
  - Swartland (10): Tariff 2 Commercial (three bands), Tariff 3 Bulk Maximum Demand, Tariff 10 Bulk TOU, and the net-metering Tariffs 13, 14 (three bands) and 15 (export 107.05 c/kWh).
- engine: `demand_charge_kva` in an Eskom tariff may be a dict by supply voltage; the selected voltage's value is used (0 if absent). Scalars work as before.
- engine: `_TARIFF_ALIASES` in `rates.py` lets a renamed tariff keep resolving under its former name (not listed by `list_tariffs()`).
- tests: `TestEskomMegaflex2026`, `TestTariffAliases`, `TestRecon2026Corrections`, `TestNew2026Versions`, `TestRustenburg2026Charges`, `TestNewProviders2026`.

### Fixed
- tariffs: **Eskom Megaflex 2026/27 (effective 2026-04-01) was incomplete.** Built by `scripts/fix_eskom_2026_megaflex.py`. Energy and levies were already right (116 values checked, 0 differences).
  - Capacity now = generation capacity + network capacity (transmission + distribution + urban low voltage subsidy at 66 kV and above), split like Miniflex and Ruraflex. At >900 km: <500 V R42.66 -> R59.87, 500 V to 66 kV R39.13 -> R62.87, 66 to 132 kV R14.16 -> R45.00, >132 kV R0.00 -> R40.04/kVA.
  - Network demand charge added: R52.65 / R26.29 / R10.36 / R0.00 per kVA by voltage (was 0).
  - Service and admin: R215.91 + R21.07 per POD per day (> 1 MVA), key customers R1 216.44 + R21.07. `service_charge_pa` R5 453.10 (the Miniflex <= 100 kVA charge) -> R78 807.15.
  - Effect: fixed monthly charges on Megaflex sites were understated by roughly R40 to R60/kVA plus about R6 000/month. Rerun Megaflex proposals.
- tariffs: **2026/27 corrections from the December 2026 three-way reconciliation** (engine vs tariffs folder vs NERSA). Built by `scripts/fix_2026_27_recon.py`. 97 values. Only the 2026-07-01 versions change.
  - Stellenbosch (11 values): export credits on TOU LV, TOU MV and IND1 moved from the application's avoided-cost credits (LD 269.63 / 162.00 / 122.51) to NERSA's approved values (TOU LD 223.88 / 150.00 / 99.50, HD off-peak 111.75; IND1 LD 221.10 / 150.00 / 96.80 c/kWh).
  - JB Marks (20): Tariff D LV and MV moved from the 13% application to NERSA's 11% (e.g. LV basic R868.15 -> R852.78, demand R149.04 -> R146.40, HD peak 927.01 -> 910.60 c/kWh). AMR charge R4 083.54 -> R4 011.26.
  - Newcastle (9): basic charges moved from the draft +9% to the final +6% (Scale 3/3T R1 272.73 -> R1 237.70, 4S/4T R2 737.57 -> R2 662.22, 5S/5T R5 376.89 -> R5 228.91; vacant stand R1 269.59 -> R1 234.65).
  - Sol Plaatje (37): basic charges were missing on nine tariffs (e.g. Bulk TOU LV < 200 kVA R0 -> R1 542.52, MV R0 -> R4 425.51). Domestic tariffs moved to Council's billed 5.5% (Kimlite 20A 296.28 -> 289.43 c/kWh).
  - Tshwane (8) and Saldanha Bay (12): one-cent and whole-rand roundings replaced by the gazetted and NERSA values (e.g. Saldanha demand R533.00 -> R533.09/kVA).
- tariffs: `Midvaal Miniflex TOU (200-5000 kVA)` renamed from a name holding a double-encoded en dash, in both versions. The old name still resolves.
- tests: Sol Plaatje, JB Marks and Newcastle expectations updated to the corrected values; `test_unsplit_tariff_falls_back_to_network` now uses a municipal tariff because Megaflex is split.

### Sources
- Every source is filed in the 2026-27 tariffs folder and named in the docstring of the script that loads it. Values were cross-checked against NERSA's "Capturing of approved tariffs 4 August 2026" workbook.
- Rustenburg: Final MTREF 2026/27, Item 285 (Council 29 May 2026), tariff book pp88-89. Msunduzi: Approved Register of Tariffs and Charges 2026/2027. Midvaal: NERSA Reasons for Decision 2026/27 (+10%). Mbombela: Approved Electricity Tariffs 2026/2027 (Council 29 May 2026). Buffalo City: BCMM Tariff Book 2026/2027 (Council 28 May 2026). Ephraim Mogale: NERSA workbook (Limpopo).
- George: Tariff Listing 2026/27 v2, pp20-22. Breede Valley: WC025 Approved Budget Tariffs List 2026-2027, 1.2.2. Steve Tshwete: Schedule 1 Final Tariffs 2026-2027, pp17-19. Swartland: WC015 2026-27 Final Tariff Summary, pp4-7.
- Eskom: Schedule of standard prices 1 April 2026, Table 1, and the workbook sheet "Megaflex NLA".

### Notes
- **Judgement calls (municipal document vs NERSA):**
  - Stellenbosch: NERSA's RfD p31 prints TOU LD peak export 233.88; its own +11% and TOU2.1 give 223.88, which is loaded. Confirmed by NERSA's approval letter of 28 May 2026 and the Mayoral Committee item of 17 Jun 2026 (item 7.6.1, Annexure C, "Corrected tariffs to NERSA"), which say the application's avoided-cost export credits were corrected to the phased values. Every Stellenbosch 2026/27 value in the engine appears in that Annexure C.
  - Sol Plaatje domestic: Council billed 5.5%, below NERSA's approved 8%. The billed values are loaded.
  - Rustenburg: the book's Bulk MV basic R5 388.84 and energy 349.67 come from a mistyped 2025/26 base; NERSA's R5 384.48 and 359.48 (before the legacy charge) are loaded. The book also prints slightly lower legacy (R0.2282 and R0.2458/kWh) and generation capacity (R7.04 and R8.40/kVA) charges for the bulk and 11 kV TOU tariffs; NERSA's values are loaded.
  - Buffalo City: NERSA's precise energy rates are loaded (the book rounds to whole cents of a rand). The low-season peak feed-in is not printed; 190 c/kWh is loaded.
  - George: NERSA's workbook repeats the LV energy for 3.B and swaps 3.C demand and access; the listing is loaded.
  - Steve Tshwete: LV TOU low-season off-peak 181.67 (municipal) over NERSA's 182.21 (the high-season value repeated).
- **Confirm before relying on:** Rustenburg legacy and generation capacity charges against a bill (the book gives the generation capacity charge no billing basis; it is priced with the network access charge, on NMD or 12-month maximum demand, as Eskom's is); Ekurhuleni Tariff B and C season order, from a bill of July 2026 or later; George 3.B high-season peak 702.89 (equals 3.C's); Breede Valley LPU2 service R808.70 per day (R24 597.96/month); Swartland Tariff 14 top band printed "41 - 500 kVA" (loaded as 40-50 kVA); Ephraim Mogale Agriculture Three Phase 80A and 150A have no 2026/27 line anywhere, so their 2025/26 energy and basic charges are carried.
- **Modelling gaps (display only, not priced):** reactive energy on Rustenburg TOU, George, Breede Valley, Steve Tshwete and Megaflex. Rustenburg 2025/26 is unchanged: the 2026/27 book lists 2025/26 legacy (R0.2093 to R0.2255/kWh) and generation capacity (R6.46 or R7.71/kVA) charges that the 2025-07-01 version does not include. Megaflex network demand is applied to monthly maximum demand, not Eskom's chargeable (peak and standard) demand.
- George and Breede Valley bill per-ampere or per-day charges: George 2.B and 2.C are priced at a 100 A three phase breaker (R11.61/A/phase in `other_charges`).
- Msunduzi 2025/26 values are about 20% above Msunduzi's own 2025/26 register and Hessequa 2025/26 1.24% above; past-year values are not changed here.
- TOU clocks: `tou.py` is unchanged. Breede Valley LPU2 uses `stellenbosch-2025`, which matches Breede Valley's own table (p6) hour for hour. Every other new or updated TOU tariff uses the Eskom clock:
  - Steve Tshwete (pp23-24) and Msunduzi (p41) print the Eskom periods. Steve Tshwete's low-season "20:00 - 21:00" standard overlaps its 18:00 - 21:00 peak and is read as 21:00 - 22:00.
  - Swartland and Buffalo City print no hours and refer to Eskom's periods.
  - Rustenburg prints no hours and does not say which clock applies: the Eskom clock is an assumption.
  - George prints only part of the Eskom clock: no morning hours and no Sunday standard time.
  - Mbombela (p12 clock picture) and Midvaal (p5) print the older Eskom pattern (the `stellenbosch-2025` hours), while their text says the times follow Eskom's. The Eskom clock is kept; confirm with a bill.
- Stellenbosch 2026/27 stays on `stellenbosch-2025` (decided 20 Dec 2026). The council-adopted Appendix 3 (section 13, p10) prints that clock. The proposed annexure of 5 Mar 2026 (p9) and the NERSA application of 31 Mar 2026 (Mayco item 7.6.1 of 17 Jun 2026, Annexure A, p95) print the current Eskom hours, and NERSA's letter of 28 May 2026 prints none. Switch only if Stellenbosch or a bill confirms the Eskom hours.
- Size: about 950 stored values across 17 providers (Eskom included), well over desk-policy's 200 changed lines. Review by provider using the scripts' docstrings.
- All other providers unchanged from 1.37.0.

## [1.37.0] - 2026-12-14

### Fixed
- tariffs: **Hessequa 2026/27 (effective 2026-07-01) held Breede Valley's rates.** Now Hessequa's final 2026/27 tariff list. Built by `scripts/fix_hessequa_2026_final.py`. Changes date-based results from 1 July 2026.
  - `Hessequa Bulk 71 to 500 kVA`: basic R1 455.65 -> R6 566.09/month, energy 280.48 -> 175.91 c/kWh, demand R350.43 -> R405.12/kVA.
  - `Hessequa Bulk Greater than 500 kVA`: basic R1 455.65 -> R14 466.46/month, energy 280.48 -> 175.91 c/kWh, demand R319.13 -> R405.12/kVA.
  - Both: export null -> SSEG buy-back 124.00 c/kWh flat (section 3.7).
  - Effect: energy savings on Hessequa proposals priced on 1.20.0 to 1.36.0 were overstated by about 59%. Rerun them.
- tariffs: **City of Ekurhuleni 2026/27 (effective 2026-07-01) moved to the NERSA-aligned Schedule 2 v2026.07.30.** The City re-issued its schedule on 30 July 2026 "based on NERSA's approved tariffs - 23 May 2026" (Council resolution A-ENG BU (06-2026)). The engine held the superseded April schedule (v2026.04.15), which billed Council's own rates. Built by `scripts/fix_coe_2026_nersa_aligned.py`. 83 values change across 12 tariffs. Changes date-based results from 1 July 2026.
  - `CoE Tariff B Mixed Three Phase`: basic R100.23 -> R82.92, capacity R28.96 -> R27.97/A, energy HD 379.82 -> 423.00, LD 309.49 -> 335.00 c/kWh.
  - `CoE Tariff C LV (230/400V)`, `... LV Direct from Substation`, `... MV`: basic R3 695.14 / R3 695.14 / R5 645.86 -> R4 338.39 / R4 338.39 / R6 157.36; network access R108.08 / R104.90 / R98.21 -> R93.21 / R91.56 / R89.90; demand R264.01 / R257.85 / R247.63 -> R281.27 / R276.26 / R271.19 (weighted average, see Notes). LV low-season energy 246.81 -> 247.00 c/kWh.
  - `CoE Tariff D2/D3/D4` (Tariff D LV direct, MV, HV): D2 basic R1 122.16 -> R6 154.69, D3 R3 599.88 -> R6 154.68, D4 R12 887.64 -> R940.51; demand R184.18 / R153.36 / R131.71 -> R151.93 / R149.18 / R138.15; NAC R158.29 / R131.43 / R112.73 -> R91.15 / R89.51 / R82.83; HD peak 780.75 / 772.11 / 766.27 -> 956.48 / 908.69 / 842.22 c/kWh; all other energy rates change.
  - `CoE Tariff E LV Direct/MV/HV`: basic R3 345.78 / R5 676.25 / R7 533.81 -> R3 901.68 / R6 195.35 / R6 195.35; HD peak 1 163.23 / 1 143.54 / 1 069.02 -> 1 258.86 / 1 236.39 / 1 144.71 c/kWh; all demand, NAC and energy rates change.
  - `CoE Tariff J MV/HV Close-Coupled`: demand R87.62 -> R92.78, NAC R74.07 -> R63.63, HD peak 760.96 -> 918.72 c/kWh, all energy rates change. Basic unchanged.
  - `CoE Tariff D1 LV TOU (NAC<1MVA)` (Tariff E 230/400 V): LD off-peak 194.87 -> 194.90 c/kWh only.
  - Export credits unchanged (C/D/E/J 152.85 / 104.53, B 114.61 c/kWh).
  - Effect: high-season peak energy rises 7% to 23% on Tariffs D, E and J; low-season peaks barely move. Winter BESS arbitrage value rises.
- tests: `TestHessequa2026Final`, `TestEkurhuleni2026Aligned`.

### Sources
- Hessequa: "FINAL ELECTRICITY TARIFFS 2026/2027", Annexure A 2026/2027 Tariffs (Final), 27 May 2026, p6 section 3.3 and p7 section 3.7. Agrees with NERSA's Reasons for Decision for Hessequa and the NERSA "Capturing of approved tariffs 4 August 2026" workbook, Western Cape rows 1540-1548.
- Ekurhuleni: Schedule 2 of Electricity Tariffs 2026-27, aligned with NERSA rates approved on 23 May 2026, v.26.07.30, signed (scanned; pp10-29). Every value equals the NERSA workbook (Gauteng rows 80-298) to the cent, except the season labels below and the E MV basic, where the City prints one R6 195.35 for MV and HV (NERSA 6 195.344).
- Both PDFs are filed in the 2026-27 tariffs folder.

### Notes
- **Ekurhuleni season labels: confirm with the City.** The July schedule prints Tariff B energy as R3.35/kWh under "High Demand Season" and R4.23 under "Low Demand Season" (p10), and Tariff C demand as 267.87 high / 321.46 low (p12, LV). NERSA's workbook has both the other way round, and high season is the dearer season everywhere else in both documents, so NERSA's reading is loaded. If the City confirms its labels, Tariff B energy becomes HD 335.00 / LD 423.00 and the Tariff C demand averages rise by about 9.5%.
- **Ekurhuleni Tariff C demand is seasonal; the engine holds one demand rate.** `demand_r_kva_month` is the 12-month weighted average (3 x high + 9 x low) / 12. The seasonal rates are in `other_charges` (display only). Monthly demand costs are understated in June to August and overstated in September to May; the annual total is right for a steady demand.
- **Ekurhuleni D4 basic R940.51** (above 11 kV) is loaded as published by both the City and NERSA, although it is far below the R6 154.69 at the lower voltages. Check a D4 bill before relying on it.
- Ekurhuleni page 1: Tariff E customers above 230/400 V up to 11 kV are on an "interim billing measure pending legal process". The published E MV rates are loaded.
- `CoE Tariff D1 LV TOU (NAC<1MVA)` keeps its name so saved designs still resolve; it holds Tariff E at 230/400 V.
- Hessequa 2025/26 (effective 2025-07-01) is not changed. Its values are 1.24% above the 2025/26 column of the 2026/27 final list (e.g. R6 212.02 vs R6 135.96 basic) and their source is not on file. Past-year results only.
- All other providers unchanged from 1.36.0.

## [1.36.0] - 2026-12-14

### Added
- tariffs: new provider `Bitou Local Municipality` (Plettenberg Bay), 6 business tariffs, 2025/26 (effective 2025-07-01) and 2026/27 (effective 2026-07-01). Built by `scripts/add_bitou_2026.py`.
  - `Bitou Bulk LV (<500 V)`, `Bitou Bulk HV (500 V to 66 kV)`: flat energy, basic charge, network demand charge (monthly max demand, `demand_r_kva_month`), network access charge (higher of NMD, min 60 kVA, or 12-month max demand, `capacity_r_kva_month`).
  - `Bitou TOU LV (<500 V)`, `Bitou TOU HV (500 V to 66 kV)`: Megaflex-based, Eskom clock (`tou_schedule` "eskom", high demand June to August). Reactive energy charge in `other_charges`.
  - `Bitou Commercial Three Phase 100A`, `Bitou Commercial SSEG Three Phase 100A`: flat energy and the 100A basic charge (per-amp rate in `other_charges`). The SSEG tariff has a flat export credit.
  - 2026/27 values (NERSA approved, c/kWh, R/kVA/m, R/m): TOU LV HD 732.17 / 229.28 / 147.30, LD 317.25 / 209.90 / 161.79, demand R110.95, access R89.06, basic R1 905.36. TOU HV HD 665.31 / 217.82 / 131.54, LD 279.93 / 184.19 / 123.66, demand R120.78, access R96.99. Bulk LV 199.29 c/kWh, demand R403.07, access R101.33. Bulk HV 189.31 c/kWh, demand R382.78, access R96.23. Commercial 3ph 330.39 c/kWh, R7 836.00/m. Commercial SSEG 3ph import 416.57, export 149.78 c/kWh, R7 835.48/m.
- tests: `TestBitou`.

### Sources
- 2026/27: NERSA "Capturing of approved tariffs 4 August 2026", sheet Western Cape, "Bitou Municipality - 12.12%" (rows 306-526). All 33 stored values checked against the sheet.
- 2025/26: Bitou "Annexure D - Final Tariffs 2025-2028", cost of supply schedule, Budget Year 2025-2026 column (pp19, 21-23).

### Notes
- **The Annexure D 2026/27 column was not used.** The PDF is Bitou's 2025/26 budget annexure; its 2026/27 column is an outer-year projection (+9.90% cost of supply, +3.94% non-cost of supply). NERSA approved +12.12% with rebalanced energy rates. TOU LV HD peak, for example: PDF 699.63 c/kWh, approved 732.17 c/kWh.
- The PDF carries two parallel schedules (pp3-14 non-cost of supply, pp15-25 cost of supply "subject to approval by NERSA"). The cost of supply schedule was used for 2025/26 because every NERSA 2026/27 basic, demand, access and reactive charge equals it x 1.06 exactly.
- Source error corrected: the 2025/26 TOU HV Low Demand row is misaligned in the PDF (Peak 111.95 < Standard 207.34). Stored as Peak 207.34, Standard 147.34, Off-Peak 98.93 c/kWh (LV off-peak x 0.95, the 5% LV/HV step the schedule states). NERSA's 2026/27 HV LD rates are exactly 1.35 / 1.25 / 1.25 x these values.
- Approved 2026/27 TOU LV has low-demand off-peak (161.79) above high-demand off-peak (147.30), unusual but as published. Check against a Bitou TOU bill before relying on off-peak heavy cases.
- SSEG import energy is 26% above the normal commercial rate in 2026/27 (416.57 vs 330.39 c/kWh). A small commercial client who registers SSEG pays more for every imported kWh.
- No export credit is published for Bulk or TOU customers (export null). SSEG is credit only, the customer must stay a net consumer over the year, plant under 1 MW.
- Not modelled: domestic, prepaid, single phase commercial, streetlight and availability tariffs; NMD exceedance penalty.
- All other providers unchanged from 1.35.0.

## [1.35.0] - 2026-11-30

### Added
- tariffs: eThekwini Business Net Billing on `eThekwini Business Scale 1`, 2026/27 (effective 2026-07-01). eThekwini offers it only as an addition to Scale 1. Sources (ex VAT): tariff-rates-2026-2027.pdf p13 and the final 2026/2027 tariff tables pp227-228 (they agree). Built by `scripts/add_ethekwini_business_net_billing.py`.
  - Feed-in energy rate: 122.60 c/kWh, all seasons and periods (`export_c_per_kwh`).
  - Ancillary network charge: R161.58/kVA/month on the installed inverter/generator size while on net billing (`export_network_charge_r_kva_month`, a single number for any voltage).
  - Scale 1 import energy (415.47 high / 400.89 low c/kWh) and service charge (R528.16/month) unchanged.
- engine: `export_network_charge_r_kva_month` may be a single number (any voltage) as well as a per-voltage table; `TariffRates.export_network_charge_kva` resolves both.
- tests: `TestEThekwiniBusinessNetBilling`.

### Notes
- **At R161.58/kVA/month (R1 939/kVA/year) the charge is more than the feed-in credit an inverter can earn**: even exporting 1 500 kWh per kVA a year earns about R1 839 at 122.60 c/kWh. Business Net Billing on Scale 1 only adds cost; zero export is cheaper.
- 2025/26 is not changed (current business embedded generation in the final tables: feed-in 112.62 c/kWh, R145.32/kVA).
- The Scale 1 voltage rebate (2% off energy above 1 000 V) is still not modelled.
- All other tariffs unchanged from 1.34.0.

## [1.34.0] - 2026-11-27

### Added
- tariffs: eThekwini Industrial TOU net billing network charge as structured data, both years: `export_network_charge_r_kva_month` by supply voltage. eThekwini calls it the Industrial Net Billing "ancillary network charge": R/kVA/month on the installed inverter/generator size, payable when the customer exports. Source: final 2026/2027 tariff tables p228. 2025/26: 400V 47.80, 6.6kV 27.95, 11kV 22.50, 33kV 6.37, 132kV 4.88. 2026/27: 400V 52.11, 6.6kV 30.47, 11kV 24.86, 33kV 7.03, 132kV 5.39. No 275kV value is published (resolves to 0). Built by `scripts/add_ethekwini_net_billing_charge.py`.
- engine: `TariffRates.export_network_charge_kva` (R/kVA/month for the supply voltage; 0 for other tariffs). Selected by the same `voltage` as the voltage surcharge (default 400V). Not surcharged. The engine does not know the inverter size: consumers multiply by inverter kVA x 12 when export is on.
- tests: `TestEThekwiniNetBillingCharge`.

### Changed
- tariffs: the display-only `other_charges` entries for this charge on eThekwini Industrial TOU 2026/27 (added in 1.33.0) are removed; the structured field replaces them.

### Notes
- To confirm with eThekwini: whether battery-inverter kVA counts towards the inverter size, and whether the ITOU voltage surcharge applies on top of this charge (assumed not).
- All other providers unchanged from 1.33.1.

## [1.33.1] - 2026-11-27

### Fixed
- tariffs: eThekwini 2026/27 (effective 2026-07-01) now follows the final 2026/2027 tariff tables (`eth-final-2026-2027-tariff-tables.pdf`) where they differ from the tariff sheet `tariff-rates-2026-2027.pdf` used in 1.33.0. Built by `scripts/fix_ethekwini_2026_final.py` (updated). Changes date-based results from 1 July 2026.
  - `eThekwini Business Scale 1`: flat 403.65 c/kWh -> high season (Jun-Aug) 415.47, low season 400.89 c/kWh, no TOU (p224). Service unchanged at R528.16/month. About 0.2% higher over a year, about 3% higher in June to August.
  - `eThekwini Commercial TOU`: HD 699.94 -> 699.95, LD 345.33 / 277.82 / 161.60 -> 345.34 / 277.81 / 161.61 c/kWh; demand R149.37 -> R149.38/kVA; service R741.22 -> R741.23/month (p226). Rounding only.
  - `eThekwini Industrial TOU` `other_charges` (display only): Net Billing ancillary network charge 132kV 5.32 -> 5.39, 33kV 6.94 -> 7.03, 11kV 24.53 -> 24.86 R/kVA/month (p228). 6.6kV and 400V unchanged.

### Notes
- Industrial TOU rates, the voltage surcharge, Net Billing feed-in and all 2025/26 values already matched the final tables and are unchanged.
- The tariff sheet shows Scale 1 as flat 403.65 with seasonal pricing "TBA". If a Scale 1 bill for June to August 2026 consumption is billed at 403.65, revert Scale 1 to flat.
- All other providers unchanged from 1.33.0.

## [1.33.0] - 2026-11-27

### Added
- tariffs: eThekwini Industrial TOU voltage surcharge, both rate years (2025/26 and 2026/27). Table: 275 kV 0%, 132 kV 2.25%, 33 kV 3%, 11 kV 10.5%, 6.6 kV 12.75%, 400 V 22.5%, levied on all charges except the service charge. Sources: eThekwini tariff-rates-2026-2027.pdf p11 (ITOU) and the final 2026/2027 tariff tables p228 (same table in the 2025/26 and 2026/27 columns). Stored as `voltage_surcharge_pct` + `default_voltage` ("400V"). Built by `scripts/add_ethekwini_voltage_surcharge.py`.
- engine: municipal tariffs with `voltage_surcharge_pct` now use the `voltage` argument of `get_tariff_rates` / `get_tariff_rates_for_date`. The surcharge is built into the import energy, demand and capacity (network access) rates. Service charge and export credits are not surcharged.
- engine: `TariffRates.supply_voltage` (voltage key applied; Eskom reports its rate column, other tariffs `None`) and `TariffRates.voltage_surcharge_pct`.
- engine: `list_supply_voltages(tariff_name)` returns the valid `voltage` keys (Eskom rate columns, surcharge table keys, or `[]`).
- tariffs: new `eThekwini Commercial TOU` (CTOU, NMD 100 kVA and below), both years. 2025/26 from the final tables p228 "Current Commercial TOU": HD 642.15 / 321.30 / 156.52, LD 316.82 / 254.87 / 148.26 c/kWh, demand R137.04/kVA, service R680.02/month. 2026/27 from tariff-rates-2026-2027.pdf p10: HD 699.94 / 350.22 / 170.61, LD 345.33 / 277.82 / 161.60 c/kWh, demand R149.37/kVA, service R741.22/month.
- tests: `TestEThekwiniVoltageSurcharge`, `TestEThekwini2026Final`.

### Fixed
- tariffs: eThekwini 2026/27 (effective 2026-07-01) moved from the June draft tables (+10.5%) to the final schedule (about +9%). Built by `scripts/fix_ethekwini_2026_final.py`. Changes date-based results from 1 July 2026.
  - `eThekwini Industrial TOU`: energy HD 681.66 / 191.04 / 136.52 -> 667.89 / 187.31 / 133.91, LD 298.97 / 180.14 / 136.52 -> 293.04 / 176.64 / 133.91 c/kWh; network demand R170.56 -> R176.51/kVA; network access R58.57 -> R60.81/kVA; service R7 941.12 -> R8 079.99/month (p11). Export null -> Industrial Net Billing feed-in rates HD 640.77 / 160.19 / 106.79, LD 265.92 / 149.52 / 106.79 c/kWh (p14), as 2025/26 already had.
  - `eThekwini Business Scale 1`: **was holding the draft CTOU rates** (TOU 709.58 c/kWh peak, R151.43/kVA demand, R751.43/month). Now the flat Scale 1 tariff, 403.65 c/kWh, R528.16/month, no demand charge (p1), consistent with 2025/26. The CTOU rates are now under `eThekwini Commercial TOU`.

### Changed
- **eThekwini Industrial TOU results change for every caller.** Without `voltage`, it now resolves at 400V, so energy, demand and capacity rates are 22.5% above the base rates. MV/HV sites must pass their voltage (e.g. `voltage="11kV"`, +10.5%). See README "Municipal voltage surcharge".
- Saved designs or dashboard sites on `eThekwini Business Scale 1` that meant CTOU must move to `eThekwini Commercial TOU`.

### Notes
- **Industrial Net Billing ancillary network charge is not priced.** It is R/kVA/month on inverter size (400V R52.11, 6.6kV R30.47, 11kV R24.53, 33kV R6.94, 132kV R5.32) and is listed in ITOU 2026/27 `other_charges` for display only. At 400V it is about R625/kVA/year, so it can outweigh export credits. Consumers that price export on eThekwini ITOU must add it.
- Not modelled: the Business Scale 1/2 voltage rebate (2% off energy above 1 000 V), the CTOU 25% network surcharge (network demand at or above 110 kVA), the CTOU 50 kVA minimum demand charge. The 2025/26 ITOU keeps network access inside the demand charge (R207.35 = 154.35 + 53.00).
- The schedule still reads "subject to the approval of NERSA".
- All other providers unchanged from 1.32.0.

## [1.32.0] - 2026-11-15

### Added
- tariffs: new provider `JB Marks Local Municipality` (Potchefstroom), 2026/27 only (effective 2026-07-01), Tariff D from the JB Marks "Schedule of Tariffs for the Supply of Electricity" 1 July 2026 - 30 June 2027 (VAT excl.), pp12-15, bold 2026/27 values only (Request Desk REQ-89). Built by `scripts/add_jb_marks_2026.py`.
  - Two entries, one per voltage band: `JB Marks Tariff D LV (230/400 V)` and `JB Marks Tariff D MV (>400 V to 11 kV)`. Bulk supply up to 11 kV, >50 kVA, NMD <1 MVA.
  - Energy (printed in R/kWh, stored in c/kWh), example LV: HD 927.01 / 351.10 / 206.29, LD 374.72 / 243.28 / 179.52 c/kWh. Demand in `demand_r_kva_month` (LV R149.04, MV R146.48/kVA), NAC in `capacity_r_kva_month` (LV R97.73, MV R93.33/kVA), fixed charge = Normal Read (LV R868.15, MV R869.77/month). No export rates.
- tou: new schedule `jbmarks-2026` (Note 4, p15). Same bands as `stellenbosch-2025`; public holidays are treated as the day they fall on.

### Notes
- **The schedule is still awaiting NERSA approval** (PDF cover page). Rates may change; a follow-up release will be needed if they do.
- Not modelled: the AMR fixed charge (R4 083.54/month, kept in `other_charges` for display only, so AMR-metered sites are understated by about R38.6k/year), the exclusion of off-peak demand from the demand charge (Note 1), the NPO variants (D.4-D.6), Tariffs A, B, C, E, F, miscellaneous charges and deposits.
- Only a 2026-07-01 version exists, so lookups for earlier dates return the 2026/27 rates (as Sol Plaatje).
- All other providers unchanged from 1.31.0.

## [1.31.0] - 2026-11-15

### Fixed
- tariffs: Newcastle Scale 3, 4 and 5 now match Newcastle Municipality Notice CS 9/2026 (19 March 2026, Council resolution CM 27), pp5-6 (Request Desk REQ-76). Built by `scripts/fix_newcastle_2026.py`. Tariff names are unchanged.
- **2025/26 version (effective 2025-07-01) corrected** to the notice's "2025/2026 Approved Tariff" column. This changes date-based results for Newcastle before 1 July 2026. The old values were misplaced (demand, capacity and basic charges had been loaded as energy rates) and TOU tariffs were flat:
  - Scale 3 Small Business LV: energy 273.00 -> 273.03 c/kWh; basic 1 167.63 -> 1 167.64 R/m.
  - Scale 4S Medium Business LV: energy 261.78 -> 148.03 c/kWh (261.78 is the network demand charge); basic 0 -> 2 511.53 R/m; demand 0 -> 261.78, capacity 0 -> 227.04 R/kVA/m.
  - Scale 4T Medium Business TOU Demand: `municipal_flat` -> `municipal_tou`; flat 227.05 -> HD 583.13 / 295.73 / 166.80, LD 493.35 / 221.92 / 138.13 c/kWh; demand 1 164.66 -> 82.22, capacity 2 511.53 -> 61.48 R/kVA/m (the old values were the metered basic charge and, with a typo, the vacant-stand basic charge of 1 164.76); basic 0 -> 2 511.53 R/m.
  - Scale 5T Large Business MV TOU: `municipal_flat` -> `municipal_tou`; flat 81.71 -> HD 511.30 / 217.94 / 105.90, LD 296.09 / 188.42 / 97.77 c/kWh; demand 237.92 -> 81.71, capacity 210.97 -> 62.01 R/kVA/m (the old values were the Standard tariff's charges); basic 0 -> 4 932.93 R/m.

### Added
- tariffs: Newcastle 2026/27 version (effective 2026-07-01), the notice's "2026/2027 Proposed Tariff" column (+9% on every rate). Example Scale 3: 297.60 c/kWh, basic R1 272.73/m; Scale 4T: HD 635.61 / 322.35 / 181.81, LD 537.75 / 241.89 / 150.56 c/kWh, demand R89.62, capacity R67.01/kVA/m.
- tariffs: two Newcastle tariffs that were missing, in both versions: `Newcastle Scale 3T Small Business LV TOU` and `Newcastle Scale 5S Large Business MV` (Standard; 2026/27 energy 161.35 c/kWh, demand R259.33, capacity R229.96/kVA/m, basic R5 376.89/m).
- The vacant-stand basic charge (R1 164.76 in 2025/26, R1 269.59 in 2026/27) is shown in `other_charges` on the Standard tariffs, for display only. It has no supply, so it is not a tariff.
- tests: `TestNewcastle2026` covers both years, positive energy rates and no flat TOU tariff.

### Notes
- The 2026/27 column is the council-approved draft "for submission to NERSA", not a NERSA approval. Requester bill evidence shows it is being charged.
- The notice says consumption is billed at the new rate from the August 2026 accounts, while fixed charges start 1 July 2026. The engine has one effective date per version, so 1 July 2026 is used.
- The schedule gives one metered basic charge per scale, so the TOU tariffs carry the same `service_r_month` as the Standard tariff on that scale.
- TOU uses the default Eskom clock ("in accordance with Eskom's specified time schedule"). Scale 5's "no demand charge in off-peak" is not modelled.
- No zero-rate entry was loaded (the stray 0.00 under Scale 3 TOU is not a rate). Scales 1, 2, 6 and 7 are not in the engine. All other providers are unchanged from 1.30.0.

## [1.30.0] - 2026-11-05

### Added
- tariffs: Nelson Mandela Bay 2026/27 (effective 2026-07-01) for all 6 existing NMB tariffs, from "Capturing of approved tariffs 4 August 2026", Eastern Cape sheet, NELSON MANDELA BAY METRO section (rows 1496-1821). Built by `scripts/add_nmb_2026.py`. The 2025/26 version is unchanged and still used for dates before 1 July 2026. Tariff names are unchanged.
  - Mapping: Medium Business Single Rate to tariff 12; Medium Business Metered Demand to 14; LV Medium Business TOU to 15 (now scales 34X/34Y/34Z); Large Business Metered Demand to 16 (T35); MV Large Business TOU to 17 (40X/40Y/40Z); Extra High Voltage TOU to 18 (now scales 50X/50Y/50Z). HD = Winter, LD = Summer.
  - Change on 2025/26: energy and basic charges +12% (Medium Business), +10% (Large Business, MV TOU), +9.5% (EHV). Demand +12% (Metered Demand), +10% (T35), +5% (LV and MV TOU). Example Single Rate: winter 4.99, summer 3.69 R/kWh, basic R1 948.09/m.
  - Export credits (34Z, 40Z) updated on LV and MV TOU; MV credits fall sharply (HD peak 529.95 to 443.00 c/kWh, LD peak 229.92 to 137.00). New: EHV now carries export credits (50Z), HD 448.00 / 134.00 / 86.00, LD 198.00 / 127.00 / 95.00 c/kWh.

### Notes
- EHV demand charge falls from R19.83 to R14.00/kVA and capacity from R50.04 to R45.00/kVA as published, while energy rises 9.5%. Loaded as published; confirm against the approved schedule.
- Wheeling charges (34Y, 40Y, 50Y) and the domestic, prepaid, small business and Net Billing 32X/33X tariffs are still not in the engine.
- Sheet typos ignored: 32Z winter standard export shown as +1.82 (row 1648); 40X import labelled "34X" (row 1750).
- Tariff names still carry the old scale codes (LV TOU "32X/33Y/32Y", EHV "40A"); renaming would break existing lookups, so it is left for a separate change.
- All other providers unchanged from 1.29.1.

## [1.29.1] - 2026-10-29

### Fixed
- tariffs: removed `Sol Plaatje Availability Charge` from the Sol Plaatje tariffs (13 remain). It is a fixed R574.6239/month for stands with no supply, so it had no energy rate and is not a tariff a plant can be on; the Solar Dashboard smoke test rejected it as a non-positive rate. The charge is recorded here and in `scripts/add_sol_plaatje_2026.py` only. All other data is unchanged from 1.29.0.
- tests: every listed tariff must price at a positive energy rate in every season and period, the same check the Solar Dashboard runs.

## [1.29.0] - 2026-10-28

### Added
- tariffs: new provider `Sol Plaatje Local Municipality` (Kimberley), 2026/27 only (effective 2026-07-01), 14 tariffs from the NERSA decision "Sol Plaatje Local Municipality: Tariff Applications for the 2026/27 Financial Year", Table 6 pp24-31, APPROVED 2026/27 column (Request Desk REQ-60). Built by `scripts/add_sol_plaatje_2026.py`.
  - TOU: Bulk Consumer LV <200 kVA, LV 200-500 kVA, MV; TOU NPO/NGO/Schools LV <200 kVA, LV 200-500 kVA, MV; Small Consumer TOU <70 kVA. Network Access in `capacity_r_kva_month`, Network Demand in `demand_r_kva_month` (as CoCT). Example Bulk LV <200 kVA: HD 789.61 / 294.63 / 214.72, LD 322.34 / 239.35 / 197.42 c/kWh, ND R219.1237, NA R80.5896/kVA/m.
  - SSEG export credits on every TOU tariff as `export_c_per_kwh`: HD 572.68 / 160.39 / 114.58, LD 251.09 / 151.22 / 114.58 c/kWh. Not added as `sseg_options`, so these tariffs are not Gen-Offset eligible. SSEG support charge is approved at R0.00 and left out.
  - Non-TOU (HD = Winter, LD = Summer): Business Small Power, Public Benefit and Schools; domestic Kimlite 20A, Kimlite >20A, Kim Power Indigent Prepaid 20A; Streetlights (service = basic charge for one light); Availability Charge (R574.6239/m, no energy).
- tariffs: optional per-tariff `other_charges` list (`label`, `value`, `unit`, optional `note`) for charges the engine does not price, so viewers can show them. The engine ignores it.

### Notes
- Not in the PDF: season months and TOU hours. Sol Plaatje TOU tariffs use the Eskom clock (no `tou_schedule`).
- Not priced (kept in `other_charges` only): reactive energy R0.2934/kvarh on Bulk tariffs, per-Amp capacity charges (Kimlite >20A R4.5099, Public Benefit R5.2437, Business Small Power and Small Consumer TOU R4.5098 /Amp/phase/m), and energy blocks. Block tariffs are priced at Block 1, so modelled savings are conservative.
- Basic charges are blank in the PDF and stored as 0. Tariff codes (EL1250 etc.) are mislabelled in the PDF and were ignored; rows were mapped by Season/Period.
- All existing Eskom and municipal data is unchanged from 1.28.0.

## [1.28.0] - 2026-09-25

### Fixed
- tariffs: Stellenbosch 2026/27 tariffs (`Stellenbosch TOU LV`, `Stellenbosch TOU MV`, `Stellenbosch Large Power LV >80A (IND1)`) back on the Stellenbosch TOU clock (`stellenbosch-2025`), reversing the v1.21.0 move to the Eskom clock. v1.21.0 followed the proposed electricity annexure (p9, Eskom hours). The confirmed final schedule, WC024 Appendix 3 "Final Tariff Proposals 2026-2027" (May 2026) section 13 p10, keeps the 2025/26 Stellenbosch clock band-for-band: winter weekday peak 06-09 and 17-19, standard 09-17 and 19-22; summer weekday peak 07-10 and 18-20, standard 06-07, 10-18 and 20-22; Saturday standard 07-12 and 18-20 all year; Sunday off-peak all day. 2025/26 is unchanged.

### Verified
- tariffs: all Stellenbosch 2026/27 rates already match the final appendix (TOU1, TOU2, IND1 and the shared export rates), so no rate changes. Note: the appendix's TOU 2.1 (renewable) table shows summer standard 192.50 and winter off-peak 143.68 c/kWh where TOU2 shows 182.00 and 143.44; the engine keeps the TOU2 values. Known inconsistency left as is: the 2025/26 IND1 fixed charge includes the IND 1.1 reading cost (R3 381.54 + R146.01 = R3 527.55), the 2026/27 IND1 fixed charge does not (R3 381.53).

## [1.27.0] - 2026-09-25

### Fixed
- tariffs: City of Cape Town TOU tariffs (`CoCT LV TOU`, `CoCT MV TOU`, `CoCT HV TOU`, both 2025/26 and 2026/27) now use the CoCT TOU clock (new `coct-2025` schedule) instead of the Eskom clock. From 2025/26 CoCT uses one clock all year, equal to Eskom's Low Demand clock: weekday peak 07-09 and 18-21, standard 06-07, 09-18 and 21-22; Saturday standard 07-12 and 18-20; Sunday standard 18-20. Only the prices change in winter (Jun-Aug). Sources: Electricity Consumptive Tariffs 2025/26 p4 ("Changes for 2025/26!"), Annexure 6 2026/27 p3, and the July 2026 "Understanding Residential Electricity Tariffs" guideline p4. Summer results are unchanged. In winter the Eskom clock wrongly put 06:00-07:00 and 17:00-18:00 in peak and 08:00-09:00 and 20:00-21:00 in standard, and shifted the weekend standard windows an hour early, so CoCT winter savings (especially BESS peak shaving) were misallocated. Rates unchanged. `CoCT Small Power Users 1` is flat and stays on the default schedule.

## [1.26.0] - 2026-09-23

### Fixed
- tariffs: City of Johannesburg 2026/27 rates corrected to the approved City Power schedule ("Schedule of Approved Tariffs for FY26/27", dated 01 July 2026). v1.22.0 loaded a projection (2025/26 x 8.63%, the City's headline electricity figure); the approved LPU rates are 2025/26 x 9.01% on every line, so all 2026/27 CoJ charges were understated by about 0.35%. Energy still carries the 6 c/kWh Network Surcharge. Examples (excl VAT): Industrial TOU LV/MV/HV HD peak 770.09 -> 772.24 c/kWh, LD off-peak 192.22 -> 192.35; TOU LV demand R459.67 -> R461.28/kVA, TOU MV R429.61 -> R431.11; TOU LV fixed R4 613.51 -> R4 629.64/m, TOU MV R12 664.17 -> R12 708.47/m; Large Consumer Demand LV winter/summer 339.14/290.49 -> 339.79/290.96 c/kWh, fixed R3 847.21 -> R3 860.67/m, demand R459.61 -> R461.22; Large Consumer Demand MV 320.27/271.60 -> 320.85/272.01 c/kWh, fixed R11 691.99 -> R11 732.89/m, demand R429.61 -> R431.11.
- tariffs: CoJ 2026/27 export (Business & LPU Embedded Generator, <=1 MW) 97.82 -> 103.26 c/kWh on all five tariffs. It rose 14.67%, not the 8.63% assumed.
- tariffs: all CoJ Industrial TOU tariffs (LV/MV/HV, both 2025/26 and 2026/27) now use the City Power TOU clock (new `coj-2025` schedule) instead of the Eskom clock. City Power uses one clock all year: weekday peak 07-10 and 18-20, standard 06-07, 10-18 and 20-22; Saturday standard 07-12 and 18-20; Sunday standard 17-19. Same clock in the 2025/26 booklet (item 5.4.7) and the 2026/27 schedule (page 8). The Eskom clock put winter 06:00-07:00 and 17:00-18:00 in peak and missed 08:00-10:00, so CoJ TOU savings (especially BESS peak shaving) were misallocated in both years.

### Notes
- The approved schedule's "Industrial LV" and "Industrial MV" are the engine's `CoJ Large Consumer Demand LV/MV` (same structure, every rate equals 2025/26 x 9.01%). City Power renamed them; the established names are kept so downstream lookups stay continuous. "Industrial LV/MV (TOU)" map to `CoJ Industrial TOU LV/MV`.
- `CoJ Industrial TOU HV` is not listed in the 2026/27 schedule. It is set to 2025/26 x 9.01% (fixed R86 763.80/m, demand R400.93/kVA) with the same energy rates as LV/MV, as in 2025/26. Verify against a City Power HV bill or quote.
- Not modelled: reactive energy 46.25 c/kVArh, the 70 kVA minimum demand rule, the 2% Business/LPU surcharge (listed in the 2025/26 booklet, not in the 2026/27 schedule), and public holidays billed as Saturdays.

## [1.25.0] - 2026-08-19

### Added
- tariffs: new Mogale City tariff `Mogale City Industrial Large FlexiTime TOU` (Time-of-Use, >600 kVA industrial), added to both the 2025/26 and 2026/27 version blocks. The engine previously carried Industrial Large only as a Non-TOU (flat) tariff, so TOU-metered Industrial Large customers could not be modelled. 2026/27 values (NERSA-approved, effective 2026-07-01): service R15 721.42/m; HD peak/std/off 1194.72 / 310.65 / 165.92 c/kWh; LD peak/std/off 335.50 / 205.52 / 143.72 c/kWh; demand R146.38/kVA; capacity R51.82/kVA. 2025/26 values: service R14 422.00/m; HD 1095.97 / 285.00 / 152.20; LD 307.77 / 188.53 / 131.84; demand R134.28; capacity R47.54. Both years verified against the official NERSA approval letters (2026/27: Ref NER/D/GT411, approved 22 May 2026; 2025/26: Mogale City 2025/26 approval letter, page 5), and the 2026/27 High-Demand rates confirmed against a customer bill.

### Verified
- tariffs: confirmed all six existing Mogale City 2026/27 tariffs already match the NERSA-approved rates (approved figures equal the 9.01% column of the draft application, which is what was loaded). No rate corrections required. Note: the approved schedule also lists an Industrial Medium (Non-TOU) tariff (263.80 c/kWh) the engine does not carry; left out of scope.

## [1.24.1] - 2026-08-19

### Fixed
- tariffs: revert Mogale City 2026/27 Non-TOU tariff names to their established 2025/26 names so they stay continuous across rate years (downstream lookups are by name). The 2026/27 block had dropped the parentheses, so the engine treated them as separate tariffs and flagged them "not in 2025/26": `Mogale City Commercial Medium Non-TOU` -> `Mogale City Commercial Medium (Non-TOU)`, `Mogale City Commercial Large Non-TOU` -> `Mogale City Commercial Large (Non-TOU)`, `Mogale City Industrial Large Non-TOU` -> `Mogale City Industrial Large (Non-TOU)`. The three FlexiTime TOU names already matched across both years. Rate values unchanged.

## [1.24.0] - 2026-08-19

### Fixed
- tariffs: City of Cape Town 2026/27 energy charges corrected to the approved schedule (Annexure 6, 2026/27 Budget, June 2026). The stored 2026/27 values were a provisional estimate that overstated every energy (c/kWh) rate by exactly 4.04 c/kWh across all four modelled tariffs (SPU1, LV/MV/HV TOU) and all TOU periods. Cause: the estimate assumed an unregulated levy portion of ~41.10 c/kWh; the approved figure dropped it to 37.06 c/kWh. Examples (R excl VAT): LV TOU HD Peak 783.74 -> 779.70, LV TOU off-peak 189.53 -> 185.49, MV TOU HD Peak 759.78 -> 755.74, HV TOU HD Peak 733.51 -> 729.47, SPU1 energy 298.10 -> 294.06. Service, demand, network capacity (NMD) and all SSEG rates already matched the approved schedule and are unchanged. Slightly reduces modelled grid cost, so solar/BESS savings on CoCT cases were marginally overstated before this fix.

## [1.23.0] - 2026-07-16

### Added
- tariffs: Saldanha Bay 2026/27 rates (effective 2026-07-01), on the six established Bulk LV/MV tariffs. In the municipality's 2026/27 schedule the "Bulk LV/MV" names are marked "Deleted" and replaced by "Industrial Consumers" kVA bands (Tariff 3); the published band values are exactly the 2025/26 Bulk figures escalated by the stated 9.26% electricity increase (~9.24% realised). We keep the established Bulk names for continuity (downstream lookups are by name) and map each to the band covering its kVA range: energy 159.39 -> 174.12 c/kWh (R1.7412), demand R488 -> R533/kVA, service R4 895/m (71-500 kVA), R36 816/m (501-630), R46 510/m (501-1000 MV / 631-999 band), R72 030/m (>1000 kVA / 1-5 MVA). Export/SSEG set flat to 114 c/kWh (Tariff 4 Domestic Infeed, R1.14/kWh; was R1.04). Source: Saldanha Bay 2026/27 Rates and tariffs document, section 3, page 5.

## [1.22.0] - 2026-07-07

### Added
- tariffs: City of Johannesburg 2026/27 rates (effective 2026-07-01). All charges on all 5 CoJ tariffs (Industrial TOU LV/MV/HV, Large Consumer Demand LV/MV) escalated 8.63% off 2025/26: energy, export, service and demand. Verify against the published City Power 2026/27 schedule when available, in particular the export rate (flat 90.05 -> 97.82 c/kWh), which municipalities sometimes escalate at a different rate than consumption charges.

## [1.21.0] - 2026-07-04

### Changed
- tariffs: Stellenbosch 2026/27 TOU periods now follow the Eskom clock (per the municipality's published 2026/27 schedule, identical band-for-band). The 2026-07-01 version block points at the "eskom" TOU schedule; the 2025-07-01 block keeps "stellenbosch-2025" so historical date lookups are unchanged.

### Added
- tariffs: new provider Emfuleni (ELM) with 8 tariffs, both 2025/26 and 2026/27 (proposed, 9.01%) versions: Commercial Prepaid/Conventional (<=100 kVA), Commercial SPU LV 400V (>100 kVA), Commercial SPU MV (<1 MVA), Commercial LPU MV (>1 MVA, <=66 kV), Commercial LPU HV (66-132 kV, >1 MVA), Miniflex TOU (LV, <1 MVA), Megaflex TOU (MV, >1 MVA). Source: ELM NERSA tariff application dated 30 March 2026, effective 2026-07-01. 2026/27 rates are proposed pending NERSA approval. No export/SSEG tariffs published; Megaflex network demand charge mapped to demand, network access charge to capacity (NMD); Nightsave and closed Bulk tariffs not included (seasonal demand structure unsupported).

### Fixed
- tariffs: revert Stellenbosch 2026/27 tariff names to their established names so they stay continuous across rate years (downstream lookups are by name): `Stellenbosch TOU LV (TOU1)` -> `Stellenbosch TOU LV`, `Stellenbosch TOU MV (TOU2)` -> `Stellenbosch TOU MV`, `Stellenbosch IND1` -> `Stellenbosch Large Power LV >80A (IND1)`. Rate values unchanged.
- tests: restores the test suite to green (the renamed names had broken the tariff-name and TOU-schedule assertions).

## [1.20.0] - 2026-06-29

### Added
- tariffs: Hessequa 2026/27 rates (Bulk 71-500 kVA, Bulk >500 kVA, from BVM schedule, effective 2026-07-01)

## [1.19.0] - 2026-06-29

### Added
- tariffs: Stellenbosch 2026/27 rates (TOU LV/MV, IND1, draft schedule, effective 2026-07-01)

## [1.18.0] - 2026-06-29

### Added
- tariffs: Overstrand 2026/27 rates (TOU LV E5B, TOU MV E5A, effective 2026-07-01)

## [1.17.0] - 2026-06-29

### Added
- tariffs: Mogale City 2026/27 rates (9.01% increase, TOU + Non-TOU commercial/industrial, effective 2026-07-01)

## [1.16.0] - 2026-06-29

### Added
- tariffs: Mangaung 2026/27 rates (Elecflex 1/2/3, effective 2026-07-01)

## [1.15.0] - 2026-06-29

### Added
- tariffs: Langeberg 2026/27 rates (Bulk LT/HT, Commercial 3-phase, TOU LT/HT, effective 2026-07-01)

## [1.14.0] - 2026-06-29

### Added
- tariffs: eThekwini 2026/27 rates (Business Scale 1, Industrial TOU, effective 2026-07-01)

## [1.13.0] - 2026-06-29

### Added
- tariffs: Drakenstein 2026/27 rates (Large Bulk, Bulk TOU MV/LV, effective 2026-07-01)

All notable changes to the Forest Energy Tariff Engine are recorded here so
consuming programs (Solar Model, Solar Dashboard) know what changed when they
bump their pinned version.

The version is authored in `pyproject.toml` and released as git tag `v{version}`
(see [RELEASING.md](RELEASING.md)). This file follows
[Keep a Changelog](https://keepachangelog.com/) and
[Semantic Versioning](https://semver.org/): PATCH = data fix on existing
tariffs, MINOR = new tariffs/providers, MAJOR = schema or API break.

## [1.12.0] - 2026-06-29

### Added
- **City of Cape Town 2026/27 tariff rates (draft budget, effective 2026-07-01).**
  Updated all four existing CoCT tariffs with 2026/27 rates from the City of Cape
  Town Draft Budget Annexure 6 (March 2026). Source is draft; confirm against the
  final approved budget before the July go-live.
  - CoCT Small Power Users 1: energy 298.10 c/kWh (+6.5%), service R4 204.18/month (+8.6%).
    SSEG Tariff 1: 96.18, Tariff 1+Incentive: 121.18, Tariff 2: 68.46 c/kWh.
  - CoCT LV TOU: HD Peak 783.74, HD Std 248.96, HD OP 189.53, LD Peak 366.62,
    LD Std 237.06, LD OP 189.53 c/kWh. Service R2 519.88/month, NMD capacity
    R39.00/kVA/month, demand R254.76/kVA/month. SSEG TOU HD P/S/O: 625.73/135.65/91.18,
    LD P/S/O: 243.47/124.74/81.18 c/kWh.
  - CoCT MV TOU: HD Peak 759.78, HD Std 242.26, HD OP 184.74, LD Peak 356.12,
    LD Std 230.74, LD OP 184.74 c/kWh. Service R2 610.22/month, NMD capacity
    R19.15/kVA/month, demand R82.38/kVA/month.
  - CoCT HV TOU: HD Peak 733.51, HD Std 234.90, HD OP 179.49, LD Peak 344.60,
    LD Std 223.80, LD OP 179.49 c/kWh. Service R2 610.22/month, NMD capacity
    R18.28/kVA/month, demand R78.67/kVA/month.
  All SSEG flat rates (Tariff 1/1+Incentive/2) and TOU rates are identical across
  LV, MV, and HV TOU tariffs.

## [1.11.0] - 2026-06-18

### Added
- **Eskom 2025/26 Gen-Offset (export) rates for Miniflex and Ruraflex.**
  Previously only 2026/27 carried Eskom export rates; the 2025/26 booklet does
  publish them (Gen-offset Urban/Rural, Non-local Authority, p45). Added
  `export_energy_c_per_kwh` + `confirmed_base_export_c_per_kwh` for both tariffs
  across all zones/voltages (ex VAT). Default cell >900km <500V, HD Peak:
  Miniflex 671.06 c/kWh, Ruraflex 677.66 c/kWh. Modelled exactly like the
  2026/27 blocks (all-in export = published gen-offset energy charge; ancillary
  credit omitted, as in 2026/27).
- **Eskom 2025/26 Gen-Offset admin fee block** (`admin_fees`, p42) so
  `get_eskom_admin_fee(...)` returns the correct R/POD/day for 2025/26 instead
  of 0: urban 0.73/12.40/19.37/19.37, rural 1.35/12.40/19.37/19.37 by NMD tier.
  The service + admin charge tiers (`service_charge_tiers`) already matched the
  gen-offset values and are unchanged.

  Script: `scripts/add_eskom_2025_export.py`.

## [1.10.1] - 2026-06-18

### Changed
- **Docs:** documented the v1.10.0 NMD service/admin API in README.md and
  DASHBOARD_INTEGRATION.md (`get_tariff_rates(..., nmd_kva=, key_customer=)`,
  `TariffRates.admin_charge_pa`, and the municipality-safe behaviour). No code
  or data change.

## [1.10.0] - 2026-06-16

### Added
- **Eskom service + administration charges by NMD bracket (Miniflex and
  Ruraflex, both rate years).** Previously `service_charge_pa` was hard-coded to
  the smallest (<=100 kVA) customer category and the admin charge was not
  represented at all. The data now carries a `service_charge_tiers` block per
  Eskom flex tariff (NMD brackets <=100 / <=500 / <=1000 / >1000 kVA plus a
  Key-customer category, each with service and admin R/POD/day, ex VAT). The
  resolver selects the bracket the same way it selects zone/voltage:
  `get_tariff_rates(...)` and `get_tariff_rates_for_date(...)` take an optional
  `nmd_kva` (and `key_customer`) and return the bracket's `service_charge_pa`
  plus a new `admin_charge_pa` field on `TariffRates`.
- **`TariffRates.admin_charge_pa`** (R/year). 0 for tariffs without an admin
  charge.

### Changed / compatibility
- `service_charge_pa` is **kept**. With no `nmd_kva` it returns the smallest
  bracket (<=100 kVA) for Eskom, identical to before, so existing callers are
  unaffected. Municipal tariffs ignore `nmd_kva` entirely and keep their flat
  `service_charge_pa` with `admin_charge_pa` = 0. Example: Ruraflex 2026/27 at
  NMD 1000 kVA now resolves service R78,807.15/yr + admin R7,690.55/yr, vs the
  flat R9,190.70/yr before. Script: `scripts/add_eskom_service_tiers.py`.

### Known gaps
- Megaflex service/admin brackets are **not** included here (folded into the
  Megaflex follow-up; Megaflex has only >1MVA + Key-customer categories and its
  saved service charge is currently wrong).

## [1.9.0] - 2026-06-16

### Added
- **Split capacity charge into separate generation and network components
  (Eskom Miniflex and Ruraflex, both rate years).** `TariffRates` now exposes
  `generation_capacity_charge_kva` and `network_capacity_charge_kva` (R/kVA/month)
  alongside the existing combined `capacity_charge_kva`, which is unchanged and
  still equals generation + network. In the data, `generation_capacity_r_kva_month`
  and `network_capacity_r_kva_month` are added next to `capacity_r_kva_month`.
  The generation capacity charge is constant per voltage (Miniflex: 3.49/8.09/6.12/7.02
  in 2025/26, 5.29/12.27/9.28/10.65 in 2026/27; Ruraflex: 3.34/5.03 then 5.07/7.63),
  verified against the Eskom booklets and the 1 April 2026 schedule. Backward
  compatible: tariffs without a split (all others, including municipal) report
  generation = 0 and network = the full capacity charge. Script:
  `scripts/split_eskom_capacity.py`.

### Known gaps
- **Eskom Megaflex 2026/27 is not yet split and is under-modelled.** Its saved
  capacity (42.66 R/kVA/month, <500V) is only the distribution network capacity
  charge; the generation capacity (5.29), transmission network (~11.92) and a
  distribution network demand charge (52.65 R/kVA/month on peak demand) are not
  yet captured. To be addressed in a separate change.

## [1.8.0] - 2026-06-16

### Added
- **City of Johannesburg (City Power) Large Consumer "Demand" tariffs, LV and
  MV (2025/26).** Three-part flat tariff for large consumers: service + network
  fixed charge, monthly demand charge (R/kVA), and a flat seasonal energy charge
  (no time-of-use). Source: CoJ Schedule of Tariffs July 2025 - June 2026,
  section 4 (Large Consumers), "Large Customer Demand" segment, ex VAT. Only LV
  and MV exist for this flat tariff (the HV band is TOU only), matching the
  official schedule.
  - `CoJ Large Consumer Demand LV`: energy 312.20 c/kWh winter / 267.41 c/kWh
    summer, demand 423.10 R/kVA/month, fixed 3541.57 R/month.
  - `CoJ Large Consumer Demand MV`: energy 294.83 c/kWh winter / 250.02 c/kWh
    summer, demand 395.48 R/kVA/month, fixed 10763.13 R/month.
  - Conventions match the existing CoJ Industrial TOU entries: service + network
    summed into `service_r_month`; energy carries the +6 c/kWh Network Surcharge
    that the booklet lists separately; season split follows the default schedule
    (winter Jun-Aug, summer Sep-May). Export = 90.05 c/kWh (Business and Large
    Power User embedded generator energy charge), applied flat.
  - Script: `scripts/add_coj_large_consumer_2025.py`.

### Fixed
- **City of Johannesburg Industrial TOU export rate (2025/26): 89.79 -> 90.05
  c/kWh** on all three bands (LV, MV, HV). The stored value was the prior-year
  embedded generator rate; the 2025/26 schedule (ITEM_03C_ANNEXURE.pdf, page 24)
  lists the Business and Large Power User Embedded Generator Energy Charge as
  90.05 c/kWh. Applied flat across both seasons and all TOU periods (18 cells).

## [1.7.2] - 2026-06-16

### Fixed
- **Eskom Miniflex and Ruraflex 2026/27 capacity charge (data fix, raises the
  R/kVA/month NMD charge).** `capacity_r_kva_month` was stored as the network
  capacity charge only, dropping the generation capacity charge. Verified
  against the official Eskom 1 April 2026 schedule, which lists both as separate
  R/kVA/month charges; the 2025/26 blocks already bundle generation + network.
  Capacity is now generation + network on all 24 cells (both tariffs, all zones
  and voltages). Effect by voltage: Ruraflex +5.07 (<500V) / +7.63 (≥500V&≤22kV);
  Miniflex +5.29 (<500V) / +12.27 (≥500V<66kV) / +9.28 (≥66kV≤132kV) / +10.65
  (>132kV). Example, >900km <500V: Ruraflex 56.95 -> 62.02, Miniflex
  54.58 -> 59.87 R/kVA/month. Energy, levies and service charges were already
  correct and are unchanged. Script: `scripts/fix_eskom_2026_gen_capacity.py`.

## [1.7.1] - 2026-06-15

### Fixed
- **Eskom Miniflex and Ruraflex 2025/26 active energy charge (data fix, raises
  all-in import rates).** The 2025/26 `energy_c_per_kwh` values were stored as
  the booklet "Active energy charge" MINUS all per-kWh levies, so the engine
  (which re-adds legacy + ancillary + network demand + electrification +
  affordability) only reproduced the active energy charge and never added the
  levies on top. Energy values are now set to the booklet active energy charge,
  so all-in = active energy + levies, matching the 2025/26 PDFs and the 2026/27
  blocks. Effect: +71.73 c/kWh (Ruraflex <500V) and +62.52/+32.82 c/kWh
  (Miniflex <500V peak-standard / off-peak) on the all-in import rate; smaller
  uplifts on higher-voltage bands. Example, >900km <500V HD Peak: Ruraflex
  711.73 -> 783.46 c/kWh, Miniflex 705.13 -> 767.65 c/kWh. 144 energy cells
  updated across all zones and voltages. Levies, capacity charges, service
  charges and 2026/27 rates are unchanged. Script:
  `scripts/fix_eskom_2025_energy_levies.py`.

## [1.7.0] - 2026-06-09

### Added
- **Ephraim Mogale Church/Schools/Charitable Single 80A** (2025/26, ex VAT):
  flat energy 253.47 c/kWh, basic R377.68/month, export = Energy Feedback
  172.00 c/kWh (matching the other Ephraim Mogale tariffs). Total count 103 -> 104.

## [1.6.0] - 2026-06-05

### Added
- **Eskom Businessrate 2 and 3** (three-phase, non-local authority) for both
  rate years 2025/26 (2025-04-01) and 2026/27 (2026-04-01). Flat tariff;
  all-in energy = energy + ancillary + network demand + electrification (244.82
  c/kWh in 2025/26, 264.53 in 2026/27). R/POD/day fixed charges annualised x365
  into service_charge_pa. No export. Total tariff count 101 -> 103.
- **City of Ekurhuleni 2026/27** version block (effective 2026-07-01), all 12
  tariffs. **Provisional** (draft schedule v.2026.03.11, pending Council
  approval). +9.01% on all charges except Tariff J and every export credit,
  which rise +8.76% (Eskom Municflex-linked).
- **City of Tshwane 2026/27** version block (effective 2026-07-01), all 6
  tariffs. **Provisional**: uniform +8.8% on every rate and charge.

### Fixed
- **Eskom TOU schedule weekend correction (behavioural — affects all
  Eskom-clock tariffs).** The summer (Low Demand) Saturday/Sunday Standard
  window was corrected from 17:00-19:00 to **18:00-20:00**; winter (High Demand)
  remains 17:00-19:00. This changes Standard vs Off-Peak classification for two
  summer-weekend hours and therefore TOU savings results for every tariff using
  the `eskom` schedule (Eskom + most municipalities). CoE TOU tariffs use the
  corrected `eskom` clock (no separate CoE schedule needed).

## [1.5.0] - 2026-06-02

### Added
- **Per-tariff TOU schedules.** TOU clocks (Peak/Standard/Off-Peak hours and
  High/Low season months) are now data-driven named entries in
  `tou.TOU_SCHEDULES`. A tariff selects one via the `tou_schedule` key in
  `tariff_data.json` (absent = `"eskom"`). New public helper
  `list_tou_schedules()`; `get_tou_period()` and `build_hourly_tou()` gain an
  optional `schedule` argument defaulting to `"eskom"`; `TariffRates` gains a
  `tou_schedule` field.
- **`stellenbosch-2025` TOU schedule** (Stellenbosch Municipality 2025/26 clock:
  Winter Jun-Aug, Summer Sep-May, Sunday off-peak all day). Applied to
  `Stellenbosch TOU LV`, `Stellenbosch TOU MV`, and the new IND1 tariff.
  Schedules are year-scoped so a future revision is added as a new entry without
  breaking historical lookups.
- **Stellenbosch Large Power LV >80A (IND1)** tariff (2025/26, ex VAT): flat
  import 180.34 c/kWh, TOU export (HD 616.20/186.69/101.38, LD
  201.00/138.31/87.75), service R3 527.55/month, NMD capacity R82.52/kVA, max
  demand R458.28/kVA.

### Consumer action required
- **Solar Dashboard:** none. `calculate_hourly_savings()` reads
  `tariff_rates.tou_schedule` automatically.
- **Solar Model:** pass the schedule when building the hourly TOU array:
  `build_hourly_tou(year, schedule=rates.tou_schedule)`. Otherwise non-Eskom
  TOU tariffs are classified on the Eskom clock.

### Changed
- Eskom TOU schedule refactored into the registry; behaviour is byte-identical
  (verified across all hour/day/season combinations). Total tariff count now 101.

## [1.4.0] - 2026-06-02

### Added
- **Eskom Landrate 2** and **Eskom Landrate 3** (three-phase, non-local
  authority) for both rate years: 2025/26 (effective 2025-04-01) and 2026/27
  (effective 2026-04-01). Source: Eskom Schedule of Standard Prices, all ex VAT.
  - Flat (non-TOU) tariff at supply voltage < 500 V; all-in energy rate (active +
    ancillary + network demand) = 287.00 c/kWh (2025/26), 310.41 c/kWh (2026/27),
    identical for Landrate 2 and 3.
  - Fixed R/POD/day charges (network capacity + service & administration +
    generation capacity) summed and annualised x365 into `service_charge_pa`:
    L2 R46 303.90 / L3 R69 466.80 (2025/26); L2 R51 205.85 / L3 R77 201.15 (2026/27).
  - No export tariff (grid-tied generation mandates a TOU tariff), so no export
    rates are returned. Three-phase NMD: L2 = 50 kVA, L3 = 100 kVA.

## [1.3.0] - 2026-06-01

### Added
- **Ephraim Mogale Local Municipality** 2025/26 provider with 8 tariffs (NERSA
  approval letter Ref NER/D/CBL4, effective 1 July 2025 - 30 June 2026, all ex
  VAT, flat energy, export = Energy Feedback 172.00 c/kWh):
  - Commercial/Industrial Conventional Three Phase 80A and 150A
  - Bulk Commercial 150A and Industrial Bulk 150A (with demand charges)
  - Agriculture Three Phase 80A, 150A, and Bulk (Bulk with demand charge)
  - Church/Schools/Charitable Three Phase 80A

### Changed
- Total tariff count now 98 (doc reference in DASHBOARD_INTEGRATION.md updated).

## [1.2.1] - 2026-05-29

### Fixed
- Saldanha Bay export set to R1.04/kWh ex VAT across all 6 tariffs.

## [1.2.0] - 2026-05-16

### Added
- New commercial tariffs for City of Ekurhuleni (CoE), Langeberg, and City of
  Tshwane.

### Fixed
- 2025/26 tariff corrections.

## [1.1.0] - 2026-05-12

### Added
- `admin_fees` and `eligibility` modules for Gen-Offset and Banking.

## [1.0.0] - 2026-05-10

### Added
- Initial release, extracted from the Solar Model: tariff data, TOU logic,
  rates/savings/history modules.
