// Lado relé del protocolo ESP-NOW (ADR 0019/0020). C++ puro: el firmware de SmartRele le da la radio, el relé y la
// flash a través de Hooks; aquí solo está la lógica, probada en PC junto con EspNowMaster (test_espnow).
// Se copia tal cual a SmartRele (firmware/lib/lplink); no editar allí.
//
// Qué hace:
//   - Responde a las consultas y órdenes autenticadas del maestro (rnonce de un solo uso; una orden repetida por
//     un reintento no se ejecuta dos veces, así una rutina no vuelve a empezar).
//   - Busca al maestro cuando deja de oírlo: anuncia su Hello en su canal o, si no está atado a un router, recorre
//     los canales 1–13 hasta que el maestro le contesta (HelloAck).
//   - Recibe un firmware por trozos (parada y espera), comprueba tamaño, SHA-256, cabecera de ESP8266 y la marca
//     SMARTRELE-FW de su placa, y solo entonces lo instala y se reinicia.
#pragma once
#include "FwInfo.h"
#include "RelayProto.h"

class RelayEndpoint {
 public:
  struct Hooks {
    virtual ~Hooks() = default;
    virtual bool send(const uint8_t mac[6], const uint8_t* d, size_t n) = 0;  // mac FF:FF… = difusión
    virtual void addPeer(const uint8_t mac[6]) = 0;
    virtual uint32_t random32() = 0;
    virtual uint32_t nowMs() = 0;
    virtual void state(rp::Status& s) = 0;  // rellena mode, on, onS, offS, leftS
    virtual bool apply(rp::Mode m, uint32_t onS, uint32_t offS) = 0;  // false = valores no válidos
    virtual bool otaBegin(uint32_t size) = 0;
    virtual bool otaWrite(const uint8_t* d, size_t n) = 0;
    virtual bool otaFinish(bool commit) = 0;  // commit=false: descartar la imagen a medias
    virtual void restart() = 0;
    // El canal lo fija otro (conectado a un router, o alguien usando su punto de acceso): no se puede recorrer.
    virtual bool channelFixed() = 0;
    virtual uint8_t channel() = 0;
    virtual void setChannel(uint8_t ch) = 0;
    virtual void searching(bool active) {}  // empieza/termina un recorrido de canales (p. ej. apagar el AP)
    virtual void found(uint8_t channel) {}  // el maestro contestó en este canal
  };

  static constexpr uint32_t SILENCE_MS = 75000;     // sin noticias del maestro (consulta cada 30 s): buscarlo
  static constexpr uint32_t HELLO_FIXED_MS = 30000; // con el canal fijo: un Hello cada 30 s
  static constexpr uint32_t DWELL_MS = 150;         // espera por canal al recorrerlos
  static constexpr uint32_t SWEEP_PAUSE_MS = 20000; // entre recorridos completos sin respuesta
  static constexpr uint32_t OTA_IDLE_MS = 20000;    // OTA sin trozos nuevos: se descarta
  static constexpr uint8_t MAX_CHANNEL = 13;

  explicit RelayEndpoint(Hooks& h) : h_(h) {}
  // board: la de la marca SMARTRELE-FW que debe llevar un firmware nuevo (p. ej. "esp12f").
  void begin(const char* pass, uint32_t chipId, const char* fw, const char* host, const char* board);
  void setName(const char* name);
  void setIp(uint32_t ip) { ip_ = ip; }
  void receive(const uint8_t mac[6], const uint8_t* d, size_t n);  // desde loop(), no desde la interrupción
  void loop();

  bool masterSeen(uint32_t withinMs) const;
  uint32_t masterAgeMs() const { return seen_ ? h_.nowMs() - lastMasterMs_ : UINT32_MAX; }  // UINT32_MAX = nunca
  bool otaActive() const { return ota_.active; }
  bool sweeping() const { return sweep_; }
  const uint8_t* master() const { return master_; }
  uint32_t invalid() const { return invalid_; }  // paquetes rechazados (clave distinta, otra versión…)

 private:
  void sendHello(const uint8_t* to);
  void reply(const uint8_t* mac, rp::Status& s);
  template <typename M>
  void sendMsg(const uint8_t* mac, const M& m);
  void ackOta(const uint8_t* mac, uint32_t session, rp::Result r);
  void abortOta();
  void heard(const uint8_t mac[6]);
  void nextNonce() { rnonce_ = h_.random32() | 1; }

  Hooks& h_;
  rp::Key key_;
  uint32_t chipId_ = 0, bootId_ = 0, ip_ = 0, rnonce_ = 1, helloNonce_ = 0, lastCmdMnonce_ = 0;
  uint32_t lastMasterMs_ = 0, nextHelloMs_ = 0, dwellUntilMs_ = 0, nextSweepMs_ = 0, restartAtMs_ = 0;
  bool seen_ = false, sweep_ = false;
  uint8_t sweepCh_ = 0, sweepStart_ = 0, sweepCount_ = 0;
  uint8_t master_[6] = {};
  uint32_t invalid_ = 0;
  char fw_[12] = "", host_[24] = "", name_[24] = "", board_[16] = "";

  struct Ota {
    bool active = false, done = false;
    uint32_t session = 0, size = 0, offset = 0, lastMs = 0, beginMnonce = 0;
    uint8_t sha[32] = {};
    Sha256 hash;
    FwInfo info;
  } ota_;
};
