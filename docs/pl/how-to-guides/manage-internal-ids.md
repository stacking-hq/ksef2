---
title: Zarządzanie identyfikatorami wewnętrznymi
description: Tworzenie, listowanie i zmiana nazw identyfikatorów wewnętrznych kontekstu NIP.
---

Użyj `auth.internal_ids` do zarządzania identyfikatorami wewnętrznymi uwierzytelnionego kontekstu NIP. Identyfikator wewnętrzny oznacza jednostkę wewnętrzną, na przykład oddział, w formacie `{nip}-{5 cyfr}`, np. `5265877635-12345`. Każde wywołanie wymaga uprawnienia `Owner` albo `SubunitManage` w tym kontekście.

## Utwórz identyfikator wewnętrzny

```python
auth.internal_ids.create(internal_id="5265877635-12345", name="Oddział Kraków")
```

Część NIP musi być NIP-em uwierzytelnionego kontekstu. SDK sprawdza format i długość nazwy (1–256 znaków) przed wysłaniem żądania. KSeF odrzuca identyfikator, który już istnieje.

## Listuj identyfikatory wewnętrzne

```python
for internal_id in auth.internal_ids.list():
    print(internal_id.internal_id, internal_id.name, internal_id.date_created)

# InternalId
# {
#   "internal_id": "5265877635-12345",
#   "name": "Oddział Kraków",
#   "date_created": "2026-12-01T10:00:00Z"
# }
```

Filtruj po `internal_id` albo `name`, a rozmiar strony (10–100) ustaw przez `InternalIdParams`. KSeF sortuje wyniki według identyfikatora.

```python
from ksef2.models import InternalIdParams

branches = auth.internal_ids.list(
    name="Oddział",
    params=InternalIdParams(page_size=50),
)
first_page = branches.first_page()
```

Wynik to obiekt stronicowania, jak w innych metodach listujących: iteruj po nim, wywołaj `pages()` albo wznów odczyt przez `page(cursor)`.

## Zmień nazwę identyfikatora wewnętrznego

```python
auth.internal_ids.update(internal_id="5265877635-12345", name="Biuro Kraków")
```

Gdy identyfikator nie istnieje, KSeF zgłasza `KSeFNotFoundError` (kod `27003`).

## Użyj identyfikatora wewnętrznego

Uwierzytelnij się w kontekście identyfikatora wewnętrznego albo ogranicz do niego certyfikat przez `get_enrollment_data(context_identifier=...)`. Zobacz [Zarządzanie certyfikatami](manage-certificates.md).

## Następne kroki

- [Konfiguracja uprawnień](configure-permissions.md): nadawanie uprawnień w kontekstach jednostek podrzędnych.
- [Zarządzanie certyfikatami](manage-certificates.md): ograniczenie certyfikatu do identyfikatora wewnętrznego.
