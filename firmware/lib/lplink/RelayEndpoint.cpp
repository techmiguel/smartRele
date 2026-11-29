#include "RelayEndpoint.h"

#include <stdio.h>
#include <string.h>

namespace {
const uint8_t BROADCAST[6] = {0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF};
bool due(uint32_t now, uint32_t at) { return int32_t(now - at) >= 0; }
template <size_t N>
void copy(char (&dst)[N], const char* src) {
  snprintf(dst, N, "%s", src ? src : "");
}
}  // namespace

void RelayEndpoint::begin(const char* pass, uint32_t chipId, const char* fw, const char* host, const char* board) {
  rp::deriveKey(pass, key_);
  chipId_ = chipId;
  bootId_ = h_.random32() | 1;  // cambia en cada arranque: el maestro sabe que el relé se reinició
  nextNonce();
  copy(fw_, fw);
  copy(host_, host);
  copy(board_, board);
  if (!name_[0]) copy(name_, host);
  uint32_t now = h_.nowMs();
  nextHelloMs_ = now + 2000;  // anunciarse enseguida: el maestro se entera del arranque (y de la versión nueva)
  nextSweepMs_ = now + 2000;
}

void RelayEndpoint::setName(const char* name) { copy(name_, name && *name ? name : host_); }

bool RelayEndpoint::masterSeen(uint32_t withinMs) const {
  return seen_ && h_.nowMs() - lastMasterMs_ < withinMs;
}

template <typename M>
void RelayEndpoint::sendMsg(const uint8_t* mac, const M& m) {
  uint8_t buf[rp::MAX_PACKET];
  size_t n = rp::encode(key_, m, buf);
  if (n) h_.send(mac, buf, n);
}

void RelayEndpoint::sendHello(const uint8_t* to) {
  rp::Hello m;
  m.chipId = chipId_;
  m.bootId = bootId_;
  m.nonce = helloNonce_;
  m.ip = ip_;
  copy(m.fw, fw_);
  copy(m.host, host_);
  copy(m.name, name_);
  sendMsg(to, m);
}

void RelayEndpoint::reply(const uint8_t* mac, rp::Status& s) {
  h_.state(s);
  s.rnonce = rnonce_;
  s.bootId = bootId_;
  s.uptimeS = h_.nowMs() / 1000;
  s.ota = ota_.active ? 1 : 0;
  copy(s.fw, fw_);
  sendMsg(mac, s);
}

void RelayEndpoint::ackOta(const uint8_t* mac, uint32_t session, rp::Result r) {
  rp::OtaAck a;
  a.session = session;
  a.next = ota_.offset;
  a.result = r;
  sendMsg(mac, a);
}

void RelayEndpoint::abortOta() {
  if (ota_.active) h_.otaFinish(false);
  ota_.active = false;
}

void RelayEndpoint::heard(const uint8_t mac[6]) {
  if (!seen_ || memcmp(master_, mac, 6)) {
    memcpy(master_, mac, 6);
    h_.addPeer(mac);
  }
  seen_ = true;
  lastMasterMs_ = h_.nowMs();
}

void RelayEndpoint::receive(const uint8_t mac[6], const uint8_t* d, size_t n) {
  rp::Type t;
  if (!rp::verify(key_, d, n, t)) {
    if (rp::looksOurs(d, n)) invalid_++;  // otra contraseña; el tráfico ESP-NOW ajeno no cuenta
    return;
  }
  switch (t) {
    case rp::Type::Discover: {
      rp::Discover m;
      if (!rp::decode(d, n, m)) break;
      heard(mac);
      helloNonce_ = h_.random32() | 1;
      sendHello(mac);
      break;
    }
    case rp::Type::HelloAck: {
      rp::HelloAck m;
      if (!rp::decode(d, n, m) || m.nonce != helloNonce_ || m.chipId != chipId_) break;
      heard(mac);
      if (sweep_) {
        sweep_ = false;
        h_.searching(false);
      }
      h_.found(h_.channel());
      break;
    }
    case rp::Type::StatusReq: {
      rp::StatusReq m;
      if (!rp::decode(d, n, m)) break;
      heard(mac);
      rp::Status s;
      s.mnonce = m.mnonce;
      reply(mac, s);
      break;
    }
    case rp::Type::Command: {
      rp::Command m;
      if (!rp::decode(d, n, m)) break;
      heard(mac);
      rp::Status s;
      s.mnonce = m.mnonce;
      if (lastCmdMnonce_ && m.mnonce == lastCmdMnonce_) {
        s.result = rp::Result::Ok;  // reintento de una orden ya ejecutada (se perdió la respuesta): no repetirla
      } else if (m.rnonce != rnonce_) {
        s.result = rp::Result::BadNonce;
      } else {
        nextNonce();
        lastCmdMnonce_ = m.mnonce;
        s.result = h_.apply(m.mode, m.onS, m.offS) ? rp::Result::Ok : rp::Result::BadArgs;
      }
      reply(mac, s);
      break;
    }
    case rp::Type::OtaBegin: {
      rp::OtaBegin m;
      if (!rp::decode(d, n, m)) break;
      heard(mac);
      if (m.session && m.session == ota_.session && m.mnonce == ota_.beginMnonce && (ota_.active || ota_.done))
        return ackOta(mac, m.session, rp::Result::Ok);  // reintento
      if (m.rnonce != rnonce_) return ackOta(mac, m.session, rp::Result::BadNonce);
      nextNonce();
      abortOta();
      ota_.done = false;
      ota_.offset = 0;
      ota_.session = m.session;
      ota_.beginMnonce = m.mnonce;
      if (!m.session || !m.size || !h_.otaBegin(m.size)) return ackOta(mac, m.session, rp::Result::OtaFailed);
      ota_.active = true;
      ota_.size = m.size;
      memcpy(ota_.sha, m.sha, sizeof ota_.sha);
      ota_.hash.reset();
      ota_.info.reset();
      ota_.lastMs = h_.nowMs();
      ackOta(mac, m.session, rp::Result::Ok);
      break;
    }
    case rp::Type::OtaData: {
      rp::OtaData m;
      if (!rp::decode(d, n, m)) break;
      heard(mac);
      if (ota_.done && m.session == ota_.session) return ackOta(mac, m.session, rp::Result::Ok);
      if (!ota_.active || m.session != ota_.session) return ackOta(mac, m.session, rp::Result::BadSession);
      if (m.offset != ota_.offset) return ackOta(mac, m.session, rp::Result::Ok);  // repetido o adelantado: ver next
      if (!m.len || ota_.offset + m.len > ota_.size) {
        abortOta();
        return ackOta(mac, m.session, rp::Result::BadArgs);
      }
      if (ota_.offset == 0 && m.data[0] != 0xE9) {  // cabecera de una imagen de ESP8266
        abortOta();
        return ackOta(mac, m.session, rp::Result::BadImage);
      }
      if (!h_.otaWrite(m.data, m.len)) {
        abortOta();
        return ackOta(mac, m.session, rp::Result::OtaFailed);
      }
      ota_.hash.update(m.data, m.len);
      ota_.info.feed(m.data, m.len);
      ota_.offset += m.len;
      ota_.lastMs = h_.nowMs();
      ackOta(mac, m.session, rp::Result::Ok);
      break;
    }
    case rp::Type::OtaEnd: {
      rp::OtaEnd m;
      if (!rp::decode(d, n, m)) break;
      heard(mac);
      if (ota_.done && m.session == ota_.session) return ackOta(mac, m.session, rp::Result::Ok);
      if (!ota_.active || m.session != ota_.session) return ackOta(mac, m.session, rp::Result::BadSession);
      if (ota_.offset != ota_.size) return ackOta(mac, m.session, rp::Result::BadArgs);
      uint8_t sha[32];
      ota_.hash.finish(sha);
      bool mine = ota_.info.kind() == FwKind::SmartRele && !strcmp(ota_.info.board(), board_);
      if (!equalCt(sha, ota_.sha, sizeof sha) || !mine) {
        abortOta();
        return ackOta(mac, m.session, rp::Result::BadImage);
      }
      ota_.active = false;
      if (!h_.otaFinish(true)) return ackOta(mac, m.session, rp::Result::OtaFailed);
      ota_.done = true;
      restartAtMs_ = (h_.nowMs() + 600) | 1;  // da tiempo a que llegue la confirmación
      ackOta(mac, m.session, rp::Result::Ok);
      break;
    }
    default:
      break;  // Hello, Status y OtaAck son mensajes de relés: se ignoran
  }
}

void RelayEndpoint::loop() {
  uint32_t now = h_.nowMs();
  if (restartAtMs_ && due(now, restartAtMs_)) {
    restartAtMs_ = 0;
    h_.restart();
    return;
  }
  if (ota_.active && now - ota_.lastMs > OTA_IDLE_MS) abortOta();
  if (ota_.active || ota_.done) return;  // durante una OTA no se cambia de canal

  if (masterSeen(SILENCE_MS)) {
    if (sweep_) {
      sweep_ = false;
      h_.searching(false);
    }
    return;
  }

  if (h_.channelFixed()) {  // no se puede recorrer: anunciarse en el canal actual
    if (sweep_) {
      sweep_ = false;
      h_.searching(false);
    }
    if (due(now, nextHelloMs_)) {
      helloNonce_ = h_.random32() | 1;
      sendHello(BROADCAST);
      nextHelloMs_ = now + HELLO_FIXED_MS;
    }
    return;
  }

  if (!sweep_) {
    if (!due(now, nextSweepMs_)) return;
    sweep_ = true;
    h_.searching(true);
    helloNonce_ = h_.random32() | 1;
    uint8_t ch = h_.channel();
    sweepStart_ = sweepCh_ = (ch >= 1 && ch <= MAX_CHANNEL) ? ch : 1;  // primero el canal en el que estaba
    sweepCount_ = 0;
    h_.setChannel(sweepCh_);
    sendHello(BROADCAST);
    dwellUntilMs_ = now + DWELL_MS;
    return;
  }
  if (!due(now, dwellUntilMs_)) return;
  if (++sweepCount_ >= MAX_CHANNEL) {  // ningún canal contestó: volver al de partida y esperar
    sweep_ = false;
    h_.setChannel(sweepStart_);
    h_.searching(false);
    nextSweepMs_ = now + SWEEP_PAUSE_MS;
    return;
  }
  sweepCh_ = sweepCh_ % MAX_CHANNEL + 1;
  h_.setChannel(sweepCh_);
  sendHello(BROADCAST);
  dwellUntilMs_ = now + DWELL_MS;
}
