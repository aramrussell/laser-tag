// Shot frame (plan §5): team 2 bits | player 3 | weapon 3 | CRC-4 = 12 bits, sent MSB first.
// Checksum: CRC-4/ITU (poly x^4+x+1, init 0) over the 8 data bits. It catches every single-
// and double-bit error and every burst up to 4 bits in a 12-bit frame; a plain nibble sum or
// XOR misses some double-bit errors. Team code 3 is invalid and rejected.
#pragma once
#include <stddef.h>
#include <stdint.h>

struct Shot {
  uint8_t team, player, weapon;
  bool operator==(const Shot& o) const { return team == o.team && player == o.player && weapon == o.weapon; }
};

namespace frame {
constexpr uint8_t kBits = 12;
uint8_t crc4(uint8_t data);
uint16_t encode(const Shot& s);
bool decode(uint16_t bits, Shot* out);  // false: bad checksum, team 3 or unknown weapon

// Pulse-width line code, so timing is testable off the board.
struct Pulse { uint16_t markUs, spaceUs; };
constexpr size_t kPulses = 1 + kBits;     // header + bits
void toPulses(uint16_t bits, Pulse out[kPulses]);
// Marks/spaces as measured by the receiver. False if the header or any bit is out of tolerance.
bool fromPulses(const Pulse* in, size_t n, uint16_t* bits);
}  // namespace frame
