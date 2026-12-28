from fastapi import APIRouter

from .db import db
from .views import vexlmat_generic_router
from .views_api import vexlmat_api_router
from .views_lnurl import vexlmat_lnurl_router

vexlmat_static_files = [
    {
        "path": "/vexlmat/static",
        "name": "vexlmat_static",
    }
]

vexlmat_ext: APIRouter = APIRouter(prefix="/vexlmat", tags=["Vexlmat"])
vexlmat_ext.include_router(vexlmat_generic_router)
vexlmat_ext.include_router(vexlmat_api_router)
vexlmat_ext.include_router(vexlmat_lnurl_router)

__all__ = ["vexlmat_ext", "vexlmat_static_files", "db"]
