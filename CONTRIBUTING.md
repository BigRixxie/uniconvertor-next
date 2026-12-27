# Contributing

## Setup

Install the system libraries from [README.md](README.md), then:

```sh
python3 -m venv .venv
.venv/bin/pip install -e ".[test]"
.venv/bin/pytest -n auto
```

Tests need DejaVu fonts (`fonts-dejavu-core`). After a change of C code run
`pip install -e .` again.

## Rules

- A change of a converter needs a test which looks into the output file. An
  exit code proves nothing.
- Do not skip or weaken a test to make CI green.
- Vector objects must not be replaced with pictures.
- Never execute content of documents. Use `uc2.utils.pyliteral` for formats
  which look like Python code.
- Files are data from strangers: check sizes before reading.
- Keep the copyright headers. New code is licensed under AGPL-3.0-or-later.
- Small commits with one topic each.

## Text and bytes

Text of the document model is `str`. Files are opened in binary mode.
`AbstractLoader.readline()` and `AbstractSaver.write()` do the conversion for
text formats. Binary formats work with `bytes`.

Use `uc2.utils.round_int()` for colors and coordinates. Built-in `round()`
rounds 76.5 to 76 in Python 3.

## Reference files

`tests/data/reference` has files made by the original application on Python
2.7 from `tests/data/*.svg`. Files in `import` are made from these results: for
example `shapes_cgm.svg` is a conversion of `shapes.cgm`. Do not regenerate
them with this port: they are the only proof that nothing has changed.

If the original is wrong, change the code, describe it in CHANGELOG.md and test
the right result in `tests/test_conversion.py`.
