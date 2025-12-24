import requests
from bs4 import BeautifulSoup
import urllib.parse
import textwrap
from typing import List, Dict

from transformers import pipeline


# ---------- Web search (DuckDuckGo HTML) ----------

def search_duckduckgo(query: str, max_results: int = 5) -> List[Dict]:
    """
    Perform a web search using DuckDuckGo's HTML endpoint (no API key).
    Returns a list of dicts: [{'title': ..., 'url': ..., 'snippet': ...}, ...]
    """
    base_url = "https://duckduckgo.com/html/"
    params = {"q": query}

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (X11; Linux x86_64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/122.0 Safari/537.36"
        )
    }

    response = requests.get(base_url, params=params, headers=headers, timeout=10)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    results = []

    for result in soup.select(".result__body")[:max_results]:
        title_tag = result.select_one(".result__a")
        snippet_tag = result.select_one(".result__snippet")

        if not title_tag:
            continue

        title = title_tag.get_text(strip=True)
        url = title_tag.get("href", "")

        # Decode DuckDuckGo redirect links: /l/?kh=-1&uddg=<encoded_url>
        if url.startswith("/l/"):
            parsed = urllib.parse.urlparse(url)
            qs = urllib.parse.parse_qs(parsed.query)
            if "uddg" in qs:
                url = urllib.parse.unquote(qs["uddg"][0])

        snippet = snippet_tag.get_text(" ", strip=True) if snippet_tag else ""

        results.append(
            {
                "title": title,
                "url": url,
                "snippet": snippet,
            }
        )

    return results


# ---------- Helper: build context text ----------

def build_context_text(query: str, results: List[Dict]) -> str:
    parts = [f"User query: {query}", ""]
    for i, r in enumerate(results, start=1):
        parts.append(f"Result {i}:")
        parts.append(f"Title: {r['title']}")
        parts.append(f"URL: {r['url']}")
        parts.append(f"Snippet: {r['snippet']}")
        parts.append("")
    return "\n".join(parts)


# ---------- Local AI: summarizer + Q&A ----------

def init_pipelines():
    """
    Initialize local transformer pipelines.
    We do it once and reuse them to avoid re-loading models.
    """
    print("Loading local models (first time may take a while)...")

    summarizer = pipeline(
        "summarization",
        model="sshleifer/distilbart-cnn-12-6",  # compact summarization model
    )

    # FLAN-T5 can do basic Q&A / instruction following
    qa_generator = pipeline(
        "text2text-generation",
        model="google/flan-t5-small",
    )

    return summarizer, qa_generator


def ai_summarize(summarizer, query: str, results: List[Dict]) -> str:
    if not results:
        return "No results to summarize."

    text = build_context_text(query, results)

    # Keep within model length reasonably; we already limit to a few results
    summary_list = summarizer(
        text,
        max_length=200,
        min_length=60,
        do_sample=False,
    )
    return summary_list[0]["summary_text"].strip()


def ai_answer(qa_generator, query: str, results: List[Dict]) -> str:
    """
    Ask the local FLAN-T5 model to answer the query given the snippets.
    """
    if not results:
        return "I couldn't find any information to answer that."

    # Use only snippets as "context" (keep prompt short)
    context_snippets = " ".join(r["snippet"] for r in results if r["snippet"])
    prompt = (
        f"Answer the question based ONLY on the context.\n\n"
        f"Context:\n{context_snippets}\n\n"
        f"Question: {query}\n"
        f"Answer in 3-5 sentences:"
    )

    out = qa_generator(
        prompt,
        max_length=256,
        do_sample=False,
    )
    answer = out[0]["generated_text"].strip()
    return answer


# ---------- "AI-ish" URL ranking (simple scoring) ----------

def rank_results_by_relevance(query: str, results: List[Dict]) -> List[Dict]:
    """
    Simple keyword-based relevance scorer:
    - tokenize query into words
    - score each result by overlap with title+snippet
    This is classical IR, but it's transparent and fast.
    """
    if not results:
        return []

    query_words = [w.lower() for w in query.split() if len(w) > 2]

    def score(result):
        text = (result["title"] + " " + result["snippet"]).lower()
        score_val = 0
        for w in query_words:
            if w in text:
                score_val += 1
        return score_val

    scored = [
        {**r, "score": score(r)} for r in results
    ]
    # Sort descending by score
    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored


# ---------- CLI Main ----------

def main():
    print("=== Offline AI Web Search Assistant ===")
    query = input("Enter your search term: ").strip()

    if not query:
        print("Empty query. Exiting.")
        return

    try:
        results = search_duckduckgo(query, max_results=5)
    except Exception as e:
        print(f"Error during search: {e}")
        return

    if not results:
        print("No results found.")
        return

    # Rank results instead of blindly trusting the first one
    ranked_results = rank_results_by_relevance(query, results)
    best_match = ranked_results[0]

    # Load local models (once)
    summarizer, qa_generator = init_pipelines()

    # AI summary
    print("\n=== AI Summary of Top Results ===")
    try:
        summary = ai_summarize(summarizer, query, ranked_results)
        print(textwrap.fill(summary, width=100))
    except Exception as e:
        print(f"Summarization failed: {e}")

    # AI direct answer
    print("\n=== AI Answer to Your Question ===")
    try:
        answer = ai_answer(qa_generator, query, ranked_results)
        print(textwrap.fill(answer, width=100))
    except Exception as e:
        print(f"Q&A generation failed: {e}")

    # Best URL based on ranking
    print("\n=== Best Matching URL (Ranked) ===")
    print("Title:", best_match["title"])
    print("Score:", best_match["score"])
    print("URL  :", best_match["url"])

    print("\n=== All Ranked Results ===")
    for i, r in enumerate(ranked_results, start=1):
        print(f"{i}. [score={r['score']}] {r['title']}")
        print(f"   URL    : {r['url']}")
        print(f"   Snippet: {r['snippet'][:150]}...")
        print()


if __name__ == "__main__":
    main()


