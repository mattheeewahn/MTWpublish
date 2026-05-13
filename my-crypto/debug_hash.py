"""
서버에서 실제로 어떤 문자열로 해시를 검증하는지 출력
라즈베리파이에서 실행: python debug_hash.py
"""
import hashlib, json
from blockchain import Blockchain, Block

bc = Blockchain()

# 실제 작업 요청과 동일한 조건으로 재현
transactions = [{"amount": 50.0, "recipient": "test", "sender": "COINBASE", "tx_id": "coinbase-1"}]
ts = 1778597048.5695498
prev_hash = "4e354deb24fa1846af3e0bb8c6676b00e5b46e6ff617d2c8da7f7384dc389e06"

base = {
    "index": 1,
    "timestamp": ts,
    "transactions": transactions,
    "previous_hash": prev_hash,
}

full = json.dumps({**base, "nonce": 0}, sort_keys=True)
marker = '"nonce": 0'
idx = full.index(marker)
prefix = full[:idx + len('"nonce": ')]
suffix = full[idx + len(marker):]

print("=== 서버가 내려주는 값 ===")
print("prefix:", repr(prefix))
print("suffix:", repr(suffix[:60]) + "...")
print()

# nonce=0 일 때 문자열
data0 = prefix + "0" + suffix
print("nonce=0 문자열:", data0[:80] + "...")
print("nonce=0 해시:", hashlib.sha256(data0.encode()).hexdigest())
print()

# Block.compute_hash 와 동일한지 검증
block = Block(index=1, transactions=transactions, previous_hash=prev_hash,
              nonce=0, timestamp=ts)
print("Block.compute_hash(nonce=0):", block.compute_hash())
print("일치:", hashlib.sha256(data0.encode()).hexdigest() == block.compute_hash())
print()

# 실제 채굴
print("=== 채굴 시뮬레이션 ===")
for nonce in range(100000):
    data = prefix + str(nonce) + suffix
    h = hashlib.sha256(data.encode()).hexdigest()
    if h.startswith("000"):
        print(f"nonce={nonce}  hash={h}")
        # Block.from_dict 로 검증
        block2 = Block(index=1, transactions=transactions, previous_hash=prev_hash,
                       nonce=nonce, timestamp=ts)
        h2 = block2.compute_hash()
        print(f"Block.compute_hash: {h2}")
        print(f"일치: {h == h2}")
        break
