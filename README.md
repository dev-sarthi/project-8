# Project 8 · Bhagavad Gita Passage Search

Search the Bhagavad Gita from a terminal or a local browser. Ask a question or enter keywords to find relevant excerpts with chapter references. You can also search a text-based PDF of your own and see the original page numbers.

## Setup

Use Python 3.12 or 3.13.

```sh
python -m venv .venv
```

Activate the environment with `.venv\Scripts\Activate.ps1` in Windows PowerShell or `source .venv/bin/activate` on macOS or Linux. Then install and run:

```sh
python -m pip install -r requirements.txt
python -m gita_search
```

The terminal opens an interactive search. Enter a question such as “What is said about duty and action?” Type `exit` or `quit` to leave.

## Browser and command-line options

```sh
python -m gita_search --serve
python -m gita_search --query "mind and meditation" --section 6 --limit 5
python -m gita_search --pdf "my-edition.pdf" --query "faith and devotion"
python -m gita_search --pdf "my-edition.pdf" --serve --port 8080
```

For the default server, open [the local search page](http://127.0.0.1:8000). Set the chapter or page filter and the number of passages in the browser. In the terminal, `--section` uses the chapter number for the bundled Gita or the physical page number for a PDF.

## How search works

- The included edition is divided into 18 chapters. PDF input is extracted with pypdf, keeping the physical page numbers.
- The app indexes overlapping passages in memory and ranks them with TF-IDF and cosine similarity. Search is case and accent insensitive. Results quote the indexed text.
- Flask renders the local interface. The app binds to localhost, requires zero API keys, and searches offline after installation.
- PDFs must contain selectable text and fit within 16 MiB, 350 pages, and one million extracted characters. Apply OCR first for an image-only scan.

## Testing

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

## Credits

Inspired by the workflow in [kjaid0341-creator/PROJECT-8](https://github.com/kjaid0341-creator/PROJECT-8). The reference repository has no published license. This repository uses an independent implementation and a different edition of the Gita.

The included text is Sir Edwin Arnold’s 1885 translation, *The Song Celestial*, available through [Project Gutenberg ebook #2388](https://www.gutenberg.org/ebooks/2388). Project Gutenberg lists this edition as public domain in the United States. The included source text retains the ebook’s credits and license.
