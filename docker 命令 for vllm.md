docker 命令

```
# 创建一个新的容器并运行
# 设置--rm选项，这样在容器退出时就能够自动清理容器内部的文件系统
# https://blog.csdn.net/BREATH57/article/details/125389139
docker run --gpus all -it -p 9001:9001 --ipc=host nvcr.io/nvidia/pytorch:23.10-py3
# 列出所有容器
docker ps -a
docker container ls
# 进入容器
docker attach container-id

- 想退出但是保持容器运行，按 CTRL+P && CTRL+Q 
- 退出，并关闭停止容器，按CTRL+D或者输入exit再回车
```

http://172.24.131.101:9001/