import sys
from pathlib import Path
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')
sys.path.append(str(Path(__file__).parent.parent))


def conflict_time(satellites,final_events):
    """
    计算冲突时间窗口
    """
    conflict_events = {}
    for satellite in satellites:
        event = [x for x in final_events if x.satellite == satellite]
        event.sort(key=lambda x: x.start_time)
        i=0
        for now in event:
            target_key = now.target
            if target_key not in conflict_events:
                    conflict_events[target_key] = []
            parts = [now]
            parts.extend([x for x in event if (max(x.start_time,now.start_time)<min(x.end_time,now.end_time) and x.target!=now.target)])
            if len(parts) > 0: 
                conflict_events[target_key].append(parts) 
    return conflict_events