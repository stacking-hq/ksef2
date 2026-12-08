import asyncio

import pytest

from ksef2 import KSeFValidationError
from ksef2._clients.async_internal_ids import AsyncInternalIdsClient
from ksef2._clients.internal_ids import InternalIdsClient
from ksef2._core.routes import InternalIdRoutes
from ksef2._domain.models.internal_ids import InternalId
from ksef2._domain.models.pagination import InternalIdParams
from ksef2._endpoints.internal_ids import InternalIdsEndpoints
from ksef2._infra.schema.api import spec
from tests.unit.fakes.transport import AsyncFakeTransport, FakeTransport

_INTERNAL_ID = "5265877635-12345"
_SECOND_INTERNAL_ID = "5265877635-12346"


def _item(internal_id: str, name: str) -> dict[str, str]:
    return {
        "id": internal_id,
        "name": name,
        "dateCreated": "2026-12-01T10:00:00+00:00",
    }


class TestInternalIdsClient:
    def test_create_sends_identifier_and_name(
        self, fake_transport: FakeTransport
    ) -> None:
        fake_transport.enqueue(status_code=204, content=b"")

        InternalIdsClient(fake_transport).create(
            internal_id=_INTERNAL_ID, name="Oddział Kraków"
        )

        call = fake_transport.calls[0]
        assert call.method == "POST"
        assert call.path == InternalIdRoutes.CREATE
        assert call.json == {"id": _INTERNAL_ID, "name": "Oddział Kraków"}

    @pytest.mark.parametrize(
        ("internal_id", "name"),
        [("5265877635", "Unit"), ("5265877635-1234", "Unit"), (_INTERNAL_ID, "")],
    )
    def test_create_rejects_invalid_input_before_request(
        self, fake_transport: FakeTransport, internal_id: str, name: str
    ) -> None:
        with pytest.raises(KSeFValidationError):
            InternalIdsClient(fake_transport).create(internal_id=internal_id, name=name)

        assert fake_transport.calls == []

    def test_update_renames_identifier(self, fake_transport: FakeTransport) -> None:
        fake_transport.enqueue(status_code=204, content=b"")

        InternalIdsClient(fake_transport).update(
            internal_id=_INTERNAL_ID, name="Oddział Gdańsk"
        )

        call = fake_transport.calls[0]
        assert call.method == "POST"
        assert call.path == f"/internal-ids/{_INTERNAL_ID}"
        assert call.json == {"name": "Oddział Gdańsk"}

    def test_update_rejects_identifier_that_would_change_the_path(
        self, fake_transport: FakeTransport
    ) -> None:
        with pytest.raises(KSeFValidationError):
            InternalIdsClient(fake_transport).update(
                internal_id="../query", name="Unit"
            )

        assert fake_transport.calls == []

    def test_list_follows_continuation_token_and_sends_filters(
        self, fake_transport: FakeTransport
    ) -> None:
        fake_transport.enqueue(
            {
                "internalIds": [_item(_INTERNAL_ID, "Kraków")],
                "continuationToken": "next-page",
            }
        )
        fake_transport.enqueue(
            {
                "internalIds": [_item(_SECOND_INTERNAL_ID, "Gdańsk")],
                "continuationToken": "",
            }
        )

        result = list(
            InternalIdsClient(fake_transport).list(
                name="Oddział", params=InternalIdParams(page_size=50)
            )
        )

        assert [item.internal_id for item in result] == [
            _INTERNAL_ID,
            _SECOND_INTERNAL_ID,
        ]
        assert isinstance(result[0], InternalId)
        assert result[0].name == "Kraków"
        first, second = fake_transport.calls
        assert first.path == InternalIdRoutes.QUERY
        assert first.json == {"name": "Oddział"}
        assert first.headers is None
        assert first.params is not None
        assert first.params["pageSize"] == "50"
        assert second.headers == {"x-continuation-token": "next-page"}

    def test_list_accepts_a_response_without_continuation_token(
        self, fake_transport: FakeTransport
    ) -> None:
        fake_transport.enqueue({"internalIds": []})

        result = list(InternalIdsClient(fake_transport).list())

        assert result == []
        assert len(fake_transport.calls) == 1

    def test_list_rejects_page_size_outside_api_range(self) -> None:
        with pytest.raises(KSeFValidationError):
            _ = InternalIdParams(page_size=200)


class TestAsyncInternalIdsClient:
    def test_create_update_and_list(
        self, async_fake_transport: AsyncFakeTransport
    ) -> None:
        async_fake_transport.enqueue(status_code=204, content=b"")
        async_fake_transport.enqueue(status_code=204, content=b"")
        async_fake_transport.enqueue(
            {"internalIds": [_item(_INTERNAL_ID, "Kraków")], "continuationToken": ""}
        )
        client = AsyncInternalIdsClient(async_fake_transport)

        async def run() -> list[InternalId]:
            await client.create(internal_id=_INTERNAL_ID, name="Kraków")
            await client.update(internal_id=_INTERNAL_ID, name="Kraków 2")
            return [item async for item in client.list(internal_id=_INTERNAL_ID)]

        result = asyncio.run(run())

        assert [item.internal_id for item in result] == [_INTERNAL_ID]
        create, update, query = async_fake_transport.calls
        assert create.path == InternalIdRoutes.CREATE
        assert update.path == f"/internal-ids/{_INTERNAL_ID}"
        assert query.json == {"id": _INTERNAL_ID}


class TestInternalIdsEndpoints:
    def test_query_returns_generated_model(self, fake_transport: FakeTransport) -> None:
        fake_transport.enqueue(
            {"internalIds": [_item(_INTERNAL_ID, "Kraków")], "continuationToken": ""}
        )

        result = InternalIdsEndpoints(fake_transport).query(
            spec.QueryInternalIdsRequest(), pageSize=10
        )

        assert result.internalIds[0].id == _INTERNAL_ID
        call = fake_transport.calls[0]
        assert call.json == {}
        assert call.params is not None
        assert call.params["pageSize"] == "10"
