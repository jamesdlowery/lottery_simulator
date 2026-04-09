import random
tries=0
while True:
    a1=random.randint(1,75)
    a2=random.randint(1,75)
    a3=random.randint(1,75)
    a4=random.randint(1,75)
    a5=random.randint(1,75)
    a6=random.randint(1,15)
    b1=random.randint(1,75)
    b2=random.randint(1,75)
    b3=random.randint(1,75)
    b4=random.randint(1,75)
    b5=random.randint(1,75)
    b6=random.randint(1,15)
    tries+=1
    if a1==b1 and a2==b2 and a3==b3 and a4==b4 and a5==b5 and a6==b6:
        print(a1,a2,a3,a4,a5,a6)
        print('You finally won the MegaMillions after',tries,'tries!')
        print(b1,b2,b3,b4,b5,b6)
        break

