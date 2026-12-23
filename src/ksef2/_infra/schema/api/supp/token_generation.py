"""Supplementary model for the revision 2 token generation response.

KSeF 2.11 documents a regular expression for the generated token. The SDK does
not enforce it: the token already exists in KSeF when the response arrives and
KSeF never returns it again, so rejecting an unexpected format would lose it.
"""

from typing import Annotated

from pydantic import Field

from ksef2._infra.schema.api.supp.base import BaseSupp


class GenerateTokenResponseRev2(BaseSupp):
    """Revision 2 token generation response without the token format check."""

    referenceNumber: Annotated[str, Field(max_length=36, min_length=36)]
    """
    Numer referencyjny tokena KSeF.
    """
    token: Annotated[str, Field(max_length=160)]
    """
    Token KSeF.
    """
