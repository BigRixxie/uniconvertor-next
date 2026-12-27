# Command line

```
uniconvertor [OPTIONS] INPUT_FILE OUTPUT_FILE
uniconvertor [OPTIONS] FILE1 FILE2 ... OUTPUT_DIRECTORY
uniconvertor [OPTIONS] "PATTERN" OUTPUT_DIRECTORY
```

`uc2` is a short name of the same command. The input format is detected by the
extension and content of the file, the output format by the extension.

| Option | Meaning |
| --- | --- |
| `-h`, `--help` | Help and the list of formats |
| `-v`, `--verbose` | Show all messages, including skipped objects |
| `-vs`, `--verbose-short` | One result per file in bulk operations |
| `--format=PDF` | Output format. Required for bulk operations and for palettes with `.xml` extension |
| `--recursive` | Search the pattern in subdirectories too |
| `--dry-run` | Check formats, convert nothing |
| `--fit-page-to-image` | Resize the page to the drawing |
| `--fit-to-page=yes` | Resize the drawing to the page |
| `--image-scale=2` | Scale of PNG output |
| `--image-antialiasing=no` | Antialiasing of PNG output |
| `--log=DEBUG` | Logging level: DEBUG, INFO, WARN, ERROR |
| `--show-log` | Log of the previous run |
| `--parts` | Versions of the libraries in use |
| `--package-dir` | Directory of the Python package |
| `--show-config` | Current preferences |
| `--configure --cms_use=no` | Change preferences |

Preferences and the log are stored in `~/.config/uc2`.

## Exit code

`0` means that every file is converted. `1` means that at least one file is
not; the reason is printed and an incomplete output file is removed. In a bulk
operation the other files are still converted.

## Examples

```sh
uniconvertor logo.svg logo.pdf
uniconvertor plotter.plt plotter.svg
uniconvertor --image-scale=4 icon.svg icon.png
uniconvertor --recursive --format=PDF "clipart/*.svg" clipart_pdf/
uniconvertor --format=SOC colors.gpl colors.soc
```

Quote the pattern: the application expands it itself.
