"""Supplementary model for the internal identifier query response.

KSeF documents ``continuationToken`` as required, but KSeF TEST omits it when
there are no further pages, for example on an empty result.
"""

from ksef2._infra.schema.api.spec.models import InternalId
from ksef2._infra.schema.api.supp.base import BaseSupp


class QueryInternalIdsResponse(BaseSupp):
    """One page of internal identifiers; the continuation token may be absent."""

    internalIds: list[InternalId]
    """
    Lista identyfikatorów wewnętrznych.
    """
    continuationToken: str | None = None
    """
    Token służący do pobrania kolejnej strony wyników. Jeśli jest pusty, to nie ma kolejnych stron.
    """
