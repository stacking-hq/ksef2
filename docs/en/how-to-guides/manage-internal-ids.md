---
title: Manage Internal Identifiers
description: Create, list, and rename the internal identifiers of a NIP context.
---

Use `auth.internal_ids` to manage the internal identifiers of the authenticated
NIP context. An internal identifier names an internal unit, such as a branch,
in the `{nip}-{5 digits}` format, for example `5265877635-12345`. Every call
needs the `Owner` or `SubunitManage` permission in the context.

## Create an internal identifier

```python
auth.internal_ids.create(internal_id="5265877635-12345", name="Kraków branch")
```

The NIP part must be the NIP of the authenticated context. The SDK checks the
format and the name length (1–256 characters) before sending the request. KSeF
rejects an identifier that already exists.

## List internal identifiers

```python
for internal_id in auth.internal_ids.list():
    print(internal_id.internal_id, internal_id.name, internal_id.date_created)

# InternalId
# {
#   "internal_id": "5265877635-12345",
#   "name": "Kraków branch",
#   "date_created": "2026-12-01T10:00:00Z"
# }
```

Filter by `internal_id` or `name`, and set the page size (10–100) with
`InternalIdParams`. KSeF sorts the results by identifier.

```python
from ksef2.models import InternalIdParams

branches = auth.internal_ids.list(
    name="branch",
    params=InternalIdParams(page_size=50),
)
first_page = branches.first_page()
```

The result is a pager, like other list methods: iterate it, call `pages()`, or
resume with `page(cursor)`.

## Rename an internal identifier

```python
auth.internal_ids.update(internal_id="5265877635-12345", name="Kraków office")
```

KSeF raises `KSeFNotFoundError` (code `27003`) when the identifier does not
exist.

## Use an internal identifier

Authenticate in the internal identifier context, or restrict a certificate to it
with `get_enrollment_data(context_identifier=...)`. See
[Manage certificates](manage-certificates.md).

## Next workflows

- [Manage permissions](configure-permissions.md): Grant permissions in subunit contexts.
- [Manage certificates](manage-certificates.md): Restrict a certificate to an internal identifier.
