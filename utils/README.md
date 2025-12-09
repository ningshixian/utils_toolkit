# utils 目录说明

`utils` 目录下是一些通用的 Python 工具脚本，方便在不同项目中复用。下面按文件说明各自的功能和典型用途。

> 建议将本文件保存为 `utils/README.md` 方便查阅。

---

## args_util.py

命令行参数与配置加载工具。

- 使用 `argparse` 定义一组常用参数（环境、Apollo 配置、模型路径等）。
- 提供 `get_config_from_json(json_file)`，从 JSON 文件读取配置并转为 `DotMap` 便于点号访问。
- 模块导入时会直接解析命令行并读取 `ARGS.config`，生成全局变量 `ARGS / CONFIG / CONFIG_DICT`（使用时注意这一副作用）。

---

## async_util.py

异步/线程池工具封装。

- `AsyncUtil`：
  - `run_bg_task`：在后台线程池或协程中执行任务。
  - `async_run`：在线程池中异步执行同步函数。
  - `sync_run`：在同步环境中直接运行协程。
  - `run_jobs`：带并发控制和可选进度条（基于 `tqdm.asyncio`）地批量执行协程。
- `NestAsyncio`：封装 `nest_asyncio.apply()`，解决 REPL / Notebook 中事件循环不可重入的问题。

---

## check_socket_port.py

端口监控 + 服务自启脚本。

- 周期性检查本机 `127.0.0.1:8090` 是否可用。
- 一旦端口可用，就通过 `nohup gunicorn main:app ...` 启动 Uvicorn Worker 服务，并将日志重定向到 `logs/main.log`。
- 适合作为简单的“端口探活 + 自动拉起服务”脚本。

---

## concurrency_util.py

并发执行工具。

- `parallel_apply`：苏剑林风格的多进程/多线程队列式并行（基于 `multiprocessing` / `multiprocessing.dummy`）。适合对一个可迭代对象中的元素做无序并发处理，并支持回调。
- `thread_pool_apply`：使用 `ThreadPoolExecutor` 提交任务，按完成顺序输出结果，并统计平均耗时。
- `thread_pool_apply_2`：基于 `executor.map` 的线程池调用，**保证结果顺序与输入顺序一致**，并结合 `tqdm` 显示进度条。

---

## excel_util.py

基于 `pandas` 的 Excel 工具类。

- 数据结构：
  - `ColumnMapping`：原始列名 → 别名映射。
  - `SheetMapping`：文件名 → sheet 名映射。
  - `DataCollect`：一组数据 + 列映射 + sheet 名。
- `ExcelUtil` 提供：
  - `list_to_excel`：单个 `List[dict]` 导出为一个 Excel 文件（单 sheet）。
  - `multi_list_to_excel`：多组数据导出到同一 Excel 的多个 sheet。
  - `read_excel`：按列映射读取 Excel，为每行返回字典；可选择只取某些列、替换空值。
  - `merge_excel_files`：把多个 Excel 合并成一个文件，每个输入文件对应一个 sheet，并可通过 `SheetMapping` 重命名 sheet。

---

## file_io.py

通用文件 IO 和数据持久化工具。

- 文本按行读取：
  - `read_file_by_iter`：迭代器方式读取，支持：
    - 限制行数
    - 跳过空行
    - 自动 `json.loads` 每一行
  - `read_file_by_line`：返回列表，语义同上。
- 文本写入：
  - `write_file_by_line`：将 `list`（元素可为 `str/list/dict/set/int/float`）按行写入文件，自动做 JSON 序列化等。
- 序列化：
  - `load_from_pkl` / `dump_to_pkl`：pkl 文件的读写。
  - `load_from_json` / `dump_to_json`：JSON 文件的读写。
- 简单 Excel 操作：
  - `readExcel` / `writeExcel`：基于 `pandas` 的 Excel 读写辅助（功能相对 `excel_util` 更简单）。

---

## file_util.py

文件字节流与异步读写工具（适合 Web / API 场景）。

- `FileUtil.get_file_info`：
  - 支持传入文件路径或字节数据。
  - 返回 `(filename, file_bytes, mime_type)`，便于上传接口使用。
- `FileUtil.verify_file_ext`：校验文件后缀是否在允许集合中。
- 异步读写：
  - `aread_bytes`：异步读取整个文件为 bytes。
  - `awrite`：异步写入 bytes 到文件。
  - `read_bytes_chunked`：同步分块读取文件。
  - `aread_bytes_chunked`：异步分块读取文件（适合流式传输大文件）。

---

## gpu_util.py

PyTorch GPU 环境及显存管理工具。

- `setup_gpu_environment`：
  - 检查 `CUDA` 是否可用、PyTorch 版本、GPU 设备数量、NCCL 是否可用等。
  - 打印并返回一个包含设备信息的字典。
- `free_gpu_memory`：清理 PyTorch CUDA 缓存并触发 Python 垃圾回收。
- `occupy_all_gpus`：
  - 使用 `torch.multiprocessing` 在所有 GPU 上跑一个矩阵乘法死循环。
  - 可指定超时时间 `timeout`，用于压测 / 占用 GPU 资源。
- `atexit` 钩子：程序退出时自动调用 `free_gpu_memory`。

---

## locustin.py

基于 Locust 的接口压测脚本。

- `locustTask`：定义压测任务集合，对 `/recommend` 接口连续发送 POST 请求。
- `WebsiteUser(FastHttpUser)`：
  - 配置 `wait_time`、`host`，并绑定任务集合。
- 在 `__main__` 中给出单机压测命令示例：
  - `python3 -m locust -f locustin.py --headless -u 20 -r 2 -t 0h2m --html=./报告名.html`
- 还包含使用 `siege` 命令行压测的注释示例。

---

## plot_util.py

基于 Matplotlib 的通用画图工具（用于 AskData 的图形接口）。

- 主要用于将结构化数据（`labels + dataset`）转换为柱状图、折线图、水平柱形图等，并保存为本地 PNG。
- 设置中文字体、刻度、网格、图例等默认样式。
- `Plot4Parser`：
  - `line_plot`：多序列折线图，自动在折线节点上标注数值。
  - `bar_plot`：分组柱状图。
  - `barh_plot`：横向柱状图。
  - `table_plot`：层次柱状图（类似堆叠效果）。
- 每个方法都会把图保存到 `static/img_时间戳.png` 并返回图片路径。

---

## pprints.py

JSON / Python 对象的“漂亮打印”示例脚本。

- 展示 `pprint.pprint` 与普通 `print` 的差异：
  - 普通打印：复杂嵌套结构挤在一行。
  - 漂亮打印：自动换行缩进，便于调试和阅读。
- 可用于快速参考如何美化打印复杂 `dict` 或 JSON。

---

## re_util.py

正则表达式工具合集。

- `RegexUtil` 封装了大量常用正则模式和提取函数，包括：
  - 中文字符、双字节字符
  - 邮箱、HTTP/HTTPS URL
  - 中国大陆手机号、固定电话
  - 整数/浮点数（正负）、金额
  - QQ 号、邮编、身份证号、日期
  - 用户名（中英文、数字、下划线、减号）
  - IP 地址、HTML 标签、通用 URL、人民币金额等（部分来自 jionlp）。
- 提供两类方法：
  - `find_xxx` 系列：`find_emails` / `find_dates` 等，直接返回匹配结果列表。
  - `extract_xxx` 系列：支持返回文本及 `offset`（在原文中的位置），便于下游标注或高亮展示。

---

## serializer_util.py

模型序列化/反序列化工具。

- 目标：在以下几种数据形式之间互相转换：
  - `dict`
  - SQLAlchemy ORM 模型（继承自 `BaseOrmTable`）
  - Pydantic 模型（`BaseModel`）
  - `dataclass`
  - 以及上述对象的列表
- `SerializerUtil.data_to_model`：
  - 输入一个数据对象（或列表） + 目标模型类 `to_model`。
  - 自动根据类型调用 `to_dict()` / `model_dump()` / `asdict()` 等，构造目标模型对象。
- `SerializerUtil.model_to_data`：
  - 把 ORM / Pydantic / dataclass / RowMapping / 列表 等统一还原成 `dict` 或 `List[dict]`。

---

## sort_util.py

排序算法和概率重排工具。

- 实现了多种经典排序算法（对学习/面试场景有帮助）：
  - `bubble_sort`
  - `select_sort`
  - `insert_sort`
  - `merge_sort` / `merge_sort_r`
  - `quick_sort`
- `resort(probs)`：
  - 对概率列表进行重排，得到“排名序号”的列表。
  - 在需要把“概率最大排第 1”转成“每个元素在整体中的名次”时非常有用。

---

## time_util.py

时间工具类和计时装饰器。

- `timing_decorator`：
  - 用于给任意函数打上简单的运行时间统计（打印耗时）。
- `TimeUtil`（单例）：
  - 提供一整套常用时间操作：
    - 时间加减：`add_time` / `sub_time`
    - 字符串与 `datetime`、时间戳的互转
    - 获取昨天/明天、一周后、一月后等常用时间点
    - 获取本周、本月、本季度、本年起止日期
    - 判断是否工作日、计算两个日期之间的工作日数量等。

---

## tree_util.py

树形结构与扁平列表的互转工具。

- 将带有 `id/pid` 关系的列表转换为树：
  - `list_to_tree_dfs`：深度优先构造树（递归）。
  - `list_to_tree_bfs`：广度优先构造树（队列）。
  - 支持自定义父字段、子字段名，以及是否记录 `level` 层级。
- 将树结构扁平化：
  - `tree_to_list_dfs`：深度优先展开树为列表。
  - `tree_to_list_bfs`：广度优先展开树为列表。
- 常用于菜单、组织架构、分类树等场景。

---

## trie_tree.py

Trie 树及多模式匹配示例。

- `TrieTree`：
  - `build_trie_tree`：从词典构建 Trie。
  - `search`：在字符串头部做前向最大匹配，返回匹配长度和类型。
- 另外演示了几种常见的多模式匹配库：
  - `dictree_by_esm`：基于 `esm` 构建字典树并查询。
  - `dictree_by_ahocorasick`：基于 `ahocorasick` 的 Aho-Corasick 自动机。
  - `dictree_by_flashtext`：基于 `flashtext` 的快速关键词匹配。
- 适合做词典 NER、繁简体转换、敏感词检测等需要大量词匹配的任务。

---

## 使用建议

- 若作为库复用，建议按功能从对应模块中按需导入，如：

  ```python
  from utils.time_util import TimeUtil
  from utils.file_io import read_file_by_line
  from utils.excel_util import ExcelUtil, ColumnMapping