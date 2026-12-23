"""Async certificate branch client."""

import builtins
from collections.abc import AsyncGenerator, AsyncIterator, Coroutine
from datetime import datetime
from typing import cast, final, override

from typing_extensions import deprecated

from ksef2._domain.models.base import validation_errors

from ksef2._clients._async_handles import AsyncOperationHandle, not_after_resume
from ksef2._clients._async_pager import AsyncPager
from ksef2._clients._pagination_cursor import OffsetCursor
from ksef2._core import exceptions
from ksef2._core.async_protocols import AsyncMiddleware
from ksef2._domain.models.certificates import (
    CertificateContextIdentifier,
    CertificateEnrollmentData,
    CertificateEnrollmentResponse,
    CertificateEnrollmentResumeState,
    CertificateEnrollmentStatusResponse,
    CertificateInfo,
    CertificateLimitsResponse,
    CertificateSerialNumber,
    CertificatesInfoList,
    CertificateStatusValue,
    CertificateTypeValue,
    EnrollCertificateRequest,
    QueryCertificatesRequest,
    RetrieveCertificatesRequest,
    RetrievedCertificatesList,
    RevocationReason,
    RevokeCertificateRequest,
    validate_certificate_serial_number,
)
from ksef2._domain.models.pagination import OffsetPaginationParams, Page
from ksef2._endpoints.async_certificates import AsyncCertificatesEndpoints
from ksef2._infra.mappers.certificates import from_spec, to_spec
from ksef2._infra.mappers.certificates.requests import context_identifier_type_to_spec


@final
class AsyncCertificateEnrollment(
    AsyncOperationHandle[
        CertificateEnrollmentStatusResponse, CertificateEnrollmentStatusResponse
    ]
):
    """Handle to a certificate enrollment that KSeF issues asynchronously.

    Returned by ``auth.certificates.enroll()``. It exposes every field of the
    enrollment response, for example ``reference_number`` and ``timestamp``, and
    ``wait()`` polls until KSeF has issued the certificate.
    ``get_enrollment_status()`` on the certificates client reads the same status
    for a reference number you stored earlier.

    ``resume_state()`` saves what is needed to build the handle again after a
    restart with ``auth.certificates.enrollment(state)``. Only the reference
    number is saved, so a resumed handle has no ``timestamp``.

    Raises:
        KSeFApiError: If KSeF returns an API error response.
        KSeFValidationError: If a KSeF response cannot be parsed into SDK models.
        KSeFTransportError: If the HTTP request fails to produce a usable response.
    """

    def __init__(
        self,
        client: "AsyncCertificatesClient",
        reference_number: str,
        response: CertificateEnrollmentResponse | None = None,
    ) -> None:
        """Create the handle.

        Args:
            client: Certificates client used to poll the enrollment's status.
            reference_number: KSeF reference number of the enrollment.
            response: Response returned by KSeF when it accepted the enrollment. ``None`` for a handle rebuilt from resume state, which never held the acceptance time.
        """
        super().__init__(reference_number)
        self._client = client
        self._response = response

    def __getattr__(self, name: str) -> object:
        # A property that raises AttributeError falls through to here, so "response" is
        # answered here too and keeps its resume message.
        if name in CertificateEnrollmentResponse.model_fields or name == "response":
            if self._response is None:
                raise not_after_resume(type(self).__name__, name)
            return cast(object, getattr(self._response, name))
        raise AttributeError(
            f"{type(self).__name__!r} object has no attribute {name!r}"
        )

    def _enrollment_response(self, name: str) -> CertificateEnrollmentResponse:
        """Return the enrollment response, refusing to invent one after a resume."""
        if self._response is None:
            raise not_after_resume(type(self).__name__, name)
        return self._response

    def resume_state(self) -> CertificateEnrollmentResumeState:
        """Return the state needed to resume this enrollment after a restart.

        Persist it with ``to_json()`` and pass it to
        ``auth.certificates.enrollment(state)`` later.

        Returns:
            The enrollment's reference number as saveable state.
        """
        return CertificateEnrollmentResumeState(reference_number=self.reference_number)

    @property
    def timestamp(self) -> datetime:
        """Get when KSeF accepted the enrollment request.

        Returns:
            The acceptance time reported by KSeF.

        Raises:
            AttributeError: If the handle was rebuilt from resume state, which never holds the acceptance time.
        """
        return self._enrollment_response("timestamp").timestamp

    @property
    def response(self) -> CertificateEnrollmentResponse:
        """Get the plain enrollment response.

        Returns:
            The data model KSeF returned when it accepted the enrollment.

        Raises:
            AttributeError: If the handle was rebuilt from resume state, which never held an enrollment response.
        """
        return self._enrollment_response("response")

    @override
    async def get_status(self) -> CertificateEnrollmentStatusResponse:
        """Fetch the enrollment's current status without waiting.

        Returns:
            The enrollment status, including the certificate serial number once issued.
        """
        return await self._client.get_enrollment_status(
            reference_number=self.reference_number
        )

    @override
    def _is_pending(self, status: CertificateEnrollmentStatusResponse) -> bool:
        return status.status_code == 100

    @override
    def _check_status(self, status: CertificateEnrollmentStatusResponse) -> None:
        if status.status_code not in (100, 200):
            raise exceptions.KSeFCertificateEnrollmentFailedError(
                reference_number=self.reference_number,
                status_code=status.status_code,
                description=status.status_description,
                details=status.status_details,
            )

    @override
    def _timeout_error(self, timeout: float) -> BaseException:
        return exceptions.KSeFCertificateEnrollmentTimeoutError(
            reference_number=self.reference_number,
            timeout=timeout,
        )

    @override
    async def _finish(
        self, status: CertificateEnrollmentStatusResponse
    ) -> CertificateEnrollmentStatusResponse:
        return status

    async def wait(
        self,
        *,
        timeout: float = 60.0,
        poll_interval: float = 2.0,
    ) -> CertificateEnrollmentStatusResponse:
        """Poll until KSeF has issued the certificate.

        Args:
            timeout: Maximum number of seconds to wait before giving up.
            poll_interval: Delay in seconds between status checks.

        Returns:
            The final status, with the issued certificate's serial number.

        Raises:
            KSeFCertificateEnrollmentFailedError: If KSeF rejects, cancels or fails the enrollment.
            KSeFCertificateEnrollmentTimeoutError: If polling exceeds ``timeout``.
        """
        return await self._wait(timeout, poll_interval)


@final
class AsyncCertificatesClient:
    """Async high-level API for certificate enrollment, retrieval, and search.

    Catch ``KSeFException`` for SDK-classified failures raised by this branch,
    including ``KSeFTransportError`` for transport failures.

    Raises:
        KSeFApiError: If KSeF returns an API error response. Catch
            ``KSeFAuthError`` for authentication or authorization failures and
            ``KSeFRateLimitError`` for throttling.
        KSeFValidationError: If a KSeF response cannot be parsed into SDK models.
        KSeFTransportError: If the HTTP request fails to produce a usable response.
    """

    def __init__(self, transport: AsyncMiddleware) -> None:
        """Create the client.

        Args:
            transport: Middleware chain used for requests to KSeF.
        """
        self._endpoints = AsyncCertificatesEndpoints(transport)

    async def get_limits(self) -> CertificateLimitsResponse:
        """Return the effective certificate enrollment and issuance quotas.

        Returns:
            The effective certificate enrollment and issuance quotas.
        """
        return from_spec(await self._endpoints.get_limits())

    async def get_enrollment_data(
        self,
        *,
        context_identifier: CertificateContextIdentifier | None = None,
    ) -> CertificateEnrollmentData:
        """Return subject data needed to prepare a CSR for enrollment.

        Args:
            context_identifier: Context the certificate should be restricted to.
                KSeF then returns ``organizational_unit_name``, the ``OU`` value to
                put in the CSR. ``None`` requests data for an unrestricted
                certificate.

        Returns:
            Subject data needed to prepare a CSR for enrollment.
        """
        if context_identifier is None:
            return from_spec(await self._endpoints.get_enrollment_data())
        return from_spec(
            await self._endpoints.get_enrollment_data(
                contextIdentifierType=context_identifier_type_to_spec(
                    context_identifier.type
                ).value,
                contextIdentifierValue=context_identifier.value,
            )
        )

    async def enroll(
        self,
        *,
        certificate_name: str,
        certificate_type: CertificateTypeValue,
        csr: str,
        valid_from: datetime | str | None = None,
    ) -> AsyncCertificateEnrollment:
        """Request issuance of a certificate from a CSR.

        Args:
            certificate_name: Name to give the certificate.
            certificate_type: Certificate type to request, ``authentication`` or ``offline``.
            csr: PKCS#10 certificate signing request, DER-encoded and Base64-encoded.
            valid_from: Requested start of validity as a datetime or ISO 8601 string; ``None`` for immediately.

        Returns:
            A handle to the enrollment; call ``wait()`` to wait until KSeF has issued the certificate.

        Example:
            ```python
            enrollment = await auth.certificates.enroll(
                certificate_name="signing", certificate_type="offline", csr=csr
            )
            status = await enrollment.wait()
            print(status.certificate_serial_number)
            ```
        """
        with validation_errors():
            request = EnrollCertificateRequest(
                certificate_name=certificate_name,
                certificate_type=certificate_type,
                csr=csr,
                valid_from=valid_from,
            )
            body = to_spec(request)
        response = from_spec(await self._endpoints.enroll(body=body))
        return AsyncCertificateEnrollment(self, response.reference_number, response)

    def enrollment(
        self, state: CertificateEnrollmentResumeState | str
    ) -> AsyncCertificateEnrollment:
        """Rebuild the handle of an enrollment KSeF accepted earlier.

        Use it after a restart to keep waiting for the certificate. No request is
        made until the handle is used.

        Args:
            state: State saved with ``resume_state().to_json()``, or the object itself.

        Returns:
            A handle that polls the enrollment's status. It has no ``timestamp``: the acceptance time is not part of the saved state.

        Raises:
            KSeFValidationError: If ``state`` is JSON that is not a saved enrollment state.

        Example:
            ```python
            enrollment = auth.certificates.enrollment(saved_state)
            status = await enrollment.wait()
            ```
        """
        with validation_errors("state"):
            restored = (
                state
                if isinstance(state, CertificateEnrollmentResumeState)
                else CertificateEnrollmentResumeState.from_json(state)
            )
        return AsyncCertificateEnrollment(self, restored.reference_number)

    async def get_enrollment_status(
        self,
        *,
        reference_number: str,
    ) -> CertificateEnrollmentStatusResponse:
        """Fetch the current status of a certificate enrollment request.

        Args:
            reference_number: Reference number returned by ``enroll()``.

        Returns:
            The enrollment status, including the certificate serial number once issued.
        """
        return from_spec(
            await self._endpoints.get_enrollment_status(
                reference_number=reference_number,
            )
        )

    async def retrieve(
        self,
        *,
        certificate_serial_numbers: builtins.list[CertificateSerialNumber],
    ) -> RetrievedCertificatesList:
        """Download issued certificates by serial number.

        Args:
            certificate_serial_numbers: Serial numbers of the certificates to download.

        Returns:
            The requested certificates with their DER data.
        """
        with validation_errors():
            request = RetrieveCertificatesRequest(
                certificate_serial_numbers=certificate_serial_numbers,
            )
            body = to_spec(request)
        return from_spec(await self._endpoints.retrieve(body=body))

    async def revoke(
        self,
        *,
        certificate_serial_number: CertificateSerialNumber,
        reason: RevocationReason | None = None,
    ) -> None:
        """Revoke a certificate, optionally providing a revocation reason.

        Args:
            certificate_serial_number: Serial number of the certificate to revoke.
            reason: Reason for the revocation; ``None`` to omit it.
        """
        validated_serial_number = validate_certificate_serial_number(
            certificate_serial_number
        )
        with validation_errors():
            request = RevokeCertificateRequest(revocation_reason=reason)
            body = to_spec(request)
        await self._endpoints.revoke(
            certificate_serial_number=validated_serial_number,
            body=body,
        )

    async def _query(
        self,
        *,
        name: str | None = None,
        certificate_serial_number: CertificateSerialNumber | None = None,
        certificate_type: CertificateTypeValue | None = None,
        status: CertificateStatusValue | None = None,
        expires_after: datetime | str | None = None,
        context_identifier: CertificateContextIdentifier | None = None,
        params: OffsetPaginationParams | None = None,
    ) -> CertificatesInfoList:
        parameters = params or OffsetPaginationParams()
        with validation_errors():
            request = QueryCertificatesRequest(
                certificate_serial_number=certificate_serial_number,
                name=name,
                certificate_type=certificate_type,
                status=status,
                expires_after=expires_after,
                context_identifier=context_identifier,
            )
            body = to_spec(request)
        spec_resp = await self._endpoints.query(
            body=body, **parameters.to_query_params()
        )
        return from_spec(spec_resp)

    async def _pages(
        self,
        *,
        name: str | None,
        certificate_serial_number: CertificateSerialNumber | None,
        certificate_type: CertificateTypeValue | None,
        status: CertificateStatusValue | None,
        expires_after: datetime | str | None,
        params: OffsetPaginationParams | None,
    ) -> AsyncGenerator[CertificatesInfoList, None]:
        current_params = params or OffsetPaginationParams()

        while True:
            response = await self._query(
                name=name,
                certificate_serial_number=certificate_serial_number,
                certificate_type=certificate_type,
                status=status,
                expires_after=expires_after,
                params=current_params,
            )
            yield response

            if not response.has_more:
                break

            current_params = current_params.next_page()

    @deprecated(
        "`query()` is deprecated and will be removed no earlier than ksef2 2.0.0; "
        "use `list()` instead."
    )
    def query(
        self,
        *,
        name: str | None = None,
        certificate_serial_number: CertificateSerialNumber | None = None,
        certificate_type: CertificateTypeValue | None = None,
        status: CertificateStatusValue | None = None,
        expires_after: datetime | str | None = None,
        params: OffsetPaginationParams | None = None,
    ) -> Coroutine[None, None, CertificatesInfoList]:
        """Deprecated: fetch one page of certificate search results.

        Deprecated:
            May be removed no earlier than ksef2 2.0.0. Use ``list()`` instead; ``first_page()`` fetches one page.

        Args:
            name: Match this certificate name.
            certificate_serial_number: Match this certificate serial number.
            certificate_type: Match this certificate type.
            status: Match this lifecycle status.
            expires_after: Match certificates that expire after this datetime or ISO 8601 string.
            params: Page size and offset; defaults are used when ``None``.

        Returns:
            One page of certificate metadata.
        """
        return self._query(
            name=name,
            certificate_serial_number=certificate_serial_number,
            certificate_type=certificate_type,
            status=status,
            expires_after=expires_after,
            params=params,
        )

    @deprecated(
        "`all()` is deprecated and will be removed no earlier than ksef2 2.0.0; "
        "use `list()` instead."
    )
    async def all(
        self,
        *,
        certificate_serial_number: CertificateSerialNumber | None = None,
        name: str | None = None,
        certificate_type: CertificateTypeValue | None = None,
        status: CertificateStatusValue | None = None,
        expires_after: datetime | str | None = None,
        params: OffsetPaginationParams | None = None,
    ) -> AsyncIterator[CertificateInfo]:
        """Deprecated: iterate over all certificates matching the provided filters.

        Deprecated:
            May be removed no earlier than ksef2 2.0.0. Use ``list()`` instead.

        Args:
            certificate_serial_number: Match this certificate serial number.
            name: Match this certificate name.
            certificate_type: Match this certificate type.
            status: Match this lifecycle status.
            expires_after: Match certificates that expire after this datetime or ISO 8601 string.
            params: Page size and offset of the first page; defaults are used when ``None``.

        Yields:
            Each matching certificate, across all pages.
        """
        async for page in self._pages(
            name=name,
            certificate_serial_number=certificate_serial_number,
            certificate_type=certificate_type,
            status=status,
            expires_after=expires_after,
            params=params,
        ):
            for certificate in page.certificates:
                yield certificate

    def list(
        self,
        *,
        name: str | None = None,
        certificate_serial_number: CertificateSerialNumber | None = None,
        certificate_type: CertificateTypeValue | None = None,
        status: CertificateStatusValue | None = None,
        expires_after: datetime | str | None = None,
        context_identifier: CertificateContextIdentifier | None = None,
        params: OffsetPaginationParams | None = None,
    ) -> AsyncPager[CertificateInfo]:
        """List the certificates of the authenticated context.

        Nothing is requested until the result is consumed. Iterate it for every
        matching certificate, call ``pages()`` for page-sized lists,
        ``first_page()`` for one request only, or ``page()`` to walk it with a
        resumable cursor.

        Args:
            name: Match this certificate name.
            certificate_serial_number: Match this certificate serial number.
            certificate_type: Match this certificate type.
            status: Match this lifecycle status.
            expires_after: Match certificates that expire after this datetime or ISO 8601 string.
            context_identifier: Match certificates restricted to this context. The
                value matches as a prefix.
            params: Page size and offset of the first page; defaults are used when ``None``.

        Returns:
            A paging object over the matching certificates.

        Example:
            ```python
            async for certificate in auth.certificates.list(status="active"):
                print(certificate.certificate_serial_number)
            ```
        """
        parameters = params or OffsetPaginationParams()

        async def _fetch_page(cursor: str | None) -> Page[CertificateInfo]:
            page_params = (
                parameters
                if cursor is None
                else parameters.with_page_offset(
                    OffsetCursor.decode(
                        cursor, operation="certificates.list"
                    ).page_offset
                )
            )
            response = await self._query(
                name=name,
                certificate_serial_number=certificate_serial_number,
                certificate_type=certificate_type,
                status=status,
                expires_after=expires_after,
                context_identifier=context_identifier,
                params=page_params,
            )
            return Page[CertificateInfo](
                items=response.certificates,
                next_cursor=OffsetCursor.encode_next(
                    operation="certificates.list",
                    page_offset=page_params.page_offset,
                    has_more=response.has_more,
                ),
            )

        return AsyncPager(fetch_page=_fetch_page)
