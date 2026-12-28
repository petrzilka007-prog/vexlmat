import secrets
import time
from uuid import uuid4

from .db import db
from .helpers import generate_vexlmat_lnurl_hash
from .models import Vexlmat, VexlmatLnurl, CreateVexlmat


async def create_vexlmat(data: CreateVexlmat, wallet_id: str) -> Vexlmat:
    vexlmat_id = uuid4().hex
    api_key_id = secrets.token_hex(8)
    api_key_secret = secrets.token_hex(32)
    api_key_encoding = "hex"
    vexlmat = Vexlmat(
        id=vexlmat_id,
        wallet=wallet_id,
        api_key_id=api_key_id,
        api_key_secret=api_key_secret,
        api_key_encoding=api_key_encoding,
        **data.model_dump(),
    )
    await db.insert("vexlmat.vexlmats", vexlmat)
    return vexlmat


async def get_vexlmat(vexlmat_id: str) -> Vexlmat | None:
    return await db.fetchone(
        "SELECT * FROM vexlmat.vexlmats WHERE id = :id",
        {"id": vexlmat_id},
        Vexlmat,
    )


async def get_vexlmat_by_api_key_id(api_key_id: str) -> Vexlmat | None:
    return await db.fetchone(
        "SELECT * FROM vexlmat.vexlmats WHERE api_key_id = :id",
        {"id": api_key_id},
        Vexlmat,
    )


async def get_vexlmats(wallet_ids: str | list[str]) -> list[Vexlmat]:
    if isinstance(wallet_ids, str):
        wallet_ids = [wallet_ids]
    q = ",".join([f"'{wallet_id}'" for wallet_id in wallet_ids])
    return await db.fetchall(
        f"SELECT * FROM vexlmat.vexlmats WHERE wallet IN ({q})",
        model=Vexlmat,
    )


async def update_vexlmat(vexlmat: Vexlmat) -> Vexlmat:
    await db.update("vexlmat.vexlmats", vexlmat)
    return vexlmat


async def delete_vexlmat(vexlmat_id: str) -> None:
    await db.execute(
        "DELETE FROM vexlmat.vexlmats WHERE id = :id", {"id": vexlmat_id}
    )


async def create_vexlmat_lnurl(
    *, vexlmat: Vexlmat, secret: str, tag: str, params: str, uses: int = 1
) -> VexlmatLnurl:
    vexlmat_lnurl_id = uuid4().hex
    lnurl_hash = generate_vexlmat_lnurl_hash(secret)
    now = int(time.time())
    vexlmat_lnurl = VexlmatLnurl(
        id=vexlmat_lnurl_id,
        vexlmat=vexlmat.id,
        wallet=vexlmat.wallet,
        hash=lnurl_hash,
        tag=tag,
        params=params,
        api_key_id=vexlmat.api_key_id,
        initial_uses=uses,
        remaining_uses=uses,
        created_time=now,
        updated_time=now,
    )
    await db.insert("vexlmat.vexlmat_lnurls", vexlmat_lnurl)
    return vexlmat_lnurl


async def get_vexlmat_lnurl(secret: str) -> VexlmatLnurl | None:
    lnurl_hash = generate_vexlmat_lnurl_hash(secret)
    return await db.fetchone(
        "SELECT * FROM vexlmat.vexlmat_lnurls WHERE hash = :hash",
        {"hash": lnurl_hash},
        VexlmatLnurl,
    )
