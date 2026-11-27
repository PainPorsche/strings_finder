# Polityka bezpieczeństwa / Security policy

[Wersja PL](#wersja-pl) | [Wersja ENG](#wersja-eng)

## Wersja PL

### Wspierane wersje

Poprawki bezpieczeństwa trafiają tylko do najnowszego wydania.

### Zgłaszanie podatności

Nie zgłaszaj podatności w publicznych issues. Użyj prywatnego zgłoszenia: zakładka **Security → Report a vulnerability** w tym repozytorium, czyli https://github.com/PainPorsche/strings_finder/security/advisories/new

Opisz, jak odtworzyć problem (najlepiej z przykładowym plikiem) i której wersji dotyczy.

### Ujawnianie podatności

Po potwierdzeniu zgłoszenia poprawka trafia do nowego wydania, a następnie publikowane jest GitHub Security Advisory z opisem problemu, wersjami, których dotyczył, i podziękowaniem dla zgłaszającego, jeśli sobie tego życzy. Szczegóły podatności nie są ujawniane publicznie przed wydaniem poprawki.

### Przeglądy i testy

- [docs/bezpieczenstwo/przeglad-2026-11.md](docs/bezpieczenstwo/przeglad-2026-11.md) – model zagrożeń, znaleziska SF-1…SF-7 z pomiarami, wersje, których dotyczyły, i sposób ich odtworzenia.
- [tests/test_bezpieczenstwo.py](tests/test_bezpieczenstwo.py) – testy regresji dla każdego znaleziska, uruchamiane w CI przy każdej zmianie.

Zabezpieczenia programu, spełniane standardy i sposób weryfikacji wydań opisuje sekcja [„Bezpieczeństwo i standardy”](README.md#bezpieczeństwo-i-standardy) w README.

## Wersja ENG

### Supported versions

Security fixes are released for the latest version only.

### Reporting a vulnerability

Please do not report vulnerabilities in public issues. Use private reporting: **Security → Report a vulnerability** in this repository, i.e. https://github.com/PainPorsche/strings_finder/security/advisories/new

Describe how to reproduce the issue (ideally with a sample file) and which version it affects.

### Vulnerability disclosure

Once a report is confirmed, the fix is shipped in a new release, followed by a GitHub Security Advisory describing the issue, the affected versions and crediting the reporter if they wish. Vulnerability details are not disclosed publicly before the fix is released.

### Reviews and tests

- [docs/bezpieczenstwo/przeglad-2026-11.md](docs/bezpieczenstwo/przeglad-2026-11.md) – the threat model, findings SF-1…SF-7 with measurements, the versions they affected and how to reproduce them.
- [tests/test_bezpieczenstwo.py](tests/test_bezpieczenstwo.py) – a regression test for each finding, run in CI on every change.

The program's protections, the standards it follows and how to verify releases are described in the [“Security and standards”](README.md#security-and-standards) section of the README.
