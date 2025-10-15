class visible_time:
    """可见时间窗口  
    """
    def __init__(self,
                target:str,
                satellite:str,
                start_time:float,
                end_time:float,
                length:float):
        """初始化时间窗口
        """
        self.target = target
        self.satellite = satellite
        self.start_time = start_time
        self.end_time = end_time
        self.length = length
    def __str__(self) -> str:
        return f"{self.target},{self.satellite},{self.start_time},{self.end_time},{self.length}"