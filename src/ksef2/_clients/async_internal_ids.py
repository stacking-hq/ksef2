"""Async client for internal identifiers of a NIP context."""

from typing import final

from ksef2._clients._async_pager import AsyncPager
from ksef2._clients._pagination_cursor import ContinuationCursor
from ksef2._core.async_protocols import AsyncMiddleware
from ksef2._domain.models.base import validation_errors
from ksef2._domain.models.internal_ids import (
    CreateInternalIdRequest,
    InternalId,
    InternalIdsPage,
    InternalIdsQuery,
    UpdateInternalIdRequest,
)
from ksef2._domain.models.pagination import InternalIdParams, Page
from ksef2._endpoints.async_internal_ids import AsyncInternalIdsEndpoints
from ksef2._infra.mappers.internal_ids import from_spec, to_spec


@final
class AsyncInternalIdsClient:
    """API for creating, listing and renaming internal identifiers.

    Internal identifiers (``{nip}-{5 digits}``) name internal units of a NIP
    context. Every call needs the ``Owner`` or ``SubunitManage`` permission in
    that context.
    """

    def __init__(self, transport: AsyncMiddleware) -> None:
        """Create the client.

        Args:
            transport: Middleware chain used for requests to KSeF.
        """
        self._endpoints = AsyncInternalIdsEndpoints(transport)

    async def create(self, *, internal_id: str, name: str) -> None:
        """Create an internal identifier for the authenticated NIP context.

        Args:
            internal_id: Identifier in the ``{nip}-{5 digits}`` format.
            name: Name of the internal unit, 1–256 characters.

        Raises:
            KSeFValidationError: If ``internal_id`` or ``name`` has an invalid format.
        """
        with validation_errors():
            request = CreateInternalIdRequest(internal_id=internal_id, name=name)
        await self._endpoints.create(body=to_spec(request))

    async def update(self, *, internal_id: str, name: str) -> None:
        """Rename the internal unit behind an internal identifier.

        Args:
            internal_id: Identifier in the ``{nip}-{5 digits}`` format.
            name: New name of the internal unit, 1–256 characters.

        Raises:
            KSeFValidationError: If ``internal_id`` or ``name`` has an invalid format.
        """
        with validation_errors():
            request = UpdateInternalIdRequest(internal_id=internal_id, name=name)
        await self._endpoints.update(
            internal_id=request.internal_id, body=to_spec(request)
        )

    async def _query(
        self,
        *,
        filters: InternalIdsQuery,
        continuation_token: str | None,
        params: InternalIdParams | None,
    ) -> InternalIdsPage:
        parameters = params or InternalIdParams()
        return from_spec(
            await self._endpoints.query(
                body=to_spec(filters),
                continuation_token=continuation_token,
                **parameters.to_query_params(),
            )
        )

    def list(
        self,
        *,
        internal_id: str | None = None,
        name: str | None = None,
        params: InternalIdParams | None = None,
    ) -> AsyncPager[InternalId]:
        """List the internal identifiers of the authenticated NIP context.

        Nothing is requested until the result is consumed. Iterate it for every
        identifier, call ``pages()`` for page-sized lists, ``first_page()`` for one
        request only, or ``page()`` to walk it with a resumable cursor.

        Args:
            internal_id: Match this internal identifier.
            name: Match internal units with this name.
            params: Page size (10–100); defaults are used when ``None``.

        Returns:
            A paging object over the matching internal identifiers, sorted by identifier.

        Example:
            ```python
            async for internal_id in auth.internal_ids.list():
                print(internal_id.internal_id, internal_id.name)
            ```
        """
        filters = InternalIdsQuery(internal_id=internal_id, name=name)

        async def _fetch_page(cursor: str | None) -> Page[InternalId]:
            continuation_token = (
                None
                if cursor is None
                else ContinuationCursor.decode(
                    cursor, operation="internal_ids.list"
                ).continuation_token
            )
            response = await self._query(
                filters=filters,
                continuation_token=continuation_token,
                params=params,
            )
            return Page[InternalId](
                items=response.internal_ids,
                next_cursor=ContinuationCursor.encode_next(
                    operation="internal_ids.list",
                    continuation_token=response.continuation_token,
                ),
            )

        return AsyncPager(fetch_page=_fetch_page)
