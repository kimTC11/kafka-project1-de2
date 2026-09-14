from src.code_base.strategy import *
from src.code_base.strategy.cook import Cooker


class Saver(ABC):
    
    def __init__(self):
        self.df = None

    # tham số cooker (datatype là class object Cooker) được dùng để
    # lấy thông tin từ hàm run của cooker (dataframe được return lại)
    # để lưu trữ (save)
    def run(self, cooker: Cooker, *args, **kwargs):
        pass