class target_bind:
    """目标绑定
    """
    def __init__(self,
                 target:str,
                 lists:list):
        """初始化目标绑定
        """
        self.target = target
        self.lists = lists
    def __str__(self) -> str:
        return f"{self.target}\n{self.lists}"