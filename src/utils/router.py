from fastapi import APIRouter

def create_router(prefijo: str = '/api'):
    """ Funcion para crear un router con un prefijo dado """
    return APIRouter(prefix=prefijo)