let map;
let routingControl = null;
let currentRoute = null;

// Puntos predefinidos
const defaultPoints = {
    'universidad central': { lat: 4.6097, lng: -74.0817, name: 'Universidad Central' },
    'biblioteca central': { lat: 4.6135, lng: -74.0750, name: 'Biblioteca Central' },
    'facultad ingeniería': { lat: 4.6070, lng: -74.0825, name: 'Facultad de Ingeniería' },
    'campus norte': { lat: 4.6250, lng: -74.0850, name: 'Campus Norte' },
    'campus sur': { lat: 4.5900, lng: -74.0780, name: 'Campus Sur' }
};

function initMap() {
    map = L.map('map').setView([4.6097, -74.0817], 13);
    
    L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png', {
        attribution: '&copy; OpenStreetMap contributors',
        subdomains: 'abcd',
        maxZoom: 19
    }).addTo(map);
    
    const geocoder = L.Control.geocoder({
        defaultMarkGeocode: false,
        placeholder: 'Buscar ubicación...'
    }).on('markgeocode', function(e) {
        const center = e.geocode.center;
        map.fitBounds(e.geocode.bbox);
        
        const activeElement = document.activeElement;
        if (activeElement.id === 'origin') {
            document.getElementById('origin').value = e.geocode.name;
        } else if (activeElement.id === 'destination') {
            document.getElementById('destination').value = e.geocode.name;
        }
    }).addTo(map);
}

async function geocodeAddress(address) {
    const lowerAddress = address.toLowerCase();
    for (const [key, point] of Object.entries(defaultPoints)) {
        if (lowerAddress.includes(key)) {
            return point;
        }
    }
    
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
        console.error('Error geocodificando:', error);
    }
    return null;
}

function drawRoute(originCoords, destCoords) {
    if (routingControl) {
        map.removeControl(routingControl);
    }
    
    routingControl = L.Routing.control({
        waypoints: [
            L.latLng(originCoords.lat, originCoords.lng),
            L.latLng(destCoords.lat, destCoords.lng)
        ],
        routeWhileDragging: true,
        showAlternatives: true,
        lineOptions: {
            styles: [{ color: '#3B82F6', opacity: 0.8, weight: 5 }]
        },
        show: false
    }).addTo(map);
    
    routingControl.on('routesfound', function(e) {
        const route = e.routes[0];
        const distance = (route.summary.totalDistance / 1000).toFixed(1);
        const duration = Math.floor(route.summary.totalTime / 60);
        
        currentRoute = {
            distance: distance,
            duration: duration,
            startAddress: document.getElementById('origin').value,
            endAddress: document.getElementById('destination').value
        };
        
        searchAvailableTrips(currentRoute);
    });
    
    setTimeout(() => {
        const bounds = L.latLngBounds([originCoords, destCoords]);
        map.fitBounds(bounds, { padding: [50, 50] });
    }, 500);
}

async function searchAvailableTrips(route) {
    const tripsList = document.getElementById('tripsList');
    const resultsCount = document.getElementById('resultsCount');
    
    tripsList.innerHTML = '<div class="loading-message">🔍 Buscando viajes disponibles...</div>';
    
    try {
        const response = await fetch('/api/viajes/buscar', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                origen: route.startAddress,
                destino: route.endAddress,
                distancia_km: parseFloat(route.distance),
                duracion_min: route.duration
            })
        });
        
        const data = await response.json();
        
        if (data.success && data.viajes.length > 0) {
            resultsCount.textContent = `${data.viajes.length} viajes encontrados`;
            displayTrips(data.viajes);
        } else {
            resultsCount.textContent = '0 viajes encontrados';
            tripsList.innerHTML = `
                <div class="no-results">
                    🚗 No hay viajes disponibles en esta ruta<br>
                    <small>¡Sé el primero en publicar un viaje!</small>
                </div>
            `;
        }
    } catch (error) {
        console.error('Error:', error);
        tripsList.innerHTML = '<div class="no-results">❌ Error al buscar viajes</div>';
    }
}

function displayTrips(trips) {
    const tripsList = document.getElementById('tripsList');
    
    tripsList.innerHTML = trips.map(trip => `
        <div class="trip-card-result" onclick="joinTrip(${trip.id})">
            <div class="trip-header">
                <span class="trip-rating">⭐ ${trip.calificacion || '4.8'}</span>
                <span class="trip-seats">🚗 ${trip.asientos_disponibles} asientos</span>
            </div>
            <h4>${trip.conductor_nombre || 'Conductor verificado'}</h4>
            <div class="trip-info">🕐 ${trip.hora_salida}</div>
            <div class="trip-info">📅 ${trip.fecha}</div>
            <div class="trip-price">💰 ${trip.precio} COP</div>
        </div>
    `).join('');
}

async function joinTrip(tripId) {
    const userData = sessionStorage.getItem('userLogged');
    if (!userData) {
        mostrarNotificacion('Por favor, inicia sesión', 'error');
        window.location.href = '/';
        return;
    }
    
    const user = JSON.parse(userData);
    
    if (confirm('¿Deseas solicitar este viaje?')) {
        try {
            const response = await fetch('/api/viajes/solicitar', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    viaje_id: tripId,
                    pasajero_id: user.id,
                    pasajero_nombre: user.nombre
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                mostrarNotificacion('✅ Solicitud enviada', 'success');
            } else {
                mostrarNotificacion('❌ Error: ' + data.message, 'error');
            }
        } catch (error) {
            mostrarNotificacion('❌ Error al enviar solicitud', 'error');
        }
    }
}

async function searchRoute() {
    const origin = document.getElementById('origin').value.trim();
    const destination = document.getElementById('destination').value.trim();
    
    if (!origin || !destination) {
        mostrarNotificacion('Ingresa origen y destino', 'error');
        return;
    }
    
    const searchBtn = document.getElementById('searchBtn');
    const originalText = searchBtn.innerHTML;
    searchBtn.innerHTML = '🔄 Buscando...';
    searchBtn.disabled = true;
    
    try {
        const originCoords = await geocodeAddress(origin);
        const destCoords = await geocodeAddress(destination);
        
        if (!originCoords || !destCoords) {
            mostrarNotificacion('No se encontraron las ubicaciones', 'error');
            return;
        }
        
        drawRoute(originCoords, destCoords);
    } catch (error) {
        mostrarNotificacion('Error en la búsqueda', 'error');
    } finally {
        searchBtn.innerHTML = originalText;
        searchBtn.disabled = false;
    }
}

function swapLocations() {
    const origin = document.getElementById('origin');
    const destination = document.getElementById('destination');
    const temp = origin.value;
    origin.value = destination.value;
    destination.value = temp;
}

// Event listeners
document.addEventListener('DOMContentLoaded', () => {
    initMap();
    document.getElementById('searchBtn').addEventListener('click', searchRoute);
    document.getElementById('swapBtn').addEventListener('click', swapLocations);
    
    document.getElementById('origin').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') searchRoute();
    });
    document.getElementById('destination').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') searchRoute();
    });
});