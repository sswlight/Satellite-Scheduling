import sys
from pathlib import Path
from datetime import datetime
import math

sys.stdout.reconfigure(encoding='utf-8')
sys.path.append(str(Path(__file__).parent.parent))

from tools.const import WINDOW_LENGTH,RANDOM,NORMAL
import tools.read as read
import random
def Greedy_DFS(targets,conflict_events,target_state,target_value,rand):
    """
    贪心算法
    """
    all_events = []
    for target in targets:
        if(target not in conflict_events):
            continue
        for events in conflict_events[target]:
            all_events.append(events)
    # all_events.sort(key=lambda x: (x[0].value*math.exp(-1*max(0,max(item.value for item in x if(target_state[item.target] == "unscheduled"))))), reverse=True)
    if(rand==1):
        random.shuffle(all_events)
    else:
        all_events.sort(key=lambda x: x[0].value, reverse=True)
    for events in all_events:
        event = events[0]
        if(target_state[event.target] == "scheduled"):
            continue
        flag=0
        for now in events:
            if(now.target == event.target):
                continue
            if(target_state[now.target] == "scheduled" and target_value[now.target][0].__dict__ == now.__dict__):
                flag=1
                break  
        if(flag==1):
            continue
        target_state[event.target] = "scheduled"
        target_value[event.target].clear()
        target_value[event.target].append(event)
    return target_state,target_value

def Normal_DFS(targets,conflict_events,target_state,target_value):
    """
    贪心算法
    """
    all_events = []
    for target in targets:
        for events in conflict_events[target]:
            all_events.append(events)
    all_events.sort(key=lambda x: (x[0].value*math.exp(-1e-3*max(0,max(item.value for item in x if(target_state[item.target] == "unscheduled"))))), reverse=True)
    # all_events.sort(key=lambda x: x[0].value, reverse=True)
    for events in all_events:
        event = events[0]
        if(target_state[event.target] == "scheduled"):
            continue
        flag=0
        for now in events:
            if(now.target == event.target):
                continue
            if(target_state[now.target] == "scheduled" and target_value[now.target][0].__dict__ == now.__dict__):
                flag=1
                break  
        if(flag==1):
            continue
        target_state[event.target] = "scheduled"
        target_value[event.target].clear()
        target_value[event.target].append(event)
    return target_state,target_value

def schedule(targets,satellites,conflict_events,final_events,mode=0):
    """
    计算调度
    """
    result=[]
    events = final_events
    events.sort(key=lambda x: (x.target,-x.value), reverse=False)
    priority_events = list(set(events))
    priority_events.sort(key=lambda x: x.value, reverse=True)
    now=[]

    final_value={}
    final_state={}

    for i,event in enumerate(priority_events):
        final_value[event.target] = []
        final_state[event.target] = "unscheduled"
    # read.save_to_file(priority_events, "data/priority.txt")

    # return priority_events
    for i,event in enumerate(priority_events):
        # print(i)
        now.append(event.target)
        if((i+1)%WINDOW_LENGTH == 0 or i == len(priority_events)-1):
            tmp_state = final_state
            tmp_value = final_value
            if(mode==1):
                final_state,final_value = Normal_DFS(now, conflict_events, tmp_state, tmp_value)
            else:
                final_state,final_value = Greedy_DFS(now, conflict_events, tmp_state, tmp_value,NORMAL)
            now.clear()
    return final_value

def random_schedule(targets,satellites,conflict_events,final_events):
    now_targets = targets
    final_value={}
    final_state={}
    random.shuffle(now_targets)
    for target in now_targets:
        final_value[target] = []
        final_state[target] = "unscheduled"
    final_state,final_value = Greedy_DFS(now_targets, conflict_events, final_state, final_value,RANDOM)
    return final_value

