from fastapi import FastAPI
from . import healt
from .paginas import templates_route
from .login import login
from .viajes import viajes

def init_app(app: FastAPI):
    """Function to initialize the API by including routers"""

    app.include_router(healt.router)
    app.include_router(templates_route.router)
    app.include_router(login.router)
    app.include_router(viajes.router)