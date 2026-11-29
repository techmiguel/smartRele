#include "FwInfo.h"

#include <string.h>

namespace {
const char* const PREFIX[2] = {"LOADPILOT-FW:", "SMARTRELE-FW:"};
bool markerChar(uint8_t c) { return (c >= '0' && c <= '9') || (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || c == '.' || c == '-' || c == '_' || c == ':'; }
}  // namespace

void FwInfo::init(Pattern& p, const char* text) {
  p.text = text;
  p.len = uint8_t(strlen(text));
  p.state = 0;
  p.fail[0] = 0;  // tabla de fallos de KMP: no se pierde una marca que empieza dentro de un intento fallido
  for (uint8_t i = 1, k = 0; i < p.len; i++) {
    while (k && text[i] != text[k]) k = p.fail[k - 1];
    if (text[i] == text[k]) k++;
    p.fail[i] = k;
  }
}

void FwInfo::reset() {
  init(pat_[0], PREFIX[0]);
  init(pat_[1], PREFIX[1]);
  capturing_ = -1;
  capLen_ = 0;
  found_[0] = found_[1] = false;
  board_[0] = version_[0] = 0;
}

void FwInfo::finishCapture() {
  cap_[capLen_] = 0;
  char* colon = strchr(cap_, ':');
  if (colon && colon != cap_ && colon[1] && size_t(colon - cap_) < sizeof board_ && strlen(colon + 1) < sizeof version_ &&
      !strchr(colon + 1, ':')) {
    found_[capturing_] = true;
    memcpy(board_, cap_, size_t(colon - cap_));
    board_[colon - cap_] = 0;
    strcpy(version_, colon + 1);
  }
  capturing_ = -1;
  capLen_ = 0;
}

void FwInfo::feed(const uint8_t* d, size_t n) {
  for (size_t i = 0; i < n; i++) {
    uint8_t c = d[i];
    if (capturing_ >= 0) {
      if (markerChar(c) && size_t(capLen_) + 1 < sizeof cap_) {
        cap_[capLen_++] = char(c);
        continue;
      }
      finishCapture();
    }
    for (uint8_t k = 0; k < 2; k++) {
      Pattern& p = pat_[k];
      while (p.state && c != uint8_t(p.text[p.state])) p.state = p.fail[p.state - 1];
      if (c == uint8_t(p.text[p.state])) p.state++;
      if (p.state == p.len) {
        p.state = 0;
        capturing_ = int8_t(k);
        capLen_ = 0;
      }
    }
  }
}

FwKind FwInfo::kind() const {
  if (found_[0] && found_[1]) return FwKind::Ambiguous;
  if (found_[0]) return FwKind::LoadPilot;
  if (found_[1]) return FwKind::SmartRele;
  return FwKind::Unknown;
}

const char* FwInfo::name() const {
  switch (kind()) {
    case FwKind::LoadPilot: return "LoadPilot";
    case FwKind::SmartRele: return "SmartRele";
    default: return "";
  }
}
