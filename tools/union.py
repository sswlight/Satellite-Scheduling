import sys
from pathlib import Path
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')
sys.path.append(str(Path(__file__).parent.parent))

import tools.read as read
from models.final_time import final_time
from tools.const import BETA
import math

def tan_to_cos(tan_theta):
    # 计算绝对值
    abs_cos = 1 / math.sqrt(1 + tan_theta**2)
    return abs_cos


def union_time(satellites,targets,visible_events,communication_events,upload_time,occupy_time):
    """
    合并时间窗口
    """
    # count=0
    result = []
    result_extra = []
    # visible_event=[]
    # communication_event=[]
    for satellite in satellites:
        # count+=1
        # print(count)
        # print('\n')
        communication_event = [x for x in communication_events if x.satellite == satellite]
        communication_event.sort(key=lambda x: x.start_time)
        # for target in targets:
        visible_event = [x for x in visible_events if x.satellite == satellite ]
        visible_event.sort(key=lambda x: x.start_time)
        vis_len=len(visible_event)
        com_len=len(communication_event)
        i=0
        j=0
        # print(vis_len,com_len)
        while i<vis_len and j<com_len:
            if(communication_event[j].end_time<visible_event[i].start_time):
                j+=1
                i-=1
            else:
                target = visible_event[i].target
                start = max(visible_event[i].start_time, communication_event[j].start_time)
                end = min(visible_event[i].end_time, communication_event[j].end_time)
                # end = visible_event[i].end_time
                length = end - start
                if(length>occupy_time[target] and start>upload_time[target]):
                    event_start = final_time(visible_event[i].target, communication_event[j].station, satellite.strip(), start, start+occupy_time[target], occupy_time[target],upload_time[target])
                    result.append(event_start)
                    # event_medium = final_time(visible_event[i].target, communication_event[j].station, satellite.strip(), (start+end)/2-occupy_time[target]/2, (start+end)/2+occupy_time[target]/2, occupy_time[target],upload_time[target])
                    # result.append(event_medium)
                    event_end = final_time(visible_event[i].target, communication_event[j].station, satellite.strip(), end-occupy_time[target], end, occupy_time[target],upload_time[target])
                    result.append(event_end)
                if(length/occupy_time[target]>0.4):
                    length=min(0.9*occupy_time[target],length)
                    beta=math.acos(tan_to_cos(1.7/300/2*length)/tan_to_cos(1.7/300/2*occupy_time[target])*math.cos(BETA))
                    if(BETA-beta<0 or (BETA-beta)>(math.pi/4)):
                        continue
                    delta=(BETA-beta)/math.radians(10)
                    if(delta>0 and (start+end)/2-occupy_time[target]/2-delta>=upload_time[target]):
                        event_extra = final_time(visible_event[i].target, communication_event[j].station, satellite.strip(), (start+end)/2-occupy_time[target]/2-delta, (start+end)/2+occupy_time[target]/2+delta, occupy_time[target]+2*delta,upload_time[target])
                        result_extra.append(event_extra)
            i+=1    
        # read.save_to_file(visible_event, "data/test.txt")
    result_extra.extend(result)
    return result,result_extra
        