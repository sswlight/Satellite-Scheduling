class communication_time:
    """通信时间窗口  
    """
    def __init__(self,
                satellite:str,
                station:str,
                start_time:float,
                end_time:float,
                length:float):
        """初始化时间窗口
        """
        self.satellite = satellite
        self.station = station
        self.start_time = start_time
        self.end_time = end_time
        self.length = length
    def __str__(self) -> str:
        return f"{self.satellite},{self.station},{self.start_time},{self.end_time},{self.length}"