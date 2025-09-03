"""
JSON 和 Python 对象的漂亮打印问题：查看复杂的 JSON 或字典数据时很混乱。 
解决方案：使用 pprint 模块。
"""
import json
from pprint import pprint

# 假设有一个复杂的嵌套字典或JSON字符串
complex_data = {
    'name': 'John', 'age': 30, 'pets': [
        {'type': 'dog', 'name': 'Spot'}, 
        {'type': 'cat', 'name': 'Fluffy'}
    ], 
    'address': {'street': '123 Main St', 'city': 'Anytown'}
}

print("普通打印:")
print(complex_data) # 一行显示，难以阅读

print("\n漂亮打印:")
pprint(complex_data, indent=4, width=50) # 格式化输出，清晰易读

# 如果是JSON字符串，可以先加载
# json_data = json.loads(json_string)
# pprint(json_data)

