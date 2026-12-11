import argparse
from pathlib import Path

from .documents import DocumentError, open_edition, open_pdf
from .search import LIMITS, PassageIndex
from .web import create_app


def print_matches(index, question, limit, section):
    matches = index.search(question, limit=limit, section=section)
    if not matches:
        print("No matching passages. Try another term.")
    for match in matches:
        print(f"\n{match.passage.label}\n{match.passage.text}")


def main():
    parser = argparse.ArgumentParser(description="Find related passages in the Bhagavad Gita.")
    parser.add_argument("--pdf", type=Path, help="search a text-based PDF")
    parser.add_argument("--limit", type=int, choices=LIMITS, metavar="1-10", default=3)
    parser.add_argument("--section", type=int, help="restrict terminal search to a chapter or PDF page")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--query", help="search once and print matches")
    mode.add_argument("--serve", action="store_true", help="open a local web search interface")
    parser.add_argument("--port", type=int, default=8000, help="local web server port")
    args = parser.parse_args()

    try:
        document = open_pdf(args.pdf) if args.pdf else open_edition()
        index = PassageIndex(document)
        if args.serve:
            create_app(index).run(host="127.0.0.1", port=args.port)
        elif args.query is not None:
            print_matches(index, args.query, args.limit, args.section)
        else:
            if args.section is not None and args.section not in index.sections:
                raise ValueError("Choose a chapter or page from this document.")
            print(f"{document.title} | Enter a question or type exit to leave.")
            while True:
                question = input("\nSearch > ").strip()
                if question.casefold() in {"exit", "quit"}:
                    break
                if question:
                    try:
                        print_matches(index, question, args.limit, args.section)
                    except ValueError as invalid:
                        print(invalid)
    except (DocumentError, OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    except (EOFError, KeyboardInterrupt):
        print()


if __name__ == "__main__":
    main()
