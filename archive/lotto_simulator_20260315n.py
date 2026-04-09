#!/usr/bin/env python3
import random
import sys
import collections
import time
import pickle
import os
import glob
import datetime
import json
import requests
import platform
import select
import termios
import tty
import math

# [All previous constants, FALLBACK_LOTTERIES, PRIZE_TIERS, SOCRATA_ENDPOINTS, CACHE_DIR etc. remain unchanged]

def simulate_draws(white_pool, draw_white, red_pool, draw_red, lottery_name=None):
    picks = []
    sim_draws = []
    draw_num = 0
    old_term_settings = None
    tier_counter = collections.Counter()

    # Resume / pick entry logic unchanged (using normal print/input)

    files = list_save_files()
    if files:
        resp = input("Save files found. Load and resume? (y/n): ").lower().strip()
        if resp == 'y':
            picks, sim_draws, draw_num = load_state()
            if picks is None:
                picks, sim_draws, draw_num = [], [], 0

    if not picks:
        print("\nEnter your picks (multiple allowed):")
        while True:
            choice = input("  'u' user pick, 'q' quick pick, 'd' done/start: ").lower().strip()
            if choice == 'd':
                break
            if choice == 'q':
                pick = generate_quick_pick(white_pool, draw_white, red_pool, draw_red)
                print(f"    Quick pick: White {pick[0]}, Red {pick[1]}")
                picks.append(pick)
                continue
            try:
                white_str = input(f"    {draw_white} white (space sep): ").strip()
                white = sorted([int(n) for n in white_str.split()])
                red = int(input(f"    Red: ").strip())
                if len(white) != draw_white or len(set(white)) != draw_white or any(n < 1 or n > white_pool for n in white) or red < 1 or red > red_pool:
                    print("    Invalid.")
                    continue
                print(f"    Added: White {white}, Red {red}")
                picks.append((white, red))
            except:
                print("    Error.")
    
    if not picks:
        print("No picks. Exiting.")
        return
    
    print(f"\nRunning continuous simulation ({len(picks)} pick(s)).")
    print("Output shown ONLY when ≥2 white matches OR ≥1 red match on any pick.")
    print("Press 'q' to quit, 's' to save & continue, 'r' to reload & resume.")
    print("Running... (use Ctrl+C to force stop if needed)\n")
    
    try:
        old_term_settings = set_raw_mode(enable=True)
        
        running = True
        while running:
            draw_num += 1
            white_draw = sorted(random.sample(range(1, white_pool + 1), draw_white))
            red_draw = random.randint(1, red_pool)
            sim_draws.append((white_draw, red_draw))
            
            matching_picks = []
            for i, (p_white, p_red) in enumerate(picks, 1):
                w_matches = len(set(p_white) & set(white_draw))
                r_match = (p_red == red_draw)
                if w_matches >= 2 or r_match:
                    matching_picks.append((i, w_matches, r_match))
                    tier_label = get_tier_label(w_matches, r_match)
                    tier_counter[tier_label] += 1
            
            if matching_picks:
                # Temporarily disable raw mode for clean output
                set_raw_mode(enable=False)
                time.sleep(0.05)  # brief settle time
                
                sys.stdout.write(f"\r\nDraw {draw_num}: White {white_draw}, Red {red_draw}\n")
                for pick_i, w_m, r_m in matching_picks:
                    prize = get_prize_tier(w_m, r_m, lottery_name) if lottery_name else "N/A"
                    line = f"Pick {pick_i}: {w_m} white, {1 if r_m else 0} red"
                    if prize:
                        line += f" (Prize: {prize})"
                    sys.stdout.write(f"{line}\n")
                sys.stdout.write("\n")  # blank line separator
                sys.stdout.flush()
                
                # Re-enable raw mode
                set_raw_mode(enable=True)
            
            key = is_key_pressed()
            if key:
                if key == 'q':
                    running = False
                elif key == 's':
                    set_raw_mode(enable=False)
                    print("\n's' pressed - Saving...")
                    save_state(picks, sim_draws, draw_num)
                    set_raw_mode(enable=True)
                elif key == 'r':
                    set_raw_mode(enable=False)
                    print("\n'r' pressed - Reloading...")
                    picks_new, sim_draws_new, draw_num_new = load_state()
                    if picks_new is not None:
                        picks = picks_new
                        sim_draws = sim_draws_new
                        draw_num = draw_num_new
                        print("Resumed from save.")
                    set_raw_mode(enable=True)
            
            time.sleep(0.015)
        
        # Quit prompt (after loop, raw mode already off from last key or finally block)
        time.sleep(0.1)
        print("\n'q' pressed – simulation stopped.")
        save_resp = input("Save before quitting? (y/n): ").lower().strip()
        if save_resp in ('y', 'yes'):
            save_state(picks, sim_draws, draw_num)
            print("State saved.")
        else:
            print("No save performed.")
    
    except KeyboardInterrupt:
        print("\nCtrl+C - Aborting simulation.")
    except Exception as e:
        print(f"Unexpected error in simulation: {e}")
    finally:
        if old_term_settings is not None:
            set_raw_mode(enable=False)
    
    print(f"\nSimulation ended after {draw_num} draws.")
    
    if sim_draws:
        # [stats computation and print_analysis unchanged]
        white_all = [num for draw in sim_draws for num in draw[0]]
        red_all = [draw[1] for draw in sim_draws]
        white_counter = collections.Counter(white_all)
        red_counter = collections.Counter(red_all)
        
        position_counters = [collections.Counter() for _ in range(draw_white)]
        for white_draw, _ in sim_draws:
            for pos, num in enumerate(white_draw):
                position_counters[pos][num] += 1
        
        sim_info = {
            'total_draws': draw_num,
            'common_white': white_counter.most_common(10),
            'position_common': [counter.most_common(5) for counter in position_counters],
            'common_red': red_counter.most_common(10),
            'hot_white': white_counter.most_common(10),
            'cold_white': list(reversed(white_counter.most_common()[-5:])) if white_counter else [],
            'hot_red': red_counter.most_common(5),
            'cold_red': list(reversed(red_counter.most_common()[-5:])) if red_counter else []
        }
        print_analysis("Simulated Lottery", sim_info, white_pool, red_pool, draw_white,
                       simulated=True, sim_draws=sim_draws, lottery_name=lottery_name, tier_counter=tier_counter)

# Main program (unchanged from v12)
print("Lottery Analysis & Simulation Tool (v13 – Fixed output indentation)")
try:
    white_pool = int(input("White pool (1-99): "))
    red_pool = int(input("Red pool (1-50): "))
    draw_white = int(input(f"White draw count (≤{white_pool}): "))
    draw_red = int(input(f"Red draw count (≤{red_pool}): "))

    if not (1 <= white_pool <= 99 and 1 <= red_pool <= 50 and 1 <= draw_white <= white_pool and 1 <= draw_red <= red_pool):
        print("Invalid parameters.")
        sys.exit(1)

    lottery_name = find_lottery(white_pool, red_pool, draw_white, draw_red)
    has_historical = lottery_name in SOCRATA_ENDPOINTS

    print("\nOptions:")
    if has_historical:
        print(f"1. Historical analysis ({lottery_name}) – from API/cache")
    else:
        print("1. (No historical data available)")
    print("2. Simulate drawings (non-blocking, conditional output)")
    if has_historical:
        print("3. Force update historical data from API")
    choice = input("Choose (1, 2, or 3): ").strip()

    if choice == '3' and has_historical:
        draws, err = fetch_historical_data(lottery_name)
        if err:
            print(f"Update failed: {err}")
        else:
            print("Update complete.")
    elif choice == '1' and has_historical:
        draws = load_cached_data(lottery_name)
        if not draws:
            print("No cache found – fetching fresh data...")
            draws, err = fetch_historical_data(lottery_name)
            if err or not draws:
                print(f"Fetch failed: {err or 'No data'} – falling back to static stats.")
                info = FALLBACK_LOTTERIES.get(lottery_name)
            else:
                info = compute_stats_from_draws(draws, draw_white=draw_white)
        else:
            info = compute_stats_from_draws(draws, draw_white=draw_white)
        
        if info:
            print_analysis(lottery_name, info, white_pool, red_pool, draw_white, lottery_name=lottery_name)
        else:
            print("No data available.")
    elif choice == '2':
        simulate_draws(white_pool, draw_white, red_pool, draw_red, lottery_name=lottery_name)
    else:
        print("Invalid choice or no historical data available.")

    print("\nSession complete.")
except Exception as e:
    print(f"Critical error in main program: {type(e).__name__}: {e}")
    sys.exit(1)
