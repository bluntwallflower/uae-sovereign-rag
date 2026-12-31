from dataclasses import dataclass
from typing import Literal

from fastapi import Depends, Header, HTTPException, status

from uae_sovereign_rag.config import get_settings

Role = Literal["reader", "approver", "auditor", "admin"]


@dataclass(frozen=True)
class Principal:
    user_id: str
    tenant_id: str
    roles: frozenset[str]
    group_ids: frozenset[str]


def _split_csv(value: str | None) -> frozenset[str]:
    if not value:
        return frozenset()
    return frozenset(item.strip() for item in value.split(",") if item.strip())


async def get_current_principal(
    x_mock_user_id: str | None = Header(default=None),
    x_mock_tenant_id: str | None = Header(default=None),
    x_mock_roles: str | None = Header(default=None),
    x_mock_groups: str | None = Header(default=None),
) -> Principal:
    settings = get_settings()

    if settings.auth_mode != "mock":
        raise HTTPException(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            detail="Entra ID JWT validation adapter not yet wired",
        )

    if not x_mock_user_id or not x_mock_tenant_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authentication headers",
        )

    return Principal(
        user_id=x_mock_user_id,
        tenant_id=x_mock_tenant_id,
        roles=_split_csv(x_mock_roles),
        group_ids=_split_csv(x_mock_groups),
    )


def require_role(*allowed_roles: Role):
    async def _check(principal: Principal = Depends(get_current_principal)) -> Principal:
        if not principal.roles.intersection(allowed_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient role permissions",
            )
        return principal

    return _check
