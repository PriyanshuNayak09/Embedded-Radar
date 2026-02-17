#include <Servo.h>

const int trigPin = 10;
const int echoPin = 11;
const int radarServoPin = 12;  // Servo 1 (Radar)
const int laserServoPin = 6;   // Servo 2 (Laser)
const int laserPin = 7;        // Laser control pin

Servo radarServo;
Servo laserServo;

long duration;
int distance;
int threshold = 20;  // Lock-on distance in cm

void setup() {
  pinMode(trigPin, OUTPUT);
  pinMode(echoPin, INPUT);
  pinMode(laserPin, OUTPUT);

  digitalWrite(laserPin, LOW); // Laser OFF initially

  Serial.begin(115200);

  radarServo.attach(radarServoPin);
  laserServo.attach(laserServoPin);

  Serial.println("Radar-Laser System Ready");
}

void loop() {
  // Forward sweep
  for (int angle = 15; angle <= 165; angle++) {
    radarServo.write(angle);
    delay(25);
    distance = calculateDistance();

    Serial.print(angle);
    Serial.print(",");
    Serial.print(distance);
    Serial.print(".");

    if (distance > 0 && distance <= threshold) {
      engageLaser(angle);
    }
  }

  // Backward sweep
  for (int angle = 165; angle >= 15; angle--) {
    radarServo.write(angle);
    delay(25);
    distance = calculateDistance();

    Serial.print(angle);
    Serial.print(",");
    Serial.print(distance);
    Serial.print(".");

    if (distance > 0 && distance <= threshold) {
      engageLaser(angle);
    }
  }
}

// ---------------- FUNCTIONS ------------------

int calculateDistance() {
  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);

  duration = pulseIn(echoPin, HIGH, 20000); // timeout 20ms
  if (duration == 0) return -1;

  int dist = duration * 0.034 / 2;
  if (dist > 40) return -1;
  return dist;

}

void engageLaser(int angle) {
  Serial.println("\nTarget Locked!");
  radarServo.write(angle);   // Freeze radar
  laserServo.write(angle);   // Aim laser
  digitalWrite(laserPin, HIGH);

  int lostCount = 0; // counts how many times object not detected
  while (true) {
    int recheck = calculateDistance();

    // if reading is valid and within range, reset lost counter
    if (recheck > 0 && recheck <= threshold) {
      lostCount = 0;
    } else {
      lostCount++;
    }

    // after 5 missed detections, release lock
    if (lostCount >= 5) {
      Serial.println("Target Lost. Resuming Scan...");
      digitalWrite(laserPin, LOW);
      break;
    }

    delay(100); // short wait for next reading
  }
}
