import pandas as pd
from collections import defaultdict
from tqdm import tqdm
from logzero import logger
def get_chinese_characters():
    """获取所有常用汉字 (基本汉字: U+4E00-U+9FFF)"""
    chinese_chars = []
    for code_point in range(0x4E00, 0x9FFF + 1):
        char = chr(code_point)
        chinese_chars.append(char)
    return chinese_chars

# 获取所有基本汉字
all_chinese = get_chinese_characters()
print(f"基本汉字数量: {len(all_chinese)}")  # 20992 个
names=['铃','锁','锦','镜','钰','金']
loc = [1,1,1,1,1,0]
csv = pd.read_csv('stoke.dat',header=None,sep='|')
stok_map = {}
stok_list = defaultdict(list)
for i in range(len(csv)):
    row = csv.iloc[i]
    text = row[1]
    stok = row[2]
    stok_map[text] = stok
    stok_list[stok].append(text)
ans = []
ans.append("名称,笔画")
for taget in [24,31,35]:#总笔画
    remain = taget-14
    for l,name in tqdm(list(zip(loc,names)),desc=f'{remain}_{taget}'):
        name_stock = stok_map[name]   
        leave_stock = remain - name_stock
        if leave_stock<0:
            continue
        for char in stok_list[leave_stock]:
            if l==0:
                ans.append(f'{name+char}')
            else:
                ans.append(f'{char+name}')
with open('可选名字.txt','w') as f:
    f.write('\n'.join(ans))

         