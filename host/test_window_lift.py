import matlab.engine
import time
import pytest

MODEL_NAME = 'hil_system_can'
SIMULINK_DIR = r'C:\Users\Noel\automotive-hil-sim\simulink'
HOST_DIR = r'C:\Users\Noel\automotive-hil-sim\host'

CMD_IDLE = 0
CMD_UP = 1
CMD_DOWN = 2


def start_simulation(eng):
    eng.set_param(MODEL_NAME, 'SimulationCommand', 'start', nargout=0)
    timeout = 10
    start = time.time()
    while eng.get_param(MODEL_NAME, 'SimulationStatus', nargout=1) != 'running':
        if time.time() - start > timeout:
            raise Exception('Timeout: Simulation did not start within 10 seconds')
        time.sleep(0.2)
    print("Simulation started")


def stop_simulation(eng):
    eng.set_param(MODEL_NAME, 'SimulationCommand', 'stop', nargout=0)
    while eng.get_param(MODEL_NAME, 'SimulationStatus', nargout=1) == 'running':
        time.sleep(0.2)
    print("Simulation stopped")


def set_cmd(eng, value):
    eng.set_param('hil_system_can/cmd', 'Value', str(value), nargout=0)


def set_obstacle(eng, value):
    eng.set_param('hil_system_can/cmd_test_obstacle', 'Value', str(value), nargout=0)


def read_signals(eng):
    signals = eng.read_can_signals(nargout=1)
    return {
        'motor_speed': signals['motor_speed'],
        'motor_dir':   signals['motor_dir'],
        'position':    signals['position'],
        'current':     signals['current']
    }


def wait_until_position_below(eng, threshold, timeout=20):
    """Väntar tills position sjunker under threshold, eller timeout."""
    start = time.time()
    while time.time() - start < timeout:
        signals = read_signals(eng)
        if signals['position'] < threshold:
            return signals
        time.sleep(0.5)
    raise Exception(f'Timeout: position nådde inte under {threshold} inom {timeout} sekunder')


def wait_until_position_above(eng, threshold, timeout=20):
    """Väntar tills position stiger över threshold, eller timeout."""
    start = time.time()
    while time.time() - start < timeout:
        signals = read_signals(eng)
        if signals['position'] > threshold:
            return signals
        time.sleep(0.5)
    raise Exception(f'Timeout: position nådde inte över {threshold} inom {timeout} sekunder')


def wait_until_motor_stops(eng, timeout=10):
    """Väntar tills motor_speed är 0 minst en gång, eller timeout."""
    start = time.time()
    while time.time() - start < timeout:
        signals = read_signals(eng)
        if signals['motor_speed'] == 0:
            return signals
        time.sleep(0.2)
    raise Exception(f'Timeout: motor_speed nådde inte 0 inom {timeout} sekunder')


def safe_stop(eng, timeout=15):
    """Skickar IDLE kommando och väntar tills motorn faktiskt stannat innan simulation stoppas."""
    set_cmd(eng, CMD_IDLE)
    start = time.time()
    while time.time() - start < timeout:
        signals = read_signals(eng)
        if signals['motor_speed'] == 0:
            break
        time.sleep(0.3)
    stop_simulation(eng)
    time.sleep(1)


# Fixtures
@pytest.fixture(scope="session")
def simulink_session():
    print("\nStartar MATLAB engine...")
    eng = matlab.engine.start_matlab()
    eng.addpath(SIMULINK_DIR, nargout=0)
    eng.addpath(HOST_DIR, nargout=0)
    eng.open_system(MODEL_NAME, nargout=0)
    yield eng
    try:
        stop_simulation(eng)
    except Exception:
        pass
    eng.quit()


@pytest.fixture(scope="function")
def fresh_simulation(simulink_session):
    eng = simulink_session
    set_cmd(eng, CMD_IDLE)
    set_obstacle(eng, 0)
    start_simulation(eng)
    time.sleep(1)
    yield eng
    safe_stop(eng)


# Testfall
def test_tc_move_down(fresh_simulation):
    """TC_MOVE_DOWN: cmd=2 ska ge motor_speed=200, motor_dir=0 och position ska sjunka under 50."""
    eng = fresh_simulation
    set_cmd(eng, CMD_DOWN)

    # Vänta tills motorn är i rörelse och position börjat sjunka
    start = time.time()
    while time.time() - start < 20:
        signals = read_signals(eng)
        if signals['position'] < 50 and signals['motor_speed'] == 200:
            break
        time.sleep(0.3)

    assert signals['motor_speed'] == 200, f"Expected motor_speed=200, got {signals['motor_speed']}"
    assert signals['motor_dir'] == 0,     f"Expected motor_dir=0, got {signals['motor_dir']}"
    assert signals['position'] < 50,      f"Expected position<50, got {signals['position']}"


def test_tc_move_up(fresh_simulation):
    """TC_MOVE_UP: cmd=1 ska ge motor_speed=200, motor_dir=1 och position ska stiga över start_pos+20."""
    eng = fresh_simulation
    set_cmd(eng, CMD_DOWN)
    wait_until_position_below(eng, threshold=30)
    start_pos = read_signals(eng)['position']
    set_cmd(eng, CMD_UP)
    signals = wait_until_position_above(eng, threshold=start_pos + 20)
    assert signals['motor_speed'] == 200,          f"Expected motor_speed=200, got {signals['motor_speed']}"
    assert signals['motor_dir'] == 1,              f"Expected motor_dir=1, got {signals['motor_dir']}"
    assert signals['position'] > start_pos + 20,   f"Expected position>{start_pos + 20}, got {signals['position']}"


def test_tc_obstacle_stop(fresh_simulation):
    """TC_OBSTACLE_STOP: obstacle=1 under uppåtrörelse ska ge motor_speed=0 inom 10 sekunder."""
    eng = fresh_simulation

    # Setup: kör ner så att det finns utrymme att köra upp
    set_cmd(eng, CMD_DOWN)
    wait_until_position_below(eng, threshold=30)

    # Börja köra upp
    set_cmd(eng, CMD_UP)
    time.sleep(1)

    # Injicera hinder medan motorn kör uppåt
    set_obstacle(eng, 1)
    signals = wait_until_motor_stops(eng, timeout=10)
    set_obstacle(eng, 0)

    assert signals['motor_speed'] == 0, f"Expected motor_speed=0, got {signals['motor_speed']}"
