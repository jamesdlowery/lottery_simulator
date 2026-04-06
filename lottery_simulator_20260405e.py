#!/usr/bin/env python3
import random
import sys
import collections
import time
import os
import glob
import datetime
import json
import requests
import platform
import math

# ────────────────────────────────────────────────
# Constants
# ────────────────────────────────────────────────
FALLBACK_LOTTERIES = {
    'Powerball': {
        'white_pool': 69, 'red_pool': 26, 'draw_white': 5, 'draw_red': 1,
        'total_draws': 1328,
        'common_white': [(61, 119), (21, 117), (23, 116), (28, 116), (33, 114),
                         (27, 113), (32, 113), (64, 113), (69, 112), (62, 110)],
        'common_red': [(4, 64), (21, 63), (14, 61), (24, 61), (18, 59),
                       (5, 56), (20, 56), (25, 56), (9, 55), (1, 54)],
        'position_common': [
            [(8, 55), (9, 54), (10, 53), (7, 52), (11, 51)],
            [(12, 52), (13, 51), (15, 50), (14, 49), (16, 48)],
            [(23, 50), (24, 49), (27, 48), (28, 47), (25, 46)],
            [(42, 48), (45, 47), (47, 46), (40, 45), (43, 44)],
            [(69, 58), (68, 56), (67, 55), (66, 54), (65, 53)]
        ],
        'hot_white': [(61, 119), (21, 117), (23, 116), (28, 116), (33, 114),
                      (27, 113), (32, 113), (64, 113), (69, 112), (62, 110)],
        'cold_white': [(13, 70), (26, 78), (46, 80), (65, 83), (49, 85)],
        'hot_red': [(4, 64), (21, 63), (14, 61), (24, 61), (18, 59)],
        'cold_red': [(16, 40), (15, 42), (12, 45), (17, 46), (23, 48)]
    },
    'Mega Millions': {
        'white_pool': 70, 'red_pool': 25, 'draw_white': 5, 'draw_red': 1,
        'total_draws': 900,
        'common_white': [(18, 13), (10, 12), (40, 14), (42, 14), (6, 11),
                         (11, 11), (17, 10), (24, 10), (27, 10), (49, 12)],
        'common_red': [(24, 7), (1, 7), (7, 6), (9, 6), (16, 6),
                       (11, 5), (22, 5), (4, 5), (18, 5), (13, 5)],
        'position_common': [
            [(3, 48), (4, 47), (2, 46), (5, 45), (1, 44)],
            [(10, 46), (11, 45), (9, 44), (12, 43), (13, 42)],
            [(20, 44), (22, 43), (17, 42), (25, 41), (24, 40)],
            [(45, 42), (46, 41), (42, 40), (47, 39), (40, 38)],
            [(70, 48), (69, 47), (68, 46), (67, 45), (66, 44)]
        ],
        'hot_white': [(18, 13), (10, 12), (40, 14), (42, 14), (6, 11),
                      (11, 11), (17, 10), (24, 10), (27, 10), (49, 12)],
        'cold_white': [(51, 2), (61, 3), (1, 3), (3, 3), (5, 3)],
        'hot_red': [(24, 7), (1, 7), (7, 6), (9, 6), (16, 6)],
        'cold_red': [(15, 2), (4, 3), (25, 3), (2, 3), (5, 3)]
    }
}

PRIZE_TIERS = {
    'Powerball': [
        (5, True, 'Grand Prize'), (5, False, '$1,000,000'),
        (4, True, '$50,000'), (4, False, '$100'),
        (3, True, '$100'), (3, False, '$7'),
        (2, True, '$7'), (1, True, '$4'), (0, True, '$4')
    ],
    'Mega Millions': [
        (5, True, 'Grand Prize'), (5, False, '$1,000,000'),
        (4, True, '$10,000'), (4, False, '$500'),
        (3, True, '$200'), (3, False, '$10'),
        (2, True, '$10'), (1, True, '$4'), (0, True, '$2')
    ]
}

SOCRATA_ENDPOINTS = {
    'Powerball': 'https://data.ny.gov/resource/d6yy-54nr.json',
    'Mega Millions': 'https://data.ny.gov/resource/5xaw-6ayf.json'
}

CACHE_DIR = "lottery_cache"
os.makedirs(CACHE_DIR, exist_ok=True)

# ────────────────────────────────────────────────
# Helper Functions
# ────────────────────────────────────────────────

def get_cache_file(name):
    return os.path.join(CACHE_DIR, f"{name.lower().replace(' ', '_')}_historical.json")

def fetch_historical_data(lottery_name, limit=50000, offset=0, max_pages=10):
    url = SOCRATA_ENDPOINTS.get(lottery_name)
    if not url:
        return None, "No endpoint"
    cache_file = get_cache_file(lottery_name)
    draws = []
    current_offset = offset
    page = 0
    print(f"Fetching {lottery_name} data...")
    while page < max_pages:
        params = {'$limit': limit, '$offset': current_offset, '$order': 'draw_date DESC'}
        try:
            resp = requests.get(url, params=params, timeout=15)
            resp.raise_for_status()
            page_data = resp.json()
            if not page_data:
                break
            for row in page_data:
                nums = [int(n) for n in row.get('winning_numbers', '').split()]
                if len(nums) != 6:
                    continue
                white = sorted(nums[:5])
                red = nums[5]
                draws.append({'date': row.get('draw_date'), 'white': white, 'red': red})
            current_offset += len(page_data)
            page += 1
        except Exception as e:
            print(f"API error on page {page + 1}: {e}")
            if draws:
                print(f"Partial fetch: keeping {len(draws)} draws retrieved so far.")
            else:
                return None, str(e)
            break
    if draws:
        with open(cache_file, 'w') as f:
            json.dump({'draws': draws, 'last_update': datetime.datetime.now(datetime.timezone.utc).isoformat()}, f)
        print(f"Saved {len(draws)} draws.")
    return draws, None

def load_cached_data(lottery_name):
    cache_file = get_cache_file(lottery_name)
    if os.path.exists(cache_file):
        try:
            with open(cache_file) as f:
                data = json.load(f)
            return data['draws']
        except Exception as e:
            print(f"Cache load error for {lottery_name}: {e}")
    return None

def compute_stats_from_draws(draws, draw_white=5):
    if not draws:
        return None
    white_all = [num for d in draws for num in d['white']]
    red_all = [d['red'] for d in draws]
    white_counter = collections.Counter(white_all)
    red_counter = collections.Counter(red_all)
    position_counters = [collections.Counter() for _ in range(draw_white)]
    for d in draws:
        for pos, num in enumerate(d['white']):
            position_counters[pos][num] += 1
    return {
        'total_draws': len(draws),
        'common_white': white_counter.most_common(10),
        'common_red': red_counter.most_common(10),
        'position_common': [c.most_common(5) for c in position_counters],
        'hot_white': white_counter.most_common(10),
        'cold_white': list(reversed(white_counter.most_common()[-5:])) if white_counter else [],
        'hot_red': red_counter.most_common(5),
        'cold_red': list(reversed(red_counter.most_common()[-5:])) if red_counter else []
    }

def find_lottery(white_pool, red_pool, draw_white, draw_red):
    for name, info in FALLBACK_LOTTERIES.items():
        if (info['white_pool'] == white_pool and info['red_pool'] == red_pool and
            info['draw_white'] == draw_white and info['draw_red'] == draw_red):
            return name
    return None

def get_prize_tier(w_match, r_match, lottery_name):
    tiers = PRIZE_TIERS.get(lottery_name, [])
    for tw, tr, prize in tiers:
        if w_match == tw and bool(r_match) == tr:
            return prize
    return None

def get_tier_label(w_match, r_match):
    return f"{w_match}+{'1' if r_match else '0'}"

def calculate_tier_odds(white_pool, draw_white, red_pool, w_match, r_match):
    if w_match > draw_white or w_match < 0:
        return "Impossible"
    ways_white = math.comb(draw_white, w_match) * math.comb(white_pool - draw_white, draw_white - w_match)
    ways_red = 1 if r_match else (red_pool - 1 if red_pool > 1 else 0)
    total_ways = math.comb(white_pool, draw_white) * red_pool
    if ways_white == 0 or ways_red == 0:
        return "Impossible"
    odds = total_ways / (ways_white * ways_red)
    return f"1 in {odds:,.0f}"

def print_analysis(name, info, white_pool, red_pool, draw_white, simulated=False, sim_draws=None, lottery_name=None, tier_counter=None):
    prefix = "Simulated" if simulated else "Historical"
    draws_count = info.get('total_draws', len(sim_draws) if sim_draws else 0)
    print(f"\n{prefix} Analysis for {name} ({draws_count} draws):")
    print("Most common white balls overall:")
    for num, count in info['common_white'][:10]:
        print(f"  {num}: {count}")
    for pos in range(len(info['position_common'])):
        pos_name = ["1st (smallest)", "2nd", "3rd", "4th", "5th (largest)"][pos]
        print(f"Most common in {pos_name} position:")
        nums_str = ', '.join(str(num) for num, _ in info['position_common'][pos])
        print(f"  {nums_str}")
    print("Most common red ball overall:")
    for num, count in info['common_red'][:10]:
        print(f"  {num}: {count}")
    print("\nHot white balls:")
    for num, count in info['hot_white'][:10]:
        print(f"  {num}: {count}")
    print("Cold white balls:")
    for num, count in info['cold_white'][:5]:
        print(f"  {num}: {count}")
    print("Hot red balls:")
    for num, count in info['hot_red'][:5]:
        print(f"  {num}: {count}")
    print("Cold red balls:")
    for num, count in info['cold_red'][:5]:
        print(f"  {num}: {count}")
    print("\nTheoretical Odds for Prize Tiers:")
    tiers = PRIZE_TIERS.get(lottery_name, [])
    if tiers:
        for w, r, prize in sorted(tiers, key=lambda x: (-x[0], -x[1])):
            odds = calculate_tier_odds(white_pool, draw_white, red_pool, w, r)
            print(f"  {get_tier_label(w, r)} ({prize}): {odds}")
    if simulated and tier_counter:
        print("\nTier Hit Counts in Simulation:")
        if isinstance(tier_counter, collections.Counter):
            for tier, count in sorted(tier_counter.items(), key=lambda x: -int(x[0].split('+')[0])):
                prize = next((p for w,r,p in tiers if get_tier_label(w,r) == tier), "N/A")
                print(f"  {tier} ({prize}): {count} times")

def generate_quick_pick(white_pool, draw_white, red_pool, draw_red):
    white = sorted(random.sample(range(1, white_pool + 1), draw_white))
    red = random.randint(1, red_pool)
    return white, red

def get_timestamped_filename():
    dtg = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d%H%M%S')
    return f"lotto_sim_save_{dtg}.json"

def save_state(picks, draw_num, white_counter, red_counter, position_counters, tier_counter):
    filename = get_timestamped_filename()
    state = {
        'picks': picks,
        'draw_num': draw_num,
        'white_counter': dict(white_counter),
        'red_counter': dict(red_counter),
        'position_counters': [dict(c) for c in position_counters],
        'tier_counter': dict(tier_counter),
    }
    try:
        with open(filename, 'w') as f:
            json.dump(state, f)
        print(f"State saved to: {filename} ({draw_num} draws)")
        return filename
    except Exception as e:
        print(f"Save failed: {e}")
        return None

def list_save_files():
    return sorted(glob.glob("lotto_sim_save_*.json"), reverse=True)

def load_state(draw_white):
    files = list_save_files()
    if not files:
        print("No save files found.")
        return None, 0, None, None, None, None
    print("\nAvailable saves (newest first):")
    for i, f in enumerate(files[:5], 1):
        print(f"  {i}. {f}")
    filename = input("\nEnter filename (or Enter for newest): ").strip()
    if not filename and files:
        filename = files[0]
    elif not filename:
        return None, 0, None, None, None, None
    if not os.path.exists(filename):
        print(f"File not found: {filename}")
        return None, 0, None, None, None, None
    try:
        with open(filename) as f:
            state = json.load(f)
        # Support old-format saves (sim_draws list) gracefully
        if 'sim_draws' in state:
            print(f"Loaded legacy save: {filename} – rebuilding counters from draws.")
            sim_draws = state['sim_draws']
            draw_num = state['draw_num']
            white_counter = collections.Counter(n for draw in sim_draws for n in draw[0])
            red_counter   = collections.Counter(draw[1] for draw in sim_draws)
            position_counters = [collections.Counter() for _ in range(draw_white)]
            for draw in sim_draws:
                for pos, num in enumerate(draw[0]):
                    position_counters[pos][num] += 1
            tier_counter = collections.Counter()
        else:
            draw_num          = state['draw_num']
            white_counter     = collections.Counter({int(k): v for k, v in state['white_counter'].items()})
            red_counter       = collections.Counter({int(k): v for k, v in state['red_counter'].items()})
            position_counters = [collections.Counter({int(k): v for k, v in c.items()})
                                 for c in state['position_counters']]
            tier_counter      = collections.Counter(state['tier_counter'])
        print(f"Loaded: {filename} ({draw_num} draws)")
        return state['picks'], draw_num, white_counter, red_counter, position_counters, tier_counter
    except Exception as e:
        print(f"Load failed: {e}")
        return None, 0, None, None, None, None

def is_key_pressed():
    if platform.system() == 'Windows':
        import msvcrt
        if msvcrt.kbhit():
            return msvcrt.getch().decode('utf-8', errors='ignore').lower()
        return None
    else:
        import select
        if select.select([sys.stdin], [], [], 0)[0]:
            return sys.stdin.read(1).lower()
        return None

def set_raw_mode(enable=True, old_settings=None):
    if platform.system() == 'Windows':
        return None
    import termios, tty
    fd = sys.stdin.fileno()
    if enable:
        old = termios.tcgetattr(fd)
        tty.setraw(fd)
        return old
    else:
        if old_settings is not None:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        return None

def simulate_draws(white_pool, draw_white, red_pool, draw_red, lottery_name=None):
    picks        = []
    draw_num     = 0
    old_term_settings = None
    tier_counter      = collections.Counter()
    white_counter     = collections.Counter()
    red_counter       = collections.Counter()
    position_counters = [collections.Counter() for _ in range(draw_white)]

    # ── Resume or clean up saves ─────────────────────────────────────────────
    files = list_save_files()
    if files:
        try:
            resp = input("Save files found. (l)oad & resume, (d)elete all saves, or (n)ew game? ").lower().strip()
            if resp == 'l':
                (picks, draw_num,
                 white_counter, red_counter,
                 position_counters, tier_counter) = load_state(draw_white)
                if picks is None:
                    picks, draw_num = [], 0
                    white_counter, red_counter = collections.Counter(), collections.Counter()
                    position_counters = [collections.Counter() for _ in range(draw_white)]
                    tier_counter = collections.Counter()
            elif resp == 'd':
                for f in files:
                    try:
                        os.remove(f)
                    except Exception as e:
                        print(f"  Could not delete {f}: {e}")
                print(f"Deleted {len(files)} save file(s).")
        except Exception as e:
            print(f"Resume prompt error: {e}")

    # ── Pick entry ───────────────────────────────────────────────────────────
    if not picks:
        print("\nEnter your picks (multiple allowed):")
        while True:
            try:
                choice = input("  'u' user pick, 'q' quick pick, 'd' done/start: ").lower().strip()
                if choice == 'd':
                    break
                elif choice == 'q':
                    pick = generate_quick_pick(white_pool, draw_white, red_pool, draw_red)
                    print(f"    Quick pick: White {pick[0]}, Red {pick[1]}")
                    picks.append(pick)
                elif choice == 'u':
                    white_str = input(f"    {draw_white} white (space sep): ").strip()
                    white = sorted([int(n) for n in white_str.split()])
                    red = int(input(f"    Red: ").strip())
                    if (len(white) != draw_white or len(set(white)) != draw_white
                            or any(n < 1 or n > white_pool for n in white)
                            or red < 1 or red > red_pool):
                        print("    Invalid.")
                        continue
                    print(f"    Added: White {white}, Red {red}")
                    picks.append((white, red))
                else:
                    print("    Unrecognized input. Enter 'u', 'q', or 'd'.")
            except Exception as e:
                print(f"Pick entry error: {e}")
                continue

    if not picks:
        print("No picks. Exiting.")
        return

    try:
        delay = float(input("\nEnter delay between draws in seconds (0 = fastest, default 0.015): ") or 0.015)
    except Exception:
        delay = 0.015

    is_windows = platform.system() == 'Windows'
    print(f"\nSimulation starting... ({len(picks)} pick(s), delay={delay:.3f}s)")
    if is_windows:
        print("Note: running on Windows – ANSI cursor codes are not used.")
    print("Output shown ONLY when ≥2 white matches OR ≥1 red match on any pick.")
    print("Press 'q' to quit, 's' to save & continue, 'r' to reload & resume.")
    print("Running...\n")

    # ── Main simulation loop ─────────────────────────────────────────────────
    try:
        old_term_settings = set_raw_mode(enable=True)

        running = True
        while running:
            draw_num += 1
            white_draw = sorted(random.sample(range(1, white_pool + 1), draw_white))
            red_draw   = random.randint(1, red_pool)

            # Accumulate stats incrementally — no list needed
            white_counter.update(white_draw)
            red_counter[red_draw] += 1
            for pos, num in enumerate(white_draw):
                position_counters[pos][num] += 1

            matching_picks = []
            for i, (p_white, p_red) in enumerate(picks, 1):
                w_matches = len(set(p_white) & set(white_draw))
                r_match   = (p_red == red_draw)
                if w_matches >= 2 or r_match:
                    matching_picks.append((i, w_matches, r_match))
                    tier_counter[get_tier_label(w_matches, r_match)] += 1

            if matching_picks:
                set_raw_mode(enable=False, old_settings=old_term_settings)
                time.sleep(0.05)
                if not is_windows:
                    sys.stdout.write("\r\x1b[1G\n")
                else:
                    sys.stdout.write("\n")
                sys.stdout.write(f"Draw {draw_num}: White {white_draw}, Red {red_draw}\n")
                for pick_i, w_m, r_m in matching_picks:
                    prize = get_prize_tier(w_m, r_m, lottery_name) if lottery_name else "N/A"
                    line  = f"Pick {pick_i}: {w_m} white, {1 if r_m else 0} red"
                    if prize:
                        line += f" (Prize: {prize})"
                    sys.stdout.write(f"{line}\n")
                sys.stdout.write("\n")
                sys.stdout.flush()
                set_raw_mode(enable=True, old_settings=old_term_settings)

            key = is_key_pressed()
            if key:
                if key == 'q':
                    running = False
                elif key == 's':
                    set_raw_mode(enable=False, old_settings=old_term_settings)
                    print("\n's' pressed - Saving...")
                    save_state(picks, draw_num, white_counter, red_counter,
                               position_counters, tier_counter)
                    set_raw_mode(enable=True, old_settings=old_term_settings)
                elif key == 'r':
                    set_raw_mode(enable=False, old_settings=old_term_settings)
                    print("\n'r' pressed - Reloading...")
                    (picks_new, draw_num_new,
                     wc_new, rc_new, pc_new, tc_new) = load_state(draw_white)
                    if picks_new is not None:
                        picks, draw_num               = picks_new, draw_num_new
                        white_counter, red_counter     = wc_new, rc_new
                        position_counters, tier_counter = pc_new, tc_new
                        print("Resumed from save.")
                    set_raw_mode(enable=True, old_settings=old_term_settings)

            time.sleep(delay)

        set_raw_mode(enable=False, old_settings=old_term_settings)
        time.sleep(0.1)
        print("\n'q' pressed – simulation stopped.")
        try:
            save_resp = input("Save before quitting? (y/n): ").lower().strip()
            if save_resp in ('y', 'yes'):
                save_state(picks, draw_num, white_counter, red_counter,
                           position_counters, tier_counter)
                print("State saved.")
            else:
                print("No save performed.")
        except Exception as e:
            print(f"Error during final save prompt: {e}")

    except KeyboardInterrupt:
        print("\nCtrl+C - Aborting simulation.")
    except Exception as e:
        print(f"Unexpected error in simulation loop: {e}")
    finally:
        set_raw_mode(enable=False, old_settings=old_term_settings)

    print(f"\nSimulation ended after {draw_num} draws.")

    if draw_num > 0:
        sim_info = {
            'total_draws': draw_num,
            'common_white': white_counter.most_common(10),
            'position_common': [c.most_common(5) for c in position_counters],
            'common_red': red_counter.most_common(10),
            'hot_white': white_counter.most_common(10),
            'cold_white': list(reversed(white_counter.most_common()[-5:])) if white_counter else [],
            'hot_red': red_counter.most_common(5),
            'cold_red': list(reversed(red_counter.most_common()[-5:])) if red_counter else [],
        }
        print_analysis("Simulated Lottery", sim_info, white_pool, red_pool, draw_white,
                       simulated=True, lottery_name=lottery_name, tier_counter=tier_counter)

# ────────────────────────────────────────────────
# MAIN
# ────────────────────────────────────────────────
if __name__ == "__main__":
    print("Lottery Analysis & Simulation Tool (v22 – Polish: memory, partial fetch, save mgmt, Windows, u-prompt, utcnow)")
    try:
        # ── Step 1: choose lottery type ──────────────────────────────────────
        print("\nSelect lottery:")
        print("  (1) Mega Millions")
        print("  (2) Powerball")
        print("  (3) Custom lottery")
        lottery_choice = input("Choice (1/2/3): ").strip()

        if lottery_choice == '1':
            lottery_name = 'Mega Millions'
            cfg = FALLBACK_LOTTERIES[lottery_name]
            white_pool, red_pool = cfg['white_pool'], cfg['red_pool']
            draw_white, draw_red  = cfg['draw_white'],  cfg['draw_red']
        elif lottery_choice == '2':
            lottery_name = 'Powerball'
            cfg = FALLBACK_LOTTERIES[lottery_name]
            white_pool, red_pool = cfg['white_pool'], cfg['red_pool']
            draw_white, draw_red  = cfg['draw_white'],  cfg['draw_red']
        elif lottery_choice == '3':
            lottery_name = None
            white_pool = int(input("White pool (1-99): "))
            red_pool   = int(input("Red pool (1-50): "))
            draw_white = int(input(f"White draw count (≤{white_pool}): "))
            draw_red   = int(input(f"Red draw count (≤{red_pool}): "))
            if not (1 <= white_pool <= 99 and 1 <= red_pool <= 50 and
                    1 <= draw_white <= white_pool and 1 <= draw_red <= red_pool):
                print("Invalid parameters.")
                sys.exit(1)
            lottery_name = find_lottery(white_pool, red_pool, draw_white, draw_red)
        else:
            print("Invalid choice.")
            sys.exit(1)

        has_historical = lottery_name in SOCRATA_ENDPOINTS if lottery_name else False

        # ── Step 2: choose action ────────────────────────────────────────────
        print("\nOptions:")
        if has_historical:
            print(f"  1. Historical analysis ({lottery_name}) – from API/cache")
        else:
            print("  1. (No historical data available)")
        print("  2. Simulate drawings (non-blocking, conditional output)")
        if has_historical:
            print("  3. Force update historical data from API")

        prompt = "Choose (1, 2"
        if has_historical:
            prompt += ", or 3"
        prompt += "): "
        action = input(prompt).strip()

        if action == '3' and has_historical:
            draws, err = fetch_historical_data(lottery_name)
            if err:
                print(f"Update failed: {err}")
            else:
                print("Update complete.")
        elif action == '1' and has_historical:
            draws = load_cached_data(lottery_name)
            if not draws:
                print("No cache found – fetching fresh data...")
                draws, err = fetch_historical_data(lottery_name)
                if err or not draws:
                    print("Fetch failed – falling back to built-in data.")
                    info = FALLBACK_LOTTERIES.get(lottery_name)
                else:
                    info = compute_stats_from_draws(draws, draw_white=draw_white)
            else:
                info = compute_stats_from_draws(draws, draw_white=draw_white)
            if info:
                print_analysis(lottery_name, info, white_pool, red_pool, draw_white, lottery_name=lottery_name)
            else:
                print("No data available.")
        elif action == '2':
            simulate_draws(white_pool, draw_white, red_pool, draw_red, lottery_name=lottery_name)
        else:
            print("Invalid choice.")

        print("\nSession complete.")
    except Exception as e:
        print(f"Critical error: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc(file=sys.stdout)
        sys.exit(1)
