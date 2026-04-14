"""
姓名打分程序 (基于五格剖象法与三才配置)
整合 stoke.dat 笔画数据
"""

import json

import pandas as pd
import requests
from bs4 import BeautifulSoup
import time



def fetch_buyiju_score(last_name, first_name):
    """
    爬取卜易居网站的名字评分（包含详细的三才解析和五格运势）
    返回: (评分, 详细信息) 或 (None, 错误信息)
    """
    try:
        # 卜易居测名接口（正确的接口）
        url = "https://xmcs.buyiju.com/dafen.php"
        
        # 构建请求参数
        params = {
            'xs': last_name,
            'mz': first_name,
            'action': 'test'
        }
        
        # 设置请求头，模拟浏览器访问
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Referer': 'https://www.buyiju.com/cm/',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Connection': 'keep-alive',
        }
        
        # 发送POST请求
        response = requests.post(url, data=params, headers=headers, timeout=10)
        response.encoding = 'utf-8'
        
        if response.status_code != 200:
            return None, f"请求失败，状态码: {response.status_code}"
        
        # 解析HTML
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 提取评分信息
        score_info = {}
        
        # 查找总分
        import re
        for div in soup.find_all('div'):
            text = div.get_text(strip=True)
            score_match = re.search(r'(\d+\.?\d*)\s*分', text)
            if score_match:
                score = float(score_match.group(1))
                if 50 <= score <= 100:
                    score_info['总分'] = score
                    break
        
        # 查找五格详细信息
        wuge_keywords = ['天格', '人格', '地格', '外格', '总格']
        for keyword in wuge_keywords:
            # 查找包含关键词的段落
            elements = soup.find_all(string=re.compile(f'{keyword}\\d+'))
            for elem in elements:
                parent = elem.parent if hasattr(elem, 'parent') else None
                if parent:
                    text = parent.get_text(strip=True)
                    # 提取数字和五行
                    numbers = re.findall(r'(\d+)', text)
                    wuxing = re.findall(r'([金木水火土])', text)
                    if numbers:
                        wuge_info = {
                            '数值': numbers[0]
                        }
                        if wuxing:
                            wuge_info['五行'] = wuxing[0]
                        score_info[keyword] = wuge_info
        
        # 查找五格运势详细解析
        read_content = soup.find('div', class_='read-content')
        if read_content:
            # 提取每个格的详细解析
            wuge_details = {}
            
            # 辅助函数：清理HTML标签并提取有用信息
            def extract_wuge_info(pattern, wuge_name):
                """提取五格信息"""
                match = re.search(pattern, str(read_content), re.DOTALL)
                if match:
                    text = match.group(0)
                    # 只提取到下一个<B>标签之前的内容
                    text = re.split(r'<B>', text)[0]
                    # 移除HTML标签
                    text = re.sub(r'<[^>]+>', '', text)
                    # 移除多余的空白
                    text = re.sub(r'\s+', ' ', text).strip()
                    
                    # 提取数理
                    shuli_match = re.search(r'『数理』：\[([^\]]+)\]\s+([^\[]+)\[([^\]]+)\]', text)
                    shuli = None
                    jixiong = None
                    if shuli_match:
                        shuli = shuli_match.group(1)
                        jixiong = shuli_match.group(3)
                    
                    # 提取签语
                    qianyu_match = re.search(r'『签语』：([^\n]+)', text)
                    qianyu_text = qianyu_match.group(1).strip() if qianyu_match else None
                    
                    # 提取含义
                    hanyi_match = re.search(r'『含义』：([^\n]+)', text)
                    hanyi_text = hanyi_match.group(1).strip() if hanyi_match else None
                    
                    info = {
                        '数理': shuli,
                        '吉凶': jixiong,
                        '签语': qianyu_text,
                        '含义': hanyi_text
                    }
                    
                    # 移除None值
                    info = {k: v for k, v in info.items() if v is not None}
                    
                    return info
                return None
            
            # 提取五格运势
            wuge_details['天格'] = extract_wuge_info(r'天格\d+所示之先天运.*?(?=<B>|$)', '天格')
            wuge_details['人格'] = extract_wuge_info(r'人格\d+所示之主运.*?(?=<B>|$)', '人格')
            wuge_details['地格'] = extract_wuge_info(r'地格\d+所示之前运.*?(?=<B>|$)', '地格')
            wuge_details['外格'] = extract_wuge_info(r'外格\d+所示之副运.*?(?=<B>|$)', '外格')
            wuge_details['总格'] = extract_wuge_info(r'总格\d+所示之后运.*?(?=<B>|$)', '总格')
            
            score_info['五格运势'] = wuge_details
        
        # 查找三才配置详细解析
        sancai_pattern = re.compile(r'三才配置.*?卜易居解析：.*?(?=<B>|$)', re.DOTALL)
        sancai_match = sancai_pattern.search(str(read_content))
        if sancai_match:
            sancai_text = sancai_match.group(0).strip()
            # 提取三才配置（如：金金木）
            sancai_config = re.search(r'([金木水火土]{3})', sancai_text)
            if sancai_config:
                score_info['三才配置'] = sancai_config.group(1)
            
            # 提取解析内容
            sancai_analysis = re.search(r'卜易居解析：(.*?)(?:\(|$)', sancai_text, re.DOTALL)
            if sancai_analysis:
                score_info['三才解析'] = sancai_analysis.group(1).strip()
        
        # 查找基础运、成功运、社交运
        yunshi_info = {}
        
        # 基础运
        jichu_pattern = re.compile(r'<B>基础运</B>：([^<]+)', re.DOTALL)
        jichu_match = jichu_pattern.search(str(read_content))
        if jichu_match:
            jichu_text = jichu_match.group(1).strip()
            # 提取吉凶
            jichu_jixiong = re.search(r'（([^)]+)）', jichu_text)
            if jichu_jixiong:
                yunshi_info['基础运'] = {
                    '解析': jichu_text,
                    '吉凶': jichu_jixiong.group(1)
                }
        
        # 成功运
        chenggong_pattern = re.compile(r'<B>成功运</B>：([^<]+)', re.DOTALL)
        chenggong_match = chenggong_pattern.search(str(read_content))
        if chenggong_match:
            chenggong_text = chenggong_match.group(1).strip()
            # 提取吉凶
            chenggong_jixiong = re.search(r'（([^)]+)）', chenggong_text)
            if chenggong_jixiong:
                yunshi_info['成功运'] = {
                    '解析': chenggong_text,
                    '吉凶': chenggong_jixiong.group(1)
                }
        
        # 社交运
        shejiao_pattern = re.compile(r'<B>社交运</B>：([^<]+)', re.DOTALL)
        shejiao_match = shejiao_pattern.search(str(read_content))
        if shejiao_match:
            shejiao_text = shejiao_match.group(1).strip()
            yunshi_info['社交运'] = {
                '解析': shejiao_text
            }
        
        if yunshi_info:
            score_info['运势分析'] = yunshi_info
        
        # 保存原始HTML用于调试
        if not score_info:
            with open('/Users/mix/ai_helper/debug_buyiju_response.html', 'w', encoding='utf-8') as f:
                f.write(response.text)
        
        if score_info:
            return score_info.get('总分', None), score_info
        else:
            return None, "未找到评分信息，可能是网站结构已变化"
            
    except requests.exceptions.Timeout:
        return None, "请求超时"
    except requests.exceptions.RequestException as e:
        return None, f"网络请求错误: {str(e)}"
    except Exception as e:
        return None, f"解析错误: {str(e)}"

def calculate_name_score(last_name, first_name, target_gender=None, fetch_online=True):
    """
    主函数：计算姓名得分（只保留卜易居在线评分）
    target_gender: "girl" 或 "boy"，不指定则不计算性别评分
    fetch_online: 是否爬取卜易居在线评分（默认为True）
    """
    # 爬取卜易居在线评分
    online_score, online_info = fetch_buyiju_score(last_name, first_name)
    
    if not online_score:
        return {"error": "无法获取卜易居评分，请检查网络连接"}
    
    result = {
        "姓名": f"{last_name}{first_name}",
        "卜易居评分": online_score,
        "详细信息": online_info
    }
    
    return result

if __name__ == "__main__":    
    print("\n" + "=" * 50)
    print("测试4: 爬取卜易居在线评分（需要网络连接）")
    print("=" * 50)
    print("正在爬取卜易居评分，请稍候...")
    names="""月锦书锦凤锦岚铃芸铃丹锦云锦艺锦岚钰金柔金秋婉铃婕铃婵铃雪铃婉钰婵钰菁钰雪钰金滢金瑗金筠金韵金颖金蓓玉锁梦铃怡锦枝锦画锦诗锦雨锦尐锦文锦木锦妍铃秀铃妍钰金姣金娅金娜金洁金珊金眉金茜淑铃知锦萍钰依锦茕锦金姚金意金娇金娆金娫"""
    from pairless import group_by_n
    import time
    from tqdm import tqdm
    import random
    ans = []
    
    for name_group in tqdm(list(names)>>group_by_n(2)):
        name = "翟"+''.join(name_group)            
        print(name)
        result = calculate_name_score("翟", ''.join(name_group), fetch_online=True)
        ans.append(result)        
        # print(json.dumps(ans, indent=4, ensure_ascii=False))
        time.sleep(random.random()*10)
    with open('/Users/mix/ai_helper/name_score.json', 'w', encoding='utf-8') as f:
        json.dump(ans, f, indent=4, ensure_ascii=False)
    pd.DataFrame(ans).to_csv('/Users/mix/ai_helper/name_score.csv', index=False,encoding='gbk')