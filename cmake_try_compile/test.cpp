#include "add_jit.h"
#include <iostream>
#include <cstdint>

int main() {
    std::cout << "TEST add with int32" << std::endl;
    int32_t a = 1, b = 2, c = 0;
    add(&a, &b, &c, DataType::INT32);
    std::cout << "c = " << c << std::endl;

    std::cout << "TEST add with float32" << std::endl;
    float d = 1.0f, e = 2.0f, f = 0.0f;
    add(&d, &e, &f, DataType::FLOAT32);
    std::cout << "f = " << f << std::endl;

    return 0;
}