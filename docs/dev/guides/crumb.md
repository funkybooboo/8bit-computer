# CRUMB (.cru) reference

For the developer editing the machine's CRUMB circuits.
When you would read it: before editing a .cru file, before diagnosing a CRUMB simulation result, or whenever a pull or push of the save files is about to happen.

The build's current state and the sync scripts live in [crumb/README.md](../../../crumb/README.md); this guide carries what the files themselves cannot say -- the format, the geometry, the edit discipline, and the traps that have bitten.

## Sync workflow (order matters)

- `crumb/pull-from-crumb.sh` = pull (game -> repo). Warns if the game runs.
- `crumb/push-to-crumb.sh` = push (repo -> game). HARD-REFUSES while the game runs (`pgrep -f 'CRUMB\.exe'`); never deletes game-side files.
- Edit sequence: pull -> edit repo file -> commit -> close game -> push -> relaunch. NEVER pull after editing the repo copy without committing first: a pull overwrites repo edits with the game's copy.
- The game reorders components and renames the design on every in-game save, so git diffs of .cru files are noisy line-wise; judge edits structurally.

## File format

- UTF-8 BOM + CRLF line endings. One `<SaveData>` root: `<name>`, `<components>` (list of `<SaveComponent>`), camera/frequency settings.
- `<SaveComponent>`: `<toolID>` + `<data>` of `<anyType>` children, in FIXED order (a .NET XmlSerializer schema -- do not reorder or invent fields): guid -> Vector3S (position) -> QuaternionS (rotation) -> optional ArrayOfTiePointID -> part scalars.
- 2-pin parts (wire/resistor/cap/LED): an `ArrayOfVector3S` path (first and last points are the leg hole coordinates) plus `ArrayOfTiePointID` (leg1, leg2 in path order). Each `TiePointID` = `<id>` + `<parentIdentifier>` (the board's full guid).
- FLOATING PART SIGNATURE: a part plugged into nothing has `<anyType xsi:nil="true" />` where its tie array would be. To wire it, replace the nil element with an ArrayOfTiePointID block (match the 8/10/12 space indent + CRLF of the file).
- Ground truth for ANY format question: the game ships ~15 example circuits as raw XML TextAssets. Extract by regex `<SaveData.*?</SaveData>` (DOTALL) over CRUMB_Data/resources.assets (1) + sharedassets0.assets (14). Example part list: Synth Sound, Siren (two LM555s), LCD, EEPROM Programmer, etc.

## Part map (toolIDs; example-verified)

| toolID | part | scalars (in order) |
|--------|------|-------------------|
| 0, 1 | breadboards (0 = big 4-field, 1 = long rail board) | pos only |
| 2 | wire | int color/layer, float |
| 3 | resistor | float ohms, float watts (0.25) |
| 4 | capacitor | double FARADS (0.002 = 2000uF), int, bool=polarized |
| 5 | DIP ICs generally: int = chip model (0 = LM555); base64Binary scalar on 24-pin ones = programmed EEPROM contents; ties = pins |
| 6 | LED | double Vf (2.2), int color, double |
| 7 | POWER SUPPLY (not a clock!) | bool on, float volts; ties = its 2 leads |
| 8, 9 | other ICs / diode family; 11 = text label; 12/14 = 7-seg; 13, 15 |
| 16 | transistor; 17 = inductor; 18 = buzzer; 19 = HD44780 LCD |
| 10 | potentiometer | float wiper 0..1, double total ohms |
| 20 | scripted part (strings look like source) - unexplored |

555 tie array order = pin order 1-8, DIP-8 straddling the board center channel: pins 1-4 walk along one row, 5-8 back along the other; the notch is at the pin-1/pin-8 end.

## Board geometry + hole-id formula

Units: 1.27 per hole pitch. col = x/1.27, row = (z - board_pos_z)/1.27 (board pos is its center channel). Fields (electrically one column each, proven continuous across the visual row-6 groove):

| field | rows | base | formula |
|-------|------|------|---------|
| lower-outer | -11..-7 | 470 | id = 2.5*col + (row+11)/2 + 470 |
| lower-inner | -5..-1 | 475 | id = 2.5*col + (row+1)/2 + 475 |
| upper-inner | 1..5 | 154 | id = 2.5*col + (row-1)/2 + 154 |
| upper-outer | 7..11 | 157 | id = 2.5*col + (row-7)/2 + 157 |

Validated against 40+ holes in project saves AND example circuits (also works for negative cols). Odd rows only produce integer ids on even cols (and vice versa) -- that is normal; observed holes always land on integer ids. Disambiguate which hole a tie really means by the part's path coordinates, not the id alone.
Rail boards (toolID 1) have holes at rows +-1 only. Each line is 50
holes in 5-hole groups with a gap pitch every 6th position (k = 5,
11, 17, ... has no hole); rails are ELECTRICALLY CONTINUOUS end to
end (proven: the Synth example powers itself across every group gap).
Tie id = 2*(k - (k+1)//6) + line, counting real holes only; inverse
k = 6*(h//5) + h%5 with h = (id - line)//2 (proven against every
wired rail hole in both project saves; parts snap to real holes, so a
leg can angle over a gap pitch to the next group).

Pot leg geometry (from example pots): 3 legs along x at 2.54 (2-col) pitch centered on the body; body row = the two end legs' row; wiper is 2 rows toward the board center; tie order = [wiper, right end, left end].

## Safe edit recipe (proven twice)

1. Python byte surgery, not a text editor (editor read layers can hide the CRLF/BOM): open bytes, decode('utf-8-sig'), assert a UNIQUE anchor (e.g. the part guid, then the first value line after it), replace, write back b'\xef\xbb\xbf' + utf-8 bytes.
2. Reparse with ElementTree, print the changed part's fields, assert the change landed and nothing else moved (diff vs the pre-edit copy).
3. Commit BEFORE pushing (protects against accidental pull-overwrite).
4. Only the game can prove the edit loads: push, relaunch, verify; keep the pre-edit commit as rollback.

## 555 astable math (the Clock.cru case)

f = 1.44 / ((R1 + 2*R2) * C), R1 = VCC->DISCH, R2 = DISCH->TRIG/THRES net.
Timing cap = the one from TRIG (pin 2/6 net) to ground; cap choice sets the frequency RANGE, the pot sweeps within it. Ben Eater-style visible-blink values: C = 100uF with R2 = 1k..101k gives ~4.8 Hz down to ~0.07 Hz.
Decoupling caps (across supply rails, pin 5 CTRL->GND) do not affect f. Monostable pulse: T = 1.1*R*C. Both formulas VERIFIED live in CRUMB.

## Mike Bushell's reference build (crumb/Computer-Mike-Bushell.cru)

The CRUMB creator's own 8-bit-computer build (764 components, from his video KYTkgplXpXE) - THE reference for this project. Clock module: astable = 1k + 50k + 1M pot + 1uF (~0.7-14 Hz); debounce monostable = 1M + 0.45uF (0.5 s pulse). Supply float 6.16 V. His save also shows the full computer: 12x 14-pin + 20x 16-pin + 7x 20-pin ICs, 5x EEPROMs with base64 programmed data, 7-seg displays, 1M pot.

## Simulation vs real hardware

CRUMB's chips are behavioral models, not transistors: the bits inside
a register are simulator variables, not cells held by supply voltage.
Four differences are confirmed; each has bitten this build once.

| behavior | CRUMB | real hardware |
|---|---|---|
| undriven digital input | reads LOW (ground) | 74LS drifts high -- an input-structure side effect, not a pull-up (the 74LS173 contains none), unspecified, and 74HC floats undefined |
| PSU switched off | IC state survives; the module resumes its old value when power returns | the 74LS173 is volatile: power-up leaves registers random or zero |
| power-on behavior | cannot be rehearsed in the sim | random power-up state is why the machine asserts CLR at boot |
| the .cru save file | carries IC state: EEPROM contents survive save and load (how the reference build keeps its programmed ROMs) | EEPROMs are nonvolatile; registers are not |
| LED directly on an LS output | confirmed: bare LEDs on the A register's Q outputs dragged them low enough that the 245 read every bit as 0; 1k series resistors fixed it | the LS output stage's internal source resistance saves the chip, but the LED clamps the node near its ~2 V forward voltage, barely above the 2.0 V logic-high minimum; a known marginal-levels trap |

- Undriven-input rule: every active-low pin (173 ~DE and ~MR, 245
  ~OE) must sit on +5 while idle. In CRUMB, disconnected reads LOW,
  which ASSERTS an active-low pin. A clear line resting on the ground
  rail, or left loose, holds the register at zero and reads as
  "Enable is broken": the enabled output drives 0x00 onto the bus and
  the LEDs stay dark. Park control wires on +5; move them to ground
  only to assert.
- Ben Eater's undriven-bus demonstration (load with nothing driving
  the bus; every LED lights) cannot be reproduced in CRUMB -- the
  bus reads zero. Test loading by driving bits to +5 instead.
- LED policy: every LED in this build gets a 1k series resistor. A
  bare LED on an LS output rides the output stage's internal source
  resistance, which clamps the node near 2 V -- fine for a demo,
  marginal in a machine (see the table row above). The A register's
  eight LEDs were re-tied through 1k (2026-12-27); the bus LEDs
  already had resistors; the clock module's LED was re-tied in-game
  the same day.
- The 74LS245 output enable responds active-LOW, like real
  hardware: grounding pin 19 drives the B side onto the bus (verified
  on the A register after the LED fix). The active-HIGH 245 model
  reported on the crumbsim forum in 2022 does not apply to this game
  version.
- To clear IC state in CRUMB: the circuit's own reset line (verified
  on the A register), or the game's Reset State, the game-wide
  simulation reset (the docs show it restoring the battery's charge).
- netlist.py defaults to whole-line rail continuity, matching the
  Synth-example proof in the geometry section above; its --check
  flags any control pin found on a power rail because a parked wire
  and a welded one look identical in a save snapshot.

## Traps learned the hard way

- "tool 7 = clock" is WRONG (it is the power supply); "tool 3 = LED" is WRONG (resistor); LED = 6. Misidentifying parts cost two wrong diagnoses -- verify against example circuits, which are authoritative.
- A wire's "wrong-looking" landing hole may be a deliberate pad for a part not yet plugged in; check for a hovering part (y=3.5 over the board, nil tie array) before "fixing" wires.
- Frequency complaints that match the RC math exactly are not simulation bugs: check cap values in farads first (0.002 F is enormous).
- CRUMB's 555 with FLOATING pin 4 (RESET) is dead or erratic - not high-floating like real silicon often is. Tie it to +5V. Cost two debug rounds before the pattern was clear. The general rule: CRUMB reads every undriven input as LOW -- see Simulation vs real hardware above.
- Root `<frequency>`/`<timeStep>` are solver RESOLUTION only: frequency x timeStep = 1.0 in every shipped example = the sim always runs real-time. Do not chase 'sim speed' when pulse lengths look wrong.
- DIAGNOSIS DISCIPLINE: verify every claim against the RAW file bytes before pronouncing. Two of four 'bugs' called in one session were artifacts of the analysis scripts themselves (a coordinate misread produced a retracted wrong-rail diagnosis; a dict-overwrite printed watts as ohms). Read raw, print exact fields, then conclude.
- GENERATED components must match a real block of the same toolID element-for-element: wires carry a color index (xsd:int) and gauge (xsd:float) AFTER their ties, which a template built from the resistor/LED shapes misses. The game's loader then rejects the whole file and shows an empty circuit. Clone real blocks, or diff the element skeleton against one. Cost: one blank-circuit push (fixed in 9db3645).
