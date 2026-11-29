# Research notes for the passenger stock models

Working notes: what each figure is, where it came from, and how sure it is. "Read from drawing"
means the number was read off a scanned general-arrangement drawing and may be off by a digit.

## WDP-4D (EMD JT46PACe, dual cab)

Source: RDSO "Diagram book of WDP4D (4500 HP) dual cab AC-AC traction locomotive", MP.MISC-316
(Rev 0.00), September 2016. The live RDSO site was unreachable; read from the Wayback Machine copy:
https://web.archive.org/web/20231108201920/https://rdso.indianrailways.gov.in/works/uploads/File/WDP4D%20(MP-Misc-316)%20(Rev-00)%20SEPT-2016%20(WDP4D%204500%20HP).pdf

Text and main-particulars table (clear):
- Length 23,002 mm over buffers. Cab-1 2,377 mm long, Cab-2 2,232 mm long.
- Weight 123 t, axle load 20.5 t, wheel diameter 1,092 mm new (1,054 half worn), max 140 km/h design,
  certified 135 km/h. Engine 710 G3B, 16 cylinders, 4,500 hp. Two radiator fans. Fuel tank 5,000 L,
  one, detachable. 8 sand boxes. Headlight 200 W 30 V PAR-56. H-type couplers, side buffers, cattle
  guards at both ends. HTSC bogies, "bolsterless", three motors each, end axles can yaw.
- Dynamic brake grid blower; AC radiator fan motors; under-slung hotel-load inverter if provided.

General arrangement drawing EK.DL-4686 (read from drawing):
- 21,792 over buffer beams (23,002 - 2 x 605 buffers: consistent).
- Truck rotation centre 3,048 from each buffer beam, so pivot centres 15,696 ("BETWEEN PIVOT
  CENTRES" label is blurred but agrees).
- Axles from the buffer beam: 1,362 to the first axle, then 2,083, then 2,134. The pivot is about
  397 outboard of the middle axle.
- Front view: about 3,050 over the cab; heights 1,728 and 2,181 stacked (deck and cab).
- Item list: cab-1, cab seat, control console, horn, sand boxes, EP coupler, hand rails, hood
  (engine, removable), hood cooling, hood inertial filter, hatch (gen/turbo), electrical control
  cabinet, traction control cabinet, air brake rack, MU receptacles both ends, jacking pads,
  exhaust, water tank, battery box, fuel tank 5,000 L, main air reservoirs, trucks HTSC,
  cooling fans, radiators, inertial filter, compressor, dust-bin blower.
- Side elevation, from the Cab-1 end: sloped-windshield cab, short section with two dynamic-brake
  grid hatches on the roof and large side filter openings, engine hood with a row of doors,
  compressor/radiator section with inclined radiator hatch, then Cab-2 (shorter, also sloped front).
- TrainTrackers: "Cab-I has a wider profile like WDP-4B ... Cab-II is smaller."

Implication for WDP-4 / WDP-4B (single cab): the Indian Railways parameter table gives 19,964 over
buffer beams and 21,244 overall; with the same truck geometry (pivot 3,048 from each beam) the pivot
centres are 13,868. That is derived, not published.

## WAP-4

- IRFCA electric loco FAQ: built 1994-2015 by CLW; Hitachi HS15250 motors; Co-Co Flexicoil Mark-1
  cast bogies; 112.8 t; axle load 18.8 t; length over buffers 18,794 mm; pantographs two Stone India
  AM-12 (later Schunk, Faiveley, Contransys). Older shell and newer shell differ: newer ones have
  roof-mounted twin-beam headlights and square WAP-5 type windscreens. A few have side signal lamps.
- loco-info.com: rigid (bogie) wheelbase 3.90 m.
- Wikipedia: width 3,179, height 4,272, wheel 1,092.
- Bogie centres: not found in any table so far.

## WAP-5

- Wikipedia (infobox): 18,162 over buffers; 16,880 over headstocks; body width 3,142; pantograph
  locked-down height 4,237; bogie centres 10,200; bogie wheelbase 2,800; cab length 2,434; 78 t.
- IRFCA: Bo-Bo Henschel Flexifloat bogies, fully suspended motors, wheel-mounted disc brakes,
  two Faiveley AM-92 pantographs (later other makes).

## EMU / coaches

- IRFCA rolling-stock FAQ: ICF-type main-line stock is 70 ft (21.3 m) over body, 10 ft 8 in
  (3.25 m) wide; LHB is 3.240 m wide; "BG EMU coaches are slightly shorter, at 66 ft"; the
  double-decker is about 4.5 in taller than a normal coach; rakes with CBC couplers carry a yellow
  strip the height of the coach end.
- RCF three-phase MEMU specification: length over body 21,337 +/- 10, over buffers 22,297 +/- 15,
  width over body 3,245 +/- 5, over flasher light 3,402.

## WAP-4 bogie (Flexicoil Mark-1)

Source: "Study on Bogie and Suspension System of an Electric Locomotive (WAP-4)", IJMER vol 4 iss 4
(2014), which reproduces the RDSO "General arrangement of B.G. Flexi-coil bogie Mk-1" drawing:
https://ijmer.com/papers/Vol4_Issue4/Version-1/A044010114.pdf
- Axle spacing 1,735 + 2,160 = 3,895 mm (asymmetric; agrees with loco-info's 3.90 m).
- Cast frame with a bolster; components: bogie frame, bolster, centre pivot, primary suspension
  (coil springs over each axlebox, on equaliser-like seats), secondary suspension, traction motors
  (axle-hung, nose-suspended), gear case, brake rigging, brake cylinders, lifting links.
- Same paper: weight 113 t, axle load 18.8 t, pantographs Stone India AM-92 / CCPL IR 03 H; first
  ~150 had the headlamp at waist level in a nacelle, from 22579 on the roof.

## Photo observations (Wikimedia Commons, category "Indian locomotive class ...")

### WAP-4 (22352 BRC, 22607 SCR, 22596 LGD, 22917 BRC)
- Flat cab front with a slight upper rake; two windscreens, each behind a hinged wire-mesh stone
  guard (very characteristic); wiper below each; horizontal handrail under the windscreens.
- Roof: twin-beam headlamp in a box on the cab roof centre, horns beside it, a flasher/marker
  lamp; grey or dark roof. Between the cabs: pantographs (yellow frames on some), a row of
  dark ribbed rheostatic-brake resistor boxes on the roof, insulators, bus bar.
- Front: class and number in yellow on the red above the band ("WAP4 22352"), zone letters and shed
  code low down ("WR", "BRC", "SCR"); marker/tail lamp pairs at band level near the corners; two
  small cab-heater/vent cowls; MU and brake hoses; round side buffers on a red beam; mesh cattle guard
  with a flat lower bar.
- Side: one cab door per side per cab, directly behind the cab front corner, with full-height
  handrails and a 3-step ladder; a small cab side window between the corner and the door (22917).
  Body between the cabs: an upper row of about 9-10 small rounded-rectangle windows and, below it,
  a row of about 10 rectangular louvre panels; yellow band below the louvres with the road number
  on it in large red figures near the middle; lower body and underframe grey/dark with the shed
  name ("VADODARA") and "CAB-2" stencils; cream/yellow lining varies by shed.
- Liveries seen: red with yellow band and grey skirt (BRC, SCR), red/cream/blue (BRC 22917),
  plain red with yellow band (LGD).

### WAP-5 (30006, 30022, 30026, 30032, 30013 "Navkirti", 30044)
- White body, two red/orange bands (upper thick with the number plate area at the front, lower
  thick), thin white gap, dark grey/black skirt; roof light grey.
- Front: two windscreens with mesh guards and visor frames; between the bands at the centre a
  rectangular twin headlamp unit; "WAP-5" left and number right on the upper band, white letters;
  vertical marker/tail lamp pairs at the outer ends of the upper band; two lamp brackets on the
  lower band; "(zone) GHAZIABAD" lettering in Hindi on the skirt; side buffers, mesh cattle guard.
- Side: cab side window then door close behind the front corner; the body side is fluted
  (corrugated) over most of its height on early units; large "भारतीय रेल" in dark grey/black on one
  half and "INDIAN RAILWAYS" in dark letters on the other; two tall narrow grilled openings per
  side (one near each end of the machine room); number repeated on the band mid-body; a horizontal
  pipe/handrail along the sole bar. Named locos carry the name on the skirt ("NAVKIRTI").
- Roof: single-arm pantographs, a tall equipment box (air conditioner / filter) on 30013, horns.

### WDM-3A (16447 GY, full side elevation photo; 16467R front detail)
- Side profile, from the short-hood end: short hood about 1.5 m (full height, with the dynamic
  brake grid opening near its top), cab about 2.4 m with a wide two-pane sliding window, long hood
  about 8.5 m, radiator compartment about 3.4 m with a full-height black grille (three vertical
  dividers) and a handrail in front.
- Deck (walkway) about 1.75 m above rail; yellow handrails along the walkway edge on stanchions;
  ladders at the four corners.
- Hood: about 12 tall engine doors each with two hinges and a latch; an upper strip of louvres on
  some doors; lifting eyes; a raised roof hatch section; twin exhaust near the middle.
- Under the frame: small cylindrical fuel tank between the bogies with air reservoirs alongside.
- Bogies: Alco cast trimount, equaliser beams over the axleboxes, coil springs, red sand boxes at the
  ends; unequal axle spacing clearly visible.
- Livery (GY): red-oxide all over with a white "wing" outline around the number on the hood, yellow
  number on the cab side, black underframe. Front (NGC): blue with white lettering "16467R WDM3A",
  twin sealed-beam headlamp in an oval housing set into the hood end, a shed roundel below it, twin
  horns and trumpet horns on top, a marker lamp to one side, handrail across the hood end.

### WDM-3D (11466 MLDT, NFR)
- Blue with a broad white band at cab-window-sill height, red buffer beam, black underframe.
- Short hood full height with the twin headlamp set into the top of its end and "WDM3D" lettered
  beside it; groups of vertical white louvres on the short-hood sides; a long horizontal intake
  grille along the top of the short hood.
- Cab with a large two-pane window; number in yellow below it with zone ("NFR") and shed ("MLDT").
- Long hood: a large dark grille panel just behind the cab, many doors, radiator grille at the far
  end; walkway handrails all round; big rectangular fuel tank between the bogies; fabricated
  high-adhesion bogies; an angled solid plate cattle guard.

### WDP-4 (20094 SGUJ)
- Cab at the very end: sloped two-pane windscreen with white roof, very short low nose carrying
  the twin headlamp, number boards either side ("WDP4 20094"); cab side has a large sliding window
  with a mirror; number and Hindi class lettering in red on the cream band below it.
- Directly behind the cab: the dynamic-brake section, with flared grille openings along the top
  edge and three large vertical louvre/filter panels on the side; then the long engine hood
  with the cream band and "भारतीय रेल" in red; hood top steps down toward the radiator end.
- Livery: blue above and below a broad cream band; walkway handrails; long cylindrical fuel tank
  and two air reservoirs between the bogies; HTSC cast bogies with large coil springs; steps at
  the cab corner; side buffers and coupler.

### WDP-4B (40017 KJM)
- Wide cab: white/cream with a yellow-orange band carrying the number in red, "WDP4B" and shed
  code below; cab roof white.
- Body blue; white band over a yellow-orange band; "INDIAN RAILWAYS" in large red letters on the
  white band; behind the cab the dynamic-brake section (top grilles, doors, one large vertical
  louvre panel), then the engine hood with many door panels; handrail stanchions along the walkway.

### WDP-4D (40109 TKD)
- Cab front: cream; two windscreens behind mesh guards with wipers; a single marker lamp at the
  top centre and a horn on the roof; twin headlamp unit at the centre just below the windscreens;
  red/white marker lamp pairs near both corners on an orange band that dips to the centre;
  "डब्ल्यू डी पी 4डी 40109" in red below, shed code "TKD"; blue skirt; side buffers, coupler,
  hoses; a solid plate cattle guard.
- Behind this cab the flared, inclined radiator intake section, then the blue hood with white and
  orange bands and "INDIAN RAILWAYS" in red; walkway handrails; large fuel tank.

## Coach liveries (Wikimedia Commons photographs)

- **Rajdhani-type LHB (used for the pantry car and power car):** red upper body, grey band from
  just below the windows to the bottom, grey ribbed roof. No dark window band. Windows have
  bright metal or black rubber frames with rounded corners. Above the windows three boards
  (Hindi, train name, English); a small white coach-number plate between windows ("A-4"); IR
  roundel on the grey band; "AC HOT BUFFET CAR" in dark letters high on the pantry car, which has
  very few windows on the kitchen side.
- **Tejas:** yellow-orange all over with fine wavy orange lines, sunburst motifs and paisley
  flourishes near the ends, "TEJAS" in gold; windows with black frames; grey roof; "AC CHAIR CAR".
  The power car has large rounded maroon louvre panels and roof grilles.
- **Humsafar:** turquoise with a lighter damask pattern, a yellow/orange wave along the bottom
  edge, ornate dark-blue "हमसफर" plaque; grey roof; bright metal window frames.
- **Garib Rath:** green with a yellow band at window level (the windows sit in the yellow band);
  large yellow "वातानुकूलित 3 टियर / A.C. 3 TIER" lettering above; grey roof.
- **Antyodaya:** maroon-red with a yellow band, yellow destination boards.
- **Double decker:** yellow; a red band between the two window rows that spreads into fully red
  end sections through an angled (chevron) edge; six windows per deck between the bogies; yellow
  doors; "DOUBLE DECKER" logo on the red end; boards on the red band; plate "C2".
- **Vistadome (LHB):** blue/turquoise in the examples found; very tall side windows.

## Multiple units (Wikimedia Commons photographs)

- **Three-phase MEMU (ER):** light grey body, blue lower band and a thin blue stripe at the cant
  rail; raked cab with a yellow panel round the windscreens, dark band with lamp clusters below;
  cab door with a tall window beside it; louvre panels behind the cab; horn and flasher on the roof,
  single-arm pantograph over the cab end.
- **RCF MEMU:** white front with an orange surround to the windscreens, blue band with "RCF",
  twin headlamp at roof centre, marker lamps each side, side buffers plus coupler, slatted guard.
- **DEMU (SCR):** dark blue body, red band at the cant rail and at the bottom with a cream stripe
  above the lower red; grey roof with ventilators; shuttered windows.
- **Mumbai EMU:** white/cream body with a violet lower band; raked cab; open doorways; windows with
  bars/shutters; four-digit/five-digit unit number beside the cab door.

## Flexicoil Mark-I bogie handbook (official)

CAMTECH "Maintenance handbook on Flexicoil bogies Mark-I", CAMTECH/2002/E/Bogie/1.0, May 2002
(RDSO site copy read through the Wayback Machine):
https://web.archive.org/web/20231214144702/https://rdso.indianrailways.gov.in/works/uploads/File/Maintenance%20handbook%20on%20Flexicoil%20Bogies%20Mark-I(1).pdf
- Fitted to all WAP-1 and WAP-4 locomotives; three traction motors per bogie.
- Bogie frame and bolster are steel castings of box-type construction; the cast "H" type bolster
  sits on the frame at four corners on pairs of helical springs in spring pockets of the main
  longitudinal members; the frame rests on further springs on top of the axle boxes; the bolster
  is located by upright pedestals; lateral stops on bolster and frame; centre pivot in a bolster bowl.
- Figure 1.1 (the same general arrangement as in the IJMER paper): journal centres 2,197 mm.
- No whole-locomotive dimensions, so the WAP-4 bogie centres remain an estimate.

## Still not found

- WAP-4 bogie centre distance (estimated 10,400 mm).
- WDP-4 / WDP-4B general arrangement (pivot centres derived from the WDP-4D drawing).
- A dimensioned drawing of the 12 ft wide suburban EMU body.
- The South Eastern Railway "main parameters of diesel locomotives" table would not load
  (connection timed out in two browsers); its WDP-4 figures are quoted from a search summary.

## Interior photo observations

From Wikimedia Commons photographs and image-search thumbnails (thumbnails are small; treat
those points as indicative).

- **Tejas chair car** (Commons, "Inner view of the TEJAS train", 2017): blue reclining seats with
  a yellow lumbar inset, an entertainment screen in a grey housing on every seat back with a
  fold-down tray below, blue window blinds, grey overhead racks, grey carpet, glass doors at the
  saloon end.
- **Pantry car** (Commons, "Indian Railways Kitchen coach"): stainless steel wall panels and
  counters, chequer-plate floor, stacked blue crates, serving hatch, menu board.
- **Double decker** (Commons, "Inside pic of double decker train"): green patterned seats; from the
  end section a few chequer-plate steps go up to the upper deck and down to the lower one, with
  steel handrails and glass panels; strip lights.
- **Mumbai EMU** (Commons, "Rare empty local train of Mumbai"): blue bench seats on steel frames,
  dense stainless grab rails with hanging handles, stainless rod luggage racks, ceiling fans,
  stainless screens beside the doorways, barred windows.
- **Conventional electric loco cab** (Commons, "LP in ALP's view"; WAP-4 cab thumbnails): desk
  with brake valve handles, a panel of gauges and meters, master controller, switch rows; seat with
  armrests; dark green/grey paint.
- **Alco cab** (thumbnails, WDM-3A/3D cab rides): pale green interior; an upright control stand with
  a sloping panel of round gauges and throttle / reverser / dynamic-brake handles; brake valves on a
  pedestal; electrical control panel with meters and breaker rows on the long-hood wall.
- **WDP-4D cab** (thumbnails): full-width grey desk with three display screens, round gauges, master
  controller and brake handles; windscreens behind mesh.
- **LHB power car** (thumbnails): turquoise diesel generator sets; a control board of meters,
  indicator lamps and switches.
- **LHB Vistadome** (thumbnails): red (or teal) 2+2 seats with white headrest covers, a row of
  glass roof panels each side of a central ceiling duct, overhead displays, red carpet.

Locomotive machine-room and engine-room equipment is modelled as recognisable items in a
plausible order; no layout drawing was found for the WAP-4 or WAP-5 machine rooms.
