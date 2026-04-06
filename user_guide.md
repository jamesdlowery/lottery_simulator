# Lottery Analysis & Simulation Tool — User Guide

**Version 22** | Python 3.8+ | Cross-platform (Linux, macOS, Windows)

---

## Table of Contents

1. [Overview](#overview)
2. [Requirements](#requirements)
3. [Running the Tool](#running-the-tool)
4. [Step 1 — Select a Lottery](#step-1--select-a-lottery)
5. [Step 2 — Choose an Action](#step-2--choose-an-action)
6. [Historical Analysis](#historical-analysis)
7. [Running a Simulation](#running-a-simulation)
8. [Entering Picks](#entering-picks)
9. [During the Simulation](#during-the-simulation)
10. [Save & Resume](#save--resume)
11. [End-of-Session Report](#end-of-session-report)
12. [Save File Management](#save-file-management)
13. [Data & Cache](#data--cache)
14. [Prize Tiers Reference](#prize-tiers-reference)
15. [Tips & Notes](#tips--notes)

---

## Overview

The Lottery Analysis & Simulation Tool is a command-line Python application that lets you:

- **Analyse historical draw data** for Mega Millions and Powerball, pulled live from the NY Open Data API and cached locally.
- **Simulate lottery drawings** against your own number picks and see how often they would match — from a single draw to millions of draws — without storing every draw in memory.
- **Track prize tier hits** and frequency statistics across the simulation.

The tool supports Mega Millions, Powerball, and any custom lottery configuration you define.

---

## Requirements

- Python 3.8 or later
- The `requests` library (`pip install requests`)
- Internet access (only required for the first historical data fetch or a forced update; subsequent runs use the local cache)

---

## Running the Tool

```
python3 lotto_simulator_20260405e.py
```

On Windows:

```
python lotto_simulator_20260405e.py
```

---

## Step 1 — Select a Lottery

The first prompt you see after launch:

```
Select lottery:
  (1) Mega Millions
  (2) Powerball
  (3) Custom lottery
Choice (1/2/3):
```

| Choice | What happens |
|--------|-------------|
| **1** | Loads Mega Millions settings (70 white balls, 25 gold balls, draw 5+1) |
| **2** | Loads Powerball settings (69 white balls, 26 red balls, draw 5+1) |
| **3** | Prompts you to enter your own pool sizes and draw counts |

### Custom Lottery Parameters (Choice 3)

```
White pool (1-99):        ← total white balls in the drum
Red pool (1-50):          ← total bonus/power balls in the drum
White draw count (≤N):    ← how many white balls are drawn
Red draw count (≤N):      ← how many bonus balls are drawn (usually 1)
```

If your custom parameters happen to match Mega Millions or Powerball exactly, the tool will recognise this and enable historical data for that game.

---

## Step 2 — Choose an Action

After selecting a lottery, the action menu appears:

```
Options:
  1. Historical analysis (Mega Millions) – from API/cache
  2. Simulate drawings (non-blocking, conditional output)
  3. Force update historical data from API
Choose (1, 2, or 3):
```

Option 3 only appears for Mega Millions and Powerball (which have known API endpoints). For a custom lottery only option 2 is available.

---

## Historical Analysis

**Action 1** loads draw history and displays frequency statistics.

On first use the tool fetches data from the NY Open Data API and saves it to a local cache file in the `lottery_cache/` folder. Subsequent runs load from cache instantly.

### What is displayed

- **Most common white balls overall** — top 10 by frequency
- **Most common ball per position** — position 1 (smallest) through 5 (largest), top 5 each
- **Most common bonus/power balls** — top 10
- **Hot white balls** — most frequently drawn
- **Cold white balls** — least frequently drawn
- **Hot/cold bonus balls**
- **Theoretical odds for every prize tier**

---

## Running a Simulation

**Action 2** runs a continuous simulation loop, drawing random numbers at whatever speed you set. Output is shown only when one of your picks achieves a noteworthy match, keeping the screen readable.

### Output is shown when:

- 2 or more white balls match, **or**
- The bonus ball matches

This filters out the large majority of non-event draws while surfacing every prize-eligible result.

---

## Entering Picks

Before the simulation starts you will be prompted to enter your picks.

```
Enter your picks (multiple allowed):
  'u' user pick, 'q' quick pick, 'd' done/start:
```

| Key | Action |
|-----|--------|
| `u` | Enter your own numbers manually |
| `q` | Generate a random quick pick |
| `d` | Finish entering picks and start the simulation |

You can enter as many picks as you like — the simulation checks every pick against every draw.

### Manual entry example (Mega Millions)

```
  'u' user pick, 'q' quick pick, 'd' done/start: u
    5 white (space sep): 7 14 28 42 66
    Red: 11
    Added: White [7, 14, 28, 42, 66], Red 11
```

White numbers are automatically sorted after entry. The tool validates your numbers against the pool sizes and rejects invalid entries.

### Speed setting

After picking, you are asked for the delay between draws:

```
Enter delay between draws in seconds (0 = fastest, default 0.015):
```

- `0` — as fast as your CPU allows (millions of draws per minute)
- `0.015` — roughly 65 draws per second (default)
- Any value — e.g. `1.0` for one draw per second, useful for watching results scroll

---

## During the Simulation

```
Running...

Draw 84213: White [7, 21, 28, 42, 66], Red 5
Pick 1: 3 white, 0 red (Prize: $10)

Draw 201847: White [3, 14, 28, 42, 66], Red 11
Pick 1: 4 white, 1 red (Prize: $200)
```

### Keyboard controls

| Key | Action |
|-----|--------|
| `q` | Stop the simulation |
| `s` | Save current state and continue |
| `r` | Reload a previously saved state and resume |

> **Windows note:** ANSI cursor positioning is not used on Windows. Output formatting is slightly different but fully functional.

---

## Save & Resume

Pressing `s` during a simulation saves the current state — your picks, draw count, and all accumulated statistics — to a timestamped JSON file in the current directory (e.g. `lotto_sim_save_20260405143022.json`).

When you quit (`q`) you will also be offered a final save prompt:

```
Save before quitting? (y/n):
```

### Resuming a saved session

The next time you run the simulation, if save files are found:

```
Save files found. (l)oad & resume, (d)elete all saves, or (n)ew game?
```

| Key | Action |
|-----|--------|
| `l` | List available saves and choose one to resume |
| `d` | Delete all save files (with confirmation per file) |
| `n` | Start fresh (save files are left on disk) |

When loading, you can press Enter to load the most recent save, or type a specific filename.

> **Compatibility:** If you have save files from an older version of the tool (which stored raw draw lists), they are automatically detected and converted to the new counter format on load.

---

## End-of-Session Report

When the simulation ends, a full statistical report is printed covering all draws completed in the session:

- Most common white and bonus balls
- Frequency by ball position
- Hot and cold balls
- Theoretical prize odds
- **Tier hit counts** — how many times each prize tier was hit across all picks and all draws

Example tier hit summary:

```
Tier Hit Counts in Simulation:
  5+1 (Grand Prize): 0 times
  5+0 ($1,000,000): 0 times
  4+1 ($10,000): 1 times
  4+0 ($500): 3 times
  3+1 ($200): 12 times
  3+0 ($10): 47 times
  2+1 ($10): 89 times
  1+1 ($4): 312 times
  0+1 ($2): 401 times
```

---

## Save File Management

Save files are named `lotto_sim_save_YYYYMMDDHHMMSS.json` and are stored in the directory from which you run the script. They grow negligibly in size (a few kilobytes each) because only counters are stored, not individual draw results.

To delete old saves, either:
- Choose `d` at the resume prompt when starting a new simulation, or
- Delete the `.json` files manually

---

## Data & Cache

Historical draw data is cached in the `lottery_cache/` folder:

| File | Contents |
|------|----------|
| `lottery_cache/mega_millions_historical.json` | Cached Mega Millions draw history |
| `lottery_cache/powerball_historical.json` | Cached Powerball draw history |

To refresh the data from the API, choose **Action 3** ("Force update historical data from API") from the action menu. This re-fetches all available draws and overwrites the cache.

If the API is unavailable, the tool falls back to built-in reference statistics. If a network error occurs mid-fetch, any pages already downloaded are saved rather than discarded.

---

## Prize Tiers Reference

### Mega Millions

| Match | Prize |
|-------|-------|
| 5 white + Mega Ball | Grand Prize (jackpot) |
| 5 white | $1,000,000 |
| 4 white + Mega Ball | $10,000 |
| 4 white | $500 |
| 3 white + Mega Ball | $200 |
| 3 white | $10 |
| 2 white + Mega Ball | $10 |
| 1 white + Mega Ball | $4 |
| Mega Ball only | $2 |

### Powerball

| Match | Prize |
|-------|-------|
| 5 white + Powerball | Grand Prize (jackpot) |
| 5 white | $1,000,000 |
| 4 white + Powerball | $50,000 |
| 4 white | $100 |
| 3 white + Powerball | $100 |
| 3 white | $7 |
| 2 white + Powerball | $7 |
| 1 white + Powerball | $4 |
| Powerball only | $4 |

---

## Tips & Notes

- **Memory usage is flat.** The simulation accumulates frequency counters rather than storing every draw result. You can run at `delay=0` indefinitely without RAM growth.
- **Multiple picks multiply your chances of seeing output.** Running 10 picks simultaneously is far more interesting than one.
- **Quick picks are truly random.** They use Python's `random.sample` seeded from the OS entropy source.
- **Historical data is read-only during simulation.** The cached files are not touched once the simulation starts.
- **The tool is for entertainment and analysis only.** Past draw frequencies do not predict future results — all lottery draws are independent random events.
