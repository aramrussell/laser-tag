// Test mode (plan §7): serial commands in, one JSON line per event out. Pure, so the bench
// script's protocol is unit-tested. Commands, one per line:
//   down|up|tap <trigger|shield|reload|mode|laser>   same path as the real buttons
//   hit <team> <player> <weapon>                     a decoded shot, as if received
//   raw <12-bit frame>                               undecoded frame (decimal or 0x..), tests the decoder
//   battery <pack mV>                                feed the low-battery check
//   testmode <0|1>, player <0-7>, status             saved settings and a state dump
#pragma once
#include <stddef.h>
#include <stdint.h>

#include "game.h"

namespace testmode {

struct Command {
  enum Kind : uint8_t { Invalid, Down, Up, Tap, Hit, Raw, Battery, TestMode, Player, Status } kind;
  Button button;
  Shot shot;
  uint32_t value;
};

Command parse(const char* line);
// Runs the commands that only touch the game (Down, Up, Tap, Hit, Battery). Returns false otherwise.
bool apply(const Command& c, Game& g, uint32_t now);
// One JSON line (no newline) for an event, or the state dump when e is null. Returns its length.
int format(char* buf, size_t size, const char* ev, const Event* e, const Game& g, uint32_t now);

}  // namespace testmode
