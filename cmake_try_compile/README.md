# cmake_try_compile

## 为什么做这个

工作中需要支持非常多数据类型，每个类型都要写一套模板特化代码。
如果编译时全部展开，构建会非常慢。

所以采用 **JIT（运行时编译）** 的方式：模板代码只写一份，运行到哪个类型就现场编译哪个，用 `-DDATATYPE=X` 控制特化。

## 这里面有什么

- **`add_impl.cpp`** — 模板实现，编译时用 `-DDATATYPE=X` 特化出具体类型的加法
- **`add_jit.cpp`** — JIT 运行时：自动找编译器 → 编译 `.so` → `dlopen` 加载 → 调用
- **`CMakeLists.txt`** — 构建配置，用 `try_compile` 在 configure 阶段验证模板代码能否被正常编译，避免等到 JIT 运行时才发现编译错误

## 使用

```bash
mkdir build && cd build
cmake ..
make
./test_jit
```