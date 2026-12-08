"""Mappings from internal identifier domain models to API schema models."""

from functools import singledispatch
from typing import overload

from pydantic import BaseModel

from ksef2._domain.models.internal_ids import (
    CreateInternalIdRequest,
    InternalIdsQuery,
    UpdateInternalIdRequest,
)
from ksef2._infra.schema.api import spec


@overload
def to_spec(request: CreateInternalIdRequest) -> spec.CreateInternalIdRequest: ...


@overload
def to_spec(request: UpdateInternalIdRequest) -> spec.UpdateInternalIdRequest: ...


@overload
def to_spec(request: InternalIdsQuery) -> spec.QueryInternalIdsRequest: ...


def to_spec(request: BaseModel) -> BaseModel:
    """Convert an internal identifier domain object into an API payload.

    Args:
        request: Domain model to map.

    Returns:
        The matching generated API model.

    Raises:
        NotImplementedError: If no mapper exists for the provided type.
    """
    return _to_spec(request)


@singledispatch
def _to_spec(request: BaseModel) -> BaseModel:
    raise NotImplementedError(
        f"No mapper registered for {type(request).__name__}. "
        f"Register one with @to_spec.register"
    )


@_to_spec.register
def _(request: CreateInternalIdRequest) -> spec.CreateInternalIdRequest:
    return spec.CreateInternalIdRequest(id=request.internal_id, name=request.name)


@_to_spec.register
def _(request: UpdateInternalIdRequest) -> spec.UpdateInternalIdRequest:
    return spec.UpdateInternalIdRequest(name=request.name)


@_to_spec.register
def _(request: InternalIdsQuery) -> spec.QueryInternalIdsRequest:
    return spec.QueryInternalIdsRequest(id=request.internal_id, name=request.name)
