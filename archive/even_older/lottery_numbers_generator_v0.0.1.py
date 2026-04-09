# Need to validate inputs!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
# 292,201,338 possible combinations
import random
import time

lottery=input('What is the name of the lottery? ')
boring_balls=int(input('How many regular balls are in the pool to choose from? '))
boring_ball_picks=int(input('And how many regular balls are drawn? '))
bonus_balls=int(input('How many bonus balls are in the pool to choose from? '))

i=1
temp_total_poss=boring_balls
boring_odds_factor=boring_ball_picks

for poss in range(1,boring_ball_picks):
    temp_total_poss*=(boring_balls-i)
    boring_odds_factor*=(boring_ball_picks-i)
    i+=1

total_possibilities=temp_total_poss/boring_odds_factor*bonus_balls

tries=0
start_time=time.time()

#Need to create and name file based on lottery name and DTG
with open('all_possible_powerball_draws.txt','a') as file_object:

    while True:
        rand_boring_balls_list_2=random.sample(range(1,boring_balls+1),boring_balls)
        rand_bonus_balls_list_2=random.sample(range(1,bonus_balls+1),bonus_balls)

        draw_boring_balls=random.sample(rand_boring_balls_list_2,boring_ball_picks)
        draw_bonus_ball=random.sample(rand_bonus_balls_list_2,1)

        rand_draw=sorted(draw_boring_balls)+sorted(draw_bonus_ball)

        tries+=1

        file_object.write('{0}\n'.format(rand_draw))

        if tries == total_possibilities:
            print
            break
            
        if float(tries) % 1000000==0:
            elapsed_time=time.time()
            print("{0:,.0f}".format(int(float(elapsed_time)-float(start_time))),'seconds to complete',"{0:,.0f}".format(tries),'attempts')
            print()

