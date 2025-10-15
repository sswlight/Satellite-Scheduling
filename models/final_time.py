import math
import sys
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass

sys.stdout.reconfigure(encoding='utf-8')
sys.path.append(str(Path(__file__).parent.parent))

from tools.const import TIME_CONST

@dataclass
class final_time:
    """时间可见窗口  
    """
    def __init__(self,
                target:str,
                station:str,
                satellite:str,
                start_time:float,
                end_time:float,
                length:float,
                upload_time:float,):
        """初始化时间窗口
        """
        self.target = target
        self.station = station
        self.satellite = satellite
        self.start_time = start_time
        self.end_time = end_time
        self.length = length
        self.priority = 100
        self.value = math.exp(-TIME_CONST*(start_time-upload_time))*self.priority
        self.latency = start_time-upload_time
    def __str__(self) -> str:
        return f"{self.target},{self.latency}"
        # return f"{self.target},{self.value:.9f},{self.station},{self.satellite},{self.start_time},{self.end_time},{self.length},{self.latency}"
    
    def __hash__(self):
        return hash(self.target) 
    
    def __eq__(self, other):
        return self.target == other.target  