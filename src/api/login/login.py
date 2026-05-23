from ...services import Login
from ...utils import create_router
from ...models import UserLogin

router = create_router()

@router.post('/login', tags=['login'])
async def inicio_sesion(data: UserLogin):
    result = Login.login(data)

    return result