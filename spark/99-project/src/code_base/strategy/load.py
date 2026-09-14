from src.code_base.strategy import * 

class Loader(ABC):
    def __init__(self):
        self.dim_date = None

    def run(self, spark: SparkSession, *arg, **kwargs):
        pass

# def __init__(self): đây là khởi tạo các thuộc tính chung (constructor function).
# hàm này sẽ được chạy ngay khi class được khởi tạo

# tham số đầu tiên của method __innit__ này sẽ luôn là self, để đại diện cho chính object được khởi tạo từ class
# => cho phép truy cập đến dữ liệu của đối tượng đó thông qua self.tên_thuộc_tính (nếu cần)
# và cách ta lưu trữ các attributes nằm trong mỗi instance

# quy ước về gạch chân đơn "_" và gạch chân kép "__" trong python: https://docs.python.org/3/tutorial/classes.html#tut-private
# gạch đơn _ : nếu một thuộc tính được gạch chân đơn ở đằng trước (prefix) thì có nghĩa đó là biến nội bộ (pri)

# *args và **kwargs: tham số động (dynamic parameters), cho phép method nhận số lượng tham số bất kỳ (nguồn: https://mimo.org/glossary/python/args-kwargs)
# Nên sử dụng khi: chưa rõ cụ thể bao nhiêu tham số cần truyền vào method
# hoặc khi muốn method có tính linh hoạt cao ngay khi các requirements thay đổi, 
# không cần phải động chạm vào code quá nhiều
# 