from fastapi.responses import HTMLResponse
from fastapi import Request, APIRouter
from fastapi.templating import Jinja2Templates

router = APIRouter(prefix='')

# Configurar templates HTML
templates = Jinja2Templates(directory="templates")

@router.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@router.get("/inicio", response_class=HTMLResponse)
async def inicio(request: Request):
    return templates.TemplateResponse("inicio.html", {"request": request})

@router.get("/buscar-ruta", response_class=HTMLResponse)
async def inicio(request: Request):
    return templates.TemplateResponse("buscar_ruta.html", {"request": request})

@router.get("/publicar-viaje", response_class=HTMLResponse)
async def publicar_viaje(request: Request):
    return templates.TemplateResponse("publicar_viaje.html", {"request": request})

@router.get("/mis-viajes", response_class=HTMLResponse)
async def mis_viajes(request: Request):
    # Por ahora usa layout, después creas mis_viajes.html
    return templates.TemplateResponse("layout.html", {"request": request})

@router.get("/mensajes", response_class=HTMLResponse)
async def mensajes(request: Request):
    return templates.TemplateResponse("layout.html", {"request": request})

@router.get("/perfil", response_class=HTMLResponse)
async def perfil(request: Request):
    return templates.TemplateResponse("layout.html", {"request": request})