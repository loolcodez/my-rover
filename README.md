TODO:

1) Figure out how to handle this problem in the code:
# Give these command in the terminal if 'no permission to use USB'
# to create new dialout group and give right to use that
# groups
# newgrp dialout
# groups
# sudo usermod -a -G dialout $USER

2) Resolve random /dev/ttyUSB* problem (lsusb, ls /dev/ttyUSB*)

3) Add exception handling for the case where there is no connection to motor and Joystick sends commands

4) Add battery% in addition to battery voltage to be sent to joystick

5) Add possibility to send location information to joystick

6) Create instructions how to add etc supervision

7) Robot should shutdown when battery voltage drops low enough
   Draining battery too low level can negatively impact its
   overall lifespan and performance

8) Push to git


It looks like your rover control system is functioning correctly with the steering angles ranging from -45 degrees to +45 degrees. Here's a summary of what you're seeing and some insights on how everything fits together:

### Summary of Log Information

1. **Initialization**:
   - The rover initializes components such as wheels and servos successfully.
   - The base angle is calibrated, providing a reference for steering adjustments.

2. **Steering Command Logs**:
   - Each log entry shows the computed steering angle, indicating the rover's direction.
   - Angles are formatted and displayed with precision, ensuring clarity in reporting.

3. **Movement Updates**:
   - Each movement command reflects changes in x and y offsets alongside the respective steering commands.
   - The logs also show real-time status updates from the front left wheel, including angles, speeds, and directions.

### Working Angle Range
- The system allows steering from **-45 degrees** (full left) to **+45 degrees** (full right), which is typical for many steering mechanisms. This range provides good maneuverability for the rover while maintaining stability.

### Considerations for Future Improvements
- **Smoother Steering Transitions**: Depending on the application, you might want to implement gradual steering to avoid sudden jerks.
- **Adjustable Steering Sensitivity**: Allow users to configure the sensitivity of steering based on different terrains or applications.
- **Error Handling**: Make sure to include robust error handling for servo commands to manage unexpected behavior effectively—e.g., if the servo cannot reach the commanded angle.
- **Real-Time Feedback**: Ensure that the logging captures essential telemetry data over time so you can analyze performance during various activities.

### Example Improvement: Gradual Steering Transition
If you want to implement a smoother transition when changing angles based on joystick input, you could introduce an interpolation function that gradually moves the servo to the new commanded angle rather than jumping directly to it.

Here's how you might implement this:

```python
import time

def smooth_steer(current_angle, target_angle, duration):
    steps = 20  # Number of steps in the transition
    step_duration = duration / steps
    angle_step = (target_angle - current_angle) / steps
    
    for i in range(steps):
        current_angle += angle_step
        self.servo.move(current_angle)
        time.sleep(step_duration)

# In your steer function, replace direct servo move call:
# self.servo.move(commanded_angle)
smooth_steer(self.servo.get_physical_angle(), commanded_angle, duration=1.0)  # Duration in seconds
```

This code smoothly transitions the servo from its current angle to the commanded angle over a specified duration. Adjust `steps` and `duration` based on your application's needs. 

Let me know if you need assistance with any specific features or further development!