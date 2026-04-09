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

# Fallback hardcoded stats as of March 15, 2026
FALLBACK_LOTTERIES = {
    'Powerball': {
        'white_pool': 69,
        'red_pool': 26,
        'draw_white': 5,
        'draw_red': 1,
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
        'white_pool': 70,
        'red_pool': 25,
        'draw_white': 5,
        'draw_red': 1,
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

SOCRATA_ENDPOINTS = {
    'Powerball': 'https://data.ny.gov/resource/d6yy-54nr.json',
    'Mega Millions': 'https://data.ny.gov/resource/5xaw-6ayf.json'
}

CACHE_DIR = "lottery_cache"
os.makedirs(CACHE_DIR, exist_ok=True)

def get_cache_file(name):
    return os.path.join(CACHE_DIR, f"{name.lower().replace(' ', '_')}_historical.json")

def fetch_historical_data(lottery_name, limit=50000, offset=0, max_pages=10):
    url = SOCRATA_ENDPOINTS.get(lottery_name)
    if not url:
        return None, "No endpoint for this lottery"
    
    cache_file = get_cache_file(lottery_name)
    draws = []
    current_offset = offset
    page = 0
    
    print(f"Fetching {lottery_name} data from NY Open Data API...")
    while page < max_pages:
        params = {'$limit': limit, '$offset': current_offset, '$order': 'draw_date DESC'}
        try:
            resp = requests.get(url, params=params, timeout=15)
            resp.raise_for_status()
            page_data = resp.json()
            if not page_data:
                break
            for row in page_data:
                draw_date = row.get('draw_date')
                numbers_str = row.get('winning_numbers', '')
                if not numbers_str:
                    continue
                nums = [int(n) for n in numbers_str.split()]
                if len(nums) != 6:
                    continue
                white = sorted(nums[:5])
                red = nums[5]
                draws.append({'date': draw_date, 'white': white, 'red': red})
            current_offset += len(page_data)
            page += 1
            print(f"  Page {page}: {len(draws)} draws so far")
        except Exception as e:
            print(f"API fetch error: {e}")
            return None, str(e)
    
    if draws:
        with open(cache_file, 'w') as f:
            json.dump({'draws': draws, 'last_update': datetime.datetime.utcnow().isoformat()}, f)
        print(f"Saved {len(draws)} draws to cache.")
    return draws, None

def load_cached_data(lottery_name):
    cache_file = get_cache_file(lottery_name)
    if os.path.exists(cache_file):
        try:
            with open(cache_file, 'r') as f:
                data = json.load(f)
            return data['draws']
        except:
            pass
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
    
    common_white = white_counter.most_common(10)
    common_red = red_counter.most_common(10)
    position_common = [counter.most_common(5) for counter in position_counters]
    
    hot_white = common_white
    cold_white = list(reversed(white_counter.most_common()[-5:])) if white_counter else []
    hot_red = common_red[:5]
    cold_red = list(reversed(red_counter.most_common()[-5:])) if red_counter else []
    
    return {
        'total_draws': len(draws),
        'common_white': common_white,
        'common_red': common_red,
        'position_common': position_common,
        'hot_white': hot_white,
        'cold_white': cold_white,
        'hot_red': hot_red,
        'cold_red': cold_red
    }

def find_lottery(white_pool, red_pool, draw_white, draw_red):
    for name, info in FALLBACK_LOTTERIES.items():
        if (info['white_pool'] == white_pool and info['red_pool'] == red_pool and
            info['draw_white'] == draw_white and info['draw_red'] == draw_red):
            return name
    return None

def print_analysis(name, info, simulated=False, sim_draws=None):
    prefix = "Simulated" if simulated else "Historical"
    draws_count = info['total_draws'] if 'total_draws' in info else len(sim_draws) if sim_draws else 0
    print(f"\n{prefix} Analysis for {name} ({draws_count} draws):")
    
    print("Most common white balls overall:")
    for num, count in info['common_white'][:10]:
        print(f"  {num}: {count}")
    
    for pos in range(len(info['position_common'])):
        pos_name = ["1st (smallest)", "2nd", "3rd", "4th", "5th (largest)"][pos]
        print(f"Most common in {pos_name} position:")
        nums_str = ', '.join([str(num) for num, _ in info['position_common'][pos]])
        print(f"  {nums_str}")
    
    print("Most common red ball overall:")
    for num, count in info['common_red'][:10]:
        print(f"  {num}: {count}")
    
    print("\nHot white balls (most frequent):")
    for num, count in info['hot_white'][:10]:
        print(f"  {num}: {count}")
    print("Cold white balls (least frequent):")
    for num, count in info['cold_white'][:5]:
        print(f"  {num}: {count}")
    
    print("Hot red balls:")
    for num, count in info['hot_red'][:5]:
        print(f"  {num}: {count}")
    print("Cold red balls:")
    for num, count in info['cold_red'][:5]:
        print(f"  {num}: {count}")

def generate_quick_pick(white_pool, draw_white, red_pool, draw_red):
    white = sorted(random.sample(range(1, white_pool + 1), draw_white))
    red = random.randint(1, red_pool)
    return white, red

def get_timestamped_filename():
    dtg = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d%H%M%S')
    return f"lotto_sim_save_{dtg}.pkl"

def save_state(picks, sim_draws, draw_num):
    filename = get_timestamped_filename()
    state = {
        'picks': picks,
        'sim_draws': sim_draws,
        'draw_num': draw_num
    }
    try:
        with open(filename, 'wb') as f:
            pickle.dump(state, f)
        print(f"State saved to: {filename} ({draw_num} draws)")
        return filename
    except Exception as e:
        print(f"Save failed: {e}")
        return None

def list_save_files():
    return sorted(glob.glob("lotto_sim_save_*.pkl"), reverse=True)  # newest first

def load_state():
    files = list_save_files()
    if not files:
        print("No save files found.")
        return None, None, 0
    
    print("\nAvailable saves (newest first):")
    for i, f in enumerate(files[:5], 1):
        print(f"  {i}. {f}")
    if len(files) > 5:
        print(f"  ... ({len(files)-5} more)")
    
    filename = input("\nEnter filename (or Enter for newest): ").strip()
    if not filename and files:
        filename = files[0]
    elif not filename:
        return None, None, 0
    
    if not os.path.exists(filename):
        print(f"File not found: {filename}")
        return None, None, 0
    
    try:
        with open(filename, 'rb') as f:
            state = pickle.load(f)
        print(f"Loaded: {filename} ({state['draw_num']} draws)")
        return state['picks'], state['sim_draws'], state['draw_num']
    except Exception as e:
        print(f"Load failed: {e}")
        return None, None, 0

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

def simulate_draws(white_pool, draw_white, red_pool, draw_red):
    picks = []
    sim_draws = []
    draw_num = 0
    old_term_settings = None
    
    # Offer to resume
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
    print("Press 'q' to quit, 's' to save & continue, 'r' to reload save & resume.")
    print("Draws run non-stop; matches printed as found.\n")
    
    try:
        old_term_settings = set_raw_mode(enable=True)
        
        running = True
        while running:
            draw_num += 1
            white_draw = sorted(random.sample(range(1, white_pool + 1), draw_white))
            red_draw = random.randint(1, red_pool)
            sim_draws.append((white_draw, red_draw))
            
            matches_found = False
            for i, (p_white, p_red) in enumerate(picks, 1):
                w_matches = len(set(p_white) & set(white_draw))
                r_match = (p_red == red_draw)
                if w_matches > 0 or r_match:
                    if not matches_found:
                        print(f"Draw {draw_num}: White {white_draw}, Red {red_draw}")
                        matches_found = True
                    print(f"  Pick {i}: {w_matches} white, {1 if r_match else 0} red")
            
            # Non-blocking key check
            key = is_key_pressed()
            if key:
                if key == 'q':
                    set_raw_mode(enable=False)  # Restore for input
                    save_resp = input("\n'q' pressed - Save before quit? (y/n): ").lower().strip()
                    if save_resp == 'y':
                        save_state(picks, sim_draws, draw_num)
                    running = False
                    set_raw_mode(enable=True)  # If continuing, but here exiting
                elif key == 's':
                    print("\n's' pressed - Saving...")
                    save_state(picks, sim_draws, draw_num)
                elif key == 'r':
                    print("\n'r' pressed - Reloading...")
                    set_raw_mode(enable=False)  # Temp restore if needed
                    picks_new, sim_draws_new, draw_num_new = load_state()
                    if picks_new is not None:
                        picks = picks_new
                        sim_draws = sim_draws_new
                        draw_num = draw_num_new
                    set_raw_mode(enable=True)
            
            time.sleep(0.005)  # Adjustable: 0 for max speed, higher for less CPU/visible output
    
    except KeyboardInterrupt:
        print("\nCtrl+C - Aborting.")
    finally:
        if old_term_settings is not None:
            set_raw_mode(enable=False)
    
    print(f"\nStopped after {draw_num} draws.")
    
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
        print_analysis("Simulated Lottery", sim_info, simulated=True, sim_draws=sim_draws)

# Main
print("Lottery Analysis & Simulation Tool (v6 - Non-blocking Simulation)")
white_pool = int(input("White pool (1-99): "))
red_pool = int(input("Red pool (1-50): "))
draw_white = int(input(f"White draw count (≤{white_pool}): "))
draw_red = int(input(f"Red draw count (≤{red_pool}): "))

if not (1 <= white_pool <= 99 and 1 <= red_pool <= 50 and 1 <= draw_white <= white_pool and 1 <= draw_red <= red_pool):
    print("Invalid.")
    sys.exit(1)

lottery_name = find_lottery(white_pool, red_pool, draw_white, draw_red)
has_historical = lottery_name in SOCRATA_ENDPOINTS

print("\nOptions:")
if has_historical:
    print(f"1. Historical ({lottery_name}) - from API/cache")
else:
    print("1. (No historical)")
print("2. Simulate (non-blocking keys)")
if has_historical:
    print("3. Force API update")
choice = input("Choose: ").strip()

if choice == '3' and has_historical:
    draws, err = fetch_historical_data(lottery_name)
    if err:
        print(f"Update failed: {err}")
    else:
        print("Updated.")
elif choice == '1' and has_historical:
    draws = load_cached_data(lottery_name)
    if not draws:
        print("No cache - fetching...")
        draws, err = fetch_historical_data(lottery_name)
        if err or not draws:
            print("Fetch failed - fallback.")
            info = FALLBACK_LOTTERIES.get(lottery_name, {})
        else:
            info = compute_stats_from_draws(draws, draw_white=draw_white)
    else:
        info = compute_stats_from_draws(draws, draw_white=draw_white)
    
    if info:
        print_analysis(lottery_name, info)
    else:
        print("No data.")
elif choice == '2':
    simulate_draws(white_pool, draw_white, red_pool, draw_red)
else:
    print("Invalid.")

print("\nDone.")
