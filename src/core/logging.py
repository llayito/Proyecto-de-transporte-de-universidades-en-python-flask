import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path


def configure_logging(config):
    """Configure application logging with rotation and environment awareness"""
    
    # Crear directorio de logs si no existe
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # Determinar nivel según configuración
    level = logging.DEBUG if config.DEBUG else logging.INFO
    
    # Configurar logger root
    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    
    # Limpiar handlers existentes
    root_logger.handlers.clear()
    
    # Formato consistente
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Handler para consola (siempre)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)
    
    # Handler para archivo con rotación (solo si no estamos en test)
    if not getattr(config, "TESTING", False):
        file_handler = RotatingFileHandler(
            "logs/app.log",
            maxBytes=10_485_760,  # 10MB
            backupCount=5,
            encoding="utf-8"
        )
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)
    
    # Silenciar logs excesivos de librerías externas
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING) 