# import os
# os.environ["CUDA_VISIBLE_DEVICES"] = "0,1"
import time
import torch
import torch.multiprocessing as mp 
import atexit
import gc


def setup_gpu_environment():
    """
    检查GPU环境并返回设备信息
    """
    # 检查CUDA是否可用
    cuda_available = torch.cuda.is_available()
    print(f"CUDA是否可用: {cuda_available}")
    
    # 查看PyTorch版本
    pytorch_version = torch.__version__
    print(f"PyTorch版本: {pytorch_version}")
    
    device_info = {
        "cuda_available": cuda_available,
        "pytorch_version": pytorch_version
    }
    
    device = "cuda" if cuda_available else "cpu"
    device_info["device"] = device
    
    if device == "cuda":
        # 查看当前使用的GPU设备名称：
        gpu_name = torch.cuda.get_device_name()
        print(f"GPU设备名称: {gpu_name}")
        
        # 查看CUDA版本和设备数量
        cuda_version = torch.version.cuda
        device_count = torch.cuda.device_count()
        print(f"CUDA版本: {cuda_version}, GPU设备数量: {device_count}")
        
        # 查看剩余GPU显存：
        reserved_memory = torch.cuda.memory_reserved()
        allocated_memory = torch.cuda.memory_allocated()
        free_memory = reserved_memory - allocated_memory
        print(f"剩余GPU显存: {free_memory}")
        
        # 查看当前使用的GPU设备索引：
        current_device = torch.cuda.current_device()
        print(f"当前GPU设备索引: {current_device}")
        
        # 检查NCCL是否可用
        nccl_available = torch.cuda.nccl.is_available(torch.rand(10).cuda())
        print(f"NCCL 是否可用: {nccl_available}")
        
        device_info.update({
            "gpu_name": gpu_name,
            "cuda_version": cuda_version,
            "device_count": device_count,
            "free_memory": free_memory,
            "current_device": current_device,
            "nccl_available": nccl_available
        })
    
    return device_info


def free_gpu_memory():
    """
    释放GPU缓存，以及触发Python的垃圾回收
    """
    try:
        # 检查是否有可用的CUDA设备
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        gc.collect()
    except Exception as e:
        print(f"清理内存时出错: {e}")


@atexit.register
def clean():
    """注册退出时执行清理函数"""
    free_gpu_memory()


# GrabGPU 强制跑满GPU，避免显卡被释放
def occupy_all_gpus(tensor_size=(100, 100), timeout=None):
    """
    占用所有可用GPU的函数
    
    Args:
        tensor_size (tuple): 用于计算的张量大小，默认为(100, 100)
        timeout (float): 超时时间（秒），如果为None则无限运行，默认为None
    """
    
    # 定义一个占满单个GPU的函数
    def intensive_computation(device_id, tensor_size, timeout):
        # 设置当前进程使用的设备
        device = torch.device(f'cuda:{device_id}')
        # 创建一个大型张量并执行矩阵乘法
        large_tensor = torch.randn(tensor_size, device=device)
        start_time = time.time() if timeout else None
        
        while True:
            _ = torch.matmul(large_tensor, large_tensor)
            # 检查是否超时
            if timeout and (time.time() - start_time) > timeout:
                break

    # PyTorch的多进程启动方式
    mp.set_start_method('spawn', force=True)

    # 获得可用的GPU数量
    num_gpus = torch.cuda.device_count()

    # 为每个GPU创建一个进程
    processes = []
    for i in range(num_gpus):
        p = mp.Process(target=intensive_computation, args=(i, tensor_size, timeout))
        p.start()
        processes.append(p)

    # 等待所有进程完成
    for p in processes:
        p.join()


# 使用示例
if __name__ == "__main__":
    # 设置GPU环境
    info = setup_gpu_environment()
    print(f"设备信息: {info}")
    
    # 在需要时释放GPU内存
    free_gpu_memory()

    # 占用所有GPU，运行60秒后停止
    occupy_all_gpus(tensor_size=(500, 500), timeout=60)
    
    # 或者无限运行直到手动停止
    # occupy_all_gpus()
