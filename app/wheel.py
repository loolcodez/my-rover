# https://github.com/ethanlipson/PyLX-16A/blob/master/documentation.md
import time
import logging as log
from logging_config import setup_logging
from pylx16a.lx16a import *

class Wheel:

    def __init__(self, wheel_id: int, wheel_position: str, name: str):
        self.wheel_id = wheel_id
        self.wheel_position = wheel_position
        self.name = name
        self.current_x_offset = 0.0
        self.current_y_offset = 0.0
        self.base_angle = 0.0       # Physical servo angle when wheel is in straight position
        self.steering_range = 45.0  # Maximum steering angle in degrees
        self.wheel_angle = 0
        self.current_speed = 0
        self.current_direction = ''
        self.steer_servo = None
        self.drive_servo = None
        self.init_rover_servos(wheel_id, wheel_position)

    def init_rover_servos(self, wheel_id: int, wheel_position: str):
        log.info(f"Initializing wheel: {wheel_id} {wheel_position}")
        try:
            LX16A.initialize("/dev/ttyUSB0", 0.1)
            log.info(f"Initializing drive servo: {wheel_id}")
            self.drive_servo = LX16A(wheel_id)
            if wheel_position != "middle_left" and wheel_position != "middle_right":
                wheel_id = wheel_id + (wheel_id * 10) # 1 -> 11, 2 -> 22, ...
                log.info(f"Initializing steer servo: {wheel_id}")
                self.steer_servo = LX16A(wheel_id)
        except ServoTimeoutError as e:
            log.error(f"Servo id {e.id_} is not responding. Exiting...")
            quit()

        try:
            over_temperature = True
            over_voltage = True
            rotor_locked = True
            #over_temperature = False
            #over_voltage = False
            #rotor_locked = False
            if self.steer_servo != None:
                # Init steer servo
                self.steer_servo.led_power_off()
                self.steer_servo.set_led_error_triggers(over_temperature, over_voltage, rotor_locked)
                self.calibrate()
                time.sleep(0.5) # Wait settings to be deployed
                self.get_servo_info(self.steer_servo, "steer", self.name)
           
            # Init drive servo
            self.drive_servo.motor_mode(0)
            self.drive_servo.led_power_off()
            self.drive_servo.set_led_error_triggers(over_temperature, over_voltage, rotor_locked)
            time.sleep(0.5) # Wait settings to be deployed
            self.get_servo_info(self.drive_servo, "drive", self.name)
        except Exception as e:
            log.error("Error initializing servos failed: ", e)

    def move_wheel(self, x_offset: float, y_offset: float):
        if x_offset == self.current_x_offset and y_offset == self.current_y_offset:
            log.debug(f"Filtering out same command: x-offset {x_offset}, y-offset {y_offset}")
            return
        
        log.info(f"Moving robot: x-offset {x_offset}, y-offset {y_offset}")
        self.set_angle(x_offset, y_offset)
        self.set_speed(x_offset, y_offset)
        self.current_x_offset = x_offset
        self.current_y_offset = y_offset

    def set_speed(self, x_offset: float, y_offset: float):
        # x-offset and y-offset range is -1.0 .. 1.0
        try:
            if y_offset > 0.0:
                direction = 'FORWARD'
                speed = y_offset 
            else:
                direction = 'REVERSE'
                speed = -y_offset 
            
            # Set speed and direction (positive/negative)
            self.current_speed = int(speed * 1000)
            # Enforce speed limits. Motor rotation speed: -1000 - 1000
            if self.current_speed > 1000:
                self.current_speed = 1000
            elif self.current_speed < -1000:
                self.current_speed = -1000            
            
            self.drive_servo.motor_mode(self.current_speed)
            self.current_direction = direction
            log.info(f"{self.name} (ID: {self.wheel_id}) - Speed: {self.current_speed}, Direction: {self.current_direction}")
        except Exception as e:
            log.error(f"An unexpected error occurred on setting speed: {e}")  # Catch any other exceptions

    def set_angle(self, x_offset: float, y_offset: float):

        # x-offset and y-offset range is -1.0 .. 1.0
        # Set turning angle for corner wheels
        """Adjust the servo angle based on joystick input."""
        try:
            # Validate joystick input
            if not -1.0 <= x_offset <= 1.0:
                raise ValueError("Joystick value must be between -1.00 and 1.00.")
            
            # Front and rear wheels should turn different direction
            if self.name == "rear_left" or self.name == "rear_right":
                x_offset = -x_offset
            
            # Calculate the new adjustment based on joystick input
            adjustment_angle = -x_offset * self.steering_range
            
            # Ensure the commanded angle is within ±45 degrees of the base angle
            commanded_angle = self.base_angle + adjustment_angle
            commanded_angle = max(self.base_angle - self.steering_range, 
                                  min(commanded_angle, self.base_angle + self.steering_range))

            # Ensure the commanded angle remains within servo limits
            commanded_angle = max(0, min(commanded_angle, 240))  # Assume 0° to 240° is valid
            
            # Command the servo to move to the new angle
            self.steer_servo.move(commanded_angle)
            log.info(f"Steering to angle: {commanded_angle:.2f}")
            self.wheel_angle = self.base_angle - commanded_angle
            log.info(f"{self.name} (ID: {self.wheel_id}) - Angle: {self.wheel_angle:.2f}")

        except ValueError as ve:
            log.error(f"Error: {ve}")  # Handle invalid joystick value
        except Exception as e:
            log.error(f"An unexpected error occurred: {e}")  # Catch any other exceptions

    def calibrate(self):
            """Calibrate by reading current angle when robot starts."""
            self.base_angle = self.steer_servo.get_physical_angle()
            log.info(f"Base angle calibrated to: {self.base_angle}")

    def get_battery_status(self):
        if self.drive_servo != None:
            return str(self.drive_servo.get_vin() / 1000) + 'V'
        return None

    def get_servo_info(self, servo, servo_name, wheel_name):
        log.info("")
        log.info(f"Getting {servo_name} servo info: {wheel_name}")
        try:
            log.info(f"servo.get_id: {servo.get_id()}") # Get the ID of the servo
            log.info(f"servo.get_vin: {servo.get_vin()}") # Get the servo's current input voltage
            log.info(f"servo.get_temp_limit: {servo.get_temp_limit()}") # Get the servo's temperature limit in degrees Celsius
            log.info(f"servo.get_temp: {servo.get_temp()}") # Get the servo's current temperature
            log.info(f"servo.is_motor_mode: {servo.is_motor_mode()}") # Check if the servo is in motor mode
            if servo.is_motor_mode():
                log.info(f"servo.get_motor_speed: {servo.get_motor_speed()}") # If the servo is in motor mode, get its speed
            log.info(f"servo.is_led_power_on : {servo.is_led_power_on()}") # Check if the servo's LED is currently enabled
            log.info(f"servo.get_led_error_triggers : {servo.get_led_error_triggers()}") # Check what conditions will cause the servo's LED to flash
            log.info(f"servo.get_physical_angle : {servo.get_physical_angle()}") # Get the servo's physical angle
            log.info(f"servo.get_commanded_angle : {servo.get_commanded_angle()}") # Get the servo's commanded angle
            log.info(f"servo.get_angle_offset : {servo.get_angle_offset()}") # Get the servo's angle offset
            log.info(f"servo.get_angle_limits : {servo.get_angle_limits()}") # Get the servo's angle limits
            log.info(f"servo.get_last_instant_move_hw : {servo.get_last_instant_move_hw()}") # Get the angle and time of the last call to LX16A.move(..., wait=False)
            log.info(f"servo.get_timeout : {servo.get_timeout()}") # Get the serial port's read and write timeouts
        except Exception as e:
            log.error("Error on getting {wheel_name} {servo_name} servo info: ", e)
        