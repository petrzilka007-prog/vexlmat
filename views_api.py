from http import HTTPStatus

from fastapi import APIRouter, Depends, Query
from lnbits.core.crud import get_user
from lnbits.core.models import WalletTypeInfo
from lnbits.decorators import require_admin_key
from loguru import logger
from starlette.exceptions import HTTPException

from .crud import (
    create_vexlmat,
    delete_vexlmat,
    get_vexlmat,
    get_vexlmats,
    update_vexlmat,
)
from .exchange_rates import fetch_fiat_exchange_rate
from .models import Vexlmat, CreateVexlmat

vexlmat_api_router = APIRouter()


@vexlmat_api_router.get("/api/v1/vexlmats")
async def api_vexlmats(
    wallet: WalletTypeInfo = Depends(require_admin_key),
    all_wallets: bool = Query(False),
) -> list[Vexlmat]:
    wallet_ids = [wallet.wallet.id]

    if all_wallets:
        user = await get_user(wallet.wallet.user)
        wallet_ids = user.wallet_ids if user else []

    return await get_vexlmats(wallet_ids)


@vexlmat_api_router.get("/api/v1/vexlmat/{vexlmat_id}")
async def api_vexlmat_retrieve(
    vexlmat_id, wallet: WalletTypeInfo = Depends(require_admin_key)
) -> Vexlmat:
    vexlmat = await get_vexlmat(vexlmat_id)

    if not vexlmat or vexlmat.wallet != wallet.wallet.id:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND,
            detail="Vexlmat configuration not found.",
        )

    return vexlmat


@vexlmat_api_router.post("/api/v1/vexlmat")
@vexlmat_api_router.put("/api/v1/vexlmat/{vexlmat_id}")
async def api_vexlmat_create_or_update(
    data: CreateVexlmat,
    wallet: WalletTypeInfo = Depends(require_admin_key),
    vexlmat_id=None,
) -> Vexlmat:
    fiat_currency = data.fiat_currency
    exchange_rate_provider = data.exchange_rate_provider
    try:
        await fetch_fiat_exchange_rate(
            currency=fiat_currency, provider=exchange_rate_provider
        )
    except Exception as exc:
        logger.error(exc)
        raise HTTPException(
            status_code=HTTPStatus.INTERNAL_SERVER_ERROR,
            detail=f"""
            Failed to fetch BTC/{fiat_currency} currency pair
            from `{exchange_rate_provider}`
            """,
        ) from exc

    if vexlmat_id:
        vexlmat = await get_vexlmat(vexlmat_id)
        if not vexlmat or vexlmat.wallet != wallet.wallet.id:
            raise HTTPException(
                status_code=HTTPStatus.NOT_FOUND,
                detail="Vexlmat configuration not found.",
            )

        for k, v in data.model_dump().items():
            setattr(vexlmat, k, v)
        vexlmat = await update_vexlmat(vexlmat)
    else:
        vexlmat = await create_vexlmat(wallet_id=wallet.wallet.id, data=data)

    assert vexlmat
    return vexlmat


@vexlmat_api_router.delete("/api/v1/vexlmat/{vexlmat_id}")
async def api_vexlmat_delete(
    vexlmat_id, wallet: WalletTypeInfo = Depends(require_admin_key)
) -> None:
    vexlmat = await get_vexlmat(vexlmat_id)

    if not vexlmat or vexlmat.wallet != wallet.wallet.id:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND,
            detail="Vexlmat configuration not found.",
        )

    await delete_vexlmat(vexlmat_id)
