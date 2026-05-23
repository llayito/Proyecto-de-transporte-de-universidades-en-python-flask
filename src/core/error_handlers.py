from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException
import logging
from .exceptions import InvalidUsage
from ..config import Config

logger = logging.getLogger(__name__)


def register_error_handlers(app: FastAPI):
    """Register all error handlers for the application"""
    
    # 1. Error de negocio personalizado
    @app.exception_handler(InvalidUsage)
    async def invalid_usage_handler(request: Request, exc: InvalidUsage):
        logger.warning(f"InvalidUsage: {exc.message} - Path: {request.url.path}")
        return JSONResponse(
            status_code=exc.status_code,
            content=exc.to_dict()
        )
    
    # 2. Error de validación de request (422)
    @app.exception_handler(RequestValidationError)
    async def validation_handler(request: Request, exc: RequestValidationError):
        logger.error(f"Validation error: {exc.errors()} - Path: {request.url.path}")
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "success": False,
                "error": "Validation error",
                "error_code": "VALIDATION_ERROR",
                "details": exc.errors()
            }
        )
    
    # 3. Error HTTP (404, 403, etc.)
    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        logger.warning(f"HTTP {exc.status_code}: {exc.detail} - Path: {request.url.path}")
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "error": exc.detail,
                "error_code": f"HTTP_{exc.status_code}"
            }
        )
    
    # 4. Error 500 global (captura cualquier excepción no manejada)
    @app.exception_handler(Exception)
    async def global_handler(request: Request, exc: Exception):
        config: Config = request.app.state.config
        
        logger.critical(f"Unhandled exception: {str(exc)}", exc_info=True)
        
        # En desarrollo mostrar detalles, en producción mensaje genérico
        if config.DEBUG:
            content = {
                "success": False,
                "error": str(exc),
                "error_code": "INTERNAL_ERROR"
            }
        else:
            content = {
                "success": False,
                "error": "Internal server error",
                "error_code": "INTERNAL_ERROR"
            }
        
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=content
        )