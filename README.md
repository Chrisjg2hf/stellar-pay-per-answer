# Stellar RAG Agent — pay per answer

RAG agent that pays per answer on **Stellar testnet** (x402 direction):
question → TF-IDF retrieval → cited answer → real testnet payment of
0.01 XLM whose memo commits `sha256(answer)[:28]`.

## Verified on-chain (testnet, zero real funds)
- Tx: https://stellar.expert/explorer/testnet/tx/d94ecb3e3709369c146974e56be586d8c05f4240d2cae538c59075110250d05b
- Payer `GBFDISYUND4SSDP4G47Z4SVDKH3266LADYCJXWFERPRZZXZT4HZMYMFI`
- Payee `GAVKVPVBZVY6YMH3YQAWWCARDJKUIT722WCHNKPBQRNKN2LEYVK2FGW3`
- Memo `f6a63a63134e4221880f6aba8eff` = answer hash prefix

## Live evidence
- https://stellar.expert/explorer/testnet/tx/d94ecb3e3709369c146974e56be586d8c05f4240d2cae538c59075110250d05b
- https://stellar.expert/explorer/testnet/tx/c90df5e2413cf1626549d4bd90618fc8d468f1d77607820516b413bd3c06c00d
- https://stellar.expert/explorer/testnet/tx/d1540f89e5e4736360b77640ec60962db6a4ae7e9c5c1266de1bc1d49f902746

## Run
```bash
git clone https://github.com/Chrisjg2hf/stellar-pay-per-answer
cd stellar-pay-per-answer
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python agent.py "How do agents pay?"
.venv/bin/python agent.py --pay "How do agents pay?"
.venv/bin/python tests/test_agent.py
```

Environment variables: none required. No secrets are committed; testnet accounts are Friendbot-funded.

Honest scope: settlement is a classic Stellar payment with hash memo,
the x402-style per-request pattern; full x402 facilitator/USDC flow
is the documented next step. Testnet only, Friendbot-funded.
