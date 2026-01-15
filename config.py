from dotenv import load_dotenv
import os

load_dotenv()

user = os.environ.get('DB_USER')
password = os.environ.get('DB_PASSWORD')
host = os.environ.get('DB_HOST')
port = os.environ.get('DB_PORT')
database = os.environ.get('DB_DATABASE_NAME')

DATABASE_URI = f'mysql+pymysql://{user}:{password}@{host}:{port}/{database}'