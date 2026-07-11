from setuptools import setup
from torch.utils.cpp_extension import BuildExtension, CppExtension
import os
import subprocess

impl_dir = os.path.dirname(os.path.abspath(__file__))

# 获取 macOS SDK 路径，用于 C++ 标准库头文件查找
sdk_path = subprocess.run(
    ["xcrun", "--show-sdk-path"], capture_output=True, text=True
).stdout.strip()

extra_compile_args = ["-O2"]
if sdk_path:
    extra_compile_args += [
        f"-cxx-isystem{sdk_path}/usr/include/c++/v1",
    ]

setup(
    name="signbitspack",
    ext_modules=[
        CppExtension(
            name="signbitspack",
            sources=[
                os.path.join(impl_dir, "signbitspack_torch.cpp"),
                os.path.join(impl_dir, "signbitspack_impl.cpp"),
            ],
            extra_compile_args=extra_compile_args,
        ),
    ],
    cmdclass={"build_ext": BuildExtension},
)