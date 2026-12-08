"""Domain models for internal identifiers of a NIP context."""

from datetime import datetime
from typing import Annotated

from pydantic import Field

from ksef2._domain.models.base import KSeFBaseModel

type InternalIdValue = Annotated[
    str, Field(pattern=r"^[1-9]((\d[1-9])|([1-9]\d))\d{7}-\d{5}$")
]
"""Internal identifier in the ``{nip}-{5 digits}`` format."""

type InternalIdName = Annotated[str, Field(min_length=1, max_length=256)]
"""Name of the internal unit, 1–256 characters."""


class CreateInternalIdRequest(KSeFBaseModel):
    """Payload used to create an internal identifier."""

    internal_id: InternalIdValue
    """Internal identifier in the ``{nip}-{5 digits}`` format."""
    name: InternalIdName
    """Name of the internal unit, 1–256 characters."""


class UpdateInternalIdRequest(KSeFBaseModel):
    """Payload used to rename an internal identifier."""

    internal_id: InternalIdValue
    """Internal identifier to rename, in the ``{nip}-{5 digits}`` format."""
    name: InternalIdName
    """New name of the internal unit, 1–256 characters."""


class InternalIdsQuery(KSeFBaseModel):
    """Optional filters for listing internal identifiers."""

    internal_id: str | None = None
    """Match this internal identifier."""
    name: str | None = None
    """Match internal units with this name."""


class InternalId(KSeFBaseModel):
    """Internal identifier defined for the NIP context."""

    internal_id: str
    """Internal identifier in the ``{nip}-{5 digits}`` format."""
    name: str
    """Name of the internal unit."""
    date_created: datetime
    """When the identifier was created in KSeF."""


class InternalIdsPage(KSeFBaseModel):
    """One page of internal identifiers."""

    continuation_token: str | None
    """Opaque token for requesting the next page; ``None`` when there are no more pages."""
    internal_ids: list[InternalId]
    """Internal identifiers on this page."""
