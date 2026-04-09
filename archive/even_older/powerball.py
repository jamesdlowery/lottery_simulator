import random
import time
print()
tries=0
start=time.time()
#Need to change the following to a shuffle routine*2
while True:
    a1=random.randint(1,69)
    a2=random.randint(1,69)
    a3=random.randint(1,69)
    a4=random.randint(1,69)
    a5=random.randint(1,69)
    a6=random.randint(1,26)
    b1=random.randint(1,69)
    b2=random.randint(1,69)
    b3=random.randint(1,69)
    b4=random.randint(1,69)
    b5=random.randint(1,69)
    b6=random.randint(1,26)
    tries+=1
    if tries == 777 or tries == 777*777 or tries == 777*777*777 or tries ==777*777*777*777 or tries == 777*777*777*777*777 or tries == 777*777*777*777*777*777 or tries == 777*777*777*777*777*777*777 or tries == 777*777*777*777*777*777*777*777:
        print('Iteration Number: ',tries)
        print(a1,a2,a3,a4,a5,a6)
        print(b1,b2,b3,b4,b5,b6)
        print()
    if float(tries) % 1000000000 == 0:
        finish=time.time()
        print(float(finish)-float(start),'seconds to complete',tries,'attempts')
        print()
    if a1==b1 and a2==b2 and a3==b3 and a4==b4 and a5==b5 and a6==b6:
        print(a1,a2,a3,a4,a5,a6)
        print('You finally won the Powerball after',tries,'tries!')
        print(b1,b2,b3,b4,b5,b6)
        break
    
