// Reconoce de qué firmware es una imagen .bin por su marca de texto (ADR 0016/0020), leyéndola por trozos:
//   "LOADPILOT-FW:<placa>:<versión>"  maestro          "SMARTRELE-FW:<placa>:<versión>"  relé
// Solo cuentan las marcas completas (placa y versión no vacías): los propios firmwares contienen el prefijo suelto
// para buscarlo, y eso no debe confundirse con una marca. Una imagen con marcas de los dos tipos es ambigua y se
// rechaza. C++ puro.
#pragma once
#include <stddef.h>
#include <stdint.h>

enum class FwKind : uint8_t { Unknown, LoadPilot, SmartRele, Ambiguous };

class FwInfo {
 public:
  FwInfo() { reset(); }
  void reset();
  void feed(const uint8_t* d, size_t n);
  FwKind kind() const;
  const char* board() const { return board_; }      // de la marca encontrada ("" si ninguna)
  const char* version() const { return version_; }
  const char* name() const;                          // "LoadPilot", "SmartRele" o ""

 private:
  struct Pattern {
    const char* text;
    uint8_t len, state;
    uint8_t fail[16];
  };
  void init(Pattern& p, const char* text);
  void finishCapture();
  Pattern pat_[2];
  int8_t capturing_ = -1;  // índice del patrón cuya marca se está copiando
  char cap_[40];
  uint8_t capLen_ = 0;
  bool found_[2] = {};
  char board_[16], version_[16];
};
