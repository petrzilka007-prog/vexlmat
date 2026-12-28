import json
import secrets

import pytest_asyncio
from lnbits.core.crud import create_account, create_wallet

from ..crud import create_vexlmat, create_vexlmat_lnurl
from ..exchange_rates import exchange_rate_providers
from ..helpers import (
    generate_vexlmat_lnurl_secret,
    generate_vexlmat_lnurl_signature,
    prepare_lnurl_params,
    query_to_signing_payload,
)
from ..models import CreateVexlmat

exchange_rate_providers["dummy"] = {
    "name": "dummy",
    "domain": None,
    "api_url": None,
    "getter": lambda data, replacements: str(1e8),  # 1 BTC = 100000000 sats
}


@pytest_asyncio.fixture
async def vexlmat():
    user = await create_account()
    wallet = await create_wallet(user_id=user.id, wallet_name="vexlmat_test")
    data = CreateVexlmat(
        name="Test Vexlmat",
        fiat_currency="EUR",
        exchange_rate_provider="dummy",
        fee="0",
    )
    vexlmat = await create_vexlmat(data=data, wallet_id=wallet.id)
    return vexlmat


@pytest_asyncio.fixture
async def lnurl(vexlmat):
    query = {
        "tag": "withdrawRequest",
        "nonce": secrets.token_hex(10),
        "minWithdrawable": "50000",
        "maxWithdrawable": "50000",
        "defaultDescription": "test valid sig",
    }
    tag = query["tag"]
    params = prepare_lnurl_params(tag, query)
    payload = query_to_signing_payload(query)
    signature = generate_vexlmat_lnurl_signature(
        payload=payload,
        api_key_secret=vexlmat.api_key_secret,
        api_key_encoding=vexlmat.api_key_encoding,
    )
    secret = generate_vexlmat_lnurl_secret(vexlmat.api_key_id, signature)
    params = json.JSONEncoder().encode(params)
    lnurl = await create_vexlmat_lnurl(
        vexlmat=vexlmat, secret=secret, tag=tag, params=params, uses=1
    )
    return {
        "vexlmat": vexlmat,
        "lnurl": lnurl,
        "secret": secret,
    }
