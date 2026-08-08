# pip install websockets
import asyncio
import json
import websockets
import logging as log
from logging_config import setup_logging

class Websocket:
    def __init__(self, rover):
        self.port = 6789
        self.connected_clients = set()
        self.rover = rover

    async def handle_clients(self, websocket):
        # Register the connected client
        self.connected_clients.add(websocket)
        log.info("Connected")
        battery_status = self.rover.get_battery_status()
        await self.send_to_clients(battery_status)
        
        try:
            async for message in websocket:
                await self.process_incoming_message(message)
        except websockets.exceptions.ConnectionClosedError as e:
            log.error(f"Connection closed error: {e}. Client may have disconnected.")
        except Exception as e:
            log.error("Error on receiving message from socket: ", e)
        finally:
            # Unregister the client on disconnect
            log.info("Disconnected")
            self.connected_clients.remove(websocket)

    def is_connected(self):
        if len(self.connected_clients) > 0:
            return True
        return False
    
    async def process_incoming_message(self, json_message):
        log.debug("process_incoming_message")
        try:
            json_message = json.loads(json_message)  # Parse JSON
            log.debug("Received message: ", json_message)
            sender = json_message.get('sender')
            if sender == 'Joystick':
                x_offset = float(json_message.get('xOffset', 0.0))  # Defaults to 0.0 if key is not found
                y_offset = float(json_message.get('yOffset', 0.0))  # Defaults to 0.0 if key is not found
                log.debug(f"Received message: x_offset: {x_offset}, y_offset: {y_offset}")
                response = self.rover.process_movement(x_offset, y_offset)
                if response:  # Check if there is a response to send
                    await self.send_to_clients(response)
        except Exception as e:
            log.error("Error on processing incoming message: ", e)

    async def send_to_clients(self, message):
        """Send a message to all connected clients. We will fix this later!"""
        if self.connected_clients:
            message_json = json.dumps(message)  # Convert dict to JSON string
            await asyncio.gather(*(client.send(message_json) for client in self.connected_clients))
            
    async def start_server(self):
        try:
            await websockets.serve(self.handle_clients, "0.0.0.0", self.port)
            log.info(f"WebSocket server started at ws://localhost:{self.port}", )
            await asyncio.Future()  # Keeps the server running indefinitely
        except Exception as e:
            log.error("Error on starting webserver: ", e)

