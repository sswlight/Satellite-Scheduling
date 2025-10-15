import sys
from pathlib import Path
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')
sys.path.append(str(Path(__file__).parent.parent))

from models.visible_time import visible_time
from models.communication_time import communication_time
import tools.read as read
import tools.union as union
import tools.conflict as conflict
from schedule import schedule,random_schedule
from optimize import optimize
import csv
from tools.output import print_csv,print_figure
from tools.const import NORMAL_SCHEDULE,GREEDY_SCHEDULE,TARGET_NUMBER,SATELLITE_NUMBER,STATION_NUMBER,SINGLE_CONSTELLATION

a,b,c,d=TARGET_NUMBER,SATELLITE_NUMBER,STATION_NUMBER,SINGLE_CONSTELLATION



def main(item1, item2, item3,item4,multi):
    """
    程序主函数
    """
    global a,b,c,d
    a,b,c,d=item1, item2, item3,item4
    # 获取数据文件路径（指向data目录）
    visible_data_path = "data/target_visibility.txt"
    communication_data_path = "data/com.txt"
    satellites_data_path = "data/filtered_tles.txt"
    target_data_path = "data/target.txt"
    ground_station_path = "data/ground.txt"
    visited_satellites,satellites = read.read_satellites(satellites_data_path)
    stations = read.read_stations(ground_station_path)
    targets,upload_time,occupy_time = read.read_targets(target_data_path)
    # 调用函数来获取对象列表
    visible_events = read.read_visibility(visited_satellites,targets,visible_data_path)
    communication_events = read.read_communication(stations,visited_satellites,communication_data_path)

    
    
    
    # print(len(satellites),len(stations),len(targets))

    # # 保存结果到测试文件
    # read.save_to_file(targets, "data/test.txt")
    
    


    # # 将冲突事件按target_key分组写入文件
    # with open("data/conflicts.txt", "w", encoding="utf-8") as f:
    #     for target_key, events_list in conflict_events.items():
    #         f.write(f"{target_key}\n")  # 写入目标键
    #         for parts in events_list:
    #             for item in parts:
    #                 f.write(f"{item}\n")   # 写入单个冲突事件对象
    #             f.write("\n")  # 不同事件间空行分隔
    #         f.write("\n")  # 不同目标间空行分隔
    
    
    # scheduled_state,scheduled_events = schedule(targets,satellites,conflict_events,final_events)    
    # cnt=0
    # with open("output/answer.txt", "w", encoding="utf-8") as f:
    #     for target_key, events_list in scheduled_events.items():
    #         # f.write(f"{target_key}\n")  # 写入目标键
    #         # f.write(f"{scheduled_state[target_key]}\n")
    #         for item in events_list:
    #             f.write(f"{item}\n")   # 写入单个冲突事件对象
    #             cnt+=item.value
    #         # f.write("\n")  # 不同目标间空行分隔
    #     f.write(f"{cnt}")

    # cnt = 0
    # optimized_events = optimize(targets,satellites,final_events)
    # with open("output/answer1.txt", "w", encoding="utf-8") as f:
    #     for item in optimized_events:
    #         f.write(f"{item}\n")
    #         cnt+=item.value
    #     f.write(f"{cnt}")

    print("finished 1")
    final_events,final_events_extra=union.union_time(satellites,targets,visible_events,communication_events,upload_time,occupy_time)
    # # read.save_to_file(stations, "output/test1.txt")
    # # read.save_to_file(final_events, "output/test.txt")
    print("finished 2")
    conflict_events = conflict.conflict_time(satellites,final_events)
    print("finished 3")
    greedy_events = schedule(targets,satellites,conflict_events,final_events,GREEDY_SCHEDULE)
    print("finished 4")
    scheduled_events = schedule(targets,satellites,conflict_events,final_events,NORMAL_SCHEDULE)
    print("finished 5")
    random_events = random_schedule(targets,satellites,conflict_events,final_events)
    print("finished 6")
    optimized_events = optimize(targets,satellites,final_events_extra)
    # print("finished 7")
    # optimized_events2 = optimize(targets,satellites,final_events)
    # optimized_events2 = []
    print("finished 7")
    path,name=print_csv(greedy_events,scheduled_events,optimized_events,random_events,multi)
    print_figure(path,name)
    # print_figure(f"sat{SATELLITE_NUMBER}_gs{STATION_NUMBER}_tar{TARGET_NUMBER}",f"sat{SATELLITE_NUMBER}_gs{STATION_NUMBER}_tar{TARGET_NUMBER}.csv")
    return

if __name__ == '__main__':
    main(TARGET_NUMBER,SATELLITE_NUMBER,STATION_NUMBER,SINGLE_CONSTELLATION,0)