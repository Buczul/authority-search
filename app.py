"""Wyszukiwarka z autorytetem — aplikacja Flask (etap 1)."""
from pathlib import Path

from flask import Flask, abort, render_template, request

from search import SearchEngine

BASE = Path(__file__).parent
app = Flask(__name__)
engine = SearchEngine(BASE / "data" / "corpus.json")


@app.route("/")
def index():
    query = request.args.get("q", "").strip()
    results = engine.search(query) if query else []
    return render_template("index.html", query=query, results=results)


@app.route("/doc/<doc_id>")
def document(doc_id):
    doc = engine.by_id.get(doc_id) or abort(404)
    i = engine.ids.index(doc_id)
    return render_template(
        "doc.html",
        doc=doc,
        pr=float(engine.pr[i]),
        outlinks=[engine.by_id[t] for t in doc.get("links", []) if t in engine.by_id],
        inlinks=[engine.by_id[s] for s in engine.inlinks[doc_id]],
    )


@app.route("/pagerank")
def pagerank_view():
    return render_template(
        "pagerank.html", rows=engine.pagerank_table(), iterations=engine.pr_iterations
    )


if __name__ == "__main__":
    import os

    app.run(debug=True, port=int(os.environ.get("PORT", 5001)))
