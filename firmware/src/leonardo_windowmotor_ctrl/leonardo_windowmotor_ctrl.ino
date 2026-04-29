#define M1A 9
#define M1B 10

#define PWM_SPEED 80

char current_cmd = 'S';
float position = 100.0;
unsigned long last_update = 0;
unsigned long last_pos_update = 0;
const float POSITION_STEP = 1.5;

void motorForward() {
  analogWrite(M1A, PWM_SPEED);
  analogWrite(M1B, 0);
}

void motorBackward() {
  analogWrite(M1A, 0);
  analogWrite(M1B, PWM_SPEED);
}

void motorStop() {
  analogWrite(M1A, 0);
  analogWrite(M1B, 0);
}

void setup() {
  pinMode(M1A, OUTPUT);
  pinMode(M1B, OUTPUT);
  motorStop();
  Serial.begin(9600);
}

void loop() {
  if (Serial.available() > 0) {
    char cmd = Serial.read();
    if (cmd == 'U' || cmd == 'D' || cmd == 'S') {
      current_cmd = cmd;
    }
  }

  unsigned long now = millis();

  if (now - last_pos_update >= 100) {
    last_pos_update = now;

    if (current_cmd == 'U' && position < 100.0) {
      motorForward();
      position += POSITION_STEP;
      if (position >= 100.0) {
        position = 100.0;
        current_cmd = 'S';
      }
    } else if (current_cmd == 'D' && position > 0.0) {
      motorBackward();
      position -= POSITION_STEP;
      if (position <= 0.0) {
        position = 0.0;
        current_cmd = 'S';
      }
    } else {
      motorStop();
      current_cmd = 'S';
    }
  }

  if (now - last_update >= 100) {
    last_update = now;
    int cur_int = (current_cmd != 'S') ? 60 : 20;
    Serial.print("POS:");
    Serial.print((int)position);
    Serial.print(",CUR:");
    Serial.println(cur_int);
  }
}