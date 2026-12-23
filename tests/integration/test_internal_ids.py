"""Integration tests for internal identifiers of a NIP context.

Run with:
    uv run pytest tests/integration/test_internal_ids.py -v -m integration
"""

import pytest

from ksef2 import Client
from ksef2._clients.authenticated import AuthenticatedClient
from ksef2.models import InternalId, InternalIdParams


@pytest.mark.integration
def test_owner_can_list_internal_ids(
    xades_authenticated_context: tuple[Client, AuthenticatedClient],
) -> None:
    """The context owner can page through internal identifiers."""
    _client, auth = xades_authenticated_context

    page = auth.internal_ids.list(params=InternalIdParams(page_size=10)).first_page()

    assert all(isinstance(item, InternalId) for item in page)
