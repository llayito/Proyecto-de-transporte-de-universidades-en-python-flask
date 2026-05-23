import json
import os
import logging
from pathlib import Path

class Databasesql:
    def __init__(self, json_file_path=None):
        """
        Inicializa el gestor de base de datos JSON.
        
        Args:
            json_file_path: Ruta al archivo JSON. Si no se especifica,
                           usa 'data/database.json' por defecto.
        """
        if json_file_path is None:
            # Ruta por defecto: carpeta 'data' en el directorio actual
            base_dir = Path(__file__).parent.parent
            self.json_path = base_dir / 'data' / 'database.json'
        else:
            self.json_path = Path(json_file_path)
        
        self.connect = None  # Para mantener compatibilidad, ahora es la ruta al archivo
        self.data = None
        self._ensure_directory_exists()
        self._ensure_json_file_exists()

    def _ensure_directory_exists(self):
        """Crea el directorio para el archivo JSON si no existe."""
        directory = self.json_path.parent
        if not directory.exists():
            directory.mkdir(parents=True, exist_ok=True)
            logging.info(f"Directorio creado: {directory}")

    def _ensure_json_file_exists(self):
        """
        Asegura que el archivo JSON existe con la estructura mínima.
        Si no existe, lo crea con datos iniciales de ejemplo.
        """
        if not self.json_path.exists():
            initial_data = {
                "usuarios": [
                    {
                        "id": 1,
                        "nombre": "admin",
                        "email": "admin@logimove.com",
                        "password": "admin123",
                        "rol": "administrador",
                        "activo": True
                    },
                    {
                        "id": 2,
                        "nombre": "operador",
                        "email": "operador@logimove.com",
                        "password": "operador123",
                        "rol": "operador",
                        "activo": True
                    }
                ],
                "vehiculos": [],
                "rutas": [],
                "conductores": [],
                "viajes": []
            }
            self._write_json(initial_data)
            logging.info(f"Archivo JSON creado en: {self.json_path}")

    def _read_json(self):
        """Lee y retorna el contenido del archivo JSON."""
        try:
            with open(self.json_path, 'r', encoding='utf-8') as file:
                return json.load(file)
        except json.JSONDecodeError as e:
            logging.error(f"Error al decodificar JSON: {str(e)}")
            raise ValueError(f"Archivo JSON corrupto: {str(e)}")
        except Exception as e:
            logging.error(f"Error al leer archivo JSON: {str(e)}")
            raise IOError(f"No se pudo leer el archivo: {str(e)}")

    def _write_json(self, data):
        """
        Escribe datos en el archivo JSON.
        
        Args:
            data: Diccionario con la estructura de datos a guardar.
        """
        try:
            with open(self.json_path, 'w', encoding='utf-8') as file:
                json.dump(data, file, indent=2, ensure_ascii=False)
        except Exception as e:
            logging.error(f"Error al escribir archivo JSON: {str(e)}")
            raise IOError(f"No se pudo escribir en el archivo: {str(e)}")

    def conexion_db(self):
        """
        Simula una conexión a la base de datos.
        En realidad, carga el archivo JSON en memoria.
        """
        try:
            self.data = self._read_json()
            logging.info(f"Conexión exitosa al archivo JSON: {self.json_path}")
            return self.json_path  # Retorna la ruta para mantener compatibilidad
        except Exception as e:
            error_message = f'Error al conectar con el archivo JSON: {str(e)}'
            logging.error(error_message)
            raise ConnectionError(error_message)

    def get_all(self, collection_name):
        """
        Obtiene todos los registros de una colección.
        
        Args:
            collection_name: Nombre de la colección (ej: 'usuarios', 'vehiculos')
        
        Returns:
            Lista de registros de la colección.
        """
        if self.data is None:
            self.conexion_db()
        
        return self.data.get(collection_name, [])

    def get_by_id(self, collection_name, id_value, id_field='id'):
        """
        Obtiene un registro por su ID.
        
        Args:
            collection_name: Nombre de la colección
            id_value: Valor del ID a buscar
            id_field: Nombre del campo ID (por defecto 'id')
        
        Returns:
            Registro encontrado o None.
        """
        collection = self.get_all(collection_name)
        for item in collection:
            if item.get(id_field) == id_value:
                return item
        return None

    def insert(self, collection_name, data):
        """
        Inserta un nuevo registro en una colección.
        
        Args:
            collection_name: Nombre de la colección
            data: Diccionario con los datos a insertar
        
        Returns:
            El registro insertado con su ID asignado.
        """
        if self.data is None:
            self.conexion_db()
        
        # Asignar un nuevo ID autoincremental
        collection = self.data.get(collection_name, [])
        if collection:
            max_id = max((item.get('id', 0) for item in collection), default=0)
            data['id'] = max_id + 1
        else:
            data['id'] = 1
        
        collection.append(data)
        self.data[collection_name] = collection
        self._write_json(self.data)
        logging.info(f"Registro insertado en '{collection_name}' con ID: {data['id']}")
        return data

    def update(self, collection_name, id_value, updated_data, id_field='id'):
        """
        Actualiza un registro existente.
        
        Args:
            collection_name: Nombre de la colección
            id_value: Valor del ID del registro a actualizar
            updated_data: Diccionario con los campos a actualizar
            id_field: Nombre del campo ID
        
        Returns:
            True si se actualizó, False si no se encontró.
        """
        if self.data is None:
            self.conexion_db()
        
        collection = self.data.get(collection_name, [])
        for i, item in enumerate(collection):
            if item.get(id_field) == id_value:
                # Mantener el ID original
                updated_data[id_field] = id_value
                collection[i] = {**item, **updated_data}
                self.data[collection_name] = collection
                self._write_json(self.data)
                logging.info(f"Registro actualizado en '{collection_name}' con ID: {id_value}")
                return True
        
        logging.warning(f"No se encontró registro con ID {id_value} en '{collection_name}'")
        return False

    def delete(self, collection_name, id_value, id_field='id'):
        """
        Elimina un registro de una colección.
        
        Args:
            collection_name: Nombre de la colección
            id_value: Valor del ID a eliminar
            id_field: Nombre del campo ID
        
        Returns:
            True si se eliminó, False si no se encontró.
        """
        if self.data is None:
            self.conexion_db()
        
        collection = self.data.get(collection_name, [])
        original_length = len(collection)
        collection = [item for item in collection if item.get(id_field) != id_value]
        
        if len(collection) < original_length:
            self.data[collection_name] = collection
            self._write_json(self.data)
            logging.info(f"Registro eliminado en '{collection_name}' con ID: {id_value}")
            return True
        
        logging.warning(f"No se encontró registro con ID {id_value} en '{collection_name}'")
        return False

    def query(self, collection_name, filters=None):
        """
        Realiza una búsqueda con filtros en una colección.
        
        Args:
            collection_name: Nombre de la colección
            filters: Diccionario con los filtros (ej: {'nombre': 'admin', 'activo': True})
        
        Returns:
            Lista de registros que cumplen los filtros.
        """
        collection = self.get_all(collection_name)
        
        if not filters:
            return collection
        
        results = []
        for item in collection:
            match = True
            for key, value in filters.items():
                if item.get(key) != value:
                    match = False
                    break
            if match:
                results.append(item)
        
        return results

    def close_connection(self):
        """
        Cierra la "conexión" y limpia los datos en memoria.
        """
        self.data = None
        self.connect = None
        logging.info("Conexión JSON cerrada (datos liberados de memoria).")

    def __enter__(self):
        self.conexion_db()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close_connection()


# Ejemplo de uso:
if __name__ == "__main__":
    # Configurar logging básico para pruebas
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    
    # Usar el gestor de base de datos JSON
    with Databasesql() as db:
        # Obtener todos los usuarios
        usuarios = db.get_all('usuarios')
        print("Usuarios:", usuarios)
        
        # Buscar un usuario por ID
        admin = db.get_by_id('usuarios', 1)
        print("Admin encontrado:", admin)
        
        # Insertar nuevo usuario
        nuevo_usuario = {
            "nombre": "juan_perez",
            "email": "juan@logimove.com",
            "password": "juan123",
            "rol": "conductor",
            "activo": True
        }
        inserted = db.insert('usuarios', nuevo_usuario)
        print("Usuario insertado:", inserted)
        
        # Buscar con filtros
        admins = db.query('usuarios', {'rol': 'administrador'})
        print("Administradores:", admins)
        
        # Actualizar un usuario
        db.update('usuarios', 2, {"activo": False, "email": "nuevo_email@logimove.com"})
        
        # Verificar la actualización
        usuario_actualizado = db.get_by_id('usuarios', 2)
        print("Usuario actualizado:", usuario_actualizado)