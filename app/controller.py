import asyncio
import logging as log
from logging_config import setup_logging
from rover import Rover
from websocket import Websocket

class Controller:
    def __init__(self):
        self.rover = Rover()
        self.websocket = Websocket(self.rover)
        asyncio.run(self.start())

    async def start(self):
        self.start_status_updates()
        await self.websocket.start_server()

    def start_status_updates(self):
        asyncio.create_task(self.periodic_updates())

    async def periodic_updates(self):
        """ Send battery status periodically back to joystick"""
        log.info("Periodic updates started")
        while True:
            # Wait for one minute
            await asyncio.sleep(60)
            if not self.websocket.is_connected():
                continue
            try:
                battery_status = self.rover.get_battery_status()
                if battery_status != None:
                    log.info(f"Sending battery status: {battery_status}")
                    await self.websocket.send_to_clients(battery_status)
                else:
                    log.info(f"No battery status available")
            except Exception as e:
                log.error(f"Error periodic sending to joystick failed: ", {e})
