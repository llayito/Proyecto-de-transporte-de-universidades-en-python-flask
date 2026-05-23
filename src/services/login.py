from ..repositories import Databasesql
from ..models import UserLogin

class Login:
    @staticmethod
    def login(data: UserLogin):
        try:
            with Databasesql("../../data/database.json") as db:
                # Opción 1: Usar el método query() para filtrar
                usuarios = db.query('usuarios', {'nombre': data.username, 'password': data.password})
                
                if usuarios:
                    user = usuarios[0] 
                    return {
                        "success": True,
                        "user": user,
                        "message": "Login exitoso"
                    }
                else:
                    return {
                        "success": False,
                        "message": "Usuario o contraseña incorrectos"
                    }
                    
        except Exception as e:
            return {
                "success": False,
                "message": f"Error en la autenticación: {str(e)}"
            }