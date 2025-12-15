# Poster Printer

Split large images into multiple A4 pages for printing and assembling into posters.

將大圖分割成多張 A4 頁面，方便列印後拼接成海報。

## Features

- Scale images to target dimensions (width or height in mm)
- Split into A4-sized pages with configurable margins
- Overlap regions for easier alignment when assembling
- Alignment marks on each page corner
- Page numbering with position info (Row/Col)

## Installation

Requires Python 3.13+

```bash
# Using uv (recommended)
uv sync

# Or using pip
pip install -e .
```

## Usage

```bash
# Specify target width (500mm = 50cm)
python poster_printer.py image.jpg -w 500

# Specify target height (800mm = 80cm)
python poster_printer.py image.jpg -H 800

# Specify both (maintains aspect ratio)
python poster_printer.py image.jpg -w 500 -H 800

# Custom margin and overlap
python poster_printer.py image.jpg -w 500 -m 10 -o 15

# Custom output filename
python poster_printer.py image.jpg -w 500 -O my_poster.pdf
```

### Options

| Option | Description | Default |
|--------|-------------|---------|
| `-w, --width` | Target width in mm | - |
| `-H, --height` | Target height in mm | - |
| `-m, --margin` | Page margin in mm | 5 |
| `-o, --overlap` | Overlap region in mm | 10 |
| `-d, --dpi` | Output resolution | 150 |
| `-O, --output` | Output PDF filename | `{input}_poster.pdf` |

## Assembly Tips

1. Print all pages
2. Start from top-left (Row 1, Col 1)
3. Use the overlap regions and corner marks for alignment
4. Assemble left-to-right, top-to-bottom

## Contributing

Contributions are welcome! Feel free to:

- Report bugs or suggest features via [Issues](https://github.com/p988744/poster-printer/issues)
- Submit Pull Requests for improvements
- Improve documentation or translations

歡迎貢獻！您可以透過 Issue 回報問題或建議功能，也歡迎提交 Pull Request。

## License

[MIT](LICENSE)
