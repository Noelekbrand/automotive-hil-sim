## Simulink-modeller

### window_lift_ecu.slx
Stateflow-baserad ECU-modell för fönsterhisslogik.
Tillstånd: IDLE, MOVING_UP, MOVING_DOWN, OBSTACLE_STOP
Ingångar: cmd, obstacle, limit_top, limit_bottom
Utgångar: motor_speed (0-255), motor_dir (0/1)

### motor_model.slx
DC-motormodell med positionsintegrator och strömestimering.
Ingångar: motor_speed, motor_dir
Utgångar: position (0-100%), current (A)
Not: Ström beräknas från derivatan av position,
inte från PWM-kommandot, för att korrekt återspegla
stillastående mot ändläge.