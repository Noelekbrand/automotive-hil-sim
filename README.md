# Automotive HIL testbench for a window lift ECU

A Simulink model of a window lift ECU that drives a real DC motor over CAN and serial, tested end to end with pytest.

![System diagram: Simulink model, CAN bus, serial bridge, Arduino Leonardo, motor driver and DC motor](docs/img/system-diagram.png)

Full case with more pictures: [noelekbrand.github.io/portfolio](https://noelekbrand.github.io/portfolio/projects/automotive-hil-sim.html)

## Overview

In automotive development, ECU logic is tested against a plant before it goes into a car. I built this to learn that workflow hands on, from model to motor, with tests that check the behaviour automatically.

- **ECU model:** a Stateflow chart with four states: idle, moving up, moving down and obstacle stop.
- **CAN:** the model sends and receives CAN frames on a virtual bus. [`docs/window_lift.dbc`](docs/window_lift.dbc) defines the two messages, so any CAN tool can decode them.
- **Hardware bridge:** a MATLAB System Object ([`HILSerialBridge.m`](simulink/HILSerialBridge.m)) talks serial to an Arduino Leonardo, which drives the motor.
- **Tests:** a pytest suite starts the simulation through the MATLAB Engine API and checks moving up, moving down and stopping for an obstacle. pytest-html writes a [test report](docs/test_report.html).

![The rig: Arduino Leonardo, MDD3A motor driver and DC motor](docs/img/rig-top.jpg)

## Hardware

- Arduino Leonardo
- Cytron MDD3A motor driver
- DC motor
- PC with MATLAB and Simulink

## Repository layout

| Folder | Content |
|---|---|
| `simulink/` | ECU model, motor model, the full HIL system with CAN, and the serial bridge |
| `firmware/` | Arduino sketch that runs the motor on commands from the bridge |
| `host/` | pytest suite and MATLAB helpers that read the CAN signals |
| `docs/` | DBC file and the latest test report |

## How to run

You need MATLAB with Simulink, Stateflow and Vehicle Network Toolbox, the MATLAB Engine API for Python, and the rig connected over USB.

1. Flash `firmware/src/leonardo_windowmotor_ctrl/leonardo_windowmotor_ctrl.ino` to the Leonardo.
2. Set the COM port in `simulink/HILSerialBridge.m` and the paths at the top of `host/test_window_lift.py`.
3. Run the tests:

```
pip install pytest pytest-html
pytest host/test_window_lift.py --html=host/reports/report.html
```

## Result

All three end to end tests pass on the bench, including the obstacle stop that cuts motor speed to zero.

![pytest output: three tests passed](docs/img/test-report.png)

The tests run locally with MATLAB. GitHub Actions checks the Python code style, validates the DBC file and checks that the project files are in place on every push. It does not run the HIL tests.

## What I learned

The full chain from state machine to CAN signals, hardware interface and automated tests, and how much easier a model is to trust when a test drives it the same way every time.
