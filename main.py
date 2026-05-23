from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from src.config import Config
from src.core import configure_logging, register_error_handlers
from src.api import init_app
from logging import getLogger, info, critical

logger = getLogger(__name__)

def create_app():
    """Funcion de fabrica para la creacion y configuracion de la aplicación FlaskAPI"""
    app = FastAPI()

    # Configurar CORS (ajustar origins en producción)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=Config.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Configurar logging
    configure_logging(Config)

    # Configuración de archivos estaticos como CSS, JS e Imagenes
    app.mount('/static', StaticFiles(directory='static'), name='static')

    # Inicializar rutas y manejadores de error
    try:
        # Iniciializa la API (equivalente a registrar blueprints)
        init_app(app)  # Esto registrará todos los blueprints y CORS
        
        # Register error handlers
        register_error_handlers(app)

        info("Aplicacion iniciada correctamente")

    except Exception as e:
        critical(f"Error durante la inicializacion de la app : {str(e)}", exc_info=True)
        raise

    return app

app = create_app()