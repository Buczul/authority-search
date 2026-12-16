"""Wyszukiwarka z autorytetem — aplikacja Flask (etapy 1–4)."""
import json
import os
from pathlib import Path

from flask import Flask, abort, render_template, request

from search import DEFAULT_ALPHA, DEFAULT_DAMPING, SearchEngine
from search.evaluation import METRICS, VARIANTS, load_queries, run_ablation
from search.spam import FARM_SIZES, QUERY as SPAM_QUERY, VARIANTS as SPAM_VARIANTS, run_spam_test

BASE = Path(__file__).parent
app = Flask(__name__)
engine = SearchEngine.from_file(BASE / "data" / "corpus.json")
_spam_rows = None


def _float_arg(name: str, default: float, lo: float = 0.0, hi: float = 1.0) -> float:
    try:
        value = float(request.args.get(name, default))
    except ValueError:
        value = default
    return min(max(value, lo), hi)


def _search_context():
    query = request.args.get("q", "").strip()
    alpha = _float_arg("alpha", DEFAULT_ALPHA)
    d = _float_arg("d", DEFAULT_DAMPING, 0.0, 1.0)
    results = engine.search(query, alpha=alpha, d=d) if query else []
    return {"query": query, "alpha": alpha, "d": d, "results": results,
            "converged": engine.pagerank_info(d)[2]}


@app.route("/")
def index():
    return render_template("index.html", **_search_context())


@app.route("/partial/results")
def results_partial():
    """Fragment tabeli wyników — odświeżany na żywo przez suwaki."""
    return render_template("_results.html", **_search_context())


@app.route("/doc/<doc_id>")
def document(doc_id):
    doc = engine.by_id.get(doc_id) or abort(404)
    i = engine.ids.index(doc_id)
    return render_template(
        "doc.html",
        doc=doc,
        pr=float(engine.pagerank()[i]),
        outlinks=[engine.by_id[t] for t in doc.get("links", []) if t in engine.by_id],
        inlinks=[engine.by_id[s] for s in engine.inlinks[doc_id]],
    )


@app.route("/pagerank")
def pagerank_view():
    d = _float_arg("d", DEFAULT_DAMPING)
    _, iterations, converged = engine.pagerank_info(d)
    return render_template("pagerank.html", rows=engine.pagerank_table(d), d=d,
                           iterations=iterations, converged=converged)


@app.route("/ablacja")
def ablation_view():
    d = _float_arg("d", DEFAULT_DAMPING)
    result = run_ablation(engine, load_queries(), d=d)
    best = {m: max(s[m] for s in result["mean"].values()) for m in METRICS}
    return render_template("ablation.html", res=result, variants=list(VARIANTS),
                           metrics=METRICS, best=best, d=d)


@app.route("/spam")
def spam_view():
    global _spam_rows
    if _spam_rows is None:
        docs = json.loads((BASE / "data" / "corpus.json").read_text(encoding="utf-8"))
        _spam_rows = run_spam_test(docs)
    table = {n: {r["variant"]: r for r in _spam_rows if r["farm"] == n} for n in FARM_SIZES}
    return render_template("spam.html", table=table, variants=list(SPAM_VARIANTS),
                           query=SPAM_QUERY)


if __name__ == "__main__":
    app.run(debug=True, port=int(os.environ.get("PORT", 5001)))
