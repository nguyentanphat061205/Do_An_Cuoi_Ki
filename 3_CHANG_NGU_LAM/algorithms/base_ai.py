from abc import ABC, abstractmethod 

class BaseSearchAlgorithm(ABC): 
    def __init__(self, name):
        self.name = name 

    @abstractmethod 
    def solve(self, game_state): 
        """
        Đây là hàm duy nhất mà UI sẽ gọi. 
        INPUT (game_state): Một object chứa ma trận bản đồ hiện tại, tọa độ AI, tọa độ đích, vị trí vật cản/quái vật. 
        OUTPUT: Bắt buộc trả về một list các tọa độ là đường đi AI đã giải. Ví dụ: [(0,0), (0,1), (0,2), (1,2)...] 
        """
        pass 