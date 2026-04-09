import random
import sys
import collections
import time
import pickle
import os
import glob
import datetime

# Historical stats as of March 15, 2026
LOTTERIES = {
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

def get_timestamped_filename():
    dtg = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d%H%M%S')
    return f"lotto_sim_save_{dtg}.pkl"

def find_lottery(white_pool, red_pool, draw_white, draw_red):
    for name, info in LOTTERIES.items():
        if (info['white_pool'] == white_pool and info['red_pool'] == red_pool and
            info['draw_white'] == draw_white and info['draw_red'] == draw_red):
            return name, info
    return None, None

def print_analysis(name, info, simulated=False, sim_draws=None):
    prefix = "Simulated" if simulated else "Historical"
    draws = info['total_draws'] if not simulated else len(sim_draws) if sim_draws else 0
    print(f"\n{prefix} Analysis for {name} ({draws} draws):")
    
    print("Most common white balls overall:")
    for num, count in info['common_white'][:10]:
        print(f"  {num}: {count}")
    
    for pos in range(5):
        pos_name = ["1st (smallest)", "2nd", "3rd", "4th", "5th (largest)"][pos]
        print(f"Most common in {pos_name} position:")
        nums_str = ', '.join([str(num) for num, _ in info['position_common'][pos]])
        print(f"  {nums_str}")
    
    print("Most common red ball overall:")
    for num, count in info['common_red'][:10]:
        print(f"  {num}: {count}")
    
    print("\nHot white balls (most frequent):")
    for num, count in info.get('hot_white', info['common_white'])[:10]:
        print(f"  {num}: {count}")
    print("Cold white balls (least frequent):")
    for num, count in info.get('cold_white', [])[:5]:
        print(f"  {num}: {count}")
    
    print("Hot red balls:")
    for num, count in info.get('hot_red', info['common_red'])[:5]:
        print(f"  {num}: {count}")
    print("Cold red balls:")
    for num, count in info.get('cold_red', [])[:5]:
        print(f"  {num}: {count}")

def generate_quick_pick(white_pool, draw_white, red_pool, draw_red):
    white = sorted(random.sample(range(1, white_pool + 1), draw_white))
    red = random.randint(1, red_pool)
    return white, red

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
        print("No save files found in current directory.")
        return None, None, 0
    
    print("\nAvailable saves (newest first):")
    for i, f in enumerate(files[:5], 1):  # show top 5
        print(f"  {i}. {f}")
    if len(files) > 5:
        print(f"  ... ({len(files)-5} more)")
    
    filename = input("\nEnter filename to load (or Enter for newest): ").strip()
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
        print(f"Loaded: {filename} ({state['draw_num']} draws, {len(state['sim_draws'])} recorded)")
        return state['picks'], state['sim_draws'], state['draw_num']
    except Exception as e:
        print(f"Load failed: {e}")
        return None, None, 0

def simulate_draws(white_pool, draw_white, red_pool, draw_red):
    picks = []
    sim_draws = []
    draw_num = 0
    
    # Offer to resume
    files = list_save_files()
    if files:
        resp = input(f"Save files found. Load and resume? (y/n): ").lower().strip()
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
                white_str = input(f"    {draw_white} white numbers (space sep): ").strip()
                white = sorted([int(n) for n in white_str.split()])
                red = int(input(f"    Red number: ").strip())
                if len(white) != draw_white or len(set(white)) != draw_white or any(n < 1 or n > white_pool for n in white) or red < 1 or red > red_pool:
                    print("    Invalid pick.")
                    continue
                print(f"    Added: White {white}, Red {red}")
                picks.append((white, red))
            except:
                print("    Input error.")
    
    if not picks:
        print("No picks entered. Exiting simulation.")
        return
    
    print(f"\nSimulating ({len(picks)} pick(s)). Commands during run:")
    print("  'q' → quit (with save option)")
    print("  's' → save current state (timestamped file) & continue")
    print("  'r' → reload from a save & resume")
    print("  Enter → continue\n")
    
    running = True
    last_prompt_draw = 0
    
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
                    print(f"\nDraw {draw_num}: White {white_draw}, Red {red_draw}")
                    matches_found = True
                print(f"  Pick {i}: {w_matches} white, {1 if r_match else 0} red")
        
        # Prompt on match or every 50 draws
        if matches_found or (draw_num - last_prompt_draw >= 50):
            last_prompt_draw = draw_num
            try:
                time.sleep(0.05)
                inp = input("  Command (q/s/r/Enter): ").lower().strip()
                if inp == 'q':
                    save_resp = input("  Save before quitting? (y/n): ").lower().strip()
                    if save_resp == 'y':
                        save_state(picks, sim_draws, draw_num)
                    running = False
                elif inp == 's':
                    save_state(picks, sim_draws, draw_num)
                elif inp == 'r':
                    picks_new, sim_draws_new, draw_num_new = load_state()
                    if picks_new is not None:
                        picks = picks_new
                        sim_draws = sim_draws_new
                        draw_num = draw_num_new
                        last_prompt_draw = draw_num
                        print("  Resumed from selected save.")
            except KeyboardInterrupt:
                running = False
            except:
                pass
    
    print(f"\nSimulation stopped after {draw_num} draws.")
    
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

# Main program
print("Lottery Analysis & Simulation Tool (v4 - Timestamped UTC Saves)")
white_pool = int(input("White pool size (1-99): "))
red_pool = int(input("Red pool size (1-50): "))
draw_white = int(input(f"White balls to draw (≤{white_pool}): "))
draw_red = int(input(f"Red balls to draw (≤{red_pool}): "))

if not (1 <= white_pool <= 99 and 1 <= red_pool <= 50 and
        1 <= draw_white <= white_pool and 1 <= draw_red <= red_pool):
    print("Invalid parameters.")
    sys.exit(1)

lottery_name, lottery_info = find_lottery(white_pool, red_pool, draw_white, draw_red)
has_historical = lottery_name is not None

print("\nOptions:")
if has_historical:
    print(f"1. Historical analysis ({lottery_name})")
else:
    print("1. (No historical data available)")
print("2. Simulate drawings (with save/resume)")
choice = input("Choose (1 or 2): ").strip()

if choice == '1' and has_historical:
    print_analysis(lottery_name, lottery_info)
elif choice == '2':
    simulate_draws(white_pool, draw_white, red_pool, draw_red)
else:
    print("Invalid choice or no historical data.")

print("\nSession complete.")
