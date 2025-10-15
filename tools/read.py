import sys
from pathlib import Path
from datetime import datetime
import random

sys.stdout.reconfigure(encoding='utf-8')
sys.path.append(str(Path(__file__).parent.parent))

from models.visible_time import visible_time
from models.communication_time import communication_time
from tools.random_num import generate_random_time,generate_random_int
# from tools.const import TARGET_NUMBER,SATELLITE_NUMBER,STATION_NUMBER,SINGLE_CONSTELLATION
import re


def read_visibility(visited,targets,filename="target_visibility.txt"):
    """
    读取指定的文件，解析内容，并将其转换为 visible_time 对象的列表。
    """
    visibility_events = []
    print(f"--- 开始可见时间窗口读取文件: {filename} ---".encode(sys.stdout.encoding, errors='replace').decode())

    try:
        with open(filename, 'r', encoding='utf-8') as f:
            next(f)
            for line in f:
                clean_line = line.strip()
                if not clean_line or clean_line.startswith('#'):
                    continue
                parts = clean_line.split(',')
                if len(parts) == 5:
                    target, satellite, start, end, length = parts
                    if(satellite.strip() not in visited):
                        continue
                    if(target.strip() not in targets):
                        continue
                    start_time = datetime.strptime(start.strip(), "%Y-%m-%d %H:%M:%S.%f").timestamp()
                    end_time = datetime.strptime(end.strip(), "%Y-%m-%d %H:%M:%S.%f").timestamp()
                    length = float(length.strip())

                    event = visible_time(target.strip(), satellite.strip(), start_time, end_time, length)
                    visibility_events.append(event)
                else:
                    print(f"[警告] 忽略格式不符的行: {clean_line}")

    except FileNotFoundError:
        print(f"[错误] 找不到文件: {filename}。请确认文件是否存在于同一个目录下。".encode(sys.stdout.encoding, errors='replace').decode())
        return [] # 回傳一個空列表

    print(f"--- 读取完成，共转换了 {len(visibility_events)} 个对象 ---")
    return visibility_events

def read_communication(stations,visited,filename="com.txt"):
    """
    读取指定的文件，解析内容，并将其转换为 communication_time 对象的列表。
    """
    communication_events = []
    print(f"--- 开始读取通信时间窗口文件: {filename} ---".encode(sys.stdout.encoding, errors='replace').decode())

    try:
        with open(filename, 'r', encoding='utf-8') as f:
            next(f)
            for line in f:
                clean_line = line.strip()
                if not clean_line or clean_line.startswith('#'):
                    continue
                parts = clean_line.split(',')
                if (len(parts) == 5):
                    station,satellite, start, end, length = parts
                    if(station not in stations):
                        continue
                    if(satellite not in visited):
                        continue
                    start_time = datetime.strptime(start.strip(), "%Y-%m-%d %H:%M:%S.%f").timestamp()
                    end_time = datetime.strptime(end.strip(), "%Y-%m-%d %H:%M:%S.%f").timestamp()
                    length = float(length.strip())
                    event = communication_time(satellite.strip(), station.strip(), start_time, end_time, length)
                    communication_events.append(event)
                else:
                    if('Newark, DE, USA' in clean_line):
                        if('Newark, DE, USA' not in stations):
                            continue
                        satellite=parts[0]
                        if(satellite not in visited):
                            continue
                        station='Newark, DE, USA'
                        start_time = parts[4]
                        end_time = parts[5]
                        length = parts[6]
                        start_time = datetime.strptime(start.strip(), "%Y-%m-%d %H:%M:%S.%f").timestamp()
                        end_time = datetime.strptime(end.strip(), "%Y-%m-%d %H:%M:%S.%f").timestamp()
                        length = float(length.strip())
                        event = communication_time(satellite.strip(), station.strip(), start_time, end_time, length)
                        communication_events.append(event)
                    else:
                        print(f"[警告] 忽略格式不符的行: {clean_line}")

    except FileNotFoundError:
        print(f"[错误] 找不到文件: {filename}。请确认文件是否存在于同一个目录下。".encode(sys.stdout.encoding, errors='replace').decode())
        return [] # 回傳一個空列表

    print(f"--- 读取完成，共转换了 {len(communication_events)} 个对象 ---")
    return communication_events

def read_satellites(filename="filtered_tles.txt"):
    """
    读取卫星信息
    """
    from main import a,b,c,d
    TARGET_NUMBER,SATELLITE_NUMBER,STATION_NUMBER,SINGLE_CONSTELLATION=a,b,c,d
    visited_satellites={}
    with open(filename, 'r', encoding='utf-8') as f:
            lines = [line.strip()  for i, line in enumerate(f) if i % 3 == 0]
            
    random.shuffle(lines)

    if(SINGLE_CONSTELLATION==1):
        satellites = [line.strip()  for i, line in enumerate(lines) if ("FLOCK" in line)]
    else:    
        satellites = [line.strip()  for i, line in enumerate(lines) if i+1 <= SATELLITE_NUMBER]

    for satellite in satellites:
        visited_satellites[satellite] = 1
    return visited_satellites,satellites

def read_stations(filename):
    """
    读取地面站信息
    """
    from main import a,b,c,d
    TARGET_NUMBER,SATELLITE_NUMBER,STATION_NUMBER,SINGLE_CONSTELLATION=a,b,c,d
    stations=[]
    with open(filename, 'r', encoding='utf-8') as f:
        next(f)
        lines = [line for line in f]

    random.shuffle(lines)
    
    for i,line in enumerate(lines):
        if(i>=STATION_NUMBER):
            break
        parts = line.strip().split(',')
        if(len(parts)==3):
            stations.append(parts[0])
        else:
            if('Newark, DE, USA' in line.strip()):
                stations.append('Newark, DE, USA')
            else:
                print(f"[警告] 忽略格式不符的行: {line}")
    
    return stations

def read_targets(filename):
    """
    读取目标信息
    """
    from main import a,b,c,d
    TARGET_NUMBER,SATELLITE_NUMBER,STATION_NUMBER,SINGLE_CONSTELLATION=a,b,c,d
    targets=[]
    upload_time={}
    occupy_time={}
    now=[]
    with open(filename, 'r', encoding='utf-8') as f:
        next(f)
        lines = [line for line in f]

    random.shuffle(lines)
    # print(lines[TARGET_NUMBER-1])
    for i,line in enumerate(lines):
        # print(len(now))
        clean_line = line.strip()
        if not clean_line or clean_line.startswith('#'):
            continue
        parts = clean_line.split(',')
        # the number of targets
        target = parts[0]
        if i>= TARGET_NUMBER :
            break
        # parts.append(generate_random_time())
        # parts.append(generate_random_int())
        # now.append(parts)
        upload_time[str(parts[0])]=datetime.strptime(parts[3].strip(), "%Y-%m-%d %H:%M:%S.%f").timestamp()
        occupy_time[str(parts[0])]=float(parts[4].strip())
        targets.append(parts[0])

    # print(occupy_time['target1'],occupy_time['target2'])
    # with open("output/target.txt", 'w', encoding='utf-8') as f:
    #     f.write('Target_name,longitude,latitude,upload_time,occupy_time\n')
    #     for event in now:
    #         f.write(str(event[0])+','+str(event[1])+','+str(event[2])+','+str(event[3])+','+str(event[4])+'\n')
    # print(f"数据已成功保存")
    
    return targets,upload_time,occupy_time
def save_to_file(events, filename="test.txt"):
    """
    将时间对象列表保存到文本文件
    """
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            for event in events:
                f.write(str(event)+'\n')
        print(f"数据已成功保存至 {filename}")
    except Exception as e:
        print(f"[错误] 文件保存失败: {str(e)}")