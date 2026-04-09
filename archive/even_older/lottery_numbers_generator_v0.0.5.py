# Need to validate inputs!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
# Powerball has 292,201,338 possible combinations
import random
from datetime import datetime
import time
import hashlib

print()
lottery=input('What is the name of the lottery? ')
print()
boring_balls=int(input('How many regular balls are in the pool to choose from? '))
print()
boring_ball_picks=int(input('And how many regular balls are drawn? '))
print()
bonus_balls=int(input('How many bonus balls are in the pool to choose from? '))
print()

i=1
temp_total_poss=boring_balls
boring_odds_factor=boring_ball_picks

for poss in range(1,boring_ball_picks):
    temp_total_poss*=(boring_balls-i)
    boring_odds_factor*=(boring_ball_picks-i)
    i+=1

total_possibilities=temp_total_poss/boring_odds_factor*bonus_balls

tries=0
successful_tries=0
start_time=time.time()
completed_lines_hash=set()

#Need to determine needed number of output file splits based on total_possibilities value and loop the below code accordingly

#Need to evaluate the elapsed time and covert to HH:MM:SS accordingly

with open('all_possible_'+lottery+'_draws_'+str(now.strftime("%Y%m%d%H%M%S))+'.txt','a') as file_object:

    while True:
        rand_boring_balls_list_2=random.sample(range(1,boring_balls+1),boring_balls)
        rand_bonus_balls_list_2=random.sample(range(1,bonus_balls+1),bonus_balls)

        draw_boring_balls=random.sample(rand_boring_balls_list_2,boring_ball_picks)
        draw_bonus_ball=random.sample(rand_bonus_balls_list_2,1)

        rand_draw=sorted(draw_boring_balls)+sorted(draw_bonus_ball)

        tries+=1

        hash_value=hashlib.md5((rand_draw).encode('utf-8')).hexdigest()

        if hash_value not in completed_lines_hash:
            file_object.write('{0}\n'.format(rand_draw))
            completed_lines_hash.add(hash_value)
            successful_tries+=1
                                                             
            if successful_tries == total_possibilities:
                print("{0:,.0f}".format(successful_tries),'unique lottery draws generated out of',"{0:,.0f}".format(tries),'total mock lottery draws, taking',"{0:,.0f}".format(int(float(elapsed_time)-float(start_time))),'seconds to complete.')
                #Do I need to delete a blank last line at EOF?
                break
            
            if float(tries) % 1000000==0:
                elapsed_time=time.time()
                print("{0:,.0f}".format(successful_tries),'unique lottery draws generated out of',"{0:,.0f}".format(tries),'total mock lottery draws, taking',"{0:,.0f}".format(int(float(elapsed_time)-float(start_time))),'seconds to complete.')
                print()
