#include "RelayProto.h"

namespace rp {

void deriveKey(const char* pass, Key& out) {
  static const char ctx[] = "LoadPilot-ESPNOW-1:";  // separa esta clave de cualquier otro uso de la contraseña
  Sha256 s;
  s.update(ctx, sizeof ctx - 1);
  if (pass) s.update(pass, strlen(pass));
  s.finish(out.b);
}

void tag(const Key& k, const uint8_t* d, size_t n, uint8_t out[TAG]) {
  uint8_t full[Sha256::SIZE];
  hmacSha256(k.b, sizeof k.b, d, n, full);
  memcpy(out, full, TAG);
}

bool looksOurs(const uint8_t* d, size_t n) {
  return n >= HEADER + TAG && n <= MAX_PACKET && d[0] == 'L' && d[1] == 'R' && d[2] == VERSION &&
         d[3] >= uint8_t(Type::Hello) && d[3] <= uint8_t(Type::Discover);
}

bool verify(const Key& k, const uint8_t* d, size_t n, Type& type) {
  if (!looksOurs(d, n)) return false;
  uint8_t t[TAG];
  tag(k, d, n - TAG, t);
  if (!equalCt(t, d + n - TAG, TAG)) return false;
  type = Type(d[3]);
  return true;
}

}  // namespace rp
