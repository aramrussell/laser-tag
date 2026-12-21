// IR link on RMT (core 4.0 esp32-hal-rmt). TX: 56 kHz carrier on marks. RX: the TSOP demodulates
// and idles high; a mark is a low level. 1 MHz tick = 1 µs per tick.
#include <Arduino.h>

#include "../pins.h"
#include "hw.h"

namespace ir {
namespace {
constexpr uint32_t kTickHz = 1000000;
constexpr uint16_t kIdleUs = 3000;   // > any space: ends a frame
constexpr uint8_t kGlitchUs = 3;     // IDF filter max is ~3.2 µs (255 source-clock ticks, recalled); fromPulses rejects the rest
constexpr size_t kRxSymbols = 48;    // one RMT memory block on the S3
constexpr int kTx[] = {pins::kIrTxBeam, pins::kIrTxPrecision};
constexpr size_t kRxCount = sizeof(pins::kIrRx) / sizeof(pins::kIrRx[0]);

rmt_data_t txBuf[2][frame::kPulses];
rmt_data_t rxBuf[kRxCount][kRxSymbols];
size_t rxCount[kRxCount];

void arm(size_t i) {
  rxCount[i] = kRxSymbols;
  rmtReadAsync(pins::kIrRx[i], rxBuf[i], &rxCount[i]);
}
}  // namespace

void begin() {
  for (int pin : kTx) {
    rmtInit(pin, RMT_TX_MODE, RMT_MEM_NUM_BLOCKS_1, kTickHz);
    rmtSetCarrier(pin, true, true, cfg::kCarrierHz, cfg::kCarrierDuty);
    rmtSetEOT(pin, LOW);
  }
  for (size_t i = 0; i < kRxCount; ++i) {
    rmtInit(pins::kIrRx[i], RMT_RX_MODE, RMT_MEM_NUM_BLOCKS_1, kTickHz);
    rmtSetRxMinThreshold(pins::kIrRx[i], kGlitchUs);
    rmtSetRxMaxThreshold(pins::kIrRx[i], kIdleUs);
    arm(i);
  }
}

void send(const Shot& s, cfg::Emitter e) {
  frame::Pulse p[frame::kPulses];
  frame::toPulses(frame::encode(s), p);
  rmt_data_t* buf = txBuf[e];
  for (size_t i = 0; i < frame::kPulses; ++i) {
    buf[i].level0 = 1, buf[i].duration0 = p[i].markUs;
    buf[i].level1 = 0, buf[i].duration1 = p[i].spaceUs;
  }
  rmtWriteAsync(kTx[e], buf, frame::kPulses);
}

bool receive(Shot* s, uint32_t* bad) {
  for (size_t i = 0; i < kRxCount; ++i) {
    if (!rmtReceiveCompleted(pins::kIrRx[i])) continue;
    frame::Pulse p[kRxSymbols];
    size_t n = 0;
    for (size_t k = 0; k < rxCount[i] && n < kRxSymbols; ++k) {
      const rmt_data_t& d = rxBuf[i][k];
      if (d.level0 == 0) p[n++] = {uint16_t(d.duration0), uint16_t(d.duration1)};
    }
    arm(i);
    uint16_t bits;
    if (frame::fromPulses(p, n, &bits) && frame::decode(bits, s)) return true;
    ++*bad;
  }
  return false;
}

}  // namespace ir
