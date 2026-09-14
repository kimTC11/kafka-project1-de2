import yaml
import datetime
import logging
import pyspark
from pyspark.sql.session import SparkSession
from src.code_base.run import Process


# class này đóng vai trò là class điều phối (orchestrator).
# nó có nhiệm vụ khởi tạo spark session, load config, 
# khởi tạo builder, set các thành phần (loader, cooker, saver) vào process thông qua builder
# cuối cùng build process và chạy run method của process (chạy etl)
class ETLApplication:
    
    def __init__(self, app_name: str):
        self.spark = None

        #khai báo các biến nội bộ, nên được sử dụng thông qua các hàm ở class này
        # "_" dấu gạch chân đơn chỉ là quy ước, không đảm bảo tính bảo mật thực sự
        ( 
            self._now, 
            self._config, 
            self._sql, 
            self._single_date,
            self._from_date, 
            self._to_date, 
            self._report_name 
        ) = [None for i in range(7)]

        self.process: Process | None = None
        self.app_name = app_name

    def create_spark(self):

        # tạo một đối tượng cấu hình
        # thiết lập các thông số dưới dạng key-value
        conf = pyspark.SparkConf()
        
        # sau khi đã setup xong tên app và thông số (config) thì bắt đầu build app 
        self.spark = SparkSession.builder.appName(self.app_name).config(conf=conf).getOrCreate()
        self.spark.sparkContext.setLogLevel("ERROR")

    def run(self, table_name=None, wtm=None, **kwargs):
        var_dim_datetime = datetime.datetime.strptime(self.single_date, '%Y-%m-%d').strftime('%Y%m%d')
        combined_kwargs = {
            **kwargs,
            'sql': self.sql,
            'var_from_date': self.from_date,
            'var_to_date': self.to_date,
            'var_dim_datetime': var_dim_datetime,
            'single_date': self.single_date,
            'report_name': self.report_name,
            'config': self.config,
            'table_name': table_name,
            'wtm': wtm
        }
        self.process.run(self.spark, **combined_kwargs)


    # Kiến thức về getter và setter
    # link: https://www.datacamp.com/tutorial/property-getters-setters
    @property
    def sql(self):
        return self._sql

    @property
    def config(self):
        return self._config

    @property
    def report_name(self):
        return self._report_name

    @property
    def now(self):
        return self._now

    @property
    def single_date(self):
        return self._single_date

    @property
    def from_date(self):
        return self._from_date

    @property
    def to_date(self):
        return self._to_date

    @now.setter
    def now(self, now):
        self._now = now
        date = datetime.datetime.strptime(now, '%Y-%m-%d')
        self.single_date = now 
        print("single_date: ", self.single_date)
        self.from_date = now
        print("from_date: ", self.from_date)
        self.to_date = (date + datetime.timedelta(1)).strftime('%Y-%m-%d')
        print("to_date: ", self.to_date)
    
    @single_date.setter
    def single_date(self, single_date):
        self._single_date = single_date
    
    @from_date.setter
    def from_date(self, from_date):
        self._from_date = from_date

    @to_date.setter
    def to_date(self, to_date):
        self._to_date = to_date
    
    @config.setter
    def config(self, config):
        self._config = config

    @sql.setter
    def sql(self, sql):
        self._sql = sql

    @report_name.setter
    def report_name(self, report_name):
        self._report_name = report_name

    def __str__(self):
        pass


class AppBuilder:
    def __init__(self, app_name: str):
        self.app = ETLApplication(app_name)

    def set_time(self, now: str):
        
        # self.app.now được hiểu là
        # @now.setter
        # def now(self, now):
        self.app.now = now
        return self

    def set_config(self,env):
        
        # lấy các thông số trong file yaml
        # biến env là dùng để xác định đó là file dành cho prod, uat, test...
        yaml_file = f'/spark/99-project/src/config/config_{env}.yaml'
        try:
            with open (yaml_file, 'r') as f:
                config = yaml.load(f, Loader = yaml.FullLoader)
        except FileNotFoundError:
            logging.error("File config not found.")
        except Exception as e:
            logging.error("An error occured:")
        self.app.config = config

        # sau khi đã có config đầy, khởi tạo spark app (check ở trên)
        self.app.create_spark()
        return self

    # đọc file sql đã được viết sẵn
    # đã đưa sẵn path file cố định
    def set_sql(self, path: str, type='dwh'):
        file_path = f'/opt/spark/etl-pyspark-code/src/config/sql_query/{type}/{path}'
        try:
            with open(file_path, 'r') as sql_file:
                self.app.sql = sql_file.read()
        except FileNotFoundError:
            logging.error("File sql not found.")
        except Exception as e:
            logging.error("An error occurred: ", e)
        return self
    
    def set_report(self, name: str):
        self.app.report_name = name
        return self

    def set_process(self, process: Process):
        self.app.process = process
        return self

    # Sau khi đã setup xong hết tất cả các thông số,
    # AppBuilder đã hoàn thành xong quá trình setup và return về app (class ETLApplication) ở cuối
    def build(self) -> ETLApplication:
        return self.app
    



            

        
    