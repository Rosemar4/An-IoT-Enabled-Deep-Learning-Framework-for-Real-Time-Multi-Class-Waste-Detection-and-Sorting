#include <Servo.h>
Servo sorter;

void setup() {
  sorter.attach(9);
  Serial.begin(9600);
  Serial.println("Sorter ready...");
}

void loop() {
  if (Serial.available() > 0) {
    char item = Serial.read();
    Serial.print("Received: ");
    Serial.println(item);

    //if (item == 'C') {
      //sorter.write(0);
      //Serial.println(" -> Moving to 0° (Can)");
    } 
    else if (item == 'N') {
      sorter.write(90);
      Serial.println(" -> Moving to 90° (Nylon)");
    } 
    else if (item == 'B') {
      sorter.write(180);
      Serial.println(" -> Moving to 180° (Plastic)");
    }

    delay(500);
  }
}
