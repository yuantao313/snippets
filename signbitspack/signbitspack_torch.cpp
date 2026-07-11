#include <torch/extension.h>
#include <torch/headeronly/version.h>
#include <cstdint>
#include <vector>
#include <string>

extern "C" void signbitspack(uint8_t *dst, void *src, size_t num, size_t element_size);

// 检查是否是有符号数值类型（具有符号位）
static void check_signed_type(const torch::Tensor &input) {
  auto dtype = input.dtype();
  auto scalar_type = dtype.toScalarType();

  // 允许有符号整数、浮点类型
  switch (scalar_type) {
    case torch::kInt8:
    case torch::kInt16:
    case torch::kInt32:
    case torch::kInt64:
    // 标准 float8 (NVIDIA OCP): PyTorch 2.1+
#if TORCH_VERSION_MAJOR > 2 || (TORCH_VERSION_MAJOR == 2 && TORCH_VERSION_MINOR >= 1)
    case torch::kFloat8_e5m2:
    case torch::kFloat8_e4m3fn:
#endif
    // AMD fnuz float8: PyTorch 2.2+
#if TORCH_VERSION_MAJOR > 2 || (TORCH_VERSION_MAJOR == 2 && TORCH_VERSION_MINOR >= 2)
    case torch::kFloat8_e4m3fnuz:
    case torch::kFloat8_e5m2fnuz:
#endif
    case torch::kFloat16:
    case torch::kBFloat16:
    case torch::kFloat32:
    case torch::kFloat64:
      return;
    default:
      break;
  }

  // 构造明确的错误信息
  auto dtype_name = static_cast<std::string>(dtype.name());
  TORCH_CHECK(false,
      "signbitspack: input dtype must be a signed numeric type (int/floating-point), "
      "but got ", dtype_name, ". Unsigned types (uint*, bool) and complex types "
      "(complex32/64/128) have no sign bit and are not supported.");
}

// 计算输出 shape: 前 N-1 维与输入相同，最后一维为 ceil(last_dim / 8)
static std::vector<int64_t> compute_output_shape(const torch::Tensor &input) {
  auto ndim = input.dim();
  if (ndim == 0) {
    // 标量 (0-dim) → 输出也是标量，1 个元素
    return {};
  }
  auto sizes = input.sizes();
  std::vector<int64_t> out_shape(sizes.begin(), sizes.end() - 1);
  auto last_dim = sizes[ndim - 1];
  out_shape.push_back((last_dim + 7) / 8);
  return out_shape;
}

// PyTorch custom op: 将 tensor 中每个元素的符号位打包成 bits
// 输入: 有符号数值类型 tensor (int / float), 任意 shape
// 输出: uint8 tensor, shape 前 N-1 维与输入相同, 最后一维为 ceil(last_dim / 8)
//
// 每个最后一维切片独立打包，不跨行混合。
torch::Tensor signbitspack_forward(torch::Tensor input) {
  TORCH_CHECK(input.is_contiguous(), "input must be contiguous");
  check_signed_type(input);
  auto element_size = input.element_size();

  auto out_shape = compute_output_shape(input);
  auto options = torch::TensorOptions()
                     .dtype(torch::kUInt8)
                     .device(input.device())
                     .requires_grad(false);
  auto output = torch::empty(out_shape, options);

  auto ndim = input.dim();
  if (ndim <= 1) {
    // 0-dim 或 1-dim: 整体打包即可
    auto num = input.numel();
    signbitspack(
        output.data_ptr<uint8_t>(),
        input.data_ptr(),
        num,
        element_size);
  } else {
    // N-dim (N>=2): 按最后一维切片分别打包
    auto last_dim = input.size(ndim - 1);
    auto num_rows = input.numel() / last_dim;          // 前 N-1 维的 flat 元素数
    auto row_stride = last_dim * element_size;          // 每行字节数
    auto out_last_dim = (last_dim + 7) / 8;

    auto *in_ptr = static_cast<uint8_t *>(input.data_ptr());
    auto *out_ptr = output.data_ptr<uint8_t>();

    for (int64_t r = 0; r < num_rows; r++) {
      signbitspack(
          out_ptr + r * out_last_dim,
          in_ptr + r * row_stride,
          last_dim,
          element_size);
    }
  }

  return output;
}

PYBIND11_MODULE(TORCH_EXTENSION_NAME, m) {
  m.def("signbitspack", &signbitspack_forward, "Pack sign bits of each element into bits");
}