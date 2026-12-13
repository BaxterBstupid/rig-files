# THE LASER'S TURN CLOCK, v0.4 (sheet 1)

**Written 2026-12-13, 1:18 PM CST (read from the clock). It serves box F2 of FIRST: "see if the laser bursts and the camera can be synced via a driver on the Jetson".**

**Where it stands: built and measured in the session only. Not a driver. Not on the Jetson. NOT PROVEN.**

---

## What it is

- One small file of time arithmetic: `l2_turn_clock_v0_4.hpp` (110 lines). It sits beside v0.3 and does not change it.
- It gives every laser parcel, and through it every shot, a time on the Jetson's clock.

## How it keeps time

- Every laser parcel carries the L2's own measure of how long that turn of the laser took.
- v0.4 **adds those measures up** into one running sum.
- It keeps **one line** from that sum to the Jetson's clock, laid through the earliest arrivals. A parcel can be delayed; it can never be early.
- It does not use the L2's stamp to keep time (that clock runs at half speed and shifts), and it does not label by arrival (that is rough).
- A motion reading has no turn measure. Its L2 stamp is carried onto the same sum through the laser parcels' own stamps.

## What was measured, on the two takes of today (still, 30 s; moving in your hands, 120 s)

- **Every parcel counted, none out of order, no label ever backward.**
- **Ready after 1.18 s.** Before that, a parcel carries its arrival time and says "not ready".
- **How well the line foretells:** the earliest arrival of each new stretch lands within 0.019 ms (rms) of the label made before that stretch was seen. Still and moving alike.
- **Labels against arrivals:** a parcel arrives a middle 0.08 ms after its label; 95 in 100 within 0.15 ms.
- **Motion readings on the same line:** they hold one steady distance from their own earliest arrivals, to 0.05 and 0.07 ms.
- **One new steady figure:** a motion reading arrives 0.70 ms sooner after its stamp than a laser parcel does. It is the same in both takes. What it is made of is not known.

## Faults planted in the real parcels, and what v0.4 did

| Planted | What it said | Labels afterwards |
|---|---|---|
| 6 parcels removed | wire loss, count kept | same as the clean run (0.001 ms) |
| 300 removed (1.4 s) | interruption, starts afresh | ready 1.18 s later, within 0.035 ms |
| 3,000 removed (13.9 s) | interruption, starts afresh | ready 1.18 s later, within 0.035 ms |
| one parcel sent twice | duplicate | nothing else changes |
| the L2 restarts | restart | ready 1.18 s later, within 0.028 ms |
| two turn measures spoiled | odd figure, twice | unchanged |
| every arrival 5 ms later | starts afresh | follows 2.98 s later |
| every arrival 5 ms earlier | starts afresh | ready 1.20 s later |

## Forecasts of mine that failed

- **A parcel before its label:** I set 0.05 ms as the most; the earliest came 0.059 ms before.
- **The 300-parcel gap:** I forecast it could be bridged. It was, but labels then stood up to 0.6 ms off for 2.2 seconds. **Mended:** gaps are bridged only up to 32 turns (0.15 s); longer ones start afresh and say so. The whole test set was run again after the mend.
- **Arrivals 5 ms later:** it follows in time, but by starting afresh, not by sliding as I forecast.

## What it is not, yet

- **No made-up L2 with tests over many seeds.** v0.3 had them, and they found its blind spots. v0.4 has none. This is owed before "proven" is even discussed.
- **Two takes only,** both today, one room.
- **Two things assumed, not known:** that a parcel's turn measure belongs to the turn its shots were fired in, and that the parcel leaves right after its last shot. Both are steady matters. Box F5 or the solver must show them.
- **A step of up to 0.1 ms** can happen when the line is re-laid (every 64 turns). v0.3 smoothed such a step; v0.4 does not yet.
- **No image of the room comes with this step.** The arithmetic changes times, and a time only shows in a picture once shots are placed in motion. That is the solver's test: the floor's thickness before and after.

## What comes next

1. The made-up L2 and the tests over many seeds (session only).
2. The reckoning of which test can show the times (session only).
3. Box F4: the laser's turns and the camera's photos on one clock line.
4. The driver that would carry this arithmetic: on a sheet first.

**This sheet is for your desktop filing. The files in `l2_turn_clock_v0_4` are for the session and for Shadow's record; nothing in them is for the Jetson yet.**
