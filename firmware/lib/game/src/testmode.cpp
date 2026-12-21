#include "testmode.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "feedback.h"

namespace testmode {

static const char* const kButtons[] = {"trigger", "shield", "reload", "mode", "laser"};

static bool number(const char*& p, uint32_t* v) {
  char* end;
  unsigned long n = strtoul(p, &end, 0);
  if (end == p) return false;
  p = end;
  *v = uint32_t(n);
  return true;
}

Command parse(const char* line) {
  static const struct { const char* word; Command::Kind kind; } kWords[] = {
      {"down", Command::Down}, {"up", Command::Up}, {"tap", Command::Tap}, {"hit", Command::Hit},
      {"raw", Command::Raw}, {"battery", Command::Battery}, {"testmode", Command::TestMode},
      {"player", Command::Player}, {"status", Command::Status}};
  Command c{Command::Invalid, Button::Trigger, {}, 0};
  char word[12] = {}, arg[12] = {};
  if (sscanf(line, "%11s %11s", word, arg) < 1) return c;
  const char* p = line + strspn(line, " \t") + strlen(word);

  Command::Kind kind = Command::Invalid;
  for (auto& w : kWords) if (!strcmp(word, w.word)) kind = w.kind;

  switch (kind) {
    case Command::Down: case Command::Up: case Command::Tap:
      for (int i = 0; i < int(Button::Count); ++i)
        if (!strcmp(arg, kButtons[i])) { c.button = Button(i); c.kind = kind; }
      break;
    case Command::Hit: {
      uint32_t t, pl, w;
      if (number(p, &t) && number(p, &pl) && number(p, &w) && t < 4 && pl < 8 && w < 8) {
        c.shot = {uint8_t(t), uint8_t(pl), uint8_t(w)};
        c.kind = kind;
      }
      break;
    }
    case Command::Raw: case Command::Battery: case Command::TestMode: case Command::Player:
      if (number(p, &c.value)) c.kind = kind;
      break;
    case Command::Status:
      c.kind = kind;
      break;
    default:
      break;
  }
  return c;
}

bool apply(const Command& c, Game& g, uint32_t now) {
  switch (c.kind) {
    case Command::Down: g.button(c.button, true, now); return true;
    case Command::Up: g.button(c.button, false, now); return true;
    case Command::Tap: g.button(c.button, true, now); g.button(c.button, false, now); return true;
    case Command::Hit: g.hit(c.shot, now); return true;
    case Command::Battery: g.battery(c.value, now); return true;
    default: return false;
  }
}

int format(char* buf, size_t size, const char* ev, const Event* e, const Game& g, uint32_t now) {
  int n = snprintf(buf, size,
                   "{\"ev\":\"%s\",\"t\":%lu,\"team\":%u,\"player\":%u,\"hp\":%ld,\"shield\":%ld,\"ammo\":%ld,"
                   "\"weapon\":\"%s\",\"out\":%d,\"reloading\":%d,\"shielded\":%d,\"laser\":%d,\"low_batt\":%d,"
                   "\"bars\":[%u,%u,%u]",
                   ev, (unsigned long)now, g.team(), g.player(), (long)g.health(), (long)g.shield(), (long)g.ammo(),
                   g.weapon().name, g.out(), g.reloading(), g.shieldActive(), g.laserOn(), g.lowBattery(),
                   feedback::barLit(g.health(), cfg::kMaxHealth), feedback::barLit(g.shield(), cfg::kMaxShield),
                   feedback::barLit(g.ammo(), cfg::kMagazine));
  if (e) {
    if (e->type == Ev::Shot || e->type == Ev::Hit || e->type == Ev::Ignored || e->type == Ev::Duplicate)
      n += snprintf(buf + n, n < int(size) ? size - n : 0, ",\"from\":[%u,%u,%u]", e->shot.team, e->shot.player,
                    e->shot.weapon);
    n += snprintf(buf + n, n < int(size) ? size - n : 0, ",\"sound\":\"%s\"",
                  feedback::soundName(feedback::soundFor(e->type)));
  }
  n += snprintf(buf + n, n < int(size) ? size - n : 0, "}");
  return n;
}

}  // namespace testmode
