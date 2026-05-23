from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import json
import os
from pathlib import Path

router = APIRouter(prefix='/api/viajes', tags=['viajes'])

# Ruta al archivo JSON
DATA_DIR = Path(__file__).parent.parent.parent / 'data'
VIAJES_FILE = DATA_DIR / 'viajes.json'

# Asegurar que el directorio existe
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Modelos de datos
class BuscarViajeRequest(BaseModel):
    origen: str
    destino: str
    distancia_km: float
    duracion_min: int

class SolicitarViajeRequest(BaseModel):
    viaje_id: int
    pasajero_id: int
    pasajero_nombre: str

class PublicarViajeRequest(BaseModel):
    conductor_id: int
    conductor_nombre: str
    origen: str
    destino: str
    fecha: str
    hora_salida: str
    precio: int
    asientos_disponibles: int
    observaciones: Optional[str] = None

# Función para leer viajes
def leer_viajes():
    if not VIAJES_FILE.exists():
        # Crear viajes de ejemplo
        viajes_ejemplo = [
            {
                "id": 1,
                "conductor_id": 1,
                "conductor_nombre": "Carlos Martínez",
                "origen": "Universidad Central",
                "destino": "Biblioteca Central",
                "fecha": "Hoy",
                "hora_salida": "8:00 AM",
                "precio": 2000,
                "asientos_disponibles": 3,
                "asientos_totales": 4,
                "calificacion": 4.8,
                "observaciones": "Puntualidad y buena música",
                "solicitudes": []
            },
            {
                "id": 2,
                "conductor_id": 2,
                "conductor_nombre": "Ana Rodríguez",
                "origen": "Centro",
                "destino": "Campus Sur",
                "fecha": "Hoy",
                "hora_salida": "9:30 AM",
                "precio": 1500,
                "asientos_disponibles": 2,
                "asientos_totales": 3,
                "calificacion": 4.9,
                "observaciones": "Viaje tranquilo",
                "solicitudes": []
            },
            {
                "id": 3,
                "conductor_id": 3,
                "conductor_nombre": "Juan Pérez",
                "origen": "Biblioteca",
                "destino": "Facultad Ingeniería",
                "fecha": "Hoy",
                "hora_salida": "10:15 AM",
                "precio": 1000,
                "asientos_disponibles": 4,
                "asientos_totales": 4,
                "calificacion": 4.7,
                "observaciones": "Llegada rápida",
                "solicitudes": []
            },
            {
                "id": 4,
                "conductor_id": 4,
                "conductor_nombre": "María López",
                "origen": "Campus Norte",
                "destino": "Universidad Central",
                "fecha": "Hoy",
                "hora_salida": "11:00 AM",
                "precio": 2500,
                "asientos_disponibles": 2,
                "asientos_totales": 5,
                "calificacion": 4.6,
                "observaciones": "Auto nuevo, espacio cómodo",
                "solicitudes": []
            }
        ]
        guardar_viajes(viajes_ejemplo)
        return viajes_ejemplo
    
    with open(VIAJES_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def guardar_viajes(viajes):
    with open(VIAJES_FILE, 'w', encoding='utf-8') as f:
        json.dump(viajes, f, indent=2, ensure_ascii=False)

@router.post('/buscar')
async def buscar_viajes(request: BuscarViajeRequest):
    """Busca viajes que coincidan con la ruta"""
    try:
        viajes = leer_viajes()
        
        # Filtrar viajes que coincidan con origen y destino (aproximado)
        resultados = []
        for viaje in viajes:
            # Coincidencia exacta o parcial en origen/destino
            origen_match = (request.origen.lower() in viaje['origen'].lower() or 
                           viaje['origen'].lower() in request.origen.lower())
            destino_match = (request.destino.lower() in viaje['destino'].lower() or 
                            viaje['destino'].lower() in request.destino.lower())
            
            if origen_match and destino_match and viaje['asientos_disponibles'] > 0:
                resultados.append({
                    "id": viaje['id'],
                    "conductor_nombre": viaje['conductor_nombre'],
                    "origen": viaje['origen'],
                    "destino": viaje['destino'],
                    "fecha": viaje['fecha'],
                    "hora_salida": viaje['hora_salida'],
                    "horario": viaje['hora_salida'],
                    "precio": f"${viaje['precio']:,}".replace(',', '.'),
                    "asientos_disponibles": viaje['asientos_disponibles'],
                    "calificacion": viaje['calificacion'],
                    "observaciones": viaje.get('observaciones', '')
                })
        
        return {
            "success": True,
            "viajes": resultados,
            "total": len(resultados)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post('/solicitar')
async def solicitar_viaje(request: SolicitarViajeRequest):
    """Solicita unirse a un viaje"""
    try:
        viajes = leer_viajes()
        
        for viaje in viajes:
            if viaje['id'] == request.viaje_id:
                # Verificar si ya solicitó
                for solicitud in viaje.get('solicitudes', []):
                    if solicitud['pasajero_id'] == request.pasajero_id:
                        return {
                            "success": False,
                            "message": "Ya has solicitado este viaje"
                        }
                
                # Agregar solicitud
                if 'solicitudes' not in viaje:
                    viaje['solicitudes'] = []
                
                viaje['solicitudes'].append({
                    "pasajero_id": request.pasajero_id,
                    "pasajero_nombre": request.pasajero_nombre,
                    "estado": "pendiente",
                    "fecha_solicitud": datetime.now().isoformat()
                })
                
                guardar_viajes(viajes)
                
                return {
                    "success": True,
                    "message": "Solicitud enviada correctamente"
                }
        
        return {
            "success": False,
            "message": "Viaje no encontrado"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post('/publicar')
async def publicar_viaje(request: PublicarViajeRequest):
    """Publica un nuevo viaje"""
    try:
        viajes = leer_viajes()
        
        nuevo_id = max([v['id'] for v in viajes], default=0) + 1
        
        nuevo_viaje = {
            "id": nuevo_id,
            "conductor_id": request.conductor_id,
            "conductor_nombre": request.conductor_nombre,
            "origen": request.origen,
            "destino": request.destino,
            "fecha": request.fecha,
            "hora_salida": request.hora_salida,
            "precio": request.precio,
            "asientos_disponibles": request.asientos_disponibles,
            "asientos_totales": request.asientos_disponibles,
            "calificacion": 5.0,
            "observaciones": request.observaciones or "",
            "solicitudes": []
        }
        
        viajes.append(nuevo_viaje)
        guardar_viajes(viajes)
        
        return {
            "success": True,
            "message": "Viaje publicado correctamente",
            "viaje_id": nuevo_id
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get('/mis-viajes/{usuario_id}')
async def mis_viajes(usuario_id: int):
    """Obtiene los viajes donde el usuario es conductor o pasajero"""
    try:
        viajes = leer_viajes()
        
        # Viajes como conductor
        como_conductor = [v for v in viajes if v['conductor_id'] == usuario_id]
        
        # Viajes como pasajero (donde haya solicitado)
        como_pasajero = []
        for viaje in viajes:
            for solicitud in viaje.get('solicitudes', []):
                if solicitud['pasajero_id'] == usuario_id:
                    como_pasajero.append({
                        "viaje": viaje,
                        "estado": solicitud['estado']
                    })
        
        return {
            "success": True,
            "como_conductor": como_conductor,
            "como_pasajero": como_pasajero
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))