# Import redis library
import redis

# Connect to Redis server
r = redis.Redis(
    host="localhost",
    port=6379,
    decode_responses=True  # important: strings instead of bytes
)

# Clear the database and initialize wallets
def init_wallets():
    r.flushall()
    r.hset("wallet:1", "balance", 1000)
    r.hset("wallet:2", "balance", 500)

# Transfer amount from one wallet to another - UNSAFE VERSION
def naive_transfer(from_user, to_user, amount):
    from_key = f"wallet:{from_user}"
    to_key = f"wallet:{to_user}"

    balance = int(r.hget(from_key, "balance"))

    if balance < amount:
        return False

    # Update balances one after another
    r.hincrby(from_key, "balance", -amount)
    r.hincrby(to_key, "balance", amount)
    return True

init_wallets()
naive_transfer(1, 2, 300)

print("wallet:1 =", r.hget("wallet:1", "balance"))
print("wallet:2 =", r.hget("wallet:2", "balance"))
