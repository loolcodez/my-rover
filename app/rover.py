from wheel import Wheel
import logging as log
from logging_config import setup_logging

class Rover:

    def __init__(self):
        self.current_x_offset = 0.0
        self.current_y_offset = 0.0
        # Create 6 wheels: 2 middle wheels and 4 corner wheels
        self.wheels = [
            Wheel(1, "front_left", "Front Left Wheel"),
            #Wheel(2, "front_right", "Front Right Wheel"),
            #Wheel(3, "rear_left", "Rear Left Wheel"),
            #Wheel(4, "rear_right", "Rear Right Wheel"),
            #Wheel(5, "middle_left", "Middle Left Wheel"),
            #Wheel(6, "middle_right", "Middle Right Wheel"),
        ]

    def process_movement(self, x_offset: float, y_offset: float):
        try:
            for i in range(0, len(self.wheels)):
                self.wheels[i].move_wheel(x_offset, y_offset)

            # As an example, let's say you want to return the battery status:
            #return {
            #    "type": "status_update",
            #    "battery_status": self.get_battery_status(),
            #    "location": self.get_location()  # You might include other info as well
            #}
        except Exception as e:
            log.error("Error  setting wheel speeds failed: ", e)

    def get_battery_status(self):
        battery_status = {
            "sender": "Rover",
            "type": "control",
            "battery_status": self.wheels[0].get_battery_status(),
        }
        return battery_status
    
    """ Example to get coordinates"""
   # def get_location(self):
   #     return {"latitude": 12.3456, "longitude": 65.4321}  # Example coordinates