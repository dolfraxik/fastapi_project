from fastapi import FastAPI  # type: ignore
from fastapi.middleware.cors import CORSMiddleware # type: ignore
from fastapi.staticfiles import StaticFiles # type: ignore


from .config import settings
from .database import init_db
from .routes import products_router, categories_router, cart_router

app = FastAPI(title=settings.app_name, debug=settings.debug, docs_url='/api/docs', redoc_urls='api/redoc')

app.add_middleware(
    CORSMiddleware,
        allow_origins = settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
)

app.mount('/static', StaticFiles(directory=settings.static_dir), name='static')

app.include_router(products_router)
app.include_router(categories_router)
app.include_router(cart_router)



@app.get('/')
def root():
    return {'ok': True}

