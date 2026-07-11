# signbitspack

提取 tensor 中每个元素的符号位（最高位），每 8 位打包成一个 uint8 byte。

## 编译

```bash
cd signbitspack
python3 setup.py build_ext --inplace
```

需要 Python 3.8+ 和 PyTorch（已安装 torch 的 Python 环境即可）。

## 使用

```python
import torch
import signbitspack

# 1D: 8 个元素打包为 1 个 byte
x = torch.tensor([1.0, -2.0, 3.0, -4.0, 5.0, -6.0, 7.0, -8.0], dtype=torch.float32)
packed = signbitspack.signbitspack(x)  # tensor([85], dtype=torch.uint8) = 0x55

# 2D: 每行独立打包
x = torch.tensor([[1.0, -2.0, 3.0, -4.0, 5.0, -6.0, 7.0, -8.0],
                  [-1.0, 2.0, -3.0, 4.0, -5.0, 6.0, -7.0, 8.0]], dtype=torch.float32)
packed = signbitspack.signbitspack(x)  # shape (2, 1)
```

## 输出 shape

输出 shape 的前 N-1 维与输入相同，最后一维为 `ceil(last_dim / 8)`。

| 输入 shape | 输出 shape |
|-----------|-----------|
| `(8,)`    | `(1,)`    |
| `(2, 8)`  | `(2, 1)`  |
| `(2, 3, 16)` | `(2, 3, 2)` |
| `(2, 5)`  | `(2, 1)`  |
| `()`      | `()`      |

## 支持的类型

- ✅ 有符号整数：`int8`, `int16`, `int32`, `int64`
- ✅ 浮点：`float8_e5m2`, `float8_e4m3fn`, `float16`, `bfloat16`, `float32`, `float64`
- ❌ 无符号整数：`uint8`, `uint16`, `uint32`, `uint64`
- ❌ 复数：`complex32`, `complex64`, `complex128`
- ❌ 布尔：`bool`

## 测试

```bash
python3 test.py
```