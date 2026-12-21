// Wires the pure Game to the hardware. Buttons and serial test commands both end in Game::button().
#include <Arduino.h>
#include <Preferences.h>

#include "hw/hw.h"
#include "testmode.h"

namespace {
constexpr uint32_t kBatteryEveryMs = 100, kLightsEveryMs = 20;

Preferences prefs;  // namespace "lasertag": test (bool), player (0–7), trig_nc (bool)
bool testMode = false;
char line[64];
size_t lineLen = 0;

void print(const char* ev, const Event* e, const Game& g) {
  char buf[384];
  testmode::format(buf, sizeof buf, ev, e, g, millis());
  Serial.println(buf);
}

struct Outputs : EventSink {
  void onEvent(const Event& e, const Game& g) override {
    if (e.type == Ev::Shot) ir::send(e.shot, cfg::kWeapons[e.shot.weapon].emitter);
    sound::play(feedback::soundFor(e.type));
    if (testMode) print(evName(e.type), &e, g);  // the one check per event
  }
} outputs;

Game game(&outputs);

void setTestMode(bool on) {
  testMode = on;
  prefs.putBool("test", on);
}

// Test mode off: everything but "testmode 1" is ignored.
void runLine(const char* text) {
  testmode::Command c = testmode::parse(text);
  uint32_t now = millis();
  if (c.kind == testmode::Command::TestMode) return setTestMode(c.value != 0);
  if (!testMode) return;
  if (testmode::apply(c, game, now)) return;
  Shot s;
  switch (c.kind) {
    case testmode::Command::Raw:
      if (frame::decode(uint16_t(c.value), &s)) game.hit(s, now);
      else print("bad_frame", nullptr, game);
      break;
    case testmode::Command::Player:
      prefs.putUChar("player", c.value & 7);
      game.begin(now, c.value & 7, game.team());
      break;
    case testmode::Command::Status:
      print("status", nullptr, game);
      break;
    default:
      print("bad_command", nullptr, game);
  }
}

void readSerial() {
  while (Serial.available()) {
    char ch = Serial.read();
    if (ch == '\n' || ch == '\r') {
      line[lineLen] = 0;
      if (lineLen) runLine(line);
      lineLen = 0;
    } else if (lineLen < sizeof line - 1) {
      line[lineLen++] = ch;
    }
  }
}
}  // namespace

void setup() {
  laser::begin();  // first: the laser pin must never float high
  Serial.begin(115200);
  prefs.begin("lasertag");
  testMode = prefs.getBool("test", false);
  inputs::begin(prefs.getBool("trig_nc", false));
  if (inputs::held(Button::Reload)) setTestMode(!testMode);  // power-on combination: hold Reload
  ir::begin();
  lights::begin();
  sound::begin();
  battery::begin();
  game.begin(millis(), prefs.getUChar("player", 0));
}

void loop() {
  static uint32_t lastBattery = 0, lastLights = 0, bad = 0;
  uint32_t now = millis();

  Button b;
  bool down;
  while (inputs::poll(now, &b, &down)) game.button(b, down, now);
  readSerial();

  Shot s;
  uint32_t badBefore = bad;
  while (ir::receive(&s, &bad)) game.hit(s, now);
  if (bad != badBefore && testMode) print("bad_frame", nullptr, game);

  if (now - lastBattery >= kBatteryEveryMs) {
    lastBattery = now;
    game.battery(battery::packMv(), now);
  }
  game.update(now);
  laser::set(game.laserOn());

  if (now - lastLights >= kLightsEveryMs) {
    lastLights = now;
    Rgb leds[cfg::kLedCount];
    feedback::render(game, now, leds);
    lights::show(leds);
  }
}
