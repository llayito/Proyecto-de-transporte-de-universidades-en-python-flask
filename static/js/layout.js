// Funciones globales de navegación y utilidades

// Cargar datos del usuario al iniciar
document.addEventListener('DOMContentLoaded', () => {
    const userData = sessionStorage.getItem('userLogged');
    if (userData) {
        const user = JSON.parse(userData);
        const userNameDisplay = document.getElementById('userNameDisplay');
        if (userNameDisplay) {
            userNameDisplay.textContent = user.nombre || 'Usuario';
        }
    } else {
        window.location.href = '/';
    }
    
    // Marcar página activa según URL
    markActivePage();
});

// Marcar página activa en el navbar
function markActivePage() {
    const currentPath = window.location.pathname;
    
    const routeToPage = {
        '/inicio': 'inicio',
        '/': 'inicio',
        '/index': 'inicio',
        '/buscar-ruta': 'buscar',
        '/publicar-viaje': 'publicar',
        '/mis-viajes': 'mis-viajes',
        '/mensajes': 'mensajes',
        '/perfil': 'perfil'
    };
    
    const currentPage = routeToPage[currentPath] || 'inicio';
    
    // Actualizar sidebar
    document.querySelectorAll('.nav-item').forEach(item => {
        item.classList.remove('active');
        if (item.getAttribute('data-page') === currentPage) {
            item.classList.add('active');
        }
    });
    
    // Actualizar mobile nav
    document.querySelectorAll('.mobile-nav-item').forEach(item => {
        item.classList.remove('active');
        if (item.getAttribute('data-page') === currentPage) {
            item.classList.add('active');
        }
    });
}

// Navegación entre páginas
function navigateTo(page) {
    const routes = {
        'inicio': '/inicio',
        'buscar': '/buscar-ruta',
        'mis-viajes': '/mis-viajes',
        'publicar': '/publicar-viaje',
        'mensajes': '/mensajes',
        'perfil': '/perfil'
    };
    
    if (routes[page]) {
        window.location.href = routes[page];
    }
}

// Logout
function logout() {
    sessionStorage.clear();
    localStorage.removeItem('authToken');
    localStorage.removeItem('userLogged');
    window.location.href = '/';
}

// Mostrar notificación elegante
function mostrarNotificacion(mensaje, tipo = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification notification-${tipo}`;
    notification.textContent = mensaje;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease-out';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// Event listeners para navegación
document.querySelectorAll('.nav-item, .mobile-nav-item').forEach(item => {
    item.addEventListener('click', (e) => {
        const page = item.getAttribute('data-page');
        if (page) {
            e.preventDefault();
            navigateTo(page);
        }
    });
});