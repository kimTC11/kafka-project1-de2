import sys
import argparse
import datetime
import logging

dir_path = "/spark/99-project"
sys.path.insert(0, dir_path)

from src.code_base.app import AppBuilder
from src.code_base.run import ProcessBuilder
from src.load.realtime.strategy import KafkaLoader, RawEventCooker, PostgresSaver

parser = argparse.ArgumentParser()
parser.add_argument("--execution_date", "-execution_date", help="configuration spark execution_date", default=datetime.datetime.now().strftime('%Y-%m-%d'))
parser.add_argument("--env", "-env", help="configuration spark environment", default='prod')
args = parser.parse_args()

if __name__ == '__main__':
    process_date = args.execution_date
    env = args.env
    loader = KafkaLoader()
    cooker = RawEventCooker()
    saver = PostgresSaver()
    
    run = ProcessBuilder() \
        .set_loader(loader) \
        .set_cooker(cooker) \
        .set_saver(saver) \
        .build()
        
    app = AppBuilder('realtime-elt-streaming-to-bronze') \
        .set_time(process_date) \
        .set_process(run) \
        .set_config(env) \
        .build()
        
    app.run()
    app.spark.stop()
    logging.info("Stop application!")
