// Cuándo intentar conectarse al router (ADR 0019), para maestro y relés. C++ puro, probado en PC.
//
// Mientras el ESP8266 busca un router que no está, salta de canal en canal, y en ese tiempo no oye los mensajes
// ESP-NOW del canal en que trabaja. Por eso, si el router falta más de lostAfterMs:
//   - se deja de reconectar en bucle (Disconnect);
//   - cada probeEveryMs se escucha solo el canal donde estaba el router (ProbeChannel, ~0,1 s); si aparece, se
//     conecta directamente a él en ese canal (ConnectFast);
//   - cada fullEveryMs se hace un intento completo de windowMs (por si el router cambió de canal) (Connect).
// Con el router conectado (o antes de perderlo), el núcleo del ESP8266 reconecta solo, como siempre.
// Se copia a SmartRele con el resto del protocolo (scripts/sync_lplink.py).
#pragma once
#include <stdint.h>

class StaPolicy {
 public:
  enum class Do : uint8_t {
    Nothing,
    Disconnect,    // dejar de buscar: setAutoReconnect(false) + disconnect()
    ProbeChannel,  // escanear solo knownChannel() y llamar a probeResult()
    ConnectFast,   // conectar al router en knownChannel() (y su BSSID)
    Connect,       // intento completo (todos los canales)
    Restore,       // conectado otra vez tras haberlo perdido: setAutoReconnect(true)
  };
  struct Config {
    uint32_t lostAfterMs = 60000, probeEveryMs = 60000, fullEveryMs = 10 * 60000UL, windowMs = 15000, probeMaxMs = 4000;
  };

  StaPolicy() = default;
  explicit StaPolicy(const Config& c) : c_(c) {}
  // busy: no empezar nada que mueva la radio ahora (OTA en curso, recorrido de canales…).
  Do tick(uint32_t nowMs, bool configured, bool connected, uint8_t channelNow, bool busy = false);
  void probeResult(bool found);

  // La radio puede estar cambiando de canal por la Wi-Fi (reconexión automática o un intento en curso).
  bool trying() const { return configured_ && !connected_ && (!windowed_ || attempting_ || probing_); }
  bool windowed() const { return windowed_; }  // router perdido: intentos espaciados
  uint8_t knownChannel() const { return knownCh_; }

 private:
  Config c_;
  bool configured_ = false, connected_ = false, windowed_ = false, attempting_ = false, probing_ = false, fast_ = false;
  uint8_t knownCh_ = 0;
  uint32_t lostSinceMs_ = 0, nextProbeMs_ = 0, nextFullMs_ = 0, untilMs_ = 0;
  bool lostKnown_ = false;
};
