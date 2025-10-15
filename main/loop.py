import itertools
import sys
from pathlib import Path
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')
sys.path.append(str(Path(__file__).parent.parent))

import main as main

def loop():
    # list1 = [1000,500]
    # list2 = [514,250,125]
    # list3 = [137,50,25]
    
    # list1 = [1,10,20,50,100,500]
    # list2 = [100,200,400,600]
    # list3 = [137,137,137,137,137]

    list1 = [1]
    list2 = [20]
    list3 = [137,137,137,137,137]

    for item1, item2, item3 in itertools.product(list1, list2, list3):
     
        main.main(item2, item2, item3,0,1)
        print(f"                                                 组合: {item2}, {item2}, {item3}finished")
    return

if __name__ == '__main__':
    loop()
