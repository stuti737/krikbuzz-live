import asyncio
import websockets
import json


async def test_connection():

    uri = "ws://localhost:8000/ws/matches/2"

    async with websockets.connect(uri) as websocket:

        # Pretend the viewer last received sequence 0
        await websocket.send(
            json.dumps({"last_sequence": 0})
        )

        print("CONNECTED TO KRIkBUZZ LIVE!")
        print("Waiting for replay and live events...")

        while True:
            message = await websocket.recv()
            print("EVENT RECEIVED:", message)


asyncio.run(test_connection())