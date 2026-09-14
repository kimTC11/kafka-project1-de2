import logging
from pyspark.sql.session import SparkSession
from src.code_base import Loader, Cooker, Saver


# class process này bao gồm các thuộc tính loader, cooker, saver
# hàm run của class này sẽ chạy quá trình ETL chính (đóng vai trò là executor)
class Process:

    # khởi tạo cho các thuộc tính của một process
    # ban đầu được gán bằng None, chuẩn bị sẵn chỗ trống cho loader, cooker, saver
    def __init__(self, *args):
        self.loader = None
        self.cooker = None
        self.saver = None
        self.dim_date = None
        self.df = None

    # hàm chạy quá trình ETL chính, chạy tuần tự từ loader -> cooker -> saver
    def run(self, spark: SparkSession, *args, **kwargs):
        self.loader.run(spark, **kwargs)
        self.cooker.run(spark, self.loader, **kwargs)
        self.saver.run(spark, self.cooker, **kwargs)


# class này giúp cho quá trình khởi tạo của class process được dễ dàng hơn 
# các setter loader, cooker, save giúp cho việc chạy etl được
# thực hiện gián tiếp qua ProcessBuild. Trông liền mạch hơn
# nếu không có Builder (ProcessBuilder), code sẽ phải khai báo từng dòng biến rời rạc.
# có thể truy vết lỗi khó
class ProcessBuilder:

    # trong một object ProcessBuilder sẽ có attribute process
    # các hàm set ở dưới được return về các self (tức object ProcessBuilder)
    # => để thực hiện method chaining sau này (=> trông sẽ liền mạch hơn)
    def __init__(self):
        self.process = Process()
    
    def set_loader(self, loader: Loader):
        self.process.loader = loader
        return self
    
    def set_cooker(self, cooker: Cooker):
        self.process.cooker = cooker
        return self
    
    def set_saver(self, saver: Saver):
        self.process.saver = saver
        return self

    # đây là method cuối cùng để build ra process hoàn chỉnh
    # return về process hoàn chỉnh (bao gồm loader, cooker, saver đã được set)
    def build(self) -> Process:
        return self.process


