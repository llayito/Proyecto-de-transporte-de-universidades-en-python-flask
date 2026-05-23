import os
from dotenv import load_dotenv
from typing import List

load_dotenv()

class Config:
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    DEBUG = False
    TESTING = False

    CORS_ORIGINS: List[str] = ["*"]

    # Servidor
    DB_SERVER = os.getenv('SQLSERVER')

    # Puerto
    DB_PORT = os.getenv('SQLPORT')

    # Bases de datos
    DB_NAME = os.getenv('SQLDATABASE')

    # Usuarios de bases de datos
    DB_USER = os.getenv('SQLUSER')

    # Contraseñas de bases de datos
    DB_PASSWORD = os.getenv('SQLPWD')