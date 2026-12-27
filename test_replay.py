import asyncio
import websockets
import json

async def test_replay():
    uri = "ws://localhost:8000/ws/matches/2"

    async with websockets.connect(uri) as ws:
        await ws.send(json.dumps({"last_sequence": 7}))

        print("Connected. Waiting for missed events...")

        message = await asyncio.wait_for(ws.recv(), timeout=5)

        print("REPLAYED EVENT:")
        print(message)

asyncio.run(test_replay())