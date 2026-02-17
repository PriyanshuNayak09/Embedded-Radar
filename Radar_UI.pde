import processing.serial.*;
Serial myPort;
String data = "";
String angle = "";
String distance = "";
int iAngle, iDistance;
PFont font;
boolean targetLocked = false;

// Track detection timing
long lastDetectionTime = 0;
long lockTimeout = 1500; // auto-unlock after 1.5 seconds of inactivity

// Store detected objects for persistence with fading
class Detection {
  int angle, dist;
  boolean locked;       // true while radar is locked
  long fadeTimestamp;   // when fading starts, 0 if visible

  Detection(int a, int d, boolean lockState) {
    angle = a;
    dist = d;
    locked = lockState;
    fadeTimestamp = 0;
  }
}

ArrayList<Detection> detections = new ArrayList<Detection>();

void setup() {
  size(1200, 700);
  smooth();
  font = createFont("Arial", 16, true);

  try {
    myPort = new Serial(this, "COM7", 115200);  // Change COM port as needed
    myPort.bufferUntil('.');
    println("Serial connection established on COM7");
  } catch(Exception e) {
    println("Failed to connect to COM7 : " + e.getMessage());
    println("Available ports:");
    printArray(Serial.list());
  }
}

void draw() {
  background(0);

  // --- AUTO FADE & UNLOCK LOGIC ---
  if (millis() - lastDetectionTime > lockTimeout) {
    if (targetLocked) {
      println(">> AUTO Target Lost due to inactivity");
      targetLocked = false;
    }
    for (Detection d : detections) {
      if (d.fadeTimestamp == 0) d.fadeTimestamp = millis();
    }
  }

  drawRadar();
  drawScale();
  drawDetections();
  drawSweepLine();
  drawInfoPanel();
  drawDebugInfo();
}

// ------------------- Serial Parsing -------------------
void serialEvent(Serial myPort) {
  try {
    data = myPort.readStringUntil('.');
    if (data != null) data = data.trim();

    // Handle target lock/unlock messages
    if (data.contains("Target Locked")) {
      targetLocked = true;
      println(">> TARGET LOCKED");
      return;
    }

    if (data.contains("Target Lost")) {
      targetLocked = false;
      // Start fading all current detections
      for (Detection d : detections) {
        d.locked = false;
        if (d.fadeTimestamp == 0) d.fadeTimestamp = millis();
      }
      println(">> TARGET LOST - fading blips");
      return;
    }

    // Parse angle,distance data
    if (data.contains(",")) {
      int idx = data.indexOf(",");
      if (idx > 0 && idx < data.length()-1) {
        angle = data.substring(0, idx).trim();
        distance = data.substring(idx+1).trim();
        iAngle = int(angle);
        iDistance = int(distance);

        if (iDistance >= 2 && iDistance <= 40) {
          lastDetectionTime = millis(); // refresh timestamp when valid detection received
          boolean found = false;
          // Check if blip already exists for this angle
          for (Detection d : detections) {
            if (abs(d.angle - iAngle) <= 5) { // within 5 degrees
              d.dist = iDistance;
              d.locked = targetLocked;
              d.fadeTimestamp = 0; // reset fading
              found = true;
              break;
            }
          }
          if (!found) {
            detections.add(new Detection(iAngle, iDistance, targetLocked));
          }
        }
      }
    }
  } catch(Exception e) {
    println("Serial parsing error: " + e.getMessage());
  }
}

// ------------------- Helper Functions -------------------
void removeOldDetectionsAtAngle(int targetAngle, int tolerance) {
  for (int i = detections.size()-1; i >= 0; i--) {
    Detection d = detections.get(i);
    int angleDiff = abs(d.angle - targetAngle);
    if (angleDiff <= tolerance || angleDiff >= (180 - tolerance)) {
      detections.remove(i);
    }
  }
}

void drawRadar() {
  pushMatrix();
  translate(width/2, height - height*0.07);
  stroke(0, 255, 0);
  strokeWeight(2);
  noFill();

  float maxRadius = (width - width*0.0625) / 2;
  for (int i = 1; i <= 4; i++) {
    float radius = map(i * 10, 0, 40, 0, maxRadius);
    arc(0, 0, radius * 2, radius * 2, PI, TWO_PI);
  }

  line(-maxRadius, 0, maxRadius, 0); // center line

  for (int a = 30; a <= 150; a += 30) {
    float x = maxRadius * cos(radians(a));
    float y = -maxRadius * sin(radians(a));
    line(0, 0, x, y);
  }
  popMatrix();
}

void drawScale() {
  fill(0, 255, 0);
  textFont(font);
  textSize(18);

  float centerX = width/2;
  float centerY = height - height*0.07;
  float maxRadius = (width - width*0.0625) / 2;

  for (int i = 1; i <= 4; i++) {
    float radius = map(i * 10, 0, 40, 0, maxRadius);
    text((i * 10) + "cm", centerX + radius - 15, centerY + 25);
  }
}

void drawDetections() {
  pushMatrix();
  translate(width/2, height - height*0.07);
  float maxRadius = (width - width*0.0625) / 2;

  for (int i = detections.size()-1; i >= 0; i--) {
    Detection d = detections.get(i);
    float pixDist = map(d.dist, 0, 40, 0, maxRadius);
    float angleRad = radians(d.angle);
    float x = pixDist * cos(angleRad);
    float y = -pixDist * sin(angleRad);

    float alpha = 255;
    if (!d.locked && d.fadeTimestamp > 0) {
      float elapsed = millis() - d.fadeTimestamp;
      if (elapsed >= 1000) {
        detections.remove(i);
        continue;
      }
      alpha = map(elapsed, 0, 1000, 255, 0);
    }

    drawBlip(x, y, d.dist, alpha);
  }
  popMatrix();
}

void drawBlip(float x, float y, int dist, float alpha) {
  fill(255, 0, 0, alpha*0.3);
  noStroke();
  ellipse(x, y, 25, 25);

  fill(255, 0, 0, alpha);
  ellipse(x, y, 15, 15);

  fill(255, 100, 100, alpha);
  ellipse(x, y, 8, 8);

  fill(255, 255, 0, alpha);
  textSize(12);
  text(dist + "cm", x + 15, y - 10);
}

void drawSweepLine() {
  pushMatrix();
  translate(width/2, height - height*0.07);
  float maxRadius = (width - width*0.0625) / 2;

  for (int i = 0; i < 3; i++) {
    stroke(0, 255, 0, 255 - i*80);
    strokeWeight(3 - i);
    float angleOffset = i * 2;

    float x = maxRadius * cos(radians(iAngle + angleOffset));
    float y = -maxRadius * sin(radians(iAngle + angleOffset));
    line(0, 0, x, y);

    x = maxRadius * cos(radians(iAngle - angleOffset));
    y = -maxRadius * sin(radians(iAngle - angleOffset));
    line(0, 0, x, y);
  }
  popMatrix();
}

void drawInfoPanel() {
  fill(0, 150);
  rect(0, height-80, width, 80);

  fill(0, 255, 0);
  textFont(font);
  textSize(20);
  text("Current Angle: " + iAngle + "°", 50, height-45);

  if (iDistance >= 2 && iDistance <= 40) {
    text("Current Distance: " + iDistance + " cm", 300, height-45);
  } else if (iDistance > 40) {
    text("Distance: > 40cm (Out of range)", 300, height-45);
  } else {
    text("Distance: No object detected", 300, height-45);
  }

  text("Active Detections: " + detections.size(), 650, height-45);
  text("Scan Range: 2-40 cm", 50, height-15);

  if (targetLocked) {
    fill(255, 0, 0);
    text("TARGET LOCKED", 950, height-45);
  }
}

void drawDebugInfo() {
  fill(0, 100);
  rect(width-250, 10, 240, 100);

  fill(255, 255, 0);
  textSize(14);
  text("Debug Info:", width-240, 30);
  text("Raw Data: " + data, width-240, 50);
  text("Parsed Angle: " + angle, width-240, 70);
  text("Parsed Distance: " + distance, width-240, 90);

  fill(255);
  textSize(12);
  text("Press 'c' to clear detections", 20, 30);
  text("Press 'd' to toggle debug", 20, 50);
}

void keyPressed() {
  if (key == 'c' || key == 'C') {
    detections.clear();
    println("Detections cleared");
  }
}
