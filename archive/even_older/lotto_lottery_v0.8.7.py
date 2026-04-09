    #Need to validate inputs!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

import random
import time

print('1. Would you like to enter your own numbers and play the lottery, or')
print('2. Use the quick pick feature and play?')
choice=input('Enter 1 or 2: ')

lottery=input('What is the name of the lottery? ')
boring_balls=int(input('How many regular balls are in the pool to choose from? '))
boring_ball_picks=int(input('And how many regular balls are drawn? '))
bonus_balls=int(input('How many bonus balls are in the pool to choose from? '))

if choice=='1':
    enth_list=['first','second','third','fourth','fifth','sixth','seventh','eighth','ninth','tenth']
    manual_boring_pick_list=[]
    manual_bonus_pick_list=[]
    for x in range(boring_ball_picks):
        manual_boring_pick=input('What is your number choice for your '+enth_list[x]+' ball? ')
        #Check that most recent entry isn't already in the list
        manual_boring_pick_list.append(int(manual_boring_pick))

    if bonus_balls>0:
        manual_bonus_pick=input('What is your number choice for your bonus ball? ')
        manual_bonus_pick_list.append(int(manual_bonus_pick))
        
if choice=='2':
    rand_boring_balls_list_1=random.sample(range(1,boring_balls+1),boring_balls)
    rand_bonus_balls_list_1=random.sample(range(1,bonus_balls+1),bonus_balls)

tries=0
start_time=time.time()

if choice=='2':
    while True:
        quick_boring_pick=random.sample(rand_boring_balls_list_1,boring_ball_picks)
        quick_bonus_pick=random.sample(rand_bonus_balls_list_1,1)
        quick_pick=sorted(quick_boring_pick)+sorted(quick_bonus_pick)

        rand_boring_balls_list_2=random.sample(range(1,boring_balls+1),boring_balls)
        rand_bonus_balls_list_2=random.sample(range(1,bonus_balls+1),bonus_balls)

        draw_boring_balls=random.sample(rand_boring_balls_list_2,boring_ball_picks)
        draw_bonus_ball=random.sample(rand_bonus_balls_list_2,1)

        rand_draw=sorted(draw_boring_balls)+sorted(draw_bonus_ball)

        tries+=1
        
        if tries==777 or tries==777*777 or tries==777*777*777 or tries ==777*777*777*777 or tries==777*777*777*777*777 or tries==777*777*777*777*777*777 or tries==777*777*777*777*777*777*777 or tries==777*777*777*777*777*777*777*777:
            print('Iteration Number: ',("{0:,.0f}".format(tries)))
            print(quick_pick)
            print(rand_draw)
            print()

#Need to evaluate the elapsed time and covert to HH:MM:SS accordingly

        if float(tries) % 1000000==0:
            elapsed_time=time.time()
            print("{0:,.0f}".format(int(float(elapsed_time)-float(start_time))),'seconds to complete',"{0:,.0f}".format(tries),'attempts')
            print()
            
        if quick_pick==rand_draw:
            finish_time=time.time()
            print(quick_pick)
            print(rand_draw)
            print()
            print('You finally won the',lottery,'lottery after',("{0:,.0f}".format(tries)),'tries and',("{0:,.0f}".format(int((float(finish_time)-float(start_time))))),'seconds!')
            break

if choice=='1':
    while True:
        manual_pick=sorted(manual_boring_pick_list)+sorted(manual_bonus_pick_list)

        rand_boring_balls_list_2=random.sample(range(1,boring_balls+1),boring_balls)
        rand_bonus_balls_list_2=random.sample(range(1,bonus_balls+1),bonus_balls)

        draw_boring_balls=random.sample(rand_boring_balls_list_2,boring_ball_picks)
        draw_bonus_ball=random.sample(rand_bonus_balls_list_2,1)

        rand_draw=sorted(draw_boring_balls)+sorted(draw_bonus_ball)

        tries+=1
        
        if tries==777 or tries==777*777 or tries==777*777*777 or tries==777*777*777*777 or tries==777*777*777*777*777 or tries==777*777*777*777*777*777 or tries==777*777*777*777*777*777*777 or tries==777*777*777*777*777*777*777*777:
            print('Iteration Number: ',("{0:,.0f}".format(tries)))
            print(manual_pick)
            print(rand_draw)
            print()
            
        if float(tries)%1000000==0:
            elapsed_time=time.time()
            print("{0:,.0f}".format(int(float(elapsed_time)-float(start_time))),'seconds to complete',"{0:,.0f}".format(tries),'attempts')
            print()
        if manual_pick==rand_draw:
            finish_time=time.time()
            print(manual_pick)
            print(rand_draw)
            print()
            print('You finally won the',lottery,'lottery after',("{0:,.0f}".format(tries)),'tries and',("{0:,.0f}".format(int((float(finish_time)-float(start_time))))),'seconds!')
            break

