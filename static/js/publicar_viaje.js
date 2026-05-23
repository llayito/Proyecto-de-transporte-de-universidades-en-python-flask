let map;
let routingControl = null;
let currentRoute = null;

document.addEventListener('DOMContentLoaded', () => {
    const today = new Date().toISOString().split('T')[0];
    document.getElementById('date').min = today;
    document.getElementById('date').value = today;
    
    const now = new Date();
    now.setMinutes(now.getMinutes() + 30);
    const defaultTime = now.toTimeString().slice(0, 5);
    document.getElementById('time').value = defaultTime;
});

async function geocodeAddress(address) {
    try {
        const response = await fetch(`https://nominatim.openstreetmap.org/search?format=json&q=${encodeURIComponent(address)}&limit=1`);
        const data = await response.json();
        
        if (data && data.length > 0) {
            return {
                lat: parseFloat(data[0].lat),
                lng: parseFloat(data[0].lon),
                name: data[0].display_name
            };
        }
    } catch (error) {
        console.error('Error:', error);
    }
    return null;
}

async function showRoute() {
    const origin = document.getElementById('origin').value.trim();
    const destination = document.getElementById('destination').value.trim();
    
    if (!origin || !destination) {
        mostrarNotificacion('Ingresa origen y destino', 'error');
        return;
    }
    
    const originCoords = await geocodeAddress(origin);
    const destCoords = await geocodeAddress(destination);
    
    if (!originCoords || !destCoords) {
        mostrarNotificacion('No se encontraron las ubicaciones', 'error');
        return;
    }
    
    const mapContainer = document.getElementById('mapContainer');
    mapContainer.style.display = 'block';
    
    if (!map) {
        map = L.map('map').setView([originCoords.lat, originCoords.lng], 13);
        L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png', {
            attribution: '&copy; OpenStreetMap contributors'
        }).addTo(map);
    }
    
    if (routingControl) {
        map.removeControl(routingControl);
    }
    
    routingControl = L.Routing.control({
        waypoints: [
            L.latLng(originCoords.lat, originCoords.lng),
            L.latLng(destCoords.lat, destCoords.lng)
        ],
        routeWhileDragging: true,
        lineOptions: {
            styles: [{ color: '#3B82F6', weight: 5 }]
        },
        show: false
    }).addTo(map);
    
    routingControl.on('routesfound', function(e) {
        const route = e.routes[0];
        const distance = (route.summary.totalDistance / 1000).toFixed(1);
        const duration = Math.floor(route.summary.totalTime / 60);
        
        currentRoute = { distance, duration };
        
        document.getElementById('routeInfo').innerHTML = `
            📍 Distancia: ${distance} km | ⏱️ Duración: ${duration} minutos
        `;
        
        map.fitBounds([
            [originCoords.lat, originCoords.lng],
            [destCoords.lat, destCoords.lng]
        ]);
    });
}

async function publishTrip(event) {
    event.preventDefault();
    
    const userData = sessionStorage.getItem('userLogged');
    if (!userData) {
        mostrarNotificacion('Inicia sesión para publicar', 'error');
        window.location.href = '/';
        return;
    }
    
    const user = JSON.parse(userData);
    
    const origin = document.getElementById('origin').value.trim();
    const destination = document.getElementById('destination').value.trim();
    const date = document.getElementById('date').value;
    const time = document.getElementById('time').value;
    const price = document.getElementById('price').value;
    const seats = document.getElementById('seats').value;
    const observations = document.getElementById('observations').value;
    
    if (!origin || !destination || !date || !time || !price || !seats) {
        mostrarNotificacion('Completa todos los campos', 'error');
        return;
    }
    
    const submitBtn = document.querySelector('.btn-submit');
    const originalText = submitBtn.innerHTML;
    submitBtn.innerHTML = '⏳ Publicando...';
    submitBtn.disabled = true;
    
    try {
        const response = await fetch('/api/viajes/publicar', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                conductor_id: user.id,
                conductor_nombre: user.nombre,
                origen: origin,
                destino: destination,
                fecha: date === new Date().toISOString().split('T')[0] ? 'Hoy' : date,
                hora_salida: time,
                precio: parseInt(price),
                asientos_disponibles: parseInt(seats),
                observaciones: observations || ''
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            mostrarNotificacion('✅ Viaje publicado exitosamente', 'success');
            setTimeout(() => navigateTo('inicio'), 1500);
        } else {
            mostrarNotificacion('❌ Error: ' + data.message, 'error');
        }
    } catch (error) {
        mostrarNotificacion('❌ Error al publicar', 'error');
    } finally {
        submitBtn.innerHTML = originalText;
        submitBtn.disabled = false;
    }
}

document.getElementById('showMapBtn')?.addEventListener('click', showRoute);
document.getElementById('publishForm')?.addEventListener('submit', publishTrip);