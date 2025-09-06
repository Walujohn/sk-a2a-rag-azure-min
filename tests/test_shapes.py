from src.tools.web_search import web_search

def test_web_search_shape():
    res = web_search("what is rag", top_k=2)
    assert res.query
    assert len(res.results) >= 1
