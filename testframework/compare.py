import tensorflow as tf
import torch


def compare_torch_impl(tensor1: torch.Tensor, tensor2: torch.Tensor) -> float:
    # 逐点比较两个张量，返回布尔张量
    equal_elements = tensor1 == tensor2

    # 计算相等元素的比率
    equal_ratio = torch.sum(equal_elements).item() / equal_elements.numel()
    return equal_ratio


def compare_tf_impl(tensor1: tf.Tensor, tensor2: tf.Tensor) -> float:
    equal_elements = tf.equal(tensor1, tensor2)
    equal_ratio = tf.reduce_sum(tf.cast(equal_elements, tf.float32)) / tf.size(
        tensor1, out_type=tf.float32
    )
    return equal_ratio.numpy()


if __name__ == "__main__":
    actual = [0.99, 0.99, 0.99, 1.0, 1.0]
    golden = [1.0, 1.0, 1.0, 1.0, 1.0]

    actual_torch = torch.tensor(actual)
    golden_torch = torch.tensor(golden)
    actual_tf = tf.constant(actual)
    golden_tf = tf.constant(golden)

    equal_ratio_torch = compare_torch_impl(actual_torch, golden_torch)
    equal_ratio_tf = compare_tf_impl(actual_tf, golden_tf)

    print(f"相等的比率 (torch): {equal_ratio_torch}")
    print(f"相等的比率 (tf): {equal_ratio_tf}")
