import threading
import redis

r = redis.Redis(
    host="localhost",
    port=6379,
    decode_responses=True  # important: strings instead of bytes
)

def init_wallets():
    r.flushall()
    r.hset("wallet:1", "balance", 1000)
    r.hset("wallet:2", "balance", 500)

# Transfer amount from one wallet to another - SAFE VERSION
def safe_transfer(from_user, to_user, amount, max_retries=5):
    from_key = f"wallet:{from_user}"
    to_key = f"wallet:{to_user}"

    # Retry loop for handling WatchError -- default max_retries=5
    for attempt in range(max_retries):
        try:
            with r.pipeline() as pipe:
                # 1. Watch keys
                pipe.watch(from_key, to_key)

                # 2. Read current balance
                balance = int(pipe.hget(from_key, "balance"))

                # 3. Validate business rule
                if balance < amount:
                    pipe.unwatch()
                    return False

                # 4. Start transaction -- MULTI command
                pipe.multi()
                pipe.hincrby(from_key, "balance", -amount)
                pipe.hincrby(to_key, "balance", amount)

                # 5. Execute transaction
                pipe.execute()
                return True

        except redis.WatchError:
            # Someone modified the data — retry
            continue

    raise Exception("Transaction failed after max retries")

def concurrent_test():
    init_wallets()
    threads = []

    # Create 5 threads that run concurrently and try to transfer 300 from wallet 1 to wallet 2
    for _ in range(5):
        t = threading.Thread(
            target=safe_transfer,
            args=(1, 2, 300)
        )
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    # Print final balances -- must show consistent results due to WATCH command
    print("Final wallet:1 =", r.hget("wallet:1", "balance"))
    print("Final wallet:2 =", r.hget("wallet:2", "balance"))

concurrent_test()
