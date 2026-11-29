// Protocolo ESP-NOW entre LoadPilot (maestro) y SmartRele (relés), versión 1 (ADR 0019). C++ puro, sin memoria
// dinámica; el mismo fichero se usa en los dos firmwares (copia en SmartRele: firmware/lib/lplink, no editar allí).
//
// Paquete (≤ 250 bytes, el máximo de ESP-NOW v1), enteros little-endian:
//   'L' 'R' <versión=1> <tipo> <cuerpo…> <etiqueta: 8 primeros bytes de HMAC-SHA256(clave, todo lo anterior)>
// La clave sale de la contraseña de administrador del relé (la misma que ya usa la API HTTP): sin ella no se puede
// ni ordenar ni falsear un estado. Contra la repetición de paquetes grabados:
//   - cada orden lleva el `rnonce` que el relé dio en su última respuesta, y el relé lo cambia al aceptarla;
//   - cada respuesta repite el `mnonce` aleatorio de la petición del maestro;
//   - la OTA va atada a una sesión aleatoria que abre una orden autenticada (OtaBegin).
//
//   Hello      relé -> difusión   al arrancar y mientras busca al maestro (lleva su nombre, versión e IP)
//   HelloAck   maestro -> relé    "te oigo": el relé fija el canal y la dirección del maestro
//   StatusReq  maestro -> relé    ¿qué ejecutas?            -> Status
//   Command    maestro -> relé    apagar / encender / rutina / encender durante T  -> Status (con result)
//   OtaBegin   maestro -> relé    tamaño y SHA-256 de la imagen -> OtaAck
//   OtaData    maestro -> relé    trozo en `offset`         -> OtaAck (siguiente offset esperado)
//   OtaEnd     maestro -> relé    verificar e instalar      -> OtaAck; el relé se reinicia con la versión nueva
//   Discover   maestro -> difusión  al arrancar: "¿quién está?" -> cada relé responde con su Hello
#pragma once
#include <stddef.h>
#include <stdint.h>
#include <string.h>

#include "Sha256.h"

namespace rp {

constexpr uint8_t VERSION = 1;
constexpr size_t MAX_PACKET = 250;
constexpr size_t HEADER = 4, TAG = 8;
constexpr size_t OTA_CHUNK = 200;

enum class Type : uint8_t { Hello = 1, HelloAck, StatusReq, Status, Command, OtaBegin, OtaData, OtaEnd, OtaAck, Discover };
enum class Result : uint8_t { Ok = 0, BadNonce, BadArgs, Busy, OtaFailed, BadImage, BadSession };
// Igual que ActionType (Rules.h) para el maestro: apagado, encendido, rutina on/off, encendido durante onS.
enum class Mode : uint8_t { Off = 0, On, Cycle, OnFor };

struct Key {
  uint8_t b[32] = {};
};
// Clave de 32 bytes a partir de la contraseña ("" también vale: relé sin contraseña, como en HTTP).
void deriveKey(const char* pass, Key& out);

struct Hello {
  static constexpr Type TYPE = Type::Hello;
  uint32_t chipId = 0, bootId = 0, nonce = 0, ip = 0;  // ip: la de su Wi-Fi (0 = sin conexión), para emparejar por IP
  char fw[12] = "", host[24] = "", name[24] = "";       // versión, "smartrele-xxxxxx", nombre puesto por el usuario
};
struct Discover {
  static constexpr Type TYPE = Type::Discover;
  uint32_t nonce = 0;
};
struct HelloAck {
  static constexpr Type TYPE = Type::HelloAck;
  uint32_t nonce = 0, chipId = 0;
  uint8_t channel = 0;
};
struct StatusReq {
  static constexpr Type TYPE = Type::StatusReq;
  uint32_t mnonce = 0;
};
struct Status {
  static constexpr Type TYPE = Type::Status;
  uint32_t mnonce = 0, rnonce = 0, bootId = 0, uptimeS = 0;
  Result result = Result::Ok;  // de la orden a la que responde (Ok si es una consulta)
  Mode mode = Mode::Off;
  uint8_t on = 0, ota = 0;     // con energía ahora · OTA en curso
  uint32_t onS = 0, offS = 0, leftS = 0;  // rutina: fases · OnFor: lo que queda · leftS: hasta el próximo cambio
  char fw[12] = "";
};
struct Command {
  static constexpr Type TYPE = Type::Command;
  uint32_t rnonce = 0, mnonce = 0;
  Mode mode = Mode::Off;
  uint32_t onS = 0, offS = 0;
};
struct OtaBegin {
  static constexpr Type TYPE = Type::OtaBegin;
  uint32_t rnonce = 0, mnonce = 0, session = 0, size = 0;
  uint8_t sha[32] = {};
};
struct OtaData {
  static constexpr Type TYPE = Type::OtaData;
  uint32_t session = 0, offset = 0;
  uint8_t len = 0;
  uint8_t data[OTA_CHUNK] = {};
};
struct OtaEnd {
  static constexpr Type TYPE = Type::OtaEnd;
  uint32_t session = 0;
};
struct OtaAck {
  static constexpr Type TYPE = Type::OtaAck;
  uint32_t session = 0, next = 0;  // next: siguiente offset que espera (o el tamaño total al terminar)
  Result result = Result::Ok;
};

// ---------------------------------------------------------------- lectura y escritura de campos

struct Writer {
  uint8_t* p;
  size_t cap, n = 0;
  bool ok = true;
  Writer(uint8_t* out, size_t c) : p(out), cap(c) {}
  void raw(const void* d, size_t k) {
    if (!ok || n + k > cap) return void(ok = false);
    memcpy(p + n, d, k);
    n += k;
  }
  void u8(const uint8_t& v) { raw(&v, 1); }
  void u32(const uint32_t& v) {
    uint8_t b[4] = {uint8_t(v), uint8_t(v >> 8), uint8_t(v >> 16), uint8_t(v >> 24)};
    raw(b, 4);
  }
  template <typename E>
  void e8(const E& v) {
    uint8_t b = uint8_t(v);
    u8(b);
  }
  void str(const char* s, size_t width) {  // ancho fijo, relleno con ceros
    uint8_t b[32] = {};
    size_t k = strnlen(s, width - 1);
    memcpy(b, s, k);
    raw(b, width);
  }
  void bytes(const uint8_t* d, size_t k) { raw(d, k); }
};

struct Reader {
  const uint8_t* p;
  size_t n, at = 0;
  bool ok = true;
  Reader(const uint8_t* d, size_t len) : p(d), n(len) {}
  bool take(void* d, size_t k) {
    if (!ok || at + k > n) return ok = false;
    memcpy(d, p + at, k);
    at += k;
    return true;
  }
  void u8(uint8_t& v) { take(&v, 1); }
  void u32(uint32_t& v) {
    uint8_t b[4] = {};
    if (take(b, 4)) v = uint32_t(b[0]) | uint32_t(b[1]) << 8 | uint32_t(b[2]) << 16 | uint32_t(b[3]) << 24;
  }
  template <typename E>
  void e8(E& v) {
    uint8_t b = 0;
    u8(b);
    v = static_cast<E>(b);
  }
  void str(char* s, size_t width) {
    if (take(s, width)) s[width - 1] = 0;
  }
  void bytes(uint8_t* d, size_t k) { take(d, k); }
};

// Campos de cada mensaje, en orden (el mismo código lee y escribe).
template <class IO> void fields(IO& io, Hello& m) {
  io.u32(m.chipId), io.u32(m.bootId), io.u32(m.nonce), io.u32(m.ip);
  io.str(m.fw, sizeof m.fw), io.str(m.host, sizeof m.host), io.str(m.name, sizeof m.name);
}
template <class IO> void fields(IO& io, Discover& m) { io.u32(m.nonce); }
template <class IO> void fields(IO& io, HelloAck& m) { io.u32(m.nonce), io.u32(m.chipId), io.u8(m.channel); }
template <class IO> void fields(IO& io, StatusReq& m) { io.u32(m.mnonce); }
template <class IO> void fields(IO& io, Status& m) {
  io.u32(m.mnonce), io.u32(m.rnonce), io.u32(m.bootId), io.u32(m.uptimeS);
  io.e8(m.result), io.e8(m.mode), io.u8(m.on), io.u8(m.ota);
  io.u32(m.onS), io.u32(m.offS), io.u32(m.leftS), io.str(m.fw, sizeof m.fw);
}
template <class IO> void fields(IO& io, Command& m) {
  io.u32(m.rnonce), io.u32(m.mnonce), io.e8(m.mode), io.u32(m.onS), io.u32(m.offS);
}
template <class IO> void fields(IO& io, OtaBegin& m) {
  io.u32(m.rnonce), io.u32(m.mnonce), io.u32(m.session), io.u32(m.size), io.bytes(m.sha, sizeof m.sha);
}
template <class IO> void fields(IO& io, OtaData& m) {
  io.u32(m.session), io.u32(m.offset), io.u8(m.len);
  if (m.len > OTA_CHUNK) return void(io.ok = false);
  io.bytes(m.data, m.len);
}
template <class IO> void fields(IO& io, OtaEnd& m) { io.u32(m.session); }
template <class IO> void fields(IO& io, OtaAck& m) { io.u32(m.session), io.u32(m.next), io.e8(m.result); }

void tag(const Key& k, const uint8_t* d, size_t n, uint8_t out[TAG]);

// Paquete autenticado listo para enviar. Devuelve su longitud (0 si no cabe).
template <typename M>
size_t encode(const Key& k, const M& m, uint8_t* out, size_t cap = MAX_PACKET) {
  Writer w(out, cap);
  const uint8_t head[HEADER] = {'L', 'R', VERSION, uint8_t(M::TYPE)};
  w.raw(head, HEADER);
  fields(w, const_cast<M&>(m));
  if (!w.ok || w.n + TAG > cap) return 0;
  tag(k, out, w.n, out + w.n);
  return w.n + TAG;
}

// Cabecera y versión nuestras (sin mirar la etiqueta): para distinguir "otra contraseña" de tráfico ESP-NOW ajeno.
bool looksOurs(const uint8_t* d, size_t n);

// Comprueba cabecera, versión y etiqueta. type: el tipo del paquete. false = no es nuestro, otra versión o falso.
bool verify(const Key& k, const uint8_t* d, size_t n, Type& type);

// Cuerpo de un paquete ya verificado. false si el tipo no coincide o el cuerpo no tiene el tamaño exacto.
template <typename M>
bool decode(const uint8_t* d, size_t n, M& m) {
  if (n < HEADER + TAG || d[3] != uint8_t(M::TYPE)) return false;
  Reader r(d + HEADER, n - HEADER - TAG);
  fields(r, m);
  return r.ok && r.at == r.n;
}

}  // namespace rp
