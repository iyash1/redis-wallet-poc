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

def naive_transfer(from_user, to_user, amount):
    from_key = f"wallet:{from_user}"
    to_key = f"wallet:{to_user}"

    balance = int(r.hget(from_key, "balance"))

    if balance < amount:
        return False

    # simulate delay
    r.hincrby(from_key, "balance", -amount)
    r.hincrby(to_key, "balance", amount)
    return True

# Function to perform concurrent transfers to demonstrate race condition
def concurrent_test():
    init_wallets()
    threads = []

    # Create 5 threads that run concurrently and try to transfer 300 from wallet 1 to wallet 2
    for _ in range(5):
        t = threading.Thread(
            target=naive_transfer,
            args=(1, 2, 300)
        )
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    # Print final balances -- must show inconsistent results
    print("Final wallet:1 =", r.hget("wallet:1", "balance"))
    print("Final wallet:2 =", r.hget("wallet:2", "balance"))

# Redis doesn't support locking and no WATCH command is used here
concurrent_test()
