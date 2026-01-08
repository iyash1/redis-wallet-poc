## Overview
This repo contains concise Python examples demonstrating Redis operations and safe atomic transfers using both Redis transaction primitives and Lua.

## Prerequisites
- Python 3.12+
- Redis server (running)
- Python package: `redis` (install with `pip install redis`)

## Files
1. `wallet_app.py` — Example app showing basic store, retrieve, and update operations (includes a Lua example).
2. `wallet_naive_transfer.py` — Naive transfer using basic Redis commands; vulnerable to race conditions.
3. `concurrency_fail.py` — Reproduces inconsistent results by running the naive transfer concurrently.
4. `concurrency_safe.py` — Uses `WATCH` / `MULTI` / `EXEC` to implement atomic transfers safely under concurrency.
5. `concurrency_lua.py` — Implements atomic transfers with a Lua script for correctness and performance.

## Usage
- Syntax: `python <FILE_NAME>`
- Example: `python wallet_app.py`
- Ensure Redis is running (e.g., `redis-server`) and dependencies are installed:  
    `pip install redis`

## Notes
- Concurrency examples demonstrate failure modes and two approaches to safety (Redis transactions and Lua).
- Adjust Redis host/port in the scripts if needed.