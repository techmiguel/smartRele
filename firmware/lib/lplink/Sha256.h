// SHA-256 y HMAC-SHA256 en C++ puro (FIPS 180-4 / RFC 2104). Para autenticar los mensajes ESP-NOW con los relés y
// comprobar las imágenes de firmware que se les envían (ADR 0019/0020). Sin memoria dinámica; probado en PC con los
// vectores oficiales. Se comparte tal cual con el firmware de SmartRele (copia en firmware/lib/lplink).
#pragma once
#include <stddef.h>
#include <stdint.h>

class Sha256 {
 public:
  static constexpr size_t SIZE = 32;
  Sha256() { reset(); }
  void reset();
  void update(const void* data, size_t n);
  void finish(uint8_t out[SIZE]);  // deja el objeto listo para reset()

 private:
  void block(const uint8_t* p);
  uint32_t h_[8];
  uint64_t bytes_ = 0;
  uint8_t buf_[64];
  size_t used_ = 0;
};

// HMAC-SHA256 de varios trozos seguidos (evita copiar el mensaje a un búfer).
class HmacSha256 {
 public:
  HmacSha256(const uint8_t* key, size_t keyLen);
  void update(const void* data, size_t n) { inner_.update(data, n); }
  void finish(uint8_t out[Sha256::SIZE]);

 private:
  Sha256 inner_;
  uint8_t okey_[64];
};

void hmacSha256(const uint8_t* key, size_t keyLen, const void* data, size_t n, uint8_t out[Sha256::SIZE]);

// Comparación en tiempo constante (no revela cuántos bytes coinciden).
bool equalCt(const uint8_t* a, const uint8_t* b, size_t n);
