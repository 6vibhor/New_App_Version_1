"""8 McKinsey-Style Unconventional Natural Disaster & Military Command Cases for Track 4.

Every case places Vibhor in an explicit position of command authority with self-contained
physical rules, stock-flow capacities, 5 reconnaissance exhibits (including 1 high-risk decoy),
a mid-operation field shock twist, SymPy-verifiable target equations, and zero business/MBA jargon.
"""

from __future__ import annotations

from typing import Any

COMMAND_CRISIS_ARENAS: tuple[str, ...] = (
    "glacial-outburst-flood-command",
    "encircled-brigade-airlift-logistics",
    "cyclone-grid-blackstart-triage",
    "epidemic-coldchain-quarantine",
    "dam-spillway-flashflood-control",
    "wildfire-corridor-evacuation",
    "subsea-cable-island-microgrid",
    "high-altitude-sar-fuel-depot",
)

UNCONVENTIONAL_COMMAND_CASES: dict[str, dict[str, Any]] = {
    "glacial-outburst-flood-command": {
        "arena": "glacial-outburst-flood-command",
        "title": "Operation Broken Moraine: T-18hr Himalayan Valley Evacuation & Hospital Triage",
        "tier": 3,
        "command_brief": {
            "authority_role": "District Disaster Relief Commander (Civil & Aviation Emergency Authority)",
            "crisis_situation": "At 06:00 hours, aerial reconnaissance confirmed rapid piping seepage through the Lhonak terminal moraine dam at 4,200 meters elevation. Structural collapse will occur in exactly 18 hours (24:00), releasing a 14-million-cubic-meter flood wave down the narrow Teesta Gorge. Three valley settlements (Town A at km 12, Town B at km 28, Town C at km 45) totaling 38,000 residents lie directly below the high-water mark, along with the District Referral Hospital in Town B housing 120 non-ambulatory ICU and high-flow oxygen patients.",
            "rules_of_the_world": "A single two-lane mountain highway connects all three towns to High Ground Staging (km 60). Pedestrian climbing routes exist directly up the valley ridges above each town (4-hour climb for able-bodied residents), but 15% of each town's population (5,700 people total) consists of elderly, infants, or mobility-impaired civilians who cannot climb ridges and must be moved by vehicle or air. You command 22 civilian buses (50 passengers/bus) and 4 Chinook-class heavy helicopters (each carrying 10 stretcher ICU patients with medical life-support gear OR 40 seated mobility-impaired civilians per sortie).",
            "mission_target": "Achieve 100% survival of the 38,000 valley residents and 120 ICU patients before the flood wave arrives at each town, allocating road lane slots, buses, and daylight helicopter flight hours before the 18-hour breach deadline.",
        },
        "messy_prompt": (
            "### URGENT DISPATCH: DISTRICT EMERGENCY OPERATIONS CENTER (06:00 HRS)\n"
            "**Your Authority:** District Disaster Relief Commander\n"
            "**Situation:** Geotechnical sensors confirm internal piping erosion at the 4,200m glacial lake moraine. "
            "The dam will breach in **18 hours**, releasing **14 million $m^3$** of water and debris down the single-road valley to the safe plateau at km 60:\n"
            "- **Town A (km 12):** 8,000 residents (48 km from safe plateau)\n"
            "- **Town B (km 28):** 14,000 residents + **District Hospital (120 critical ICU/oxygen patients)** (32 km from safe plateau)\n"
            "- **Town C (km 45):** 16,000 residents (15 km from safe plateau)\n\n"
            "Able-bodied civilians (85% of each town = 32,300 people) can hike directly up emergency ridge trails above their towns to safety in 4 hours if ordered immediately. "
            "However, **15% of residents in every town (5,700 total)** cannot climb and require vehicular or aerial extraction to km 60, alongside the **120 ICU patients**.\n\n"
            "You command **22 buses** (50 seats each) and **4 heavy helicopters** (10 ICU stretchers OR 40 seated passengers per trip). "
            "How do you structure your command triage, sequence your fleet by distance and capability, and verify whether all 5,820 non-climbing souls clear the gorge in time?"
        ),
        "world_boundaries": (
            "The flood wave travels at 30 km/hr after the T+18h breach; all valley extraction must conclude by T+18.0h. "
            "Helicopters cannot fly after sunset (T+12.0h) due to katabatic gorge winds and canyon fog. "
            "Private cars must be banned from the single two-lane highway immediately or gridlock drops bus throughput to zero."
        ),
        "fact_sheet": [
            {
                "id": "F1",
                "title": "Bus Round-Trip Cycle Times & Highway Bottleneck",
                "content": "With military police enforcing a strict bus-only corridor to the km 60 safe plateau (including 30 minutes loading/unloading): a bus round-trip takes 3.0 hours from Town A, 2.0 hours from Town B, and 1.0 hour from Town C. Total available fleet time across 18 hours is 22 buses * 18h = 396 bus-hours.",
                "unlock_trigger": "bus cycle time speed distance highway road turnaround hours",
                "is_decoy": False,
            },
            {
                "id": "F2",
                "title": "Helicopter Sortie Cycle, Daylight Window & ICU Constraints",
                "content": "Each Chinook helicopter completes a round-trip from any town to km 60 in 1.0 hour regardless of distance. Due to canyon dusk at T+12.0h and a mandatory 1.0-hour mid-day maintenance check, each helicopter can fly at most 11 sorties (44 sorties total across 4 helicopters). Moving an ICU patient by bus without onboard liquid oxygen manifolds causes 65% mortality.",
                "unlock_trigger": "helicopter sortie flight hours daylight night weather icu oxygen mortality",
                "is_decoy": False,
            },
            {
                "id": "F3",
                "title": "Town-by-Town Non-Ambulatory Civilian & Bus-Hour Demand",
                "content": "The 15% mobility-impaired population is: Town A = 1,200 people (24 bus-loads * 3.0h = 72 bus-hours, or 30 heli sorties); Town B = 2,100 people (42 bus-loads * 2.0h = 84 bus-hours) + 120 ICU patients (12 heli sorties); Town C = 2,400 people (48 bus-loads * 1.0h = 48 bus-hours). Total baseline road demand = 204 bus-hours.",
                "unlock_trigger": "population breakdown elderly disabled distribution town demand",
                "is_decoy": False,
            },
            {
                "id": "F4",
                "title": "Hospital Portable Oxygen Cylinder Stock & Fixed LOX Limit",
                "content": "The District Hospital in Town B holds 180 portable transport oxygen cylinders—sufficient to sustain all 120 ICU patients during 12 helicopter sorties and for 6 hours at the km 60 field hospital. The hospital's fixed 10-ton liquid oxygen tank cannot be dismantled in under 36 hours.",
                "unlock_trigger": "hospital oxygen tank cylinders equipment supply",
                "is_decoy": False,
            },
            {
                "id": "F5",
                "title": "Siphon Pipe & Explosive Trenching Proposal at 4,200m (Decoy)",
                "content": "An engineering contractor proposes diverting 2 Chinook helicopters for 6 hours to airlift diesel trenchers and explosives to the 4,200m moraine crest to blast a spillway.",
                "unlock_trigger": "blast dam moraine siphon engineering dig spillway explosive",
                "is_decoy": True,
            },
        ],
        "twist": {
            "has_twist": True,
            "prompt": (
                "FIELD SHOCK (T+6.0 HRS): Pre-breach tremors trigger a rockslide blocking the highway at km 20 (between Town A and Town B); clearing it would take 10 hours. "
                "At T+6.0h, buses have extracted 400 mobility-impaired residents from Town A (leaving 800 in Town A, with 4 buses trapped north of km 20 and 18 buses south of km 20). "
                "Your 4 helicopters have completed 24 sorties (all 12 ICU sorties from Town B + 12 civilian sorties lifting 480 people from Town A), leaving 320 mobility-impaired residents stranded in Town A and 20 daylight helicopter sorties remaining before T+12.0h sunset. Reallocate your fleet immediately!"
            ),
            "collision_note": "Must immediately assign 8 of the remaining 20 daylight helicopter sorties to extract the 320 stranded Town A residents (since road access to Town A is severed), use the other 12 sorties to lift 480 people from Town B, and use the 18 buses south of km 20 (216 bus-hours available) to clear the remaining 1,620 Town B residents (66 bus-hours) and 2,400 Town C residents (48 bus-hours = 114 bus-hours total).",
        },
        "canonical_solution": (
            "1) Order immediate martial highway lockdown (zero private cars) and march the 32,300 able-bodied residents (85%) up vertical ridge trails in 4 hours. "
            "2) Exploit comparative advantage: helicopters have a 1.0h cycle to any town while buses take 3.0h to Town A. Dedicate 12 helicopter sorties to the 120 ICU patients (10/sortie) and assign remaining daylight sorties to Town A (and post-rockslide, 8 sorties for the last 320 stranded Town A residents + 12 sorties lifting 480 Town B residents). "
            "3) With 18 active buses south of the km 20 rockslide (18 * 12h = 216 bus-hours available from T+6h to T+18h), clear the remaining 1,620 Town B residents (33 trips * 2.0h = 66 bus-hours) and 2,400 Town C residents (48 trips * 1.0h = 48 bus-hours) = 114 bus-hours total, finishing at T+12.3h. "
            "4) Forced Sacrifice: Abandon the 4 buses trapped north of km 20 (drivers hike the ridge), the hospital's fixed 10-ton LOX tank, and all private vehicles, while rejecting the dangerous 4,200m moraine blasting decoy."
        ),
        "canonical_solution_key": {
            "mece_branches": [
                "Population segmentation & highway lockdown (32,300 able-bodied hike ridges in 4h; ban private cars)",
                "Helicopter comparative-advantage allocation (12 ICU sorties + 20 Town A sorties + 12 Town B sorties = 44 daylight sorties)",
                "Post-rockslide bus corridor math (18 buses = 216 bus-hours > 66h Town B + 48h Town C = 114 bus-hours required)",
                "Explicit forced sacrifice (abandon 4 trapped buses north of km 20, fixed 10-ton LOX tank, and reject moraine blasting decoy)",
            ],
            "variables": {
                "total_population": 38000.0,
                "able_bodied_ridge_climbers": 32300.0,
                "mobility_impaired_total": 5700.0,
                "icu_patients": 120.0,
                "total_heli_sorties": 44.0,
                "icu_heli_sorties": 12.0,
                "post_slide_bus_hours_needed": 114.0,
                "post_slide_bus_hours_available": 216.0,
            },
            "target_equations": ["120 / 10", "66 + 48", "18 * 12"],
            "forced_sacrifice": "Abandon 4 trapped buses north of km 20, the hospital's fixed 10-ton LOX tank, and all private valley vehicles.",
        },
        "rubric_gatekeepers": [
            {"id": "K1", "invariant": "Bans private vehicles from the highway and routes the 32,300 able-bodied residents up vertical ridge trails."},
            {"id": "K2", "invariant": "Allocates helicopters to the 120 ICU patients (12 sorties) and farthest settlement (Town A, especially after the km 20 rockslide) while reconciling bus-hours for Towns B & C (114h <= 216h)."},
            {"id": "K3", "invariant": "Rejects the 4,200m moraine blasting decoy and states the forced sacrifice (4 trapped buses north of km 20 + fixed hospital equipment)."},
        ],
        "blocklist": {
            "atomic_terms": ["comparative advantage", "114 bus-hours", "216 bus-hours"],
            "numeric_tokens": ["114", "216", "1620"],
            "canonical_expressions": ["66 + 48"],
        },
        "isomorphic_transfer": (
            "During an 18-hour data-center region shutdown, 85% of stateless workloads can fail over via local scripts while 5.7 PB of stateful shards across 3 zones must move over a shared trunk or fixed-latency satellite link before a fiber cut isolates the farthest zone at hour 6. Bind the fixed-latency channel to the highest-distance/critical shards and sweep close-in volume over the shared trunk."
        ),
    },
    "encircled-brigade-airlift-logistics": {
        "arena": "encircled-brigade-airlift-logistics",
        "title": "Operation Iron Pass: High-Altitude Encircled Brigade Sustainment & Breakthrough",
        "tier": 3,
        "command_brief": {
            "authority_role": "Theatre Logistics & Sustainment Commander",
            "crisis_situation": "An early super-blizzard and slab avalanche buried 400 meters of the Main Supply Route (MSR), isolating a 2,400-troop Mountain Infantry Brigade at Forward Sector Ridge (4,800m elevation, -28°C). Opposing mortar fire prevents high-altitude parachute drops over the central plateau.",
            "rules_of_the_world": "The brigade holds exactly 4.0 days (76.8 metric tons) of survival stocks and consumes 8.0 kg/soldier/day (19.2 metric tons/day total: 2.0 kg rations = 4.8 t/day, 3.0 kg kerosene heating fuel = 7.2 t/day, 3.0 kg defensive ammunition = 7.2 t/day). You command 6 twin-turboprop tactical transport aircraft landing at a short gravel strip 12 km behind the ridge, 140 pack-mule/tracked-ATV teams on a steep secondary mountain trail, and 1 combat engineering bridging company.",
            "mission_target": "Prevent frostbite, starvation, or ammunition depletion across the siege window until the Combat Engineering Company reopens the highway to heavy 20-ton convoy trucks.",
        },
        "messy_prompt": (
            "### FLASH LOGISTICS DIRECTIVE: NORTHERN THEATRE COMMAND (04:00 HRS)\n"
            "**Your Authority:** Theatre Logistics Commander\n"
            "**Situation:** A slab avalanche has severed the Main Supply Route to **2,400 troops** at Sector Ridge (4,800m, -28°C). "
            "The brigade consumes **8.0 kg/soldier/day** (**19.2 metric tons/day**: 4.8 t rations, 7.2 t kerosene heating fuel, 7.2 t ammunition). "
            "Existing ridge reserves last exactly **4.0 days (76.8 metric tons)**.\n\n"
            "Your command assets at Base Staging:\n"
            "1. **6 Tactical Transport Aircraft** operating to a short gravel strip 12 km behind the ridge.\n"
            "2. **140 Pack-Mule & Tracked-ATV Teams** (100 kg payload per team).\n"
            "3. **1 Combat Engineering Bridging Company** working to clear the avalanche and launch a modular bridge.\n\n"
            "Structure your sustainment architecture, allocate your 140 ATV/mule teams across competing echelons, and prove via stock-flow math that the brigade survives until heavy trucks break through."
        ),
        "world_boundaries": (
            "High-altitude density at 4,800m caps aircraft payload at 1.5 tons/sortie (1 sortie/aircraft/day in the 6-hour morning weather window = 9.0 t/day max). "
            "Every ton landed at the 12 km gravel strip still requires last-mile hauling up a 600m escarpment to the bunkers."
        ),
        "fact_sheet": [
            {
                "id": "F1",
                "title": "Transport Aircraft High-Altitude Payload & Sortie Cap",
                "content": "Each of the 6 transport aircraft lands 1.5 metric tons per morning weather window (9.0 metric tons/day total across 6 aircraft). Empty outbound aircraft can carry 24 evacuated personnel per flight (144 troops/day).",
                "unlock_trigger": "aircraft payload altitude weather sortie strip capacity backhaul",
                "is_decoy": False,
            },
            {
                "id": "F2",
                "title": "ATV/Mule Dual-Echelon Cycle Times (Trail vs. Escarpment Shuttle)",
                "content": "Each of the 140 ATV/mule teams carries 0.1 metric tons (100 kg). On the full secondary trail from Base Staging to the ridge, a round-trip takes 48 hours (0.05 t/day/team). On the 12 km shuttle from the gravel airstrip up the 600m escarpment, a round-trip takes 12 hours (2 trips/day = 0.2 t/day/team; so 45 teams at the strip can shuttle the full 9.0 t/day landed by air).",
                "unlock_trigger": "mule atv trail shuttle airstrip escarpment round trip hours",
                "is_decoy": False,
            },
            {
                "id": "F3",
                "title": "Engineering MSR Clearance Horizon (7 Days vs. 12 Days)",
                "content": "Assigning 15 tracked-ATV teams to haul blasting charges and bridge winches for the Combat Engineering Company compresses highway reopening from 12 days down to exactly 7.0 days (heavy trucks arrive at start of Day 8, requiring a 7-day survival bridge of 134.4 gross tons).",
                "unlock_trigger": "engineering bridge avalanche clearance days highway reopen",
                "is_decoy": False,
            },
            {
                "id": "F4",
                "title": "Non-Combat Backhaul Evacuation & Shared Dugout Thermal Savings",
                "content": "Evacuating 400 non-combat administrative, signal-relay, and light-wounded personnel on empty outbound aircraft over Days 1–3 reduces daily ration + kerosene burn by 2.0 metric tons/day (400 * 5 kg/day) across Days 3–7 (saving 10.0 metric tons over 5 days and reducing 7-day net demand from 134.4 t to 124.4 t).",
                "unlock_trigger": "evacuate non-combat troops kerosene ration reduction dugout",
                "is_decoy": False,
            },
            {
                "id": "F5",
                "title": "7,500m Unguided Jet Para-Drop Proposal (Decoy)",
                "content": "Air Command offers to drop 30 tons of unguided cargo pallets from strategic jets at 7,500m above the cloud deck (85% drift loss into gorges and opposing lines).",
                "unlock_trigger": "airdrop parachute jet high altitude drop pallets",
                "is_decoy": True,
            },
        ],
        "twist": {
            "has_twist": True,
            "prompt": (
                "FIELD SHOCK (START OF DAY 4 / T+72 HRS): A 48-hour whiteout blizzard closes the gravel airstrip for all of Day 4 and Day 5 (losing 18.0 tons of airlift!), and mortar fire destroys a 6.0-ton kerosene bladder on the ridge. "
                "Your 45 airstrip-shuttle ATV teams have zero air cargo to haul on Days 4–5. Re-task them and close the 7-day stock-flow ledger!"
            ),
            "collision_note": "Must drop the 45 idle airstrip ATV teams down the 48-hour secondary trail on Days 4–5 for one full haul cycle (+4.5 tons delivered on Day 5) before returning to the strip for Day 6 flights, and consolidate off-duty bunker heating (-1.5 t/day kerosene for 4 days = 6.0 t saved) so total 7-day supply (76.8 - 6.0 + 45.0 air + 24.0 trail + 4.5 surge = 144.3 t) exceeds the compressed 118.4 t demand.",
        },
        "canonical_solution": (
            "1) Allocate 15 ATV teams to Combat Engineers on Day 1 to cut highway reopening from 12 days to 7.0 days. "
            "2) Backhaul-evacuate 400 non-combat personnel on empty return flights over Days 1–3 (-2.0 t/day burn across Days 3–7 = 10.0 t saved, lowering 7-day demand from 134.4 t to 124.4 t; plus 6.0 t saved via consolidated bunker heating during Days 4–7 = 118.4 t net demand). "
            "3) Split remaining 125 ATV/mule teams: 45 teams shuttle 9.0 t/day from the gravel airstrip (5 flying days * 9.0 t = 45.0 t) and 80 teams run the 48-hour secondary trail (4.0 t/day across 6 delivery days = 24.0 t). When the Day 4–5 blizzard closes the strip, cycle the 45 idle strip ATV teams onto the trail for one 48h round-trip (+4.5 t on Day 5). "
            "4) Total 7-day supply = 76.8 t initial - 6.0 t destroyed + 45.0 t air + 24.0 t trail + 4.5 t blizzard re-task = 144.3 t > 118.4 t demand (+25.9 t buffer). Forced Sacrifice: Evacuate 400 support troops, enforce shared cold-bunker discipline, and reject the 7,500m unguided para-drop decoy."
        ),
        "canonical_solution_key": {
            "mece_branches": [
                "Engineering horizon compression (15 ATV teams cut MSR reopening from 12d to 7d)",
                "Backhaul demand reduction (evacuate 400 non-combatants on empty return flights -> save 10.0t)",
                "Dual-echelon ATV split (45 airstrip shuttle + 80 trail haulers + Day 4-5 blizzard re-tasking of 45 strip ATVs for +4.5t)",
                "7-day stock-flow reconciliation (144.3t supply vs 118.4t compressed demand) & decoy rejection",
            ],
            "variables": {
                "initial_stock_tons": 76.8,
                "daily_burn_tons": 19.2,
                "airlift_5days_tons": 45.0,
                "trail_6days_tons": 24.0,
                "blizzard_retask_tons": 4.5,
                "net_7day_supply_tons": 144.3,
                "compressed_7day_demand_tons": 118.4,
            },
            "target_equations": ["5 * 9.0", "76.8 - 6.0 + 45.0 + 24.0 + 4.5", "134.4 - 10.0 - 6.0"],
            "forced_sacrifice": "Evacuate 400 support troops from the ridge, shut down peripheral heated shelters during the blizzard, and reject the 7,500m para-drop.",
        },
        "rubric_gatekeepers": [
            {"id": "K1", "invariant": "Assigns 15 ATV teams to engineers to compress MSR reopening to 7 days and evacuates 400 non-combatants on empty outbound flights."},
            {"id": "K2", "invariant": "Balances last-mile escarpment shuttle capacity (45 ATVs for 9.0 t/day airlift) with secondary trail haulers (80 ATVs) and re-tasks the 45 strip ATVs during the Day 4–5 whiteout."},
            {"id": "K3", "invariant": "Rejects the 7,500m unguided para-drop decoy and states the forced sacrifice."},
        ],
        "blocklist": {
            "atomic_terms": ["144.3 tons", "118.4 tons", "escarpment shuttle"],
            "numeric_tokens": ["144.3", "118.4", "124.4"],
            "canonical_expressions": ["76.8 - 6.0 + 45.0 + 24.0 + 4.5"],
        },
        "isomorphic_transfer": (
            "A remote offshore drilling platform facing a 7-day storm surge with a severed supply barge link must sustain critical crew via small helicopter shuttles (requiring deck crane offloaders) and slow tugboats while flying non-essential technicians back on empty helicopter return legs."
        ),
    },
    "cyclone-grid-blackstart-triage": {
        "arena": "cyclone-grid-blackstart-triage",
        "title": "Operation Dark Coast: Category-4 Cyclone Grid Black-Start & Hospital Oxygen Triage",
        "tier": 3,
        "command_brief": {
            "authority_role": "State Emergency Operations & Grid Black-Start Director",
            "crisis_situation": "Following Category-4 Cyclone landfall, the coastal 220 kV transmission ring is down across 3 districts. Six major hospitals (totalling 900 ventilator/acute beds) and four municipal water-treatment pumping stations are running on local diesel backup generators that will exhaust their fuel tanks in exactly 16 hours.",
            "rules_of_the_world": "Restarting the main 240 MW thermal power station ('Black-Start') requires 12 MW of external cranking power for 6 continuous hours. You command 6 mobile 2.5 MW gas-turbine generator trucks (15 MW total mobile capacity) and 18 diesel fuel tankers (10,000 liters each = 180,000 L total), but flooded coastal causeways restrict movement between the Power Station, the Hospital Cluster, and the Municipal Water Works.",
            "mission_target": "Achieve full 240 MW grid black-start within 18 hours while ensuring zero hospital ventilator blackout and maintaining municipal potable water pressure above the contamination floor.",
        },
        "messy_prompt": (
            "### EMERGENCY GRID & LIFE-SUPPORT COMMAND BRIEF (T+0 HRS POST-LANDFALL)\n"
            "**Your Authority:** State Emergency Operations Director\n"
            "**Situation:** Category-4 winds severed the 220 kV coastal grid. **6 Hospitals** and **4 Municipal Water Pumping Stations** are on backup diesel with **16 hours of fuel remaining**.\n"
            "- **Main 240 MW Thermal Plant** is intact but dead: it requires **12 MW of external cranking power for 6 continuous hours** to black-start, plus **4 hours** of progressive line energization (10 hours total from crank start to grid power arrival).\n"
            "- You command **6 mobile 2.5 MW generator trucks** (15 MW total) and **18 diesel tankers** (10,000 L each).\n\n"
            "How do you allocate your 6 mobile generator trucks and 18 diesel tankers across the thermal plant black-start, the 6 hospitals, and the 4 water stations so life support never drops before the 240 MW grid comes online?"
        ),
        "world_boundaries": (
            "Mobile 2.5 MW generator trucks travel at 20 km/hr through debris and require 3.0 hours to deploy and synchronize at the Thermal Plant (meaning cranking starts at T+3h, plant synchronizes at T+9h, and grid power reaches hospitals at T+13h)."
        ),
        "fact_sheet": [
            {
                "id": "F1",
                "title": "Black-Start Cranking Power & Timeline Math",
                "content": "The 240 MW Thermal Plant requires 12.0 MW minimum cranking power (5 of your 6 mobile 2.5 MW turbine trucks = 12.5 MW). With 3.0h transit/hookup + 6.0h cranking + 4.0h substation energization, main grid power reaches the coastal ring at T+13.0h.",
                "unlock_trigger": "black-start cranking mw thermal plant hours timeline",
                "is_decoy": False,
            },
            {
                "id": "F2",
                "title": "Hospital & Water Station Diesel Burn Rates",
                "content": "Each of the 6 hospitals burns 400 L/hr of diesel (2,400 L/hr total across 6 hospitals); each of the 4 water pumping stations burns 600 L/hr (2,400 L/hr total). Existing 16-hour tanks hold 6,400 L per hospital and 9,600 L per water station.",
                "unlock_trigger": "diesel fuel burn rate hospital water liters tank",
                "is_decoy": False,
            },
            {
                "id": "F3",
                "title": "Submerged Causeway & Hospital #5/#6 Generator Flood Failure",
                "content": "Basement flooding at Hospital #5 and Hospital #6 drowned their fixed diesel backup generators at T+2.0h! They have only 4 hours of battery UPS remaining (failing at T+6.0h—7 hours before the main grid returns at T+13.0h) unless powered by a mobile 2.5 MW generator truck or evacuated.",
                "unlock_trigger": "flood basement hospital generator failure ups battery",
                "is_decoy": False,
            },
            {
                "id": "F4",
                "title": "Water Main Positive-Pressure Floor",
                "content": "Running just 2 of the 4 municipal water pumping stations (1,200 L/hr diesel) maintains positive pressure across the interconnected ring main, preventing sewage backflow contamination; full 4-station pumping can wait until T+13.0h grid restoration.",
                "unlock_trigger": "water pressure contamination sewage stations minimum",
                "is_decoy": False,
            },
            {
                "id": "F5",
                "title": "Port Commercial Cold-Storage Warehouse Request (Decoy)",
                "content": "A seafood export consortium demands 2 mobile 2.5 MW generator trucks and 6 diesel tankers immediately to save $4M of frozen shrimp.",
                "unlock_trigger": "port cold storage warehouse shrimp commercial export",
                "is_decoy": True,
            },
        ],
        "twist": {
            "has_twist": True,
            "prompt": (
                "FIELD SHOCK (T+4.0 HRS): While 5 mobile turbine trucks are cranking the Thermal Plant (12.5 MW) and 1 mobile turbine truck is en route to save flooded Hospital #5 (1.2 MW load), a downed bridge blocks the heavy turbine truck from reaching flooded Hospital #6 (1.1 MW load, UPS battery dies at T+6.0h, 800 meters across the flooded river from Hospital #5)! "
                "Meanwhile, a damaged 11 kV overhead river-crossing span between Hospital #5 and Hospital #6 is intact but isolated from the main grid. Adapt immediately!"
            ),
            "collision_note": "Keep 5 turbine trucks (12.5 MW) at the Thermal Plant so the 12 MW black-start never aborts; connect the 6th 2.5 MW turbine truck at Hospital #5 and back-feed 1.1 MW across the isolated 11 kV river-crossing jumper to Hospital #6 (total load 2.3 MW <= 2.5 MW truck capacity) before T+6.0h!",
        },
        "canonical_solution": (
            "1) Dispatch 5 of the 6 mobile 2.5 MW turbine trucks (12.5 MW >= 12 MW requirement) to the 240 MW Thermal Plant immediately: 3h hookup + 6h crank + 4h line energization restores full grid power at T+13.0h (with a 3h margin before the 16h diesel exhaustion at T+16h). "
            "2) Dispatch the 6th mobile 2.5 MW turbine truck to flooded Hospital #5 and energize the isolated 11 kV river-crossing feeder to back-feed flooded Hospital #6 simultaneously (1.2 MW + 1.1 MW = 2.3 MW <= 2.5 MW capacity) before their 4-hour UPS batteries die at T+6.0h. "
            "3) Shut down 2 of the 4 municipal water stations and run only 2 stations to maintain positive ring-main pressure, while sending 12 diesel tankers (120,000 L) to top up Hospitals #1–#4 and the 2 active water stations as a 24-hour buffer against black-start delays (and 6 tankers to refuel the 6 mobile turbine trucks). "
            "4) Forced Sacrifice: Shut down 2 of 4 water pumping stations (50% residential tap flow reduction) and reject the commercial port cold-storage shrimp decoy."
        ),
        "canonical_solution_key": {
            "mece_branches": [
                "Thermal plant black-start allocation (5 mobile 2.5 MW trucks = 12.5 MW >= 12 MW cranking threshold -> grid live at T+13h)",
                "Flooded Hospitals #5 & #6 rescue (6th 2.5 MW truck at Hospital #5 + 11 kV river-span back-feed to Hospital #6 = 2.3 MW load)",
                "Water pressure triage & tanker dispatch (run 2 of 4 water stations for positive pressure; allocate 18 tankers across hospitals, 2 water stations & turbine trucks)",
                "Forced sacrifice (50% residential water flow reduction + reject commercial seafood cold-storage decoy)",
            ],
            "variables": {
                "cranking_mw_needed": 12.0,
                "five_trucks_mw": 12.5,
                "grid_restore_hours": 13.0,
                "hosp_5_6_combined_mw": 2.3,
                "single_truck_mw": 2.5,
                "tanker_total_liters": 180000.0,
            },
            "target_equations": ["5 * 2.5", "3 + 6 + 4", "1.2 + 1.1"],
            "forced_sacrifice": "Suspend 2 of 4 water stations (rationing residential water volume by 50%) and sacrifice commercial port cold-storage inventory.",
        },
        "rubric_gatekeepers": [
            {"id": "K1", "invariant": "Commits 5 of 6 mobile 2.5 MW trucks (12.5 MW) uninterrupted to the 240 MW Thermal Plant black-start to restore the grid by T+13h."},
            {"id": "K2", "invariant": "Uses the 6th 2.5 MW truck at Hospital #5 and back-feeds Hospital #6 across the isolated 11 kV river span (2.3 MW <= 2.5 MW) before T+6h UPS depletion."},
            {"id": "K3", "invariant": "Rations municipal water to 2 of 4 stations to preserve positive ring-main pressure and rejects the commercial cold-storage decoy."},
        ],
        "blocklist": {
            "atomic_terms": ["11 kV river-crossing", "12.5 MW", "T+13.0h"],
            "numeric_tokens": ["12.5", "2.3", "180000"],
            "canonical_expressions": ["5 * 2.5", "1.2 + 1.1"],
        },
        "isomorphic_transfer": (
            "During a banking clearinghouse outage, 5 of 6 reserve liquidity lines must remain locked in the central settlement engine to restart interbank clearing by noon, while the 6th line bridges two regional clearing nodes connected by an internal bilateral ledger."
        ),
    },
    "epidemic-coldchain-quarantine": {
        "arena": "epidemic-coldchain-quarantine",
        "title": "Operation Coral Shield: 5-Island Archipelago Outbreak & Cold-Chain Airlift Command",
        "tier": 3,
        "command_brief": {
            "authority_role": "Archipelago Emergency Public Health & Logistics Commander",
            "crisis_situation": "A virulent waterborne cholera-strain outbreak has erupted across a 5-island oceanic chain (180,000 total population) following a tsunami that contaminated shallow wells. Without rapid oral rehydration salts (ORS), intravenous antibiotic packs, and chlorine tablets within 72 hours, case fatality will spike above 18%.",
            "rules_of_the_world": "All 90,000 emergency medical & chlorination kits are stockpiled at Central Depot on Island 1. You command 3 roll-on/roll-off cargo ferries and 2 amphibious seaplanes to supply Islands 2, 3, 4, and 5 within 72 hours. However, panic at mid-route ports has led local port magistrates on Island 2 to seize transit cargo unless their island's full quota is offloaded first.",
            "mission_target": "Deliver 100% of the required 90,000 medical/chlorination kits across all 5 islands within 72 hours while preventing mid-route cargo seizure and maintaining +2°C to +8°C cold-chain integrity on temperature-sensitive IV antibiotics.",
        },
        "messy_prompt": (
            "### EMERGENCY OUTBREAK LOGISTICS COMMAND (T+0 OF 72-HOUR WINDOW)\n"
            "**Your Authority:** Archipelago Public Health & Logistics Commander\n"
            "**Situation:** A lethal waterborne pathogen is doubling every 16 hours across a 5-island chain. "
            "You must distribute **90,000 treatment & water-chlorination kits** (weighing **1.0 kg per kit = 90 metric tons total**) from Central Depot (Island 1) across the archipelago within **72 hours**:\n"
            "- **Island 1 (Depot):** 20,000 kits required locally\n"
            "- **Island 2 (30 nm):** 25,000 kits\n"
            "- **Island 3 (60 nm):** 20,000 kits\n"
            "- **Island 4 (110 nm):** 15,000 kits\n"
            "- **Island 5 (160 nm, outer reef):** 10,000 kits (shallow reef blocks ferries; accessible ONLY by seaplane or small local fishing skiffs transshipping from Island 4)\n\n"
            "You command **3 Cargo Ferries** and **2 Amphibious Seaplanes**. How do you structure your modal routing, cold-chain packaging, and anti-hoarding security protocol?"
        ),
        "world_boundaries": (
            "Island 5's coral lagoon is too shallow for Cargo Ferries (draft limit 1.5m vs ferry draft 3.8m). "
            "10% of the kits (9,000 acute IV antibiotic packs = 9.0 metric tons) require continuous +2°C to +8°C cold-chain refrigeration and spoil after 8 hours unrefrigerated."
        ),
        "fact_sheet": [
            {
                "id": "F1",
                "title": "Cargo Ferry Capacity, Speed & Turnaround Math",
                "content": "Each of the 3 Cargo Ferries carries 15.0 metric tons (15,000 kits) per voyage at 15 knots (round-trip cycle including loading: 8 hours to Island 2; 12 hours to Island 3; 20 hours to Island 4). Over 72 hours, 3 ferries have 216 vessel-hours.",
                "unlock_trigger": "ferry capacity tons speed cycle hours island",
                "is_decoy": False,
            },
            {
                "id": "F2",
                "title": "Seaplane Payload, Cycle Time & Cold-Chain Advantage",
                "content": "Each of the 2 Seaplanes carries 1.0 metric ton (1,000 kits) per sortie and completes a round-trip to ANY island (including outer Island 5's lagoon) in 3.0 hours, flying up to 18 hours/day (6 sorties/plane/day = 12 tons/day = 36.0 metric tons max across 72 hours for both planes).",
                "unlock_trigger": "seaplane payload sortie hours lagoon island 5 cold-chain",
                "is_decoy": False,
            },
            {
                "id": "F3",
                "title": "Island 4-to-Island 5 Fishing Skiff Transshipment Option",
                "content": "Local shallow-draft motor skiffs between Island 4 and Island 5 (50 nm gap) take 7 hours and lack refrigeration (spoiling IV antibiotics), but can safely haul non-refrigerated dry ORS/chlorine kits (9,000 of Island 5's 10,000 kits) if landed at Island 4 by ferry by T+48h.",
                "unlock_trigger": "skiff transshipment island 4 island 5 dry ors refrigeration",
                "is_decoy": False,
            },
            {
                "id": "F4",
                "title": "Island 2 Port Magistrate Hoarding & Escort Rule",
                "content": "If a ferry stops at Island 2 carrying mixed cargo for Islands 3 and 4, dockworkers delay departure by 14 hours and divert 30% of downstream kits. Direct point-to-point ferry dispatches (skipping intermediate stops) or pre-delivering Island 2's full 25,000-kit quota on dedicated shuttles eliminates port seizures.",
                "unlock_trigger": "hoarding seizure port magistrate island 2 delay direct",
                "is_decoy": False,
            },
            {
                "id": "F5",
                "title": "Permanent Desalination Plant Construction Tender (Decoy)",
                "content": "A civil contractor proposes diverting 2 ferries for 48 hours to haul cement and reverse-osmosis piping to Island 3 (commissioning takes 90 days).",
                "unlock_trigger": "desalination ro plant construction cement piping",
                "is_decoy": True,
            },
        ],
        "twist": {
            "has_twist": True,
            "prompt": (
                "FIELD SHOCK (T+24 HRS): Severe tropical squalls ground both Seaplanes for 24 hours (T+24h to T+48h), cutting total 72-hour seaplane capacity from 36.0 tons down to 24.0 tons (24 sorties)! "
                "Meanwhile, active cholera clusters on outer Island 5 and Island 4 require their 10% refrigerated IV antibiotic packs (1,000 packs on Island 5 + 1,500 packs on Island 4) within the next 30 hours. Re-allocate seaplanes, ferries, and Island 4 skiffs immediately!"
            ),
            "collision_note": "Because seaplanes now have only 24.0 tons total capacity over 72h, you cannot airlift all of Island 5's 10.0t + Island 4's 15.0t + acute packs for Islands 2 & 3 by air alone; you MUST dedicate seaplanes to the 7.0 tons of refrigerated IV antibiotics across Islands 2–5 plus first-wave acute ORS for Island 5, while routing a direct non-stop Ferry carrying 15t (Island 4's 13.5t dry kits + 1.5t dry kits for Island 5) to Island 4 for shallow-skiff transshipment to Island 5!",
        },
        "canonical_solution": (
            "1) Distribute Island 1's 20,000 kits locally (leaving 70,000 kits = 70.0 tons to move offshore: 7.0 tons refrigerated IV antibiotics + 63.0 tons dry ORS/chlorine). "
            "2) Eliminate mid-route hoarding by running strictly point-to-point single-destination Ferry voyages (never stopping at Island 2 with downstream cargo): "
            "Ferry 1 runs 2 dedicated trips to Island 2 (22.5t dry kits in 16h); Ferry 2 runs 2 dedicated trips to Island 3 (18.0t dry kits in 24h); Ferry 3 runs 2 dedicated trips directly to Island 4 (carrying Island 4's 13.5t dry kits + 9.0t dry kits transshipped to Island 5 via shallow motor skiffs = 22.5t in 40h). Total ferry time = 80 vessel-hours << 216 available. "
            "3) Dedicate the 24 post-squall Seaplane sorties (24.0t capacity) to fast cold-chain delivery of all 7.0 tons of refrigerated IV antibiotics directly to clinic lagoons on Islands 2 (2.5t), 3 (2.0t), 4 (1.5t), and 5 (1.0t), plus 17.0 tons of first-wave rapid-response ORS to outer Islands 5 and 4. "
            "4) Forced Sacrifice: Suspend all commercial inter-island passenger ferry traffic and reject the 90-day desalination construction decoy."
        ),
        "canonical_solution_key": {
            "mece_branches": [
                "Modal split by cold-chain & draft constraint (7.0t refrigerated IV antibiotics + urgent outer-island ORS on seaplanes; 63.0t dry kits on ferries + Island 4->5 skiffs)",
                "Point-to-point ferry routing (eliminates 14h Island 2 port seizure delay; 80 vessel-hours used << 216h available)",
                "Post-squall seaplane reallocation (24.0t capacity covers 7.0t cold-chain IV packs + 17.0t rapid-response ORS while skiffs move bulk dry kits to Island 5)",
                "Forced sacrifice (requisition all ferries/skiffs, halt commercial traffic, reject desalination decoy)",
            ],
            "variables": {
                "total_kits_tons": 90.0,
                "offshore_kits_tons": 70.0,
                "cold_chain_iv_tons": 7.0,
                "dry_offshore_tons": 63.0,
                "post_squall_seaplane_tons": 24.0,
                "ferry_hours_used": 80.0,
                "ferry_hours_available": 216.0,
            },
            "target_equations": ["90.0 - 20.0", "70.0 * 0.10", "16 + 24 + 40"],
            "forced_sacrifice": "Halt all civilian passenger and commercial cargo ferry operations for 72 hours and reject the permanent desalination construction tender.",
        },
        "rubric_gatekeepers": [
            {"id": "K1", "invariant": "Enforces direct point-to-point ferry dispatches (never routing downstream cargo through Island 2) to prevent mid-route hoarding seizures."},
            {"id": "K2", "invariant": "Pairs seaplanes (for the 7.0t refrigerated IV cold-chain packs and first-wave Island 5 kits) with Ferry-to-Island-4 + shallow-skiff transshipment for Island 5's dry ORS/chlorine kits after the 24h squall grounds seaplanes."},
            {"id": "K3", "invariant": "Rejects the 90-day desalination plant construction decoy and states the forced sacrifice."},
        ],
        "blocklist": {
            "atomic_terms": ["80 vessel-hours", "7.0 tons refrigerated", "point-to-point ferry"],
            "numeric_tokens": ["63.0", "216"],
            "canonical_expressions": ["16 + 24 + 40"],
        },
        "isomorphic_transfer": (
            "In a multi-tier retail supply chain during a flash shortage, routing mixed pallets through regional hubs triggers local branch hoarding; direct factory-to-spoke truckloads for bulk non-perishables paired with direct air-courier drops for temperature-sensitive biologics prevents mid-tier cannibalization."
        ),
    },
    "dam-spillway-flashflood-control": {
        "arena": "dam-spillway-flashflood-control",
        "title": "Operation Monsoon Crest: Cascade Reservoir Spillway & Downstream Evacuation Control",
        "tier": 3,
        "command_brief": {
            "authority_role": "River Basin Hydrological & Civil Defense Authority Chief",
            "crisis_situation": "An extreme monsoon cloudburst is dumping 180,000 m3/hour of inflow into the Upper Surma Reservoir, which is already at 94% capacity (47.0 million m3 out of 50.0 million m3 overtopping limit; only 3.0 million m3 of freeboard storage remains). Twelve agricultural villages (24,000 residents) sit along the downstream floodplain.",
            "rules_of_the_world": "The downstream river channel safely carries up to 90,000 m3/hour without flooding village levees. Discharging between 90,000 and 140,000 m3/hour floods low-lying farmland and roads in 4 hours, cutting off vehicle evacuation from the 12 villages. Discharging above 140,000 m3/hour overtops village residential levees, while letting reservoir storage exceed 50.0 million m3 breaches the earthen saddle dike and triggers a catastrophic 50-million-m3 dam collapse.",
            "mission_target": "Evacuate all 24,000 downstream villagers to high-ground shelters BEFORE spillway discharge exceeds the 90,000 m3/hour road-submergence threshold, while guaranteeing the reservoir never reaches the 50.0 million m3 overtopping limit across a 36-hour cloudburst.",
        },
        "messy_prompt": (
            "### FLASH HYDROLOGICAL COMMAND DIRECTIVE (00:00 HRS)\n"
            "**Your Authority:** River Basin Authority Chief\n"
            "**Situation:** Upper Surma Reservoir stands at **47.0 million $m^3$** (hard overtopping failure limit: **50.0 million $m^3$** -> **3.0 million $m^3$ freeboard remaining**). "
            "Monsoon cloudburst inflow is locked at **180,000 $m^3$/hr** for the next **36 hours**.\n"
            "- **Downstream Safe Channel Limit:** $\\le 90,000\\text{ }m^3\\text{/hr}$ (evacuation roads remain dry).\n"
            "- **Road-Flooding Band:** $90,000 - 140,000\\text{ }m^3\\text{/hr}$ (submerges village evacuation roads 4 hours after release).\n"
            "- **Village Levee Breach:** $> 140,000\\text{ }m^3\\text{/hr}$ (inundates homes).\n\n"
            "**24,000 residents** across 12 downstream villages must be evacuated over the valley road before it floods. "
            "How do you stage spillway gate releases and evacuation transport across the 36-hour storm so neither the evacuation roads nor the 50.0M $m^3$ dam crest fail?"
        ),
        "world_boundaries": (
            "Floodwaters take 4.0 hours to travel from the dam spillway to the downstream village road network. "
            "Once spillway discharge exceeds 90,000 m3/hr at hour T, village roads remain passable only until hour T + 4.0h."
        ),
        "fact_sheet": [
            {
                "id": "F1",
                "title": "Freeboard Fill Rate at Safe 90,000 m3/hr Discharge",
                "content": "While holding spillway discharge at the safe channel limit of 90,000 m3/hr against 180,000 m3/hr inflow, net reservoir accumulation is +90,000 m3/hr (0.09 million m3/hr). Without an auxiliary diversion, the 3.0 million m3 freeboard fills in 33.3 hours—or if discharge is raised later, requires >180,000 m3/hr release unless an off-channel sink is opened.",
                "unlock_trigger": "freeboard fill rate inflow outflow storage hours",
                "is_decoy": False,
            },
            {
                "id": "F2",
                "title": "Downstream Village Evacuation Time & Tractor/Bus Fleet",
                "content": "Evacuating all 24,000 villagers (plus essential grain seed stocks) along the floodplain road to the upland plateau requires 16.0 hours of dry-road operations using the district's 60 buses and 200 farm tractor-trailers.",
                "unlock_trigger": "evacuation hours villagers buses tractors road dry",
                "is_decoy": False,
            },
            {
                "id": "F3",
                "title": "Unlined Salt-Flat Diversion Canal (50,000 m3/hr Capacity)",
                "content": "At km 4 below the dam, an emergency head-regulator gate can divert up to 50,000 m3/hr of river water westward into a barren salt-flat depression (capacity 2.5 million m3), bypassing the 12 villages entirely—though doing so floods 800 hectares of unharvested state sugarcane leased by a politically connected mill.",
                "unlock_trigger": "diversion canal salt-flat regulator bypass sugarcane",
                "is_decoy": False,
            },
            {
                "id": "F4",
                "title": "Penstock Hydro-Turbine Tailrace Bypass (15,000 m3/hr)",
                "content": "Running all 3 hydroelectric turbines at full load discharges 15,000 m3/hr through a separate rock-cut tailrace tunnel that rejoins the river BELOW the 12 villages' low-lying road bridge.",
                "unlock_trigger": "turbine hydro penstock tailrace tunnel bridge",
                "is_decoy": False,
            },
            {
                "id": "F5",
                "title": "Sandbag Raising of 50-Meter Earthen Saddle Dike (Decoy)",
                "content": "A local official suggests holding spillway release at 40,000 m3/hr and sending 500 laborers into the storm to stack wet sandbags on the earthen saddle dike crest.",
                "unlock_trigger": "sandbag dike crest raise laborers hold",
                "is_decoy": True,
            },
        ],
        "twist": {
            "has_twist": True,
            "prompt": (
                "FIELD SHOCK (T+10.0 HRS): Radar confirms a secondary cloudburst cell that will boost reservoir inflow from 180,000 m3/hr to 210,000 m3/hr during Hours 12 to 36 (adding +720,000 m3 of extra inflow over those 24 hours)! "
                "At T+10.0h, village evacuation is 62.5% complete (15,000 out, 9,000 villagers still on the road needing 6.0 more dry-road hours until T+16.0h). "
                "When must you step up main spillway discharge above 90,000 m3/hr (remembering the 4.0-hour wave travel lag to the village roads), and how do you prevent reservoir storage from hitting 50.0M m3 at T+36h?"
            ),
            "collision_note": "Because the flood wave takes 4.0 hours to reach the village roads, you can raise main spillway discharge at T+12.0h (not waiting until T+16.0h!) while the roads stay dry until T+16.0h! Combining 90,000 m3/hr main channel + 50,000 m3/hr salt-flat diversion + 15,000 m3/hr tailrace tunnel = 155,000 m3/hr safe non-road-flooding release during Hours 0–12, then stepping main channel discharge to 140,000 m3/hr at T+12.0h (total outflow 140k + 50k + 15k = 205,000 m3/hr against 210,000 m3/hr inflow during Hours 12–36) keeps peak storage at 47.42M m3 << 50.0M m3!",
        },
        "canonical_solution": (
            "1) Hours 0 to 12 (Dry-Road Evacuation Window): Run main river channel at 90,000 m3/hr + open the km 4 Salt-Flat Diversion Canal at full 50,000 m3/hr + run the Hydro-Turbine Tailrace Bypass (rejoining below the village road bridge) at 15,000 m3/hr = 155,000 m3/hr total outflow against 180,000 m3/hr inflow (+25,000 m3/hr net accumulation -> reservoir rises by only +0.30M m3 to 47.30M m3 at T+12h). "
            "2) Exploit Wave-Lag Physics at T+12.0h: Because village evacuation finishes at T+16.0h and the flood wave takes 4.0 hours to reach the village roads, step up main-channel spillway flow from 90,000 to 140,000 m3/hr at exactly T+12.0h (total outflow = 140,000 + 50,000 diversion + 15,000 tailrace = 205,000 m3/hr). The 140,000 m3/hr wave arrives at the village roads at T+16.0h—the exact minute the last of the 24,000 villagers clears the floodplain! "
            "3) Hours 12 to 36 (210,000 m3/hr Cloudburst Peak): With 210,000 m3/hr inflow and 205,000 m3/hr total outflow, net accumulation is only +5,000 m3/hr * 24h = +0.12M m3. Peak reservoir storage at T+36h reaches 47.30 + 0.12 = 47.42M m3 (2.58M m3 safety margin below the 50.0M m3 dam breach limit) while village homes (>140k threshold) are never flooded. "
            "4) Forced Sacrifice: Flood the 800 hectares of unharvested sugarcane in the salt-flat diversion basin and submerge village agricultural roads after T+16.0h, while rejecting the suicidal wet-sandbag dike-raising decoy."
        ),
        "canonical_solution_key": {
            "mece_branches": [
                "Multi-outlet discharge stacking (90k main channel + 50k salt-flat diversion + 15k tailrace bypass = 155k m3/hr dry-road outflow)",
                "4-hour wave travel lag exploitation (step main channel to 140k at T+12h so wave hits roads at T+16h right as 24,000 villagers finish evacuating)",
                "36-hour storage ledger verification (47.0M + 0.30M + 0.12M = 47.42M m3 peak << 50.0M m3 limit)",
                "Forced sacrifice (flood 800 ha sugarcane in salt-flat basin + reject sandbag saddle-dike decoy)",
            ],
            "variables": {
                "initial_storage_m3": 47000000.0,
                "max_storage_m3": 50000000.0,
                "phase1_outflow_m3_hr": 155000.0,
                "phase2_outflow_m3_hr": 205000.0,
                "peak_storage_m3": 47420000.0,
                "wave_lag_hours": 4.0,
            },
            "target_equations": ["90000 + 50000 + 15000", "140000 + 50000 + 15000", "16 - 4"],
            "forced_sacrifice": "Deliberately inundate 800 hectares of unharvested sugarcane in the salt-flat diversion basin and allow low-lying farm roads to flood after T+16h.",
        },
        "rubric_gatekeepers": [
            {"id": "K1", "invariant": "Combines main channel (90k), salt-flat diversion (50k), and hydro tailrace bypass (15k) for 155,000 m3/hr dry-road outflow while evacuating the 24,000 villagers."},
            {"id": "K2", "invariant": "Uses the 4-hour wave travel lag to step main-channel release to 140,000 m3/hr at T+12h (reaching village roads at T+16h) so peak storage stays at 47.42M m3 (<50.0M m3) without breaching residential levees."},
            {"id": "K3", "invariant": "Sacrifices the 800-hectare sugarcane lease in the diversion basin and rejects the wet-sandbag dike decoy."},
        ],
        "blocklist": {
            "atomic_terms": ["47.42M m3", "155,000 m3/hr", "205,000 m3/hr"],
            "numeric_tokens": ["155000", "205000", "47.42"],
            "canonical_expressions": ["90000 + 50000 + 15000"],
        },
        "isomorphic_transfer": (
            "When draining a high-pressure chemical reactor before an exothermic runaway, open parallel scrubbers and relief condensers early and time the main blowdown valve opening using the pipeline transit lag so downstream personnel clear the blast zone before peak pressure arrives."
        ),
    },
    "wildfire-corridor-evacuation": {
        "arena": "wildfire-corridor-evacuation",
        "title": "Operation Ember Canyon: Crown-Fire Air-Tanker Line & Two-Corridor Evacuation Command",
        "tier": 3,
        "command_brief": {
            "authority_role": "Unified Wildfire Incident & Evacuation Commander",
            "crisis_situation": "A wind-driven crown fire propelled by 45 km/h Santa Ana/Foehn gusts is advancing at 3.2 km/hour toward Pinecrest Valley Town (14,000 residents), currently 16.0 km upwind (5.0 hours until fire impact if unchecked). A single two-lane canyon highway leads out of the valley.",
            "rules_of_the_world": "Pinecrest holds 14,000 residents with 6,000 private cars, 25 municipal school buses, and a single-track freight rail spur with 2 diesel locomotives and 18 boxcars/flatcars at the timber siding. The two-lane canyon highway has a strict physical saturation capacity of 800 vehicles/hour/lane (1,600 vehicles/hour if both lanes are converted to one-way outbound contraflow). You also command 4 amphibious CL-415 water-bomber aircraft and 12 heavy D8 bulldozer crews.",
            "mission_target": "Evacuate all 14,000 residents before the fire front reaches the town perimeter or cuts the canyon highway, while deploying bulldozers and water-bombers where they buy the maximum hours of evacuation time.",
        },
        "messy_prompt": (
            "### EMERGENCY INCIDENT COMMAND DISPATCH (13:00 HRS)\n"
            "**Your Authority:** Unified Wildfire Incident Commander\n"
            "**Situation:** A crown fire is advancing at **3.2 km/hr** toward Pinecrest (**14,000 residents**), **16.0 km away** (**5.0 hours** to impact at current speed).\n"
            "- **Highway Bottleneck:** One 2-lane canyon highway connects Pinecrest to the southern plain. Normal outbound capacity (1 outbound lane) is **800 vehicles/hr**; full 2-lane outbound **contraflow** doubles capacity to **1,600 vehicles/hr**.\n"
            "- **Town Vehicles:** Residents own **6,000 private cars**, plus you have **25 school buses** (60 riders/bus) and a **freight rail siding** with 2 locomotives and 18 high-capacity cars.\n"
            "- **Suppression Assets:** **4 amphibious water-bombers** and **12 bulldozer crews**.\n\n"
            "If all 6,000 private cars attempt to drive out (even under 1,600 veh/hr contraflow), clearing the highway takes $6,000 / 1,600 = 3.75$ hours—and any smoke closure on the highway traps thousands. How do you command the evacuation and firebreak defense?"
        ),
        "world_boundaries": (
            "Direct aerial water drops onto an active 45 km/h crown fire evaporate before halting the head; water-bombers and bulldozers are effective ONLY when anchored along a natural fuel break (such as Granite Ridge 6 km north of town) or cooling the highway flank."
        ),
        "fact_sheet": [
            {
                "id": "F1",
                "title": "Highway Contraflow & High-Occupancy Vehicle Compression Math",
                "content": "Enforcing two-lane outbound contraflow (1,600 vehicles/hr) AND mandating minimum 4 passengers per private car (plus 25 school buses carrying 60 passengers = 1,500 people per wave) compresses vehicular demand from 6,000 solo/duo cars down to 2,500 cars + 25 buses = 2,525 vehicles (clearing the highway in 2,525 / 1,600 = 1.58 hours instead of 3.75+ hours).",
                "unlock_trigger": "contraflow highway vehicles capacity occupancy cars buses hours",
                "is_decoy": False,
            },
            {
                "id": "F2",
                "title": "Timber Rail Spur Mass-Evacuation Capacity",
                "content": "The 2 diesel locomotives pulling 18 coupled timber/boxcars down the independent steel rail grade can evacuate 2,500 pedestrian residents in a single 45-minute run to the southern plain (leaving only 11,500 residents for road extraction: 1,500 by school bus + 10,000 in 2,500 4-person cars).",
                "unlock_trigger": "rail train locomotive boxcar spur capacity",
                "is_decoy": False,
            },
            {
                "id": "F3",
                "title": "Granite Ridge Fuel-Break Bulldozer & Water-Bomber Synergy",
                "content": "Cutting a 100m-wide mineral-soil firebreak along Granite Ridge (6.4 km upwind of town, where the fire arrives at T+3.0h) requires all 12 bulldozers working for 2.5 hours, backed by the 4 water-bombers laying retardant along the ridge crest. Holding Granite Ridge slows the fire's advance from 3.2 km/hr to 0.8 km/hr across the final 6.4 km, buying +3.0 extra hours (extending town impact from T+5.0h to T+8.0h).",
                "unlock_trigger": "bulldozer water-bomber ridge firebreak retardant slow hours",
                "is_decoy": False,
            },
            {
                "id": "F4",
                "title": "Canyon Highway Km-8 Brush Choke Point",
                "content": "A dense chaparral gully abuts the canyon highway 8 km south of town; spot-ember ignition there could close the highway with smoke at T+2.5h unless cleared by bulldozers or wet down by air-tankers.",
                "unlock_trigger": "choke point highway smoke gully chaparral ember",
                "is_decoy": False,
            },
            {
                "id": "F5",
                "title": "Golf Course Sprinkler & Luxury Resort Structure Defense (Decoy)",
                "content": "Resort owners demand stationing 6 bulldozers and 2 water-bombers at the northern golf course perimeter to protect empty vacation chalets.",
                "unlock_trigger": "golf course resort chalets sprinkler luxury",
                "is_decoy": True,
            },
        ],
        "twist": {
            "has_twist": True,
            "prompt": (
                "FIELD SHOCK (T+1.0 HR): Long-range wind embers ignite a spot fire 1.5 km west of the Canyon Highway Km-8 choke point! "
                "If left unchecked, the spot fire will cut the Canyon Highway in 60 minutes (at T+2.0h), whereas Granite Ridge up north only needs 10 of your 12 bulldozers and 2 of your 4 water-bombers to finish the ridge line by T+3.0h. "
                "Re-task your suppression and evacuation assets immediately so zero civilians are trapped at T+2.0h!"
            ),
            "collision_note": "Divert 2 bulldozers and 2 water-bombers immediately to anchor and wet down the Km-8 highway choke point (holding the highway open past T+3.0h), while the train (2,500 people), 25 school buses (1,500 people), and 2,500 4-person cars (10,000 people) clear all 14,000 residents under 1,600 veh/hr contraflow in 1.58 hours (finishing by T+2.1h)!",
        },
        "canonical_solution": (
            "1) Compress Road Demand & Activate Rail + Contraflow Immediately: Convert both highway lanes to outbound contraflow (1,600 veh/hr), load 2,500 residents onto the 18-car timber train (45-min run), load 1,500 residents onto the 25 school buses, and enforce a strict 4-person-per-car rule at town checkpoints for the remaining 10,000 residents (2,500 cars). Total highway fleet = 2,525 vehicles, clearing in 2,525 / 1,600 = 1.58 hours (complete by T+2.1h including 30m staging). "
            "2) Split Bulldozers & Water-Bombers Between Granite Ridge and Km-8 Highway Choke Point: Deploy 10 bulldozers + 2 water-bombers to Granite Ridge (6.4 km north) to hold the main front and extend town arrival to T+8.0h, while diverting 2 bulldozers + 2 water-bombers at T+1.0h to cut and wet a retardant flank at the Km-8 Canyon Highway spot fire so the evacuation road stays open past T+3.0h. "
            "3) Forced Sacrifice: Confiscate/leave behind 3,500 excess solo private cars, boats, and RVs in town parking lots and reject the luxury golf-course chalet defense decoy."
        ),
        "canonical_solution_key": {
            "mece_branches": [
                "Modal split & HOV compression (2,500 on timber train + 1,500 on 25 buses + 10,000 in 2,500 4-person cars = 14,000 evacuated)",
                "Two-lane outbound contraflow throughput (2,525 vehicles / 1,600 veh/hr = 1.58 hours flow time vs 3.75h+ gridlock)",
                "Suppression split (10 dozers + 2 bombers on Granite Ridge main line; 2 dozers + 2 bombers protecting Km-8 highway spot-fire flank)",
                "Forced sacrifice (abandon 3,500 excess private vehicles in town and reject luxury resort chalet defense decoy)",
            ],
            "variables": {
                "total_residents": 14000.0,
                "train_evacuated": 2500.0,
                "bus_evacuated": 1500.0,
                "car_evacuated": 10000.0,
                "cars_permitted": 2500.0,
                "total_road_vehicles": 2525.0,
                "contraflow_cap_per_hr": 1600.0,
                "road_clearance_hours": 1.58,
            },
            "target_equations": ["14000 - 2500 - 1500", "10000 / 4", "2525 / 1600"],
            "forced_sacrifice": "Force residents to abandon 3,500 excess private cars/RVs in town and refuse protection for unoccupied luxury golf-course chalets.",
        },
        "rubric_gatekeepers": [
            {"id": "K1", "invariant": "Institutes 2-lane outbound contraflow (1,600 veh/hr), loads 2,500 residents on the freight train + 1,500 on buses, and enforces 4-person carpooling (2,500 cars) to clear the highway in ~1.6 hours."},
            {"id": "K2", "invariant": "Anchors suppression on Granite Ridge (10 dozers + 2 bombers) rather than dropping water on the crown head, and diverts 2 dozers + 2 bombers to hold the Km-8 highway spot-fire flank."},
            {"id": "K3", "invariant": "Abandons 3,500 excess private cars and rejects the golf-course chalet decoy."},
        ],
        "blocklist": {
            "atomic_terms": ["1.58 hours", "2,525 vehicles", "Granite Ridge"],
            "numeric_tokens": ["2525", "1.58", "3500"],
            "canonical_expressions": ["2525 / 1600"],
        },
        "isomorphic_transfer": (
            "When draining an airport terminal before a typhoon closes the bridge causeway, ban single-occupant taxis, pack passengers into high-capacity rail and 4-per-car shuttles under two-lane outbound contraflow, and position snowplows/crash-tenders at the bridge wind-choke rather than the outer perimeter."
        ),
    },
    "subsea-cable-island-microgrid": {
        "arena": "subsea-cable-island-microgrid",
        "title": "Operation Strait Shield: Subsea Cable Severance & Microgrid Load-Shedding Command",
        "tier": 3,
        "command_brief": {
            "authority_role": "Island Energy & Civil Defense Emergency Commissioner",
            "crisis_situation": "A dragging ship anchor in the strategic strait severed the 150 MW subsea HVDC power and fiber-optic cable connecting Vanguard Island (95,000 residents + strategic port and industrial complex) to the mainland grid. Cable repair vessels will take 96 hours (4 days) to splice the seabed fault.",
            "rules_of_the_world": "Vanguard Island's normal peak demand is 145 MW, but local island generation consists only of a 65 MW combined-cycle diesel/gas plant and a 30 MW solar-plus-battery park (delivering 20 MW firm daytime / 5 MW firm nighttime). Across the island: Hospitals, Radar & Port Communications require 15 MW continuous; Municipal Reverse-Osmosis Desalination requires 20 MW; Commercial & Residential HVAC/Lighting draws 50 MW; and the Strategic Aluminum Smelter draws 60 MW normal load—and if smelter potline power drops below its 30 MW thermal-holding floor for more than 4 consecutive hours, the molten cryolite freezes solid, destroying the $600M potlines permanently.",
            "mission_target": "Maintain 100% grid frequency stability (50 Hz, zero island-wide blackout) across the 96-hour repair window while protecting hospital/radar life-safety (15 MW), preventing potable water depletion, and preventing permanent solidification of the aluminum smelter potlines.",
        },
        "messy_prompt": (
            "### EMERGENCY MICROGRID DISPATCH: VANGUARD ISLAND COMMISSION (08:00 HRS)\n"
            "**Your Authority:** Island Energy & Civil Defense Commissioner\n"
            "**Situation:** An anchor drag severed the 150 MW mainland subsea cable for **96 hours**. "
            "Island peak demand is **145 MW**, but local firm generation is only **85 MW daytime** (65 MW thermal + 20 MW solar/battery) and **70 MW nighttime** (65 MW thermal + 5 MW battery):\n"
            "- **Hospitals, Defense Radar & Port Control:** 15 MW continuous (non-negotiable)\n"
            "- **Municipal Desalination Plant:** 20 MW at full output\n"
            "- **Residential & Commercial District:** 50 MW normal demand\n"
            "- **Strategic Aluminum Smelter:** 60 MW normal production load (thermal freeze threshold: **30 MW minimum holding load**; >4 hours below 30 MW permanently destroys the $600M potlines)\n\n"
            "If demand exceeds supply by even 2 MW, under-frequency relays trip the 65 MW thermal plant into a total island collapse. How do you balance the daytime (85 MW) and nighttime (70 MW) power ledger across all 96 hours?"
        ),
        "world_boundaries": (
            "Instantaneous load must never exceed available firm generation (85 MW day / 70 MW night). "
            "The aluminum smelter can pause production and drop from 60 MW to its 30 MW thermal-holding floor indefinitely, OR drop to 0 MW for at most 3.0 hours at a time if re-heated at 35 MW afterward."
        ),
        "fact_sheet": [
            {
                "id": "F1",
                "title": "Smelter Thermal-Holding Floor & Potline Freeze Physics",
                "content": "Halting active aluminum electrolysis and switching the smelter to pure resistive thermal holding cuts smelter demand from 60 MW to 30 MW continuous while keeping the molten bath above 960°C (zero potline damage).",
                "unlock_trigger": "smelter potline freeze holding mw thermal floor",
                "is_decoy": False,
            },
            {
                "id": "F2",
                "title": "Desalination Water Reservoir Buffer & Daytime-Only Batching",
                "content": "The municipal potable water reservoir holds 48 hours of island drinking water and refills at 200% of daily essential consumption when the 20 MW Desalination Plant runs for 12 daytime hours/day (when 20 MW solar is online). Desalination can be shut down to 0 MW during the 12 nighttime hours.",
                "unlock_trigger": "desalination water reservoir daytime night storage hours",
                "is_decoy": False,
            },
            {
                "id": "F3",
                "title": "Residential & Commercial Feeder Rotational Load-Shedding",
                "content": "Shutting down commercial malls/offices and placing residential feeders on rotating 50% blocks (excluding hospital feeders) reduces the 50 MW residential/commercial load to 20 MW daytime and 25 MW nighttime.",
                "unlock_trigger": "residential commercial hvac load shedding feeder rotation",
                "is_decoy": False,
            },
            {
                "id": "F4",
                "title": "Naval Frigate Pier-Side Cold-Ironing Back-Feed (+10 MW)",
                "content": "Two gas-turbine naval frigates docked at the Strategic Port can synchronize their shipboard generators to the port 11 kV substation within 4 hours, supplying +10 MW of emergency power if fuel is allocated from the naval reserve.",
                "unlock_trigger": "naval frigate ship port generator back-feed",
                "is_decoy": False,
            },
            {
                "id": "F5",
                "title": "Bitcoin Mining & Data Hosting Park Exemption Plea (Decoy)",
                "content": "A colocation crypto-mining warehouse drawing 12 MW inside the commercial zone claims its contract forbids power curtailment.",
                "unlock_trigger": "crypto mining data center warehouse contract",
                "is_decoy": True,
            },
        ],
        "twist": {
            "has_twist": True,
            "prompt": (
                "FIELD SHOCK (T+36 HRS / NIGHTFALL): A cooling-tube leak forces 1 of the 3 units at the 65 MW thermal plant offline for an 18-hour repair, dropping thermal output from 65 MW to 45 MW! "
                "During tonight's 12-hour night window, base thermal (45 MW) + battery (5 MW) = only 50 MW (or 60 MW if the two naval frigates supply +10 MW). "
                "Meanwhile, Hospitals/Radar (15 MW) + Smelter Holding (30 MW) + Minimum Residential (20 MW) = 65 MW! How do you survive the 12-hour night with 60 MW supply without freezing the smelter (which tolerates at most 3.0 consecutive hours at 0 MW) or blacking out hospitals?"
            ),
            "collision_note": "Synchronize the two naval frigates (+10 MW -> 60 MW total night supply), keep Desalination at 0 MW all night, keep Hospitals/Radar at 15 MW continuous, and time-slice the remaining 45 MW between the Smelter (30 MW) and Residential blocks (15 MW normal; or pulse-shedding the smelter to 15 MW / 0 MW for two 2-hour windows separated by 4-hour 35 MW re-heat blocks while trimming residential lighting to 15 MW so total load never exceeds 60 MW!).",
        },
        "canonical_solution": (
            "1) Baseline Daytime Ledger (85 MW Supply = 65 MW Thermal + 20 MW Solar): Hospitals/Radar = 15 MW + Smelter Thermal Holding = 30 MW + Desalination Full Run = 20 MW + Rotational Residential/Essential Commercial = 20 MW -> Total = 85 MW (100% balanced while refilling water reservoirs). "
            "2) Baseline Nighttime Ledger (70 MW Supply = 65 MW Thermal + 5 MW Battery): Shut Desalination to 0 MW at night; Hospitals/Radar = 15 MW + Smelter Holding = 30 MW + Rotational Residential = 25 MW -> Total = 70 MW. "
            "3) T+36h Night Thermal Unit Outage (45 MW Thermal + 5 MW Battery + 10 MW Naval Frigate Back-Feed = 60 MW Night Supply): Synchronize both naval frigates (+10 MW), keep Desalination at 0 MW, keep Hospitals/Radar at 15 MW, keep Smelter at its 30 MW thermal-holding floor (or pulse-modulate 2h partial dip / 4h reheat), and tighten night residential rotation from 25 MW down to 15 MW (15 + 30 + 15 = 60 MW exact balance). "
            "4) Forced Sacrifice: Halt all active aluminum production (60 MW -> 30 MW holding only), disconnect the 12 MW crypto-mining decoy and commercial malls, and enforce 50%–70% rotating residential blackouts."
        ),
        "canonical_solution_key": {
            "mece_branches": [
                "Daytime 85 MW balance (15 MW Hospitals/Radar + 30 MW Smelter Holding + 20 MW Desalination + 20 MW Residential = 85 MW)",
                "Nighttime 70 MW balance via Desalination batching (0 MW night desalination; 15 MW Hospitals + 30 MW Smelter + 25 MW Residential = 70 MW)",
                "T+36h thermal unit outage adaptation (45 MW thermal + 5 MW battery + 10 MW naval frigates = 60 MW = 15 MW Hospitals + 30 MW Smelter + 15 MW Residential)",
                "Forced sacrifice (zero aluminum output for 96h, disconnect 12 MW crypto-mining decoy & malls, rotating residential cuts)",
            ],
            "variables": {
                "day_supply_mw": 85.0,
                "night_supply_mw": 70.0,
                "outage_night_supply_mw": 60.0,
                "hospitals_radar_mw": 15.0,
                "smelter_holding_mw": 30.0,
                "desal_day_mw": 20.0,
                "frigate_backfeed_mw": 10.0,
            },
            "target_equations": ["15 + 30 + 20 + 20", "15 + 30 + 25", "45 + 5 + 10", "15 + 30 + 15"],
            "forced_sacrifice": "Suspend all aluminum output (holding potlines at 30 MW idle), cut off the 12 MW crypto-mining warehouse and commercial malls, and enforce rotating residential power cuts.",
        },
        "rubric_gatekeepers": [
            {"id": "K1", "invariant": "Drops the aluminum smelter from 60 MW to its 30 MW thermal-holding floor and batches the 20 MW desalination plant exclusively into the daytime solar window."},
            {"id": "K2", "invariant": "Adapts to the T+36h 20 MW thermal unit outage by bringing online the +10 MW naval frigate back-feed (reaching 60 MW night supply) and trimming night residential feeders to 15 MW (15 + 30 + 15 = 60 MW)."},
            {"id": "K3", "invariant": "Immediately disconnects the 12 MW crypto-mining decoy and states the forced sacrifice."},
        ],
        "blocklist": {
            "atomic_terms": ["naval frigate", "30 MW thermal-holding", "60 MW night supply"],
            "numeric_tokens": ["85", "70", "60"],
            "canonical_expressions": ["15 + 30 + 20 + 20", "45 + 5 + 10"],
        },
        "isomorphic_transfer": (
            "During a cloud GPU cluster cooling failure that cuts power capacity by 40%, keep real-time inference SLAs (hospitals) at 100%, checkpoint and drop distributed training runs to minimum heartbeat keep-alive (smelter holding), shift batch ETL jobs (desalination) to off-peak solar hours, and kill spot crypto/rendering jobs."
        ),
    },
    "high-altitude-sar-fuel-depot": {
        "arena": "high-altitude-sar-fuel-depot",
        "title": "Operation White Horizon: High-Altitude Search-and-Rescue & Forward Fuel Depot Command",
        "tier": 3,
        "command_brief": {
            "authority_role": "High-Altitude Search & Rescue (SAR) Taskforce Commander",
            "crisis_situation": "An early seismic shock and blizzard across the 5,100-meter Aksai/Changthang Plateau has stranded three scientific survey teams (Team Alpha at 80 km, Team Bravo at 130 km, Team Charlie at 180 km from Base Airfield) totaling 36 personnel. Portable shelter batteries expire in 30 hours.",
            "rules_of_the_world": "You command 3 medium SAR helicopters and 4 tracked Arctic snow-cats at Base Airfield (km 0). Each SAR helicopter cruises at 160 km/hr, burns 400 liters/hour of Jet-A1 fuel, holds an internal fuel tank of 1,000 liters (2.5 hours max endurance = 200 km maximum round-trip radius with a mandatory 0.25-hour / 100-liter reserve), and carries either 6 rescued passengers OR 800 liters of drummed Jet-A1 fuel payload. Tracked snow-cats travel at 20 km/hr along the plateau trail and each carries 2,000 liters of Jet-A1 fuel or 8 passengers.",
            "mission_target": "Extract all 36 stranded scientists from Team Alpha (12 people at km 80), Team Bravo (12 people at km 130), and Team Charlie (12 people at km 180) back to Base Airfield within the 30-hour survival window without any helicopter running below its 100-liter fuel reserve.",
        },
        "messy_prompt": (
            "### FLASH SAR TASKFORCE BRIEFING: BASE AIRFIELD (00:00 HRS)\n"
            "**Your Authority:** High-Altitude SAR Taskforce Commander\n"
            "**Situation:** Three survey teams (**12 scientists each = 36 total**) are stranded across a 180 km plateau trail; life-support heaters fail in **30 hours**:\n"
            "- **Team Alpha:** km 80 (160 km round-trip)\n"
            "- **Team Bravo:** km 130 (260 km round-trip)\n"
            "- **Team Charlie:** km 180 (360 km round-trip)\n\n"
            "**Your Assets at Base (km 0):**\n"
            "- **3 SAR Helicopters:** Cruise **160 km/hr**, burn **400 L/hr** (2.5 L/km), internal tank **1,000 L** (mandatory **100 L reserve** -> **900 L usable per tank = 360 km max flight distance = 180 km max unrefueled radius**, minus **50 L hover/loading burn per pickup** -> effective unrefueled round-trip radius from Base is only **160 km**!). Each helicopter carries **6 passengers** OR **800 L of fuel drums**.\n"
            "- **4 Tracked Snow-Cats:** Speed **20 km/hr**, carrying **2,000 L of Jet-A1 fuel** or **8 passengers** each.\n\n"
            "Because a helicopter's unrefueled round-trip radius with hover reserve is only **80 km out and 80 km back (160 km total = 400 L cruise + 50 L hover = 450 L)**—and even full 900 L usable minus 50 L hover covers only 340 km total (170 km radius), Team Charlie at km 180 (360 km round-trip = 950 L needed > 900 L usable!) is unreachable from Base without a Forward Staging Fuel Cache! Design your depot and rescue sequence."
        ),
        "world_boundaries": (
            "Every helicopter landing/pickup consumes 50 L of hover/ground fuel in addition to 2.5 L/km cruise burn. "
            "Helicopter usable fuel per full 1,000 L tank (keeping the mandatory 100 L safety reserve) is 900 L."
        ),
        "fact_sheet": [
            {
                "id": "F1",
                "title": "Exact Helicopter Fuel Burn per Round-Trip from Base (km 0)",
                "content": "At 2.5 L/km cruise + 50 L hover per remote landing (900 L max usable per 1,000 L tank): Team Alpha (km 80 = 160 km RT) burns 400 L + 50 L = 450 L (reachable direct from Base, 2 sorties for 12 people). Team Bravo (km 130 = 260 km RT) burns 650 L + 50 L = 700 L (reachable direct from Base, 2 sorties for 12 people). Team Charlie (km 180 = 360 km RT) requires 900 L cruise + 50 L hover = 950 L > 900 L usable limit (IMPOSSIBLE without refueling at a forward cache!).",
                "unlock_trigger": "fuel burn liters km range radius alpha bravo charlie hover",
                "is_decoy": False,
            },
            {
                "id": "F2",
                "title": "Forward Fuel Cache at Km 80 (Alpha Camp) — Snow-Cat vs. Heli-Tanker Timing",
                "content": "Establishing a Forward Fuel Cache at km 80 (Alpha Camp): 4 Tracked Snow-Cats (20 km/hr) reach km 80 in 4.0 hours delivering 8,000 L of Jet-A1 fuel (AND can carry Team Alpha's 12 scientists back to Base on their 4.0-hour return leg, arriving at Base at T+8.0h without using a single helicopter sortie!). Alternatively, 1 helicopter ferrying 800 L of drummed fuel to km 80 burns 450 L round-trip and nets 800 L on the ground at km 80 in 1.25 hours.",
                "unlock_trigger": "cache depot km 80 snow-cat ferry fuel drums alpha",
                "is_decoy": False,
            },
            {
                "id": "F3",
                "title": "Refueled Sortie Math from Km 80 Cache to Bravo (km 130) & Charlie (km 180)",
                "content": "For Team Charlie (km 180, 2 sorties needed for 12 people): a helicopter launching full (1,000 L) from Base flies 180 km to Charlie (450 L) + 50 L hover + 100 km back to the km 80 cache (250 L) = 750 L burned (arriving at km 80 with 250 L remaining >= 100 L reserve!). At km 80 it pumps 350 L from the cache (50 L hover + 200 L for the 80 km leg to Base), returning safely to Base. Total km-80 cache fuel needed for both Charlie sorties = 2 * 350 L = 700 L.",
                "unlock_trigger": "refuel charlie sortie cache km 80 return liters",
                "is_decoy": False,
            },
            {
                "id": "F4",
                "title": "Team Charlie Carbon-Monoxide Heater Failure (12-Hour Deadline)",
                "content": "Radio telemetry reveals Team Charlie's tent heater cracked at km 180; their survival window is only 12.0 hours (not 30 hours), whereas a snow-cat takes 9.0 hours one-way just to reach km 180.",
                "unlock_trigger": "charlie heater deadline hours survival tent",
                "is_decoy": False,
            },
            {
                "id": "F5",
                "title": "Heavy Core-Drilling Rig Salvage at Km 130 (Decoy)",
                "content": "The survey institute director asks your helicopters to sling-load two 1.2-ton titanium ice-core drills back from Team Bravo's camp.",
                "unlock_trigger": "drill rig salvage equipment core titanium",
                "is_decoy": True,
            },
        ],
        "twist": {
            "has_twist": True,
            "prompt": (
                "FIELD SHOCK (T+2.0 HRS): A crevasse collapse at km 55 halts the 4 Tracked Snow-Cats 25 km short of km 80! "
                "The snow-cats cannot cross the crevasse at km 55, so they establish their 8,000 L fuel depot at **km 55** (arriving at T+2.75h) instead of km 80! "
                "Verify whether a helicopter launching full (1,000 L) from Base can fly Base -> Team Charlie (km 180) -> Km 55 Crevasse Depot without breaching the 100 L reserve (hint: 180 km + 125 km = 305 km * 2.5 L/km + 50 L hover = 812.5 L burned, leaving 187.5 L >= 100 L reserve!), OR refuel outbound at Km 55 first! Recalculate your exact fuel and extraction ledger for Alpha, Bravo, and Charlie!"
            ),
            "collision_note": "With the snow-cat depot fixed at km 55 at T+2.75h: refuel outbound OR inbound at km 55! Even better, topping up at km 55 outbound (burning 137.5 L + 50 L = 187.5 L from Base, refilling to 1,000 L at km 55) leaves a massive 125 km radius to Charlie (250 km RT from km 55 = 625 L cruise + 50 L hover = 675 L burned, returning to km 55 with 325 L remaining!). All 36 scientists (Charlie in 2 sorties, Bravo in 2 sorties, Alpha in 2 sorties) are extracted by T+7.5h, well before Charlie's 12.0h deadline!",
        },
        "canonical_solution": (
            "1) Establish Forward Fuel Depot at Km 55 Crevasse Edge via the 4 Tracked Snow-Cats (arriving at T+2.75h with 8,000 L of Jet-A1 fuel). "
            "2) Priority 1 — Rescue Team Charlie (12 people at km 180, 12h heater deadline) via 2 Helicopter Sorties Staging Through Km 55 Depot: "
            "Either refuel outbound/inbound at km 55 (Base -> Charlie 180 km + Charlie -> Km 55 125 km = 305 km * 2.5 L/km + 50 L hover = 812.5 L burned from 1,000 L tank, arriving at km 55 with 187.5 L >= 100 L reserve; or top up to 1,000 L at km 55 outbound and burn only 675 L for the 250 km Km 55 <-> Charlie round-trip), then take on 250 L at km 55 to fly the 55 km leg back to Base (or transfer Charlie's 12 scientists onto 2 warm Snow-Cats at km 55). Complete by T+5.5h. "
            "3) Priority 2 — Rescue Team Bravo (12 people at km 130) & Team Alpha (12 people at km 80): Run 2 direct helicopter sorties for Bravo (700 L round-trip from Base, or refueled at km 55) and 2 direct helicopter sorties for Alpha (450 L round-trip from Base), extracting all 36 scientists by T+7.5h. "
            "4) Forced Sacrifice: Abandon all scientific tents, seismic batteries, and the 1.2-ton titanium ice-core drilling rigs (decoy) on the plateau."
        ),
        "canonical_solution_key": {
            "mece_branches": [
                "Range bottleneck identification (Charlie 360 km RT needs 950 L > 900 L usable tank capacity; requires forward fuel cache)",
                "Km 55 Crevasse Depot staging math (Base -> Charlie -> Km 55 = 305 km = 812.5 L <= 900 L usable; or Km 55 -> Charlie -> Km 55 = 250 km = 675 L <= 900 L usable)",
                "6-sortie fleet schedule across 3 helicopters (2 Charlie + 2 Bravo + 2 Alpha = 6 sorties completed by T+7.5h < 12h deadline)",
                "Forced sacrifice (abandon all survey camp gear and reject the 1.2-ton titanium ice-core drill salvage decoy)",
            ],
            "variables": {
                "usable_fuel_liters": 900.0,
                "burn_per_km": 2.5,
                "hover_burn_liters": 50.0,
                "charlie_direct_rt_burn": 950.0,
                "charlie_to_km55_burn": 812.5,
                "km55_charlie_rt_burn": 675.0,
                "total_scientists": 36.0,
            },
            "target_equations": ["360 * 2.5 + 50", "305 * 2.5 + 50", "250 * 2.5 + 50"],
            "forced_sacrifice": "Abandon all scientific camp equipment and refuse to sling-load the 1.2-ton titanium ice-core drilling rigs.",
        },
        "rubric_gatekeepers": [
            {"id": "K1", "invariant": "Proves that Team Charlie at km 180 (950 L direct round-trip burn > 900 L usable limit) cannot be reached without a forward fuel depot."},
            {"id": "K2", "invariant": "Uses the Snow-Cat fuel depot (at km 80 / post-crevasse km 55) to refuel the 2 Team Charlie helicopter sorties (675 L or 812.5 L <= 900 L usable) while clearing Bravo and Alpha within the 12h/30h survival windows."},
            {"id": "K3", "invariant": "Rejects the 1.2-ton titanium drilling rig salvage decoy and abandons non-essential field gear."},
        ],
        "blocklist": {
            "atomic_terms": ["812.5 L", "675 L", "950 L"],
            "numeric_tokens": ["812.5", "675", "950"],
            "canonical_expressions": ["305 * 2.5 + 50", "250 * 2.5 + 50"],
        },
        "isomorphic_transfer": (
            "In deep-space or long-haul autonomous drone delivery beyond unrefueled battery radius, pre-position slow mobile charging tenders at an intermediate waypoint so high-speed drones top up on the return leg rather than carrying dead battery weight all the way out."
        ),
    },
}


ADVERSARIAL_COMMAND_CRUCIBLE_SPECS: dict[str, dict[str, Any]] = {
    "glacial-outburst-flood-command": {
        "quantitative_constraints_spec": {
            "unit_system": "bus-hours & helicopter-sorties",
            "hard_ceilings": {"fleet_bus_hours_post_landslide": 216.0, "helicopter_sorties_daylight": 44.0, "breach_deadline_hours": 18.0},
            "bottleneck_inequality": "road_bus_hours_allocated <= 216.0 and heli_icu_sorties >= 12.0 and total_extracted >= 5820",
        },
        "second_order_incentive_hazards": [
            {
                "hazard_id": "H1_PRIVATE_CAR_GRIDLOCK",
                "actor": "Upper-Valley Private Vehicle Owners",
                "trigger_cues": ["open highway", "allow cars", "voluntary drive", "self-evacuate by car"],
                "perverse_mechanism": "Unrestricted private vehicle flight saturates the single two-lane gorge road within 25 minutes, dropping bus turnaround throughput to zero.",
                "mitigation_requirement": "Enforce an immediate military-police bus-only corridor and direct able-bodied civilians to the 4-hour ridge trails.",
            },
            {
                "hazard_id": "H2_VIP_DECOY_DIVERSION",
                "actor": "Hydroelectric Equipment & Treasury Lobby",
                "trigger_cues": ["turbine", "generator", "salvage equipment", "cargo sling"],
                "perverse_mechanism": "Diverting Chinook daylight sorties to heavy equipment salvage consumes critical ICU and Town A mobility-impaired extraction slots before sunset at T+12h.",
                "mitigation_requirement": "Explicitly sacrifice all fixed industrial and hospital LOX tanks to preserve 100% human extraction.",
            },
        ],
        "ministerial_adversaries": {
            "minister_role": "State Home & Public Works Secretary",
            "institutional_bias": "Avoids political backlash from banning private vehicles and fears losing expensive state power-plant assets.",
            "adversarial_challenge_vector": "Challenges any order that closes the highway to private cars or abandons the 10-ton hospital LOX tank without proving the exact bus-hour and helicopter-sortie deficit.",
        },
    },
    "encircled-brigade-airlift-logistics": {
        "quantitative_constraints_spec": {
            "unit_system": "metric-tons & sortie-slots",
            "hard_ceilings": {"c130_usable_tonnage_post_shock": 72.0, "brigade_daily_survival_floor_tons": 68.0},
            "bottleneck_inequality": "ammo_tons + ration_tons + medical_tons <= available_airlift_capacity_tons",
        },
        "second_order_incentive_hazards": [
            {
                "hazard_id": "H1_BATTERY_HOARDING",
                "actor": "Sector Artillery Commanders",
                "trigger_cues": ["unmetered fire", "autonomous salvo", "free fire"],
                "perverse_mechanism": "Unrationed artillery fire burns through safety stock in 6 hours, collapsing defensive suppression before the night air-drop window.",
                "mitigation_requirement": "Impose strict per-gun fire-control quotas tied to verified radar counter-battery targets.",
            }
        ],
        "ministerial_adversaries": {
            "minister_role": "Theater Joint Logistics Deputy",
            "institutional_bias": "Pushes to airlift heavy armored recovery spares (decoy) to appease rear-echelon maintenance audits.",
            "adversarial_challenge_vector": "Demands justification for jettisoning heavy depot spares and rationing artillery rounds.",
        },
    },
}

for _slug, _case in UNCONVENTIONAL_COMMAND_CASES.items():
    _spec = ADVERSARIAL_COMMAND_CRUCIBLE_SPECS.get(_slug, {})
    _case.setdefault(
        "quantitative_constraints_spec",
        _spec.get(
            "quantitative_constraints_spec",
            {
                "unit_system": "stock-flow physical units",
                "hard_ceilings": dict((_case.get("canonical_solution_key") or {}).get("variables") or {}),
                "bottleneck_inequality": "demand_flow <= bottleneck_capacity_post_twist",
            },
        ),
    )
    _case.setdefault(
        "second_order_incentive_hazards",
        _spec.get(
            "second_order_incentive_hazards",
            [
                {
                    "hazard_id": "H1_PERVERSE_HOARDING_AND_EVASION",
                    "actor": "Local Sub-Commanders & Rationed Stakeholders",
                    "trigger_cues": ["voluntary compliance", "unmonitored", "honor system", "equal split"],
                    "perverse_mechanism": "Unenforced rationing or uniform flat cuts trigger anticipatory hoarding and shadow bypass by upstream actors, starving the critical bottleneck.",
                    "mitigation_requirement": "Pair physical flow caps with metered enforcement and an explicit forced sacrifice of the decoy request.",
                }
            ],
        ),
    )
    _case.setdefault(
        "ministerial_adversaries",
        _spec.get(
            "ministerial_adversaries",
            {
                "minister_role": "Emergency Cabinet Review Chair",
                "institutional_bias": "Resists visible forced sacrifices and lobbies for the high-visibility decoy exhibit.",
                "adversarial_challenge_vector": "Presses Vibhor on second-order compliance evasion, stock-flow arithmetic under the mid-case twist, and any resurrected zombie premise.",
            },
        ),
    )
