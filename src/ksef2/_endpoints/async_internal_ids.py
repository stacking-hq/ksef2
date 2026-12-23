"""Async raw endpoints for internal identifiers of a NIP context."""

from typing import Unpack, final

from pydantic import TypeAdapter

from ksef2._core import routes
from ksef2._domain.types import InternalIdQueryParams
from ksef2._endpoints.async_base import AsyncBaseEndpoints
from ksef2._infra.schema.api import spec

_QUERY_PARAMS = TypeAdapter(InternalIdQueryParams)


@final
class AsyncInternalIdsEndpoints(AsyncBaseEndpoints):
    """Raw internal identifier endpoints backed by generated schema models."""

    async def create(self, body: spec.CreateInternalIdRequest) -> None:
        """Create an internal identifier for the NIP context.

        Args:
            body: Request payload (``spec.CreateInternalIdRequest``).
        """
        _ = await self._transport.post(
            path=routes.InternalIdRoutes.CREATE,
            json=body.model_dump(mode="json", by_alias=True),
        )

    async def query(
        self,
        body: spec.QueryInternalIdsRequest,
        continuation_token: str | None = None,
        **params: Unpack[InternalIdQueryParams],
    ) -> spec.QueryInternalIdsResponse:
        """Fetch one page of internal identifiers defined for the NIP context.

        Args:
            body: Request payload (``spec.QueryInternalIdsRequest``).
            continuation_token: Token from the previous page's response; ``None`` requests the first page.
            **params: Optional query parameters (``InternalIdQueryParams``).

        Returns:
            The parsed KSeF response (``spec.QueryInternalIdsResponse``).
        """
        headers = (
            {"x-continuation-token": continuation_token} if continuation_token else None
        )
        return self._parse(
            await self._transport.post(
                path=routes.InternalIdRoutes.QUERY,
                params=self.build_params(params, _QUERY_PARAMS),
                headers=headers,
                json=body.model_dump(mode="json", by_alias=True, exclude_none=True),
            ),
            spec.QueryInternalIdsResponse,
        )

    async def update(
        self, internal_id: str, body: spec.UpdateInternalIdRequest
    ) -> None:
        """Rename the internal unit behind an internal identifier.

        Args:
            internal_id: Internal identifier to update.
            body: Request payload (``spec.UpdateInternalIdRequest``).
        """
        _ = await self._transport.post(
            path=routes.InternalIdRoutes.UPDATE.format(internalId=internal_id),
            json=body.model_dump(mode="json", by_alias=True),
        )
