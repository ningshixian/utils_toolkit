import subprocess

def run_command(command):
    """执行系统命令
    一个通用的“执行系统命令并打印输出”的小工具，带超时时间"""
    try:
        # capture_output=True 捕获输出，text=True 返回字符串而非字节
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)
        print("STDOUT:")
        print(result.stdout)
        if result.stderr:
            print("STDERR:")
            print(result.stderr)
        print(f"返回码: {result.returncode}")
    except subprocess.TimeoutExpired:
        print("命令执行超时！")

# 使用示例
run_command("dir") # Windows
# run_command("ls -l") # Linux/Mac
