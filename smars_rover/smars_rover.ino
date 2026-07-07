/*
 * SMARS RC Rover - ESP32-C3 SuperMini
 * 基于 Hackster: https://www.hackster.io/peperusnak/smars-rc-rover-esp32-360-degree-servo-99895b
 *
 * 硬件:
 *   - ESP32-C3 SuperMini + 扩展板
 *   - 2x 360° 连续旋转舵机 (左 GPIO7, 右 GPIO9)
 *   - 18650 1S 充电盾 5V 供电 + 1000uF 电容
 *
 * 控制方式:
 *   1. WiFi: 连接热点 SMARS-Rover, 密码 rover1234, 浏览器打开 http://192.168.4.1
 *   2. BLE:  手机蓝牙搜索 "SMARS-Rover", 用 nRF Connect 等 App 写入驱动特征值
 *
 * 注意: 上传代码时不要同时接电池和 USB!
 */

#include <WiFi.h>
#include <WebServer.h>
#include <ESP32Servo.h>
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>
#include <BLE2902.h>

// ── WiFi 热点 ──────────────────────────────────────────────
const char *AP_SSID     = "SMARS-Rover";
const char *AP_PASSWORD = "rover1234";

// ── 舵机引脚 (ESP32-C3 SuperMini) ───────────────────────────
#define SERVO_LEFT_PIN  7
#define SERVO_RIGHT_PIN 9

// 360° 舵机停止脉宽 (微秒). 慢转微调: 正转→减小, 反转→增大
int stopUsLeft  = 1500;
int stopUsRight = 1500;
#define DRIVE_US_RANGE 400
#define DEADZONE       0.08f

// 无指令超时自动停车 (毫秒)
#define COMMAND_TIMEOUT_MS 800
#define STOP_HOLD_MS       30

// ── BLE UUID ────────────────────────────────────────────────
#define BLE_DEVICE_NAME "SMARS-Rover"
#define SERVICE_UUID        "4fafc201-1fb5-459e-8fcc-c5c9c331914b"
#define CHAR_DRIVE_UUID     "beb5483e-36e1-4688-b7f5-ea07361b26a8"
#define CHAR_STATUS_UUID    "beb5483e-36e1-4688-b7f5-ea07361b26a9"

WebServer server(80);
Servo servoLeft, servoRight;

float driveLeft  = 0.0f;
float driveRight = 0.0f;
unsigned long lastCommandMs = 0;
unsigned long lastHoldMs = 0;
bool bleClientConnected = false;
bool servosReady = false;

BLEServer *bleServer = nullptr;
BLECharacteristic *statusChar = nullptr;

const char B64[] =
"PCFET0NUWVBFIGh0bWw+PGh0bWw+PGhlYWQ+PG1ldGEgbmFtZT0ndmlld3BvcnQnIGNvbnRlbnQ9"
"J3dpZHRoPWRldmljZS13aWR0aCxpbml0aWFsLXNjYWxlPTEsdXNlci1zY2FsYWJsZT1ubyc+PHRp"
"dGxlPlNNQVJTPC90aXRsZT48c3R5bGU+Kntib3gtc2l6aW5nOmJvcmRlci1ib3g7bWFyZ2luOjA7"
"cGFkZGluZzowfWJvZHl7YmFja2dyb3VuZDojMTExO2NvbG9yOiNmZmY7Zm9udC1mYW1pbHk6c2Fu"
"cy1zZXJpZjtkaXNwbGF5OmZsZXg7ZmxleC1kaXJlY3Rpb246cm93O2FsaWduLWl0ZW1zOmNlbnRl"
"cjtqdXN0aWZ5LWNvbnRlbnQ6Y2VudGVyO2hlaWdodDoxMDB2aDtnYXA6MzBweDtvdmVyZmxvdzpo"
"aWRkZW47dXNlci1zZWxlY3Q6bm9uZX1oMntwb3NpdGlvbjphYnNvbHV0ZTt0b3A6MTJweDtsZWZ0"
"OjUwJTt0cmFuc2Zvcm06dHJhbnNsYXRlWCgtNTAlKTtmb250LXNpemU6MTVweDtsZXR0ZXItc3Bh"
"Y2luZzoycHg7Y29sb3I6IzRhZjt0ZXh0LXRyYW5zZm9ybTp1cHBlcmNhc2V9I2N0cmx7ZGlzcGxh"
"eTpmbGV4O2dhcDo2MHB4fS5wYWR7cG9zaXRpb246cmVsYXRpdmU7d2lkdGg6MTEwcHg7aGVpZ2h0"
"OjIwMHB4O2JhY2tncm91bmQ6IzIyMjtib3JkZXItcmFkaXVzOjU1cHg7Ym9yZGVyOjJweCBzb2xp"
"ZCAjNDQ0O3RvdWNoLWFjdGlvbjpub25lfS50aHVtYntwb3NpdGlvbjphYnNvbHV0ZTt3aWR0aDo1"
"MnB4O2hlaWdodDo1MnB4O2JvcmRlci1yYWRpdXM6NTAlO2JhY2tncm91bmQ6IzRhZjtsZWZ0OjI5"
"cHg7cG9pbnRlci1ldmVudHM6bm9uZX0ubGJse3RleHQtYWxpZ246Y2VudGVyO2ZvbnQtc2l6ZTox"
"MXB4O2NvbG9yOiM1NTU7bWFyZ2luLXRvcDo1cHg7bGV0dGVyLXNwYWNpbmc6MXB4fTwvc3R5bGU+"
"PC9oZWFkPjxib2R5PjxoMj5TTUFSUzwvaDI+PGRpdiBpZD0nY3RybCc+PGRpdj48ZGl2IGNsYXNz"
"PSdwYWQnIGlkPSdwTCc+PGRpdiBjbGFzcz0ndGh1bWInIGlkPSd0TCc+PC9kaXY+PC9kaXY+PGRp"
"diBjbGFzcz0nbGJsJz5MRUZUPC9kaXY+PC9kaXY+PGRpdj48ZGl2IGNsYXNzPSdwYWQnIGlkPSdw"
"Uic+PGRpdiBjbGFzcz0ndGh1bWInIGlkPSd0Uic+PC9kaXY+PC9kaXY+PGRpdiBjbGFzcz0nbGJs"
"Jz5SSUdIVDwvZGl2PjwvZGl2PjwvZGl2PjxzY3JpcHQ+dmFyIFBBRF9IPTIwMCxUUj0yNixUUkFD"
"Sz0xNDgsdGlkPXtMOm51bGwsUjpudWxsfSx2YWw9e0w6MCxSOjB9LHBMLHBSO2Z1bmN0aW9uIGlu"
"aXQoKXtwTD1kb2N1bWVudC5nZXRFbGVtZW50QnlJZCgncEwnKTtwUj1kb2N1bWVudC5nZXRFbGVt"
"ZW50QnlJZCgncFInKTtzZXRUaHVtYignTCcsMCk7c2V0VGh1bWIoJ1InLDApO3NldEludGVydmFs"
"KHNlbmQsODApO31mdW5jdGlvbiBzZXRUaHVtYihzLHYpe3ZhciB0aD1kb2N1bWVudC5nZXRFbGVt"
"ZW50QnlJZCgndCcrcyk7dGguc3R5bGUudG9wPSgoUEFEX0gvMiktdiooVFJBQ0svMiktVFIpKydw"
"eCc7dGguc3R5bGUuYmFja2dyb3VuZD1NYXRoLmFicyh2KTwwLjA1PycjNGFmJzonI2ZhNCc7dmFs"
"W3NdPXY7fWZ1bmN0aW9uIHNlbmQoKXt2YXIgeD1uZXcgWE1MSHR0cFJlcXVlc3QoKTt4Lm9wZW4o"
"J0dFVCcsJy9kcml2ZT9sPScrdmFsLkwudG9GaXhlZCgyKSsnJnI9Jyt2YWwuUi50b0ZpeGVkKDIp"
"LHRydWUpO3guc2VuZCgpO31mdW5jdGlvbiBjYWxjVih5LGlkKXt2YXIgcj1kb2N1bWVudC5nZXRF"
"bGVtZW50QnlJZChpZCkuZ2V0Qm91bmRpbmdDbGllbnRSZWN0KCk7dmFyIGR5PXktKHIudG9wK1BB"
"RF9ILzIpO3ZhciBtPVRSQUNLLzI7ZHk9TWF0aC5tYXgoLW0sTWF0aC5taW4obSxkeSkpO3JldHVy"
"biAtZHkvbTt9ZG9jdW1lbnQuYWRkRXZlbnRMaXN0ZW5lcigndG91Y2hzdGFydCcsZnVuY3Rpb24o"
"ZSl7ZS5wcmV2ZW50RGVmYXVsdCgpO2Zvcih2YXIgaT0wO2k8ZS5jaGFuZ2VkVG91Y2hlcy5sZW5n"
"dGg7aSsrKXt2YXIgdD1lLmNoYW5nZWRUb3VjaGVzW2ldO2lmKHBMLmNvbnRhaW5zKHQudGFyZ2V0"
"KSl0aWQuTD10LmlkZW50aWZpZXI7ZWxzZSBpZihwUi5jb250YWlucyh0LnRhcmdldCkpdGlkLlI9"
"dC5pZGVudGlmaWVyO319LHtwYXNzaXZlOmZhbHNlfSk7ZG9jdW1lbnQuYWRkRXZlbnRMaXN0ZW5l"
"cigndG91Y2htb3ZlJyxmdW5jdGlvbihlKXtlLnByZXZlbnREZWZhdWx0KCk7Zm9yKHZhciBpPTA7"
"aTxlLnRvdWNoZXMubGVuZ3RoO2krKyl7dmFyIHQ9ZS50b3VjaGVzW2ldO2lmKHQuaWRlbnRpZmll"
"cj09PXRpZC5MKXNldFRodW1iKCdMJyxjYWxjVih0LmNsaWVudFksJ3BMJykpO2Vsc2UgaWYodC5p"
"ZGVudGlmaWVyPT09dGlkLlIpc2V0VGh1bWIoJ1InLGNhbGNWKHQuY2xpZW50WSwncFInKSk7fX0s"
"e3Bhc3NpdmU6ZmFsc2V9KTtkb2N1bWVudC5hZGRFdmVudExpc3RlbmVyKCd0b3VjaGVuZCcsZnVu"
"Y3Rpb24oZSl7Zm9yKHZhciBpPTA7aTxlLmNoYW5nZWRUb3VjaGVzLmxlbmd0aDtpKyspe3ZhciB0"
"PWUuY2hhbmdlZFRvdWNoZXNbaV07aWYodC5pZGVudGlmaWVyPT09dGlkLkwpe3RpZC5MPW51bGw7"
"c2V0VGh1bWIoJ0wnLDApO31lbHNlIGlmKHQuaWRlbnRpZmllcj09PXRpZC5SKXt0aWQuUj1udWxs"
"O3NldFRodW1iKCdSJywwKTt9fX0pO2luaXQoKTs8L3NjcmlwdD48L2JvZHk+PC9odG1sPg==";

String decodeB64(const char *src) {
  const char *b64c = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
  String out = "";
  int val = 0, valb = -8;
  for (const char *p = src; *p; p++) {
    const char *pos = strchr(b64c, *p);
    if (!pos) continue;
    val = (val << 6) + (pos - b64c);
    valb += 6;
    if (valb >= 0) {
      out += (char)((val >> valb) & 0xFF);
      valb -= 8;
    }
  }
  return out;
}

static void holdStop() {
  if (!servosReady) return;
  servoLeft.writeMicroseconds(stopUsLeft);
  servoRight.writeMicroseconds(stopUsRight);
}

void applyDrive(float left, float right) {
  left  = constrain(left,  -1.0f, 1.0f);
  right = constrain(right, -1.0f, 1.0f);
  driveLeft  = left;
  driveRight = right;
  lastCommandMs = millis();
}

void setLeft(float v) {
  if (fabs(v) < DEADZONE) {
    servoLeft.writeMicroseconds(stopUsLeft);
    return;
  }
  servoLeft.writeMicroseconds(stopUsLeft - (int)(v * DRIVE_US_RANGE));
}

void setRight(float v) {
  if (fabs(v) < DEADZONE) {
    servoRight.writeMicroseconds(stopUsRight);
    return;
  }
  servoRight.writeMicroseconds(stopUsRight + (int)(v * DRIVE_US_RANGE));
}

void stopAll() {
  driveLeft  = 0.0f;
  driveRight = 0.0f;
  holdStop();
  lastHoldMs = millis();
}

void updateMotors() {
  unsigned long now = millis();

  if (driveLeft != 0.0f || driveRight != 0.0f) {
    if (now - lastCommandMs > COMMAND_TIMEOUT_MS) {
      stopAll();
      return;
    }
    setLeft(driveLeft);
    setRight(driveRight);
    return;
  }

  if (now - lastHoldMs >= STOP_HOLD_MS) {
    holdStop();
    lastHoldMs = now;
  }
}

void notifyBleStatus() {
  if (!statusChar || !bleClientConnected) return;
  char buf[32];
  snprintf(buf, sizeof(buf), "L:%.2f,R:%.2f", driveLeft, driveRight);
  statusChar->setValue(buf);
  statusChar->notify();
}

class DriveCallbacks : public BLECharacteristicCallbacks {
  void onWrite(BLECharacteristic *pChar) override {
    String value = pChar->getValue().c_str();
    value.trim();
    if (value.length() == 0) return;

    int comma = value.indexOf(',');
    if (comma > 0) {
      float l = value.substring(0, comma).toFloat();
      float r = value.substring(comma + 1).toFloat();
      applyDrive(l, r);
      notifyBleStatus();
      Serial.printf("BLE drive: L=%.2f R=%.2f\n", l, r);
    }
  }
};

class ServerCallbacks : public BLEServerCallbacks {
  void onConnect(BLEServer *pServer) override {
    bleClientConnected = true;
    Serial.println("BLE 已连接");
    pServer->getAdvertising()->stop();
  }

  void onDisconnect(BLEServer *pServer) override {
    bleClientConnected = false;
    stopAll();
    Serial.println("BLE 已断开, 停车");
    pServer->getAdvertising()->start();
  }
};

void setupServos() {
  pinMode(SERVO_LEFT_PIN, OUTPUT);
  pinMode(SERVO_RIGHT_PIN, OUTPUT);
  digitalWrite(SERVO_LEFT_PIN, LOW);
  digitalWrite(SERVO_RIGHT_PIN, LOW);

  ESP32PWM::allocateTimer(0);
  ESP32PWM::allocateTimer(1);
  ESP32PWM::allocateTimer(2);
  ESP32PWM::allocateTimer(3);

  servoLeft.setPeriodHertz(50);
  servoRight.setPeriodHertz(50);
  servoLeft.attach(SERVO_LEFT_PIN, 1000, 2000);
  servoRight.attach(SERVO_RIGHT_PIN, 1000, 2000);
  servosReady = true;

  for (int i = 0; i < 15; i++) {
    holdStop();
    delay(20);
  }
  lastHoldMs = millis();
}

void setupWiFi() {
  WiFi.mode(WIFI_AP);
  WiFi.softAP(AP_SSID, AP_PASSWORD);
  Serial.print("WiFi AP: ");
  Serial.println(AP_SSID);
  Serial.print("IP: ");
  Serial.println(WiFi.softAPIP());
}

void setupWebServer() {
  String page = decodeB64(B64);

  server.on("/", [page]() {
    server.send(200, "text/html", page);
  });

  server.on("/drive", []() {
    float l = server.hasArg("l") ? server.arg("l").toFloat() : 0.0f;
    float r = server.hasArg("r") ? server.arg("r").toFloat() : 0.0f;
    applyDrive(l, r);
    server.send(200, "text/plain", "ok");
  });

  server.on("/stop", []() {
    stopAll();
    server.send(200, "text/plain", "stopped");
  });

  server.on("/info", []() {
    String info = "{\"wifi\":\"" + String(AP_SSID) + "\",";
    info += "\"ip\":\"192.168.4.1\",";
    info += "\"ble\":\"" + String(BLE_DEVICE_NAME) + "\",";
    info += "\"left_pin\":" + String(SERVO_LEFT_PIN) + ",";
    info += "\"right_pin\":" + String(SERVO_RIGHT_PIN) + "}";
    server.send(200, "application/json", info);
  });

  server.on("/trim", []() {
    if (server.hasArg("l")) {
      int v = server.arg("l").toInt();
      if (v >= 1300 && v <= 1700) stopUsLeft = v;
    }
    if (server.hasArg("r")) {
      int v = server.arg("r").toInt();
      if (v >= 1300 && v <= 1700) stopUsRight = v;
    }
    stopAll();
    server.send(200, "text/plain",
      "左=" + String(stopUsLeft) + "us 右=" + String(stopUsRight) +
      "us\n例: /trim?l=1480&r=1520");
  });

  server.begin();
  Serial.println("Web: http://192.168.4.1");
}

void setupBLE() {
  BLEDevice::init(BLE_DEVICE_NAME);
  bleServer = BLEDevice::createServer();
  bleServer->setCallbacks(new ServerCallbacks());

  BLEService *service = bleServer->createService(SERVICE_UUID);

  BLECharacteristic *driveChar = service->createCharacteristic(
      CHAR_DRIVE_UUID,
      BLECharacteristic::PROPERTY_WRITE | BLECharacteristic::PROPERTY_WRITE_NR);
  driveChar->setCallbacks(new DriveCallbacks());

  statusChar = service->createCharacteristic(
      CHAR_STATUS_UUID,
      BLECharacteristic::PROPERTY_READ | BLECharacteristic::PROPERTY_NOTIFY);
  statusChar->addDescriptor(new BLE2902());
  statusChar->setValue("L:0.00,R:0.00");

  service->start();

  BLEAdvertising *advertising = BLEDevice::getAdvertising();
  advertising->addServiceUUID(SERVICE_UUID);
  advertising->setScanResponse(true);
  advertising->start();

  Serial.println("BLE: SMARS-Rover (低功耗蓝牙)");
}

void setup() {
  setupServos();

  Serial.begin(115200);
  delay(100);
  Serial.println();
  Serial.println("=== SMARS Rover ESP32-C3 ===");
  Serial.printf("左舵机 GPIO%d | 右舵机 GPIO%d\n", SERVO_LEFT_PIN, SERVO_RIGHT_PIN);
  Serial.printf("停止脉宽: 左=%dus 右=%dus\n", stopUsLeft, stopUsRight);

  setupWiFi();
  setupWebServer();
  setupBLE();

  Serial.println("就绪! 慢转请访问 /trim?l=1480&r=1520 微调");
}

void loop() {
  server.handleClient();
  updateMotors();
  delay(2);
}
