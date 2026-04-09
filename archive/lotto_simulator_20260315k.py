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

# (FALLBACK_LOTTERIES, PRIZE_TIERS, SOCRATA_ENDPOINTS, CACHE_DIR, get_cache_file, fetch_historical_data, load_cached_data, compute_stats_from_draws, find_lottery, get_prize_tier, get_tier_label, calculate_tier_odds, print_analysis, generate_quick_pick, get_timestamped_filename, save_state, list_save_files, load_state remain unchanged from v10)

def is_key_pressed():
    if platform.system() == 'Windows':
        import msvcrt
        if msvcrt.kbhit():
            return msvcrt.getch().decode('utf-8', errors='ignore').lower()
        return None
    else:
        if select.select([sys.stdin], [], [], 0)[0]:
            return sys.stdin.read(1).lower()
        return None

def set_raw_mode(enable=True):
    if platform.system() != 'Windows':
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        if enable:
            tty.setraw(fd)
        else:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        return old_settings if enable else None

def simulate_draws(white_pool, draw_white, red_pool, draw_red, lottery_name=None):
    picks = []
    sim_draws = []
    draw_num = 0
    old_term_settings = None
    tier_counter = collections.Counter()

    # Resume logic unchanged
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
                print(f"\nDraw {draw_num}: White {white_draw}, Red {red_draw}", flush=True)
                for pick_i, w_m, r_m in matching_picks:
                    prize = get_prize_tier(w_m, r_m, lottery_name) if lottery_name else "N/A"
                    print(f"Pick {pick_i}: {w_m} white, {1 if r_m else 0} red" + (f" (Prize: {prize})" if prize else ""), flush=True)
                print("", flush=True)

            key = is_key_pressed()
            if key:
                if key == 'q':
                    # Immediately stop loop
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

            time.sleep(0.02)

        # ────────────────────────────────────────────────
        # Quit handling – now AFTER the loop, terminal is normal
        # ────────────────────────────────────────────────
        set_raw_mode(enable=False)
        time.sleep(0.1)  # Give terminal time to stabilize

        print("\n'q' pressed – simulation stopped.")
        save_resp = input("Save before quitting? (y/n): ").lower().strip()
        if save_resp in ('y', 'yes'):
            save_state(picks, sim_draws, draw_num)
            print("State saved.")
        else:
            print("No save performed.")

    except KeyboardInterrupt:
        print("\nCtrl+C - Aborting simulation.")
    finally:
        if old_term_settings is not None:
            set_raw_mode(enable=False)

    print(f"\nSimulation ended after {draw_num} draws.")

    if sim_draws:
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

# Main program remains unchanged from v10

print("Lottery Analysis & Simulation Tool (v11 – Fixed quit handling)")
# ... (rest of main input and option selection code is identical)
