import redis
import uuid

# Redis connection
r = redis.Redis(host="localhost", port=6379, decode_responses=True)

# ---------- Lua Script ----------
# Lua script for atomic transfer with idempotency and transaction logging
lua_transfer = """
-- KEYS[1] = sender wallet
-- KEYS[2] = receiver wallet
-- KEYS[3] = tx processed key
-- KEYS[4] = sender tx log
-- KEYS[5] = receiver tx log
-- ARGV[1] = amount
-- ARGV[2] = tx_id

-- Idempotency check
if redis.call("EXISTS", KEYS[3]) == 1 then
    return 2
end

local balance = redis.call("HGET", KEYS[1], "balance")
if not balance then
    return {err = "Sender wallet not found"}
end

if tonumber(balance) < tonumber(ARGV[1]) then
    return 0
end

-- Apply transfer
redis.call("HINCRBY", KEYS[1], "balance", -ARGV[1])
redis.call("HINCRBY", KEYS[2], "balance", ARGV[1])

-- Mark transaction processed
redis.call("SET", KEYS[3], 1)

-- Log transactions
redis.call("LPUSH", KEYS[4], "sent:" .. ARGV[1] .. ":" .. ARGV[2])
redis.call("LPUSH", KEYS[5], "recv:" .. ARGV[1] .. ":" .. ARGV[2])

return 1
"""

# ---------- Helper Functions ----------

# Initialize wallet if it doesn't exist
def init_wallet_if_missing(user_id):
    key = f"wallet:{user_id}"
    if not r.exists(key):
        r.hset(key, "balance", 0)

# Check balance of a wallet; create if missing with 0 balance
def check_balance():
    user_id = input("Enter your user ID: ").strip()
    init_wallet_if_missing(user_id)

    balance = r.hget(f"wallet:{user_id}", "balance")
    print(f"\n💰 Your balance is: {balance}\n")

# Transfer amount between wallets with confirmation; uses Lua script for atomicity
def transfer_amount():
    sender = input("Sender ID: ").strip()
    receiver = input("Receiver ID: ").strip()
    amount = int(input("Amount to transfer: ").strip())

    # Create wallets if missing
    init_wallet_if_missing(sender)
    init_wallet_if_missing(receiver)

    confirm = input(
        f"\nConfirm transfer of {amount} from {sender} to {receiver}? (Y/N): "
    ).strip().upper()

    # Cancel if not confirmed; Y to confirm, anything else to cancel
    if confirm != "Y":
        print("\n❌ Transfer cancelled.\n")
        return

    # Unique transaction ID for idempotency
    tx_id = str(uuid.uuid4())

    # Execute Lua script for transfer
    result = r.eval(
        lua_transfer,
        5,
        f"wallet:{sender}",
        f"wallet:{receiver}",
        f"tx:processed:{tx_id}",
        f"wallet:txlog:{sender}",
        f"wallet:txlog:{receiver}",
        amount,
        tx_id
    )

    if result == 1:
        print("\n✅ Transfer successful!\n")
    elif result == 0:
        print("\n❌ Insufficient balance.\n")
    elif result == 2:
        print("\n⚠️ Duplicate transaction detected. Ignored.\n")
    else:
        print("\n❌ Transfer failed.\n")

# ---------- CLI Menu ----------

def main_menu():
    # Continuous menu loop -- exit on user command
    while True:
        print("==== Wallet Menu ====")
        print("1. Check balance")
        print("2. Transfer amount")
        print("3. Exit")

        # User input
        choice = input("Choose an option: ").strip()

        if choice == "1":
            check_balance()
        elif choice == "2":
            transfer_amount()
        elif choice == "3":
            print("\n👋 Goodbye!\n")
            break
        else:
            print("\n❌ Invalid option. Try again.\n")

# ---------- Entry Point ----------

if __name__ == "__main__":
    main_menu()
