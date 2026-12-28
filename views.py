from fastapi import APIRouter, Depends, Request
from lnbits.core.models import User
from lnbits.decorators import check_user_exists
from lnbits.helpers import template_renderer
from starlette.responses import HTMLResponse

from .exchange_rates import exchange_rate_providers_serializable, fiat_currencies
from .helpers import get_callback_url


def vexlmat_renderer():
    return template_renderer(["vexlmat/templates"])


vexlmat_generic_router = APIRouter()


@vexlmat_generic_router.get("/", response_class=HTMLResponse)
async def index(req: Request, user: User = Depends(check_user_exists)):
    vexlmat_vars = {
        "callback_url": get_callback_url(req),
        "exchange_rate_providers": exchange_rate_providers_serializable,
        "fiat_currencies": fiat_currencies,
    }
    return vexlmat_renderer().TemplateResponse(
        "vexlmat/index.html",
        {
            "request": req,
            "user": user.model_dump_json(),
            "vexlmat_vars": vexlmat_vars,
        },
    )
