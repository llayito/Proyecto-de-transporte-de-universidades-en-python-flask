from ..utils import create_router

router = create_router()

@router.get('/health', tags=['health'])
async def health_check():
    return {
        'status': 'success',
        'message': 'API is healthy'
    }