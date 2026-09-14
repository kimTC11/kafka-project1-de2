from src.code_base.strategy import *
from src.code_base.strategy.load import Loader


class Cooker(ABC):

    def __init__(self):
        self.df = None

    # tham số loader (datatype là class object Loader) được dùng để
    # lấy thông tin từ hàm run của load (dataframe được return lại)
    # để xử lí (transform)    
    def run(self, spark: SparkSession, loader: Loader, *args, **kwargs):        
        pass
    