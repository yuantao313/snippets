import unittest
import torch
import signbitspack


class TestSignBitsPackCorrectness(unittest.TestCase):
    """符号位打包正确性测试"""

    def test_float32(self):
        x = torch.tensor([1.0, -2.0, 3.0, -4.0, 5.0, -6.0, 7.0, -8.0], dtype=torch.float32)
        packed = signbitspack.signbitspack(x)
        # 符号位: 0,1,0,1,0,1,0,1 -> 0b01010101 = 0x55
        self.assertEqual(packed.numel(), 1)
        self.assertEqual(packed[0].item(), 0x55)

    def test_int8(self):
        x = torch.tensor([-1, -1, -1, -1, 1, 1, 1, 1], dtype=torch.int8)
        packed = signbitspack.signbitspack(x)
        # 符号位: 1,1,1,1,0,0,0,0 -> 0b11110000 = 0xf0
        self.assertEqual(packed[0].item(), 0xf0)

    def test_int64(self):
        x = torch.tensor([1, -1, 1, -1, 1, -1, 1, -1], dtype=torch.int64)
        packed = signbitspack.signbitspack(x)
        self.assertEqual(packed[0].item(), 0x55)

    def test_float16(self):
        x = torch.tensor([1.0, 1.0, 1.0, 1.0, -1.0, -1.0, -1.0, -1.0], dtype=torch.float16)
        packed = signbitspack.signbitspack(x)
        # 符号位: 0,0,0,0,1,1,1,1 -> 0b00001111 = 0x0f
        self.assertEqual(packed[0].item(), 0x0f)

    def test_more_than_8_elements(self):
        # 12 个元素，打包成 2 个 byte
        x = torch.tensor([1.0, -1.0] * 6, dtype=torch.float32)
        packed = signbitspack.signbitspack(x)
        self.assertEqual(packed.numel(), 2)
        # 前8个: 0,1,0,1,0,1,0,1 -> 0x55
        # 后4个: 0,1,0,1 -> 高位左对齐 0b0101 << 4 = 0x50
        self.assertEqual(packed[0].item(), 0x55)
        self.assertEqual(packed[1].item(), 0x50)


class TestSignBitsPackShape(unittest.TestCase):
    """多维 shape 支持测试"""

    def test_2d_shape(self):
        x = torch.tensor([[1.0, -2.0, 3.0, -4.0, 5.0, -6.0, 7.0, -8.0],
                          [-1.0, 2.0, -3.0, 4.0, -5.0, 6.0, -7.0, 8.0]], dtype=torch.float32)
        packed = signbitspack.signbitspack(x)
        self.assertEqual(packed.shape, (2, 1))
        # 第0行符号位: 0,1,0,1,0,1,0,1 -> 0x55
        # 第1行符号位: 1,0,1,0,1,0,1,0 -> 0xaa
        self.assertEqual(packed[0, 0].item(), 0x55)
        self.assertEqual(packed[1, 0].item(), 0xaa)

    def test_3d_shape(self):
        x = torch.tensor([[[ 1.0, -1.0] * 8,   # [0,0]: 0,1,0,1,... → 0x55, 0x55
                           [-1.0,  1.0] * 8,   # [0,1]: 1,0,1,0,... → 0xaa, 0xaa
                           [ 1.0,  1.0] * 8],  # [0,2]: 0,0,0,0,... → 0x00, 0x00
                          [[-1.0, -1.0] * 8,   # [1,0]: 1,1,1,1,... → 0xff, 0xff
                           [ 1.0, -1.0] * 8,   # [1,1]: 0,1,0,1,... → 0x55, 0x55
                           [-1.0,  1.0] * 8]], # [1,2]: 1,0,1,0,... → 0xaa, 0xaa
                         dtype=torch.float32)  # (2,3,16)
        packed = signbitspack.signbitspack(x)
        self.assertEqual(packed.shape, (2, 3, 2))
        expected = [[[0x55, 0x55], [0xaa, 0xaa], [0x00, 0x00]],
                    [[0xff, 0xff], [0x55, 0x55], [0xaa, 0xaa]]]
        for i in range(2):
            for j in range(3):
                for k in range(2):
                    self.assertEqual(packed[i, j, k].item(), expected[i][j][k])

    def test_non_multiple_last_dim(self):
        """最后一维不是 8 的倍数"""
        x = torch.tensor([[1.0, -2.0, 3.0, -4.0, 5.0],
                          [-1.0, 2.0, -3.0, 4.0, -5.0]], dtype=torch.float32)
        packed = signbitspack.signbitspack(x)
        self.assertEqual(packed.shape, (2, 1))
        # 第0行: 0,1,0,1,0 -> 高位左对齐 0b01010 << 3 = 0x50
        # 第1行: 1,0,1,0,1 -> 高位左对齐 0b10101 << 3 = 0xa8
        self.assertEqual(packed[0, 0].item(), 0x50)
        self.assertEqual(packed[1, 0].item(), 0xa8)

    def test_scalar(self):
        """0-dim 标量"""
        x = torch.tensor(-3.0, dtype=torch.float32)
        packed = signbitspack.signbitspack(x)
        self.assertEqual(packed.shape, ())
        # -3.0: sign bit = 1, 打包后: 0b10000000 = 0x80
        self.assertEqual(packed.item(), 0x80)


class TestSignBitsPackTypeCheck(unittest.TestCase):
    """输入类型校验测试"""

    def test_unsigned_types_rejected(self):
        unsigned_types = [
            ("uint8", torch.uint8),
            ("uint16", torch.uint16),
            ("uint32", torch.uint32),
            ("uint64", torch.uint64),
        ]
        for name, dtype in unsigned_types:
            with self.subTest(dtype=name):
                x = torch.tensor([1, 2, 3], dtype=dtype)
                with self.assertRaises(RuntimeError):
                    signbitspack.signbitspack(x)

    def test_complex_types_rejected(self):
        complex_types = [
            ("complex32", torch.complex32),
            ("complex64", torch.complex64),
            ("complex128", torch.complex128),
        ]
        for name, dtype in complex_types:
            with self.subTest(dtype=name):
                x = torch.tensor([1 + 2j, 3 + 4j], dtype=dtype)
                with self.assertRaises(RuntimeError):
                    signbitspack.signbitspack(x)

    def test_bool_rejected(self):
        x = torch.tensor([True, False, True], dtype=torch.bool)
        with self.assertRaises(RuntimeError):
            signbitspack.signbitspack(x)


if __name__ == "__main__":
    unittest.main(verbosity=2)