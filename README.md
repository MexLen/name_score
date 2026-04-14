# 姓名打分程序

基于五格剖象法与三才配置的姓名评分工具，通过爬取卜易居网站获取专业的姓名评分信息。

## 简介

本程序是一个姓名评分工具，通过整合卜易居网站的在线评分功能，为用户提供详细的姓名分析。程序能够获取姓名的总分、五格运势（天格、人格、地格、外格、总格）、三才配置、基础运、成功运和社交运等详细信息。

## 安装

### 环境要求

- Python 3.x
- 网络连接（用于访问卜易居网站）

### 依赖安装

```bash
pip install pandas requests beautifulsoup4 tqdm
```

### 额外依赖

程序依赖 `pairless` 库进行批量处理，请确保已安装：

```bash
pip install pairless
```

## 使用

### 基本用法

```python
from name_score import calculate_name_score

# 计算单个姓名评分
result = calculate_name_score("张", "三", fetch_online=True)
print(result)
```

### 批量评分

```python
from name_score import calculate_name_score
import json

names = ["张三", "李四", "王五"]
results = []

for name in names:
    last_name = name[0]
    first_name = name[1:]
    result = calculate_name_score(last_name, first_name, fetch_online=True)
    results.append(result)
    print(f"{name}: {result['卜易居评分']}分")

# 保存结果
with open('results.json', 'w', encoding='utf-8') as f:
    json.dump(results, f, indent=4, ensure_ascii=False)
```

## 接口

### calculate_name_score

计算姓名得分的主函数。

| 属性 | 类型 | 描述 | 是否必填 | 默认值 |
|------|------|------|----------|--------|
| last_name | str | 姓氏 | 是 | 无 |
| first_name | str | 名字 | 是 | 无 |
| target_gender | str | 目标性别，"girl" 或 "boy" | 否 | None |
| fetch_online | bool | 是否爬取卜易居在线评分 | 否 | True |

### fetch_buyiju_score

爬取卜易居网站的名字评分（包含详细的三才解析和五格运势）。

| 属性 | 类型 | 描述 | 是否必填 | 默认值 |
|------|------|------|----------|--------|
| last_name | str | 姓氏 | 是 | 无 |
| first_name | str | 名字 | 是 | 无 |

## 返回值格式

```json
{
  "姓名": "张三",
  "卜易居评分": 85.5,
  "详细信息": {
    "总分": 85.5,
    "天格": {
      "数值": "11",
      "五行": "木"
    },
    "人格": {
      "数值": "12",
      "五行": "木"
    },
    "地格": {
      "数值": "13",
      "五行": "火"
    },
    "外格": {
      "数值": "14",
      "五行": "火"
    },
    "总格": {
      "数值": "23",
      "五行": "火"
    },
    "五格运势": {
      "天格": {
        "数理": "11",
        "吉凶": "吉",
        "签语": "旱苗逢雨",
        "含义": "万物回春，重新发展"
      },
      "人格": {
        "数理": "12",
        "吉凶": "凶",
        "签语": "掘井无泉",
        "含义": "薄弱无力，孤立无援"
      }
    },
    "三才配置": "木木火",
    "三才解析": "配置良好，基础稳固，易得成功",
    "运势分析": {
      "基础运": {
        "解析": "基础运良好，可得贵人相助",
        "吉凶": "吉"
      },
      "成功运": {
        "解析": "成功运较佳，事业易成",
        "吉凶": "吉"
      },
      "社交运": {
        "解析": "社交运一般，需努力改善人际关系"
      }
    }
  }
}
```

## 示例

### 示例 1：单个姓名评分

```python
from name_score import calculate_name_score

result = calculate_name_score("李", "明", fetch_online=True)
print(f"姓名: {result['姓名']}")
print(f"评分: {result['卜易居评分']}分")
print(f"三才配置: {result['详细信息'].get('三才配置', '无')}")
```

### 示例 2：批量评分并导出

```python
from name_score import calculate_name_score
import pandas as pd
import json
import time
from tqdm import tqdm

# 姓名列表
names = ["张三", "李四", "王五", "赵六", "钱七"]
results = []

for name in tqdm(names, desc="评分进度"):
    last_name = name[0]
    first_name = name[1:]
    result = calculate_name_score(last_name, first_name, fetch_online=True)
    results.append(result)
    time.sleep(1)  # 避免请求过于频繁

# 保存为 JSON
with open('name_scores.json', 'w', encoding='utf-8') as f:
    json.dump(results, f, indent=4, ensure_ascii=False)

# 保存为 CSV
df = pd.DataFrame(results)
df.to_csv('name_scores.csv', index=False, encoding='gbk')

print("评分完成！结果已保存为 name_scores.json 和 name_scores.csv")
```

### 示例 3：查看详细运势

```python
from name_score import calculate_name_score
import json

result = calculate_name_score("王", "芳", fetch_online=True)

# 打印详细信息
print(json.dumps(result['详细信息'], indent=4, ensure_ascii=False))

# 查看五格运势
if '五格运势' in result['详细信息']:
    print("\n五格运势分析:")
    for wuge, info in result['详细信息']['五格运势'].items():
        print(f"\n{wuge}:")
        for key, value in info.items():
            print(f"  {key}: {value}")
```

## 注意事项

1. **网络依赖**：本程序需要网络连接才能获取卜易居的评分数据。
2. **请求频率**：为了避免被网站封禁，建议在批量评分时适当增加请求间隔时间。
3. **数据准确性**：评分数据来源于卜易居网站，如有变更可能导致程序无法正常工作。
4. **字符编码**：保存 CSV 文件时使用 GBK 编码以确保中文正常显示。

## 许可证

本项目仅供学习和研究使用。
