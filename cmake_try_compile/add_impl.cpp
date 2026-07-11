#include <cstdint>

template<typename T>
void add_impl_t(const T *lhs, const T *rhs, T *result) {
    *result = *lhs + *rhs;
}

#ifndef DATATYPE
#define DATATYPE float
#endif

extern "C" void add_impl(const void *lhs, const void *rhs, void *result) {
    auto l = static_cast<const DATATYPE *>(lhs);
    auto r = static_cast<const DATATYPE *>(rhs);
    auto res = static_cast<DATATYPE *>(result);
    add_impl_t(l, r, res);
}

// try_compile 需要可执行入口，仅在验证编译时启用
#ifdef TRY_COMPILE
int main() { return 0; }
#endif