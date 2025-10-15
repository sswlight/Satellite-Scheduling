import random
from datetime import datetime, timedelta

def generate_random_time():
    start = datetime(2025, 8, 15, 0, 0, 0)  # 00:00:00
    end = datetime(2025, 8, 15, 23, 59, 59, 999000)  # 23:59:59.999
    
    time_delta = end - start
    total_microseconds = int(time_delta.total_seconds() * 1000000)
    
    random_micro = random.randint(0, total_microseconds)
    
    random_time = start + timedelta(microseconds=random_micro)
    
    formatted_time = random_time.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3] 
    
    return random_time

def generate_random_int():
    return random.randint(40, 300)