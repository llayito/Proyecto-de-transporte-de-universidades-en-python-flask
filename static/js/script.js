// script.js - Manejo completo del login con redirección

async function autenticarAPI(username, password) {
    try {
        const response = await fetch('http://127.0.0.1:8000/api/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                username: username,
                password: password
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            // Guardar datos del usuario en localStorage/sessionStorage
            if (data.user) {
                sessionStorage.setItem('userLogged', JSON.stringify(data.user));
                localStorage.setItem('authToken', data.token || 'authenticated');
            }
            return { success: true, message: data.mensaje, userData: data.user };
        } else {
            return { success: false, message: data.error || 'Credenciales inválidas' };
        }
    } catch (error) {
        console.error('Error en autenticación:', error);
        return { success: false, message: 'Error de conexión con el servidor' };
    }
}

// Función para mostrar mensajes de error/success en el formulario
function mostrarMensaje(mensaje, tipo = 'error') {
    // Remover mensaje anterior si existe
    const mensajeExistente = document.querySelector('.form-message');
    if (mensajeExistente) {
        mensajeExistente.remove();
    }
    
    // Crear nuevo mensaje
    const messageDiv = document.createElement('div');
    messageDiv.className = `form-message form-message-${tipo}`;
    messageDiv.textContent = mensaje;
    
    // Estilos del mensaje
    messageDiv.style.cssText = `
        padding: 0.75rem 1rem;
        margin-bottom: 1rem;
        border-radius: 0.8rem;
        font-size: 0.85rem;
        font-weight: 500;
        text-align: center;
        animation: fadeSlideDown 0.3s ease-out;
    `;
    
    if (tipo === 'error') {
        messageDiv.style.background = 'rgba(248, 113, 113, 0.15)';
        messageDiv.style.border = '1px solid rgba(248, 113, 113, 0.4)';
        messageDiv.style.color = '#F87171';
    } else {
        messageDiv.style.background = 'rgba(52, 211, 153, 0.15)';
        messageDiv.style.border = '1px solid rgba(52, 211, 153, 0.4)';
        messageDiv.style.color = '#34D399';
    }
    
    // Insertar al inicio del formulario
    const form = document.getElementById('loginForm');
    form.insertBefore(messageDiv, form.firstChild);
    
    // Auto-eliminar después de 4 segundos
    setTimeout(() => {
        if (messageDiv) messageDiv.remove();
    }, 4000);
}

// Función para mostrar loading en el botón
function setLoading(button, isLoading) {
    if (isLoading) {
        button.disabled = true;
        const originalHTML = button.innerHTML;
        button.setAttribute('data-original', originalHTML);
        button.innerHTML = `
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" style="animation: spin 0.8s linear infinite; width: 18px; height: 18px;">
                <circle cx="12" cy="12" r="10" stroke-width="2"/>
                <path d="M12 2a10 10 0 0 1 10 10" stroke-width="2"/>
            </svg>
            Autenticando...
        `;
    } else {
        button.disabled = false;
        const original = button.getAttribute('data-original');
        if (original) {
            button.innerHTML = original;
        }
    }
}

// Función principal de login
async function handleLogin(event) {
    event.preventDefault();
    
    const username = document.getElementById('username').value.trim();
    const password = document.getElementById('password').value;
    const loginBtn = document.getElementById('loginBtn');
    
    // Validaciones básicas
    if (!username) {
        mostrarMensaje('Por favor, ingresa tu usuario o correo electrónico', 'error');
        document.getElementById('username').focus();
        return;
    }
    
    if (!password) {
        mostrarMensaje('Por favor, ingresa tu contraseña', 'error');
        document.getElementById('password').focus();
        return;
    }
    
    // Mostrar loading
    setLoading(loginBtn, true);
    
    try {
        // Llamar a la API
        const result = await autenticarAPI(username, password);
        
        if (result.success) {
            // Mostrar mensaje de éxito
            mostrarMensaje(`✅ ${result.message || 'Autenticación exitosa. Redirigiendo...'}`, 'success');
            
            // Guardar información del usuario si es necesario
            if (result.userData) {
                sessionStorage.setItem('userData', JSON.stringify(result.userData));
                sessionStorage.setItem('userRole', result.userData.rol || 'operador');
                sessionStorage.setItem('userName', result.userData.nombre || username);
            }
            
            // Redirigir después de 1 segundo (para que el usuario vea el mensaje)
            setTimeout(() => {
                // OPCIONES DE REDIRECCIÓN - Elige la que necesites:
                
                // Opción 1: Redirigir a layout principal (dashboard)
                window.location.href = '/inicio';
                
                // Opción 2: Redirigir según el rol del usuario
                /*
                const userRole = result.userData?.rol || 'operador';
                if (userRole === 'administrador') {
                    window.location.href = '../templates/admin_dashboard.html';
                } else if (userRole === 'operador') {
                    window.location.href = '../templates/operador_dashboard.html';
                } else {
                    window.location.href = '../templates/layout.html';
                }
                */
                
                // Opción 3: Redirigir a URL relativa diferente
                // window.location.href = '/dashboard';
                
                // Opción 4: Usar replace para no guardar el login en historial
                // window.location.replace('../templates/layout.html');
            }, 1000);
            
        } else {
            // Mostrar error
            mostrarMensaje(`❌ ${result.message}`, 'error');
            setLoading(loginBtn, false);
            // Limpiar campo contraseña por seguridad
            document.getElementById('password').value = '';
            document.getElementById('password').focus();
        }
    } catch (error) {
        console.error('Error en login:', error);
        mostrarMensaje('❌ Error inesperado. Intenta nuevamente.', 'error');
        setLoading(loginBtn, false);
    }
}

// Función para mostrar/ocultar contraseña
function setupPasswordToggle() {
    const toggleBtn = document.getElementById('togglePasswordBtn');
    const passwordInput = document.getElementById('password');
    
    if (toggleBtn && passwordInput) {
        toggleBtn.addEventListener('click', function() {
            const type = passwordInput.getAttribute('type') === 'password' ? 'text' : 'password';
            passwordInput.setAttribute('type', type);
            
            // Cambiar ícono
            const svgIcon = toggleBtn.querySelector('svg');
            if (svgIcon) {
                if (type === 'text') {
                    svgIcon.innerHTML = `
                        <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z" stroke-width="1.7"/>
                        <circle cx="12" cy="12" r="3" stroke-width="1.7"/>
                        <line x1="3" y1="3" x2="21" y2="21" stroke-width="1.7"/>
                    `;
                } else {
                    svgIcon.innerHTML = `
                        <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z" stroke-width="1.7"/>
                        <circle cx="12" cy="12" r="3" stroke-width="1.7"/>
                    `;
                }
            }
        });
    }
}

// Manejar tecla Enter en los inputs
function setupEnterKey() {
    const inputs = document.querySelectorAll('.input-field');
    inputs.forEach(input => {
        input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                e.preventDefault();
                handleLogin(e);
            }
        });
    });
}

// Verificar si ya hay una sesión activa
function checkExistingSession() {
    const userLogged = sessionStorage.getItem('userLogged');
    const authToken = localStorage.getItem('authToken');
    
    if (userLogged || authToken) {
        // Si ya hay sesión, redirigir directamente
        console.log('Sesión existente detectada, redirigiendo...');
        window.location.href = '../templates/layout.html';
        return true;
    }
    return false;
}

// Inicializar cuando el DOM esté listo
document.addEventListener('DOMContentLoaded', () => {
    // Verificar sesión existente (opcional)
    // checkExistingSession();
    
    // Configurar el formulario
    const form = document.getElementById('loginForm');
    if (form) {
        form.addEventListener('submit', handleLogin);
    }
    
    // Configurar toggle de contraseña
    setupPasswordToggle();
    
    // Configurar tecla Enter
    setupEnterKey();
    
    // Animación del botón (efecto hover mejorado)
    const loginBtn = document.getElementById('loginBtn');
    if (loginBtn) {
        loginBtn.addEventListener('mouseenter', () => {
            loginBtn.style.transform = 'translateY(-2px)';
        });
        loginBtn.addEventListener('mouseleave', () => {
            loginBtn.style.transform = 'translateY(0)';
        });
    }
});

// Función para logout (para usar en otras páginas)
window.logout = function() {
    sessionStorage.clear();
    localStorage.removeItem('authToken');
    localStorage.removeItem('userLogged');
    window.location.href = '/';
};