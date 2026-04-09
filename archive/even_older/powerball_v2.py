import random
import time
print()
tries=0
start=time.time()
balls=(range(1,70))
draw1=[]
draw2=[]
while True:
    b1=(random.sample(balls,5))
    p1=(random.randrange(1,27))
    b1.sort()
    draw1=b1
    draw1.append(p1)
    b2=(random.sample(balls,5))
    p2=(random.randrange(1,27))
    b2.sort()
    draw2=b2
    draw2.append(p2)
    tries+=1
    if tries == 777 or tries == 777*777 or tries == 777*777*777 or tries ==777*777*777*777 or tries == 777*777*777*777*777 or tries == 777*777*777*777*777*777 or tries == 777*777*777*777*777*777*777 or tries == 777*777*777*777*777*777*777*777:
        print('Iteration Number: ',tries)
        print(draw1)
        print(draw2)
        print()
    if float(tries) % 1000000 == 0:
        finish=time.time()
        print(float(finish)-float(start),'seconds to complete',tries,'attempts')
        print()
    if draw1==draw2:
        print(draw1)
        print('You finally won the Powerball after',tries,'tries!')
        print(draw2)
        break
    
