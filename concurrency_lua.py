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

# Transfer amount from one wallet to another - LUA SCRIPT VERSION
lua_transfer = """
local balance = redis.call("HGET", KEYS[1], "balance")

if not balance then
    return {err = "Sender wallet not found"}
end

if tonumber(balance) < tonumber(ARGV[1]) then
    return 0
end

redis.call("HINCRBY", KEYS[1], "balance", -ARGV[1])
redis.call("HINCRBY", KEYS[2], "balance", ARGV[1])

return 1
"""

# Function to transfer funds using Lua script -- ATOMIC
def lua_transfer_funds(from_user, to_user, amount):
    from_key = f"wallet:{from_user}"
    to_key = f"wallet:{to_user}"

    result = r.eval(
        lua_transfer,
        2,              # number of keys
        from_key,
        to_key,
        amount
    )

    return result == 1

def concurrent_test_lua():
    init_wallets()
    threads = []

    # Create 5 threads that run concurrently and try to transfer 300 from wallet 1 to wallet 2
    for _ in range(5):
        t = threading.Thread(
            target=lua_transfer_funds,
            args=(1, 2, 300)
        )
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    # Print final balances -- must show consistent results due to atomic Lua script
    print("Final wallet:1 =", r.hget("wallet:1", "balance"))
    print("Final wallet:2 =", r.hget("wallet:2", "balance"))

concurrent_test_lua()
