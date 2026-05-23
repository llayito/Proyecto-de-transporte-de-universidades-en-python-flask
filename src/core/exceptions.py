class InvalidUsage(Exception):
    """Excepción para errores de negocio/uso inválido"""
    
    def __init__(self, message: str, status_code: int = 400, error_code: str = "INVALID_USAGE"):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        super().__init__(self.message)
    
    def to_dict(self):
        return {
            "success": False,
            "error": self.message,
            "error_code": self.error_code
        }