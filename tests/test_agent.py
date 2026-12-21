import sys; sys.path.insert(0, ".")
from agent import answer, retrieve
def test_retrieve():
    hits = retrieve("agents pay x402 stellar")
    assert hits[0][1] == "stellar-x402.md"
def test_answer_cites():
    assert "Sources:" in answer("What is RAG chunk overlap?")
if __name__ == "__main__":
    test_retrieve(); test_answer_cites(); print("ok")
