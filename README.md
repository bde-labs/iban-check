A saved IBAN can leave remainder 1 and still carry check digits outside 02 through 98.

![Checks](https://github.com/bde-labs/iban-check/actions/workflows/checks.yml/badge.svg)
![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)
![Zero dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen)
![MIT](https://img.shields.io/badge/license-MIT-blue)

## Quickstart

```sh
uvx --from git+https://github.com/bde-labs/iban-check iban-check samples/clean.txt
pipx install git+https://github.com/bde-labs/iban-check
python3 -B -m iban_check samples/clean.txt
```

The clean sample prints `ok`. Checking `samples/failing.txt` prints `error bad-check-digits`.

## What it checks

The tool reads one file, removes ASCII spaces, and checks the country letters, check digits, BBAN length and characters, and modulo 97 remainder. It prints one result line.

## Scope and non-goals

The tool works offline. It ignores country assignment and the account registry. It does not generate an IBAN.

## Contributing

Issues, fixtures, and pull requests are welcome. Run `bash check` from the project directory.
