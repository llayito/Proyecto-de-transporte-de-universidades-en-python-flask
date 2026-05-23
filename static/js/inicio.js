// Funciones específicas de la página de inicio

function searchRide() {
    window.location.href = '/buscar-ruta';
}

function publishRide() {
    window.location.href = '/publicar-viaje';
}

function joinTrip(tripId) {
    if (tripId) {
        window.location.href = `/viaje/${tripId}`;
    } else {
        window.location.href = '/buscar-ruta';
    }
}

function addRoute(routeName) {
    const userData = sessionStorage.getItem('userLogged');
    if (userData) {
        const user = JSON.parse(userData);
        const savedRoutes = JSON.parse(localStorage.getItem(`rutas_${user.id}`) || '[]');
        
        if (!savedRoutes.includes(routeName)) {
            savedRoutes.push(routeName);
            localStorage.setItem(`rutas_${user.id}`, JSON.stringify(savedRoutes));
            mostrarNotificacion(`✅ Ruta a "${routeName}" agregada a tus favoritos`, 'success');
        } else {
            mostrarNotificacion(`📍 "${routeName}" ya está en tus rutas favoritas`, 'info');
        }
    } else {
        mostrarNotificacion('Por favor, inicia sesión para guardar rutas', 'error');
    }
}

function saveRoute(routeName) {
    addRoute(routeName);
}