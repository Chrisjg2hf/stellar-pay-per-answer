"""RAG agent that pays per answer on Stellar testnet (x402-style).

Flow: question -> TF-IDF retrieval over docs -> cited answer ->
answer hash committed in a real Stellar testnet payment memo.
Zero real funds: testnet XLM from Friendbot only.
"""
import hashlib, json, os, re, sys, urllib.request
from collections import Counter

DOCS = [
    ("stellar-x402.md", "x402 on Stellar enables per-request HTTP payments for AI agents. Clients pay via Soroban authorization entries; SEP-41 token transfers settle underneath. Testnet USDC issuer is GBBD47IF6LWK7P7MDEVSCWR7DPUWV3NY3DTQEVFL4NAT4AQH3ZLLFLA5."),
    ("stellar-basics.md", "Stellar is a payments network with ~5 second finality and fees around 0.00001 XLM. Friendbot funds testnet accounts for free. Horizon is the HTTP API for accounts and transactions."),
    ("rag.md", "Retrieval augmented generation answers questions from retrieved document chunks with citations, reducing hallucination. Chunk overlap preserves context across chunk boundaries."),
]

def tokens(t): return re.findall(r"[a-z0-9]+", t.lower())

def retrieve(q, k=2):
    qt = Counter(tokens(q)); scored = []
    for name, text in DOCS:
        dt = Counter(tokens(text))
        score = sum(qt[w] * dt.get(w, 0) for w in qt)
        scored.append((score, name, text))
    return sorted(scored, reverse=True)[:k]

def answer(q):
    hits = retrieve(q)
    cites = " ".join(f"[{i+1}] {n}" for i, (_, n, _) in enumerate(hits))
    body = " ".join(t for _, _, t in hits)
    return f"{body}\nSources: {cites}"

def pay_on_testnet(answer_text, amount="0.01"):
    """Real testnet payment; memo = sha256(answer)[:28] hex chars."""
    from stellar_sdk import Keypair, Network, Server, TransactionBuilder, Asset
    server = Server("https://horizon-testnet.stellar.org")
    payer = Keypair.random(); payee = Keypair.random()
    for kp in (payer, payee):
        req = urllib.request.Request(f"https://friendbot.stellar.org?addr={kp.public_key}", headers={"User-Agent": "stellar-agent/1.0"})
        urllib.request.urlopen(req, timeout=30).read()
    memo = hashlib.sha256(answer_text.encode()).hexdigest()[:28]
    acct = server.load_account(payer.public_key)
    tx = (TransactionBuilder(acct, Network.TESTNET_NETWORK_PASSPHRASE, base_fee=100)
          .append_payment_op(payee.public_key, Asset.native(), amount)
          .add_text_memo(memo).set_timeout(60).build())
    tx.sign(payer)
    resp = server.submit_transaction(tx)
    return {"tx_hash": resp["hash"], "payer": payer.public_key,
            "payee": payee.public_key, "amount_xlm": amount, "memo": memo,
            "explorer": f"https://stellar.expert/explorer/testnet/tx/{resp['hash']}"}

if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) or "How do agents pay for APIs on Stellar?"
    a = answer(q); print(a)
    if "--pay" in sys.argv or os.environ.get("PAY") == "1":
        print(json.dumps(pay_on_testnet(a), indent=2))
