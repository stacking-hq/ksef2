"""Mappings from generated internal identifier schema models to domain models."""

from functools import singledispatch
from typing import overload

from pydantic import BaseModel

from ksef2._domain.models.internal_ids import InternalId, InternalIdsPage
from ksef2._infra.schema.api import spec


@overload
def from_spec(response: spec.InternalId) -> InternalId: ...


@overload
def from_spec(response: spec.QueryInternalIdsResponse) -> InternalIdsPage: ...


def from_spec(response: BaseModel) -> object:
    """Convert a generated internal identifier schema object into a domain model.

    Args:
        response: Generated API model to map.

    Returns:
        The matching domain model.

    Raises:
        NotImplementedError: If no mapper exists for the provided type.
    """
    return _from_spec(response)


@singledispatch
def _from_spec(response: BaseModel) -> object:
    raise NotImplementedError(
        f"No mapper registered for {type(response).__name__}. "
        f"Register one with @from_spec.register"
    )


@_from_spec.register
def _(response: spec.InternalId) -> InternalId:
    return InternalId(
        internal_id=response.id,
        name=response.name,
        date_created=response.dateCreated,
    )


@_from_spec.register
def _(response: spec.QueryInternalIdsResponse) -> InternalIdsPage:
    return InternalIdsPage(
        continuation_token=response.continuationToken or None,
        internal_ids=[from_spec(item) for item in response.internalIds],
    )
