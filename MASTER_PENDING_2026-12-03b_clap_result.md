# Pending for Master 20.13.90 — the clap's first real result (2026-12-03, after Master 89 was written)

Follows Master 20.13.89 (layer XX). Master 89 XX-14 named one command as the next action; it has now been run. This note holds what it showed. Checklist lines 1.1 and 1.2 of Master 89 XX-1.2 are done.

## 1. The short answer

On `fusioncap_125927` the photos can be put on the gyro's clock, in two stretches with one break between them.

- **The camera delivers 31.4593 photos per second.**
- **At +32.5 s the photos' clock jumps by 216 ms** (6.8 frames; nearest whole number 7). Photos were lost before the camera node there, and its frame count does not show them.
- **3,505 of 3,584 photos have a time.** The 79 around the break (photos 1023 to 1101, about 2.5 s) are left untimed on purpose.
- **Inside each stretch the short stretches agree within 4.9 ms**; matching on slower or quicker motion moves the offsets by at most 0.9 ms.
- **The node's stamps were wrong by +7.301 s at the first photo and +12.625 s at the last**, which agrees with `bag_clocks` (+7.261 and +12.596 s against the recorder, less the delivery delay of about 30 ms).
- **Normally a photo reaches the recorder 22 to 45 ms after it is taken.** Between about +28 s and +90 s photos arrived up to 1.07 s late: the camera node had fallen behind. Its queue holds 30 photos, about one second. That is when the photos were lost.

Verdict of the tool: CONSISTENT, with 1 break.

## 2. Three witnesses for the lost photos

| witness | what it reads |
|---|---|
| The motion (the clap): photo times before and after | a jump of 216 ms = 6.8 frames at +32.5 s |
| Arrival times against the frame count: 3,583 frame periods should take 113.893 s; first to last arrival took 114.098 s | 205 ms unaccounted = 6.5 frames |
| How late photos arrived | up to 1.07 s late from +28 s, the size of the node's 30-photo queue; back to normal by about +95 s |

Proven: the clock breaks there, by about 7 frames. Not proven: that it is exactly 7; that all were lost at one instant (the fit of each clock, step by step, changes over between about photo 1056 and 1090); and why the node fell behind at +28 s. My suspicion for the last: the recorder could not take the photos fast enough when they grew larger (the camera had turned to a brighter, busier part of the room: tracked points per photo rise from about 48 to over 100 at the same moment). Not checked.

## 3. What was wrong with clap v1, and what v1.1 does

**v1's run on Shadow** (12-03, `C:\rig\rs\clap_125927.txt`) said NOT CONSISTENT: parts disagreeing by 42 ms, a different frame rate preferred, and no match at all in the first two parts. It was right to refuse. Two of its assumptions were false on a real recording:

1. **One unbroken line.** v1 fitted a single offset for the whole recording. With a 216 ms break at +32.5 s, one line cannot fit both sides.
2. **Frame rate from arrival times.** v1 laid a line along the earliest arrivals. With the node running up to a second late and 7 photos missing from the count, that line is wrong (it gave 31.4296; the motion gives 31.4593; photos over time gives 31.4028).

**v1.1** (`clap.py`, md5 `a0110a8a23ac7491236b89540040b914`):

- matches the photos' turning to the gyro's in short stretches (150 steps, about 5 s, every 50 steps) all along the recording, each over a wide range of offsets;
- takes the frame period from how those offsets drift, not from arrival times;
- finds where the offsets step (a break), places each break, and leaves 40 steps either side untimed;
- fits one offset per stretch with the common period, and checks that the short stretches inside it agree and that slower and quicker motion give the same offsets;
- reports, with the true times in hand, how late each photo reached the recorder.

It was fitted here from the measurements v1 had saved (`clap_125927.npz`); the photos were not read again and the operator ran nothing more.

**`clap.json` now holds stretches**: for frame count k inside a stretch, time = `t0_s + k × period_s`. A photo in no stretch has no time.

## 4. Tests of v1.1 (synthetic recordings with known clocks; motion now made so that it never repeats)

| recording | wanted | result |
|---|---|---|
| normal handheld motion | consistent | within 0.1 ms at both ends |
| blurred frames | consistent | within 0.3 ms |
| arrivals that stall and catch up | consistent | within 0.2 ms |
| gentle turning, strong sway | consistent | within 0.2 ms |
| two depths in view | consistent | within 0.3 ms |
| one photo lost | consistent, 1 break | break found (0.98 frames); within 0.7 ms; the lost photo inside the untimed zone |
| 7 photos lost at once, then 2 more later | consistent, 2 breaks | 6.90 and 1.91 frames; within 2.2 ms; both inside their untimed zones |
| 7 photos lost one by one over a second | consistent, 1 break | 6.89 frames; within 2.5 ms; all inside the untimed zone |
| two depths, very gentle turning, strong sway | either, but never a wrong "consistent" | refused |
| no motion | refused | refused |
| gyro from another motion | refused | refused |
| gyro replaced by noise | refused | refused |

The fitted jumps read about 0.1 frame low in every break case, so the 6.8 on 125927 is consistent with 7.

## 5. The report on 125927, whole (`clap_125927_v11.txt`)

```
=== CLAP v1.1  125927 ===
(measurements read from clap_125927.npz; the photos are not opened again)
gyro: 29271 samples at 251.1 per second, 18:59:41.566 to 19:01:38.128 UTC
   zero taken from its quietest 2 s (at +114.0 s): +0.130 +0.230 +0.027 deg/s
   3584 photos read (0 could not be opened); 3527 of 3583 steps followed; points kept per step: median 57

FRAME PERIOD, from the motion (one period common to all stretches)
   31.4593 photos per second, one every 31.7871 ms; the stamps assume 30 (33.333 ms)
   (photos received / time between first and last arrival gives 31.4028; lost photos make that figure too low)

THE OFFSET ALONG THE RECORDING  (every 50 steps: a stretch of 150 steps, about 5 s, matched on its own)
   at photo   time     quick turning   photo time minus count line   match   clear by
       75   +   2.4 s     1.1 deg/s             --              0.926   0.001   (cannot tell here)
      125   +   4.0 s     1.1 deg/s             --              0.926   0.003   (cannot tell here)
      175   +   5.6 s     1.1 deg/s             --              0.920   0.012   (cannot tell here)
      225   +   7.2 s     1.1 deg/s             --              0.913   0.031   (cannot tell here)
      275   +   8.7 s     1.1 deg/s             --              0.908   0.083   (cannot tell here)
      325   +  10.3 s     1.1 deg/s             --              0.910   0.162   (cannot tell here)
      375   +  11.9 s     1.3 deg/s             --              0.915   0.335   (cannot tell here)
      425   +  13.5 s     2.1 deg/s          -243.7 ms          0.934   0.379
      475   +  15.1 s     2.3 deg/s          -243.4 ms          0.936   0.333
      525   +  16.7 s     4.0 deg/s          -244.7 ms          0.949   0.700
      575   +  18.3 s     4.7 deg/s          -245.0 ms          0.952   0.763
      625   +  19.9 s     5.5 deg/s          -245.1 ms          0.963   0.834
      675   +  21.5 s     4.7 deg/s          -245.8 ms          0.969   0.712
      726   +  23.1 s     4.1 deg/s          -246.2 ms          0.973   0.558
      776   +  24.7 s     5.6 deg/s          -245.1 ms          0.825   0.389
      826   +  26.3 s     7.0 deg/s          -246.5 ms          0.792   0.400
      886   +  28.2 s     6.8 deg/s          -246.7 ms          0.786   0.371
      936   +  29.8 s     4.9 deg/s          -248.9 ms          0.798   0.416
      986   +  31.3 s     3.4 deg/s          -250.1 ms          0.878   0.413
     1036   +  32.9 s     6.0 deg/s             --              0.337   0.170   (cannot tell here)
     1086   +  34.5 s     6.4 deg/s             --              0.214   0.071   (cannot tell here)
     1136   +  36.1 s     5.9 deg/s           -30.1 ms          0.499   0.289
     1186   +  37.7 s     3.1 deg/s           -26.8 ms          0.975   0.610
     1236   +  39.3 s     2.3 deg/s           -25.4 ms          0.963   0.486
     1286   +  40.9 s     2.2 deg/s           -28.7 ms          0.820   0.312
     1363   +  43.3 s     2.2 deg/s           -28.4 ms          0.832   0.343
     1413   +  44.9 s     2.2 deg/s           -28.9 ms          0.752   0.381
     1463   +  46.5 s     2.6 deg/s           -26.8 ms          0.887   0.621
     1513   +  48.1 s     2.4 deg/s             --              0.376   0.154   (cannot tell here)
     1563   +  49.7 s     3.7 deg/s           -30.5 ms          0.609   0.341
     1613   +  51.3 s     4.7 deg/s           -30.4 ms          0.683   0.359
     1663   +  52.9 s     6.9 deg/s           -26.5 ms          0.955   0.420
     1713   +  54.5 s     6.8 deg/s           -28.6 ms          0.927   0.455
     1763   +  56.0 s     6.5 deg/s           -28.3 ms          0.936   0.516
     1813   +  57.6 s     4.4 deg/s           -30.7 ms          0.864   0.589
     1863   +  59.2 s     3.7 deg/s           -27.4 ms          0.945   0.529
     1913   +  60.8 s     3.5 deg/s           -29.9 ms          0.957   0.524
     1963   +  62.4 s     3.7 deg/s           -29.4 ms          0.972   0.608
     2013   +  64.0 s     3.9 deg/s           -28.8 ms          0.965   0.638
     2063   +  65.6 s     3.8 deg/s           -28.3 ms          0.960   0.627
     2113   +  67.2 s     3.6 deg/s           -29.1 ms          0.949   0.582
     2163   +  68.8 s     3.2 deg/s           -29.0 ms          0.948   0.506
     2213   +  70.3 s     2.6 deg/s           -28.5 ms          0.939   0.555
     2273   +  72.3 s     2.3 deg/s           -27.8 ms          0.950   0.513
     2323   +  73.8 s     2.2 deg/s           -28.4 ms          0.956   0.613
     2373   +  75.4 s     2.4 deg/s           -28.2 ms          0.961   0.569
     2423   +  77.0 s     2.5 deg/s           -28.4 ms          0.967   0.581
     2473   +  78.6 s     2.9 deg/s           -29.6 ms          0.972   0.598
     2523   +  80.2 s     3.8 deg/s           -31.1 ms          0.981   0.582
     2575   +  81.9 s     4.5 deg/s           -31.4 ms          0.939   0.509
     2628   +  83.5 s     4.9 deg/s           -32.4 ms          0.834   0.477
     2681   +  85.2 s     4.6 deg/s           -32.3 ms          0.807   0.453
     2731   +  86.8 s     4.4 deg/s           -33.7 ms          0.835   0.461
     2781   +  88.4 s     4.6 deg/s           -29.8 ms          0.972   0.579
     2831   +  90.0 s     5.3 deg/s           -29.2 ms          0.974   0.593
     2881   +  91.6 s     5.3 deg/s           -28.8 ms          0.969   0.617
     2931   +  93.2 s     5.4 deg/s           -28.4 ms          0.958   0.710
     2981   +  94.8 s     5.0 deg/s           -28.5 ms          0.954   0.700
     3031   +  96.3 s     4.6 deg/s           -28.0 ms          0.954   0.633
     3081   +  97.9 s     3.4 deg/s           -28.9 ms          0.951   0.649
     3131   +  99.5 s     2.3 deg/s           -26.9 ms          0.942   0.644
     3181   + 101.1 s     2.0 deg/s           -25.6 ms          0.942   0.533
     3231   + 102.7 s     1.7 deg/s           -24.2 ms          0.937   0.370
     3281   + 104.3 s     1.3 deg/s             --              0.909   0.440   (cannot tell here)
     3331   + 105.9 s     1.0 deg/s             --              0.874   0.137   (cannot tell here)
     3381   + 107.5 s     0.8 deg/s             --              0.857   0.046   (cannot tell here)
     3431   + 109.1 s     0.8 deg/s             --              0.885   0.027   (cannot tell here)
     3481   + 110.7 s     0.8 deg/s             --              0.889   0.007   (cannot tell here)
   (the count line: time = last arrival + (count - last count) x period. A steady column = one unbroken clock.)

STRETCHES  (inside each, photo time = t0 + count x period)
   #   photos (count)      from       to        first photo taken at   last photo taken at    match   agree inside within
   1       0 to  1022   +   0.0 s  +  32.5 s     18:59:43.963 UTC      19:00:16.449 UTC     0.869     3.7 ms (11 checked)
   2    1102 to  3583   +  35.0 s  + 113.9 s     19:00:19.208 UTC      19:01:38.072 UTC     0.897     4.9 ms (38 checked)
   BREAK after photo 1022 (+32.5 s): the photos' clock jumps by +216.2 ms = 6.80 frames (nearest whole number 7). Photos 1023 to 1101 are not timed.

HOW LATE EACH PHOTO REACHED THE RECORDER  (arrival minus the moment it was taken; twelve equal parts)
   part   from      least     typical    most   (ms)
    1   +   0.0 s       22        31       45
    2   +   9.5 s       22        30       43
    3   +  18.9 s       23        32       45
    4   +  28.4 s       46       861     1071
    5   +  37.9 s       23       186      985
    6   +  47.4 s       27       525      998
    7   +  56.8 s       28       325      427
    8   +  66.3 s       27        37       56
    9   +  75.8 s       28        71      260
   10   +  85.3 s       26        35      189
   11   +  94.7 s       25        33       45
   12   + 104.2 s       24        31       45
   stamp minus true time: +7.301 s at the first timed photo, +12.625 s at the last

CHECK: the same stretches matched on slower and on quicker motion move their offsets by at most 0.9 ms
   all timed photos together: match 0.886; size of the turns, photos against gyro 0.883 (1 = same); 91 % of the quick turning lies in timed stretches

VERDICT: CONSISTENT, with 1 break (photos lost before the camera node)
   3505 of 3584 photos have a time. Inside every stretch the short stretches agree within 4.9 ms.
wrote clap_125927_v11.json
=== END ===
```

## 6. What follows

- **Bundler v7 (checklist 1.3) takes its photo times from the stretches**, leaves out untimed photos, and leaves out the first seconds of the solve. It is the next piece of work; mine, here.
- **The frame count in the stamps is still what the clap reads.** Leave the node's stamping alone (Master 89 XX-1.1 item 5). But the node losing photos silently is now a measured fault of the capture path, not only of the stamps.
- **For the HUD and the capture script (Phase 2):** a capture can lose photos and run a second late without any sign on screen or in the bag's counts. Something to show after a capture: photos received against photos expected from the time span, and the clap's verdict once it has been run.
- **Open:** why the node fell behind at +28 s (section 2); whether more light, by changing the photos' size, makes it better or worse; whether the recorder's settings or the node's queue should change. One read-only command would show the size of every photo over time. Not yet asked for.
- **Correction to Master 89 XX-9.1:** "It relies on the node's stamps being a clean frame count. If a photo is lost before the node, the count does not show it; the six parts then disagree and the verdict says so." v1.1 goes further: it finds the break and times both sides.

## 7. Files

| file | md5 | where |
|---|---|---|
| `clap.py` v1.1 | `a0110a8a23ac7491236b89540040b914` | project, chat, `C:\rig\rs\tools` |
| `mkclap.py` | `084711e288842501c8b4f5727e64e366` | project, chat |
| `clap_125927_v11.json`, `clap_125927_v11.txt` | — | `C:\rig\rs` (written from this session) |
| `clap_125927.json`, `.txt`, `.npz` | — | `C:\rig\rs` (v1's run by the operator; the `.npz` is the measurements v1.1 was fitted from) |
