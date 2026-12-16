#include "StaPolicy.h"

namespace {
bool due(uint32_t now, uint32_t at) { return int32_t(now - at) >= 0; }
}  // namespace

void StaPolicy::probeResult(bool found) {
  probing_ = false;
  fast_ = found;
}

StaPolicy::Do StaPolicy::tick(uint32_t now, bool configured, bool connected, uint8_t channelNow, bool busy) {
  configured_ = configured;
  connected_ = connected;
  if (!configured) {
    windowed_ = attempting_ = probing_ = fast_ = lostKnown_ = false;
    return Do::Nothing;
  }
  if (connected) {
    knownCh_ = channelNow;
    lostKnown_ = attempting_ = probing_ = fast_ = false;
    if (windowed_) {
      windowed_ = false;
      return Do::Restore;
    }
    return Do::Nothing;
  }
  if (!windowed_) {  // aún reconecta solo
    if (!lostKnown_) {
      lostKnown_ = true;
      lostSinceMs_ = now;
    }
    if (now - lostSinceMs_ < c_.lostAfterMs) return Do::Nothing;
    windowed_ = true;
    nextProbeMs_ = now + c_.probeEveryMs;
    nextFullMs_ = now + c_.fullEveryMs;
    return Do::Disconnect;
  }
  if (attempting_) {
    if (!due(now, untilMs_)) return Do::Nothing;
    attempting_ = false;
    return Do::Disconnect;
  }
  if (probing_) {
    if (due(now, untilMs_)) probing_ = false;  // el escaneo no respondió: se da por no encontrado
    return Do::Nothing;
  }
  if (fast_) {
    fast_ = false;
    attempting_ = true;
    untilMs_ = now + c_.windowMs;
    return Do::ConnectFast;
  }
  if (busy) return Do::Nothing;
  if (knownCh_ && due(now, nextProbeMs_)) {
    nextProbeMs_ = now + c_.probeEveryMs;
    probing_ = true;
    untilMs_ = now + c_.probeMaxMs;
    return Do::ProbeChannel;
  }
  if (due(now, nextFullMs_)) {
    nextFullMs_ = now + c_.fullEveryMs;
    attempting_ = true;
    untilMs_ = now + c_.windowMs;
    return Do::Connect;
  }
  return Do::Nothing;
}
