const int trigPin = 9;
const int echoPin = 8;
const int buzzerPin = 11;
const int dangerDistanceCm = 45; // Beeps if closer than 45 cm

void setup() {
  Serial.begin(9600);
  pinMode(trigPin, OUTPUT);
  pinMode(echoPin, INPUT);
  pinMode(buzzerPin, OUTPUT);
}

long readDistanceCm() {
  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);

  long duration = pulseIn(echoPin, HIGH, 25000);
  if (duration == 0) return 999;
  return (duration * 0.0343) / 2;
}

void loop() {
  long dist = readDistanceCm();
  Serial.println(dist);

  if (dist < dangerDistanceCm) {
  tone(buzzerPin, 2800, 70);
  delay(85);
  tone(buzzerPin, 3200, 70);
} else {
  noTone(buzzerPin);
}


  delay(80);
}
