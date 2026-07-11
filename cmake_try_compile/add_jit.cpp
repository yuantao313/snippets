#include <string>
#include <cstdlib>
#include <cstdio>
#include <dlfcn.h>
#include <iostream>
#include <sstream>
#include "add_jit.h"

static std::string get_compiler() {
    const char *cc = std::getenv("CXX");
    if (cc) return std::string(cc);

    // Homebrew GCC 常用版本
    const char *candidates[] = {"g++-16", "g++-15", "g++-14", "g++-13", "g++-12", "c++", nullptr};
    for (int i = 0; candidates[i]; ++i) {
        if (std::system((std::string("which ") + candidates[i] + " >/dev/null 2>&1").c_str()) == 0)
            return candidates[i];
    }
    return "c++";
}

std::string get_compile_macro(const DataType type) {
    switch (type) {
        case DataType::INT32:
            return "-DDATATYPE=int32_t";
        case DataType::FLOAT32:
            return "-DDATATYPE=float";
        default:
            return "";
    }
}

static void *jit_compile(DataType type) {
    std::string macro = get_compile_macro(type);
    if (macro.empty()) return nullptr;

    std::string src_path = ADD_IMPL_SRC;
    std::string out_path = "/tmp/add_jit_" + std::to_string(type) + ".so";

    std::ostringstream cmd;
    cmd << get_compiler() << " -shared -O2 -fPIC -o " << out_path
        << " " << src_path << " " << macro;

    if (std::system(cmd.str().c_str()) != 0) {
        std::cerr << "[JIT] compile failed:\n  " << cmd.str() << std::endl;
        return nullptr;
    }

    void *handle = dlopen(out_path.c_str(), RTLD_NOW | RTLD_LOCAL);
    if (!handle)
        std::cerr << "[JIT] dlopen failed: " << dlerror() << std::endl;
    return handle;
}

void add(const void *lhs, const void *rhs, void *result, DataType type) {
    void *handle = jit_compile(type);
    if (!handle) return;

    using AddFunc = void (*)(const void *, const void *, void *);
    auto func = reinterpret_cast<AddFunc>(dlsym(handle, "add_impl"));
    if (!func) {
        std::cerr << "[JIT] dlsym add_impl failed: " << dlerror() << std::endl;
        dlclose(handle);
        return;
    }

    func(lhs, rhs, result);
    dlclose(handle);
}