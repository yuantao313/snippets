#include <stddef.h>
#include <stdint.h>

#define GET_B8_SIGN(value) ((value) >> 7)

// 从 src 中提取 num 个元素的符号位（最高位），每 8 位打包成一个 byte 写入 dst
// element_size: 每个元素的字节数
extern "C" void signbitspack(uint8_t *dst, void *src, size_t num, size_t element_size) {
  uint8_t buffer = 0;
  int bit_count = 0;
  for (size_t i = 0; i < num; i++) {
    buffer <<= 1;
    buffer |= GET_B8_SIGN(*((uint8_t *)src + i * element_size + element_size - 1));
    bit_count++;
    if (bit_count == 8) {
      *dst++ = buffer;
      buffer = 0;
      bit_count = 0;
    }
  }
  if (bit_count > 0) {
    buffer <<= (8 - bit_count);
    *dst = buffer;
  }
}