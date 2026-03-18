#include <WiFi.h>
#include "esp_wifi.h"
#include <HardwareSerial.h>

// ---------------- SIM800 ----------------
HardwareSerial sim800(2);
#define SIM_TX 17
#define SIM_RX 16

// ---------------- MQTT CONFIG ----------------
String broker = "broker.hivemq.com";
int port = 1883;
String topic  = "paxcounter/data";

// ---------------- DEVICE FILTER ----------------
unsigned long lastSendTime = 0;
#define SEND_INTERVAL 200   // ms (limit spam)

// ---------------- AT COMMAND ----------------
void sendAT(String cmd, int delayTime = 2000) {
  sim800.println(cmd);
  delay(delayTime);
  while (sim800.available()) {
    Serial.write(sim800.read());
  }
}

// ---------------- SIM800 INIT ----------------
void sim800_init() {
  sim800.begin(9600, SERIAL_8N1, SIM_RX, SIM_TX);
  delay(3000);

  sendAT("AT");
  sendAT("AT+CSQ");
  sendAT("AT+CREG?");

  // GPRS setup
  sendAT("AT+SAPBR=3,1,\"CONTYPE\",\"GPRS\"");
  sendAT("AT+SAPBR=3,1,\"APN\",\"airtelgprs.com\"");
  sendAT("AT+SAPBR=1,1");
  sendAT("AT+SAPBR=2,1");

  // TCP connection
  sendAT("AT+CIPSTART=\"TCP\",\"broker.hivemq.com\",\"1883\"", 5000);
}

// ---------------- MQTT CONNECT ----------------
void mqtt_connect() {

  String clientID = "ESP32_CLIENT";

  int len = 12 + clientID.length();

  sim800.write(0x10);
  sim800.write(len);

  sim800.write(0x00);
  sim800.write(0x04);
  sim800.print("MQTT");

  sim800.write(0x04);
  sim800.write(0x02);
  sim800.write(0x00);
  sim800.write(60);

  sim800.write(0x00);
  sim800.write(clientID.length());
  sim800.print(clientID);

  delay(3000);
}

// ---------------- MQTT PUBLISH ----------------
void mqtt_publish(String payload) {

  int len = payload.length() + topic.length() + 2;

  sim800.write(0x30);

  if (len < 128) {
    sim800.write(len);
  }

  sim800.write(0x00);
  sim800.write(topic.length());
  sim800.print(topic);

  sim800.print(payload);

  delay(100);
}

// ---------------- SNIFFER ----------------
void sniffer(void* buf, wifi_promiscuous_pkt_type_t type) {

  if (type != WIFI_PKT_MGMT) return;

  wifi_promiscuous_pkt_t *pkt = (wifi_promiscuous_pkt_t*)buf;

  int rssi = pkt->rx_ctrl.rssi;
  uint8_t *payload = pkt->payload;

  uint8_t *mac = payload + 10;

  // Limit sending rate
  if (millis() - lastSendTime < SEND_INTERVAL) return;
  lastSendTime = millis();

  // Convert MAC to string
  char macStr[18];
  sprintf(macStr, "%02X:%02X:%02X:%02X:%02X:%02X",
          mac[0], mac[1], mac[2],
          mac[3], mac[4], mac[5]);

  // Create JSON
  String json = "{";
  json += "\"mac\":\"" + String(macStr) + "\",";
  json += "\"rssi\":" + String(rssi);
  json += "}";

  // Debug
  Serial.println(json);

  // Send to MQTT
  mqtt_publish(json);
}

// ---------------- SETUP ----------------
void setup() {
  Serial.begin(115200);

  sim800_init();
  mqtt_connect();

  WiFi.mode(WIFI_MODE_NULL);
  esp_wifi_set_promiscuous(true);
  esp_wifi_set_promiscuous_rx_cb(sniffer);
}

// ---------------- LOOP ----------------
void loop() {
  delay(1000); // idle loop
}