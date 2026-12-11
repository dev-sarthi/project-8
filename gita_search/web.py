from flask import Flask, render_template, request

from .search import LIMITS, MAX_QUERY

SUGGESTIONS = ("duty and action", "mind and meditation", "faith and devotion")


def create_app(index):
    app = Flask(__name__)

    @app.after_request
    def headers(response):
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; img-src 'self' data:; frame-ancestors 'none'; "
            "base-uri 'none'; form-action 'self'"
        )
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.get("/")
    def home():
        question = request.args.get("q", "").strip()
        limit = request.args.get("limit", "3")
        section = request.args.get("section", "")
        matches = []
        error = ""
        if "q" in request.args:
            try:
                if limit not in {str(number) for number in LIMITS}:
                    raise ValueError("Choose between 1 and 10 passages.")
                if section and section not in {str(number) for number in index.sections}:
                    raise ValueError("Choose a chapter or page from this document.")
                matches = index.search(question, limit=int(limit),
                                       section=int(section) if section else None)
            except ValueError as invalid:
                error = str(invalid)
        return render_template(
            "search.html", book=index.document, question=question, limit=limit,
            section=section, matches=matches, suggestions=SUGGESTIONS,
            limits=LIMITS, max_query=MAX_QUERY, error=error,
        ), 400 if error else 200

    return app
