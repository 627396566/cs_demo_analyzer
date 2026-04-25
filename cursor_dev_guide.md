# **CS Demo 分析工具 (基于 awpy & LLM) \- Cursor 开发说明书**

## **1\. 项目概述 (Project Overview)**

本项目旨在开发一个自动化的 CS (Counter-Strike) Demo 数据分析与战报生成工具。

核心架构采用**极度颗粒化的微模块设计**：利用开源库 awpy 解析 .dem 文件，将**每一个数据指标都拆分为一个独立的 Python 脚本**。每个脚本独立执行并返回标准化字典数据，最终由一个主控程序自动遍历加载所有脚本的输出，合并为完整的 JSON，并调用大语言模型（LLM）API 生成自然语言战报。

### **1.1 技术栈**

* **语言**: Python 3.10+  
* **核心库**: awpy (解析 Demo), pandas, numpy (数据处理)  
* **输出格式**: JSON (模块间数据传递)  
* **LLM 接口**: OpenAI API / Anthropic API / Gemini API (任选其一)

## **2\. 项目目录结构设计 (Directory Structure)**

请 Cursor 在开发时严格遵循以下微模块化目录结构：

cs\_demo\_analyzer/  
│  
├── data/                   \# 存放原始 .dem 文件  
├── outputs/                \# 存放合并后的 JSON 数据和最终报告  
│   ├── full\_match\_data.json  
│   └── final\_report.md  
│  
├── core/                   \# 核心支撑逻辑  
│   ├── \_\_init\_\_.py  
│   ├── parser.py           \# 负责调用 awpy 解析 demo，返回包含多个 DataFrame 的字典  
│   └── aggregator.py       \# 动态扫描 metrics/ 目录，执行所有分析脚本并合并结果  
│  
├── metrics/                \# ★ 独立指标算法目录 (每一个指标为一个单独的 .py 文件)  
│   ├── \_\_init\_\_.py  
│   ├── team/               \# \--- 团队能力指标 \---  
│   │   ├── map\_control.py               
│   │   ├── advantage\_conversion.py      
│   │   ├── eco\_win\_rate.py              
│   │   ├── utility\_economy.py           
│   │   ├── first\_kill\_time.py           
│   │   ├── plant\_defuse\_rate.py         
│   │   └── trade\_kill\_spacing.py        
│   │  
│   ├── player/             \# \--- 个人能力指标 \---  
│   │   ├── basic\_stats.py               
│   │   ├── kast\_calculator.py           
│   │   ├── hitbox\_distribution.py       
│   │   ├── time\_to\_kill.py              
│   │   ├── trade\_efficiency.py          
│   │   ├── engagement\_distance.py       
│   │   ├── multikill\_rate.py            
│   │   ├── opening\_duel.py              
│   │   └── clutch\_win\_rate.py           
│   │  
│   ├── utility/            \# \--- 进阶道具有效性 \---  
│   │   ├── key\_utility\_win\_rate.py      
│   │   ├── area\_denial\_time.py          
│   │   ├── entry\_conversion.py          
│   │   ├── enemy\_blind\_time.py          
│   │   ├── team\_flash\_rate.py           
│   │   └── he\_damage\_avg.py             
│   │  
│   └── tactical/           \# \--- 战术有效性 \---  
│       ├── zone\_control\_win\_rate.py     
│       ├── default\_vs\_execute.py        
│       ├── fake\_attack\_success.py       
│       └── plant\_position\_yield.py      
│  
├── llm\_generator.py        \# 读取 full\_match\_data.json，调用 LLM 生成最终战报  
├── main.py                 \# 主程序入口 (调用 parser \-\> aggregator \-\> llm\_generator)  
└── requirements.txt        \# 依赖清单

## **3\. 各微模块功能与业务说明 (Micro-Modules Description)**

请 Cursor 仔细阅读以下每个模块的业务含义，在编写具体脚本时准确贴合 CS 实战逻辑：

### **3.1 团队能力指标 (metrics/team/)**

* **map\_control.py (地图控制能力):** 评估队伍对地图关键区域的控制与推进情况，可通过 Tick 坐标的凸包面积或特定区域占据人数计算。  
* **advantage\_conversion.py (人数优劣势转化):** 计算拿首杀后(5v4)与被首杀后(4v5)的回合胜率，反映队伍扩大优势与残局韧性。  
* **eco\_win\_rate.py (经济劣势局胜率):** 统计强起局或半甲手枪局的翻盘胜率。  
* **utility\_economy.py (道具经济转化):** 购买道具的总花费与实际造成的伤害/致盲收益的比值。  
* **first\_kill\_time.py (场均首杀时间):** 统计每回合发生第一次击杀的平均时间，判断队伍偏向快攻（Rush）还是慢速默认控图。  
* **plant\_defuse\_rate.py (安放/拆除率):** 进点后的炸弹守包成功率，以及CT方的回防拆弹成功率。  
* **trade\_kill\_spacing.py (补枪空间流):** 发生击杀时，计算阵亡玩家与其最近存活队友的三维欧氏距离，量化团队走位是否脱节。

### **3.2 个人能力指标 (metrics/player/)**

* **basic\_stats.py (基础数据):** 计算 K/D（击杀死亡比）与 ADR（回合平均造成伤害）。  
* **kast\_calculator.py (KAST计算器):** 统计包含击杀(Kill)、助攻(Assist)、存活(Survive)或死后被队友补枪(Trade)的回合占总回合的百分比。  
* **hitbox\_distribution.py (击中部位分布):** 爆头率及命中胸部、腹部、腿部的概率分布。  
* **time\_to\_kill.py (秒杀能力/TTK):** 开枪到击杀的时间差（基于 weapon\_fire 到 player\_death 的 tick 差计算）。  
* **trade\_efficiency.py (补枪效率):** 队友倒下后，该玩家在极短时间（如 3 秒内）迅速击杀凶手完成补枪的成功率。  
* **engagement\_distance.py (平均交火距离):** 判断玩家倾向于近战突破（冲锋枪/步枪近战）还是远距离架枪（狙击手）。  
* **multikill\_rate.py (多杀占比):** 单回合完成双杀及以上的比例，体现选手爆发力。  
* **opening\_duel.py (首发交火):** 首杀尝试率（参与全场第一枪的比例）与首杀成功率，是突破手/狙击手的核心考核指标。  
* **clutch\_win\_rate.py (残局胜率):** 1v1, 1v2, 1v3+ 状况下的单兵作战胜率。

### **3.3 进阶道具有效性 (metrics/utility/)**

* **key\_utility\_win\_rate.py (关键道具胜率):** 统计特定坐标的关键道具（如VIP烟）成功爆开后，与最终该回合胜率的相关性（寻找胜负手道具）。  
* **area\_denial\_time.py (空间拒止时长):** 统计 CT 方燃烧弹和烟雾弹在关键交火路口阻挡敌方推进的有效总时长。  
* **entry\_conversion.py (破点击杀转化率):** 投掷辅助道具（如闪光/瞬爆雷）后短时间内（5秒内）己方成功取得首杀的概率。  
* **enemy\_blind\_time.py (有效致盲时长):** 掷出的闪光弹平均致盲敌人的有效时长（秒）。  
* **team\_flash\_rate.py (团队致盲率):** 闪白队友的次数或时长，反映队伍协同失误率（即“白给”次数）。  
* **he\_damage\_avg.py (手雷场均伤害):** 衡量几何雷、炸沙袋等高阶投掷物技巧的熟练度。

### **3.4 战术有效性 (metrics/tactical/)**

* **zone\_control\_win\_rate.py (特定区域胜率转化):** 队伍在开局时间（如 40 秒内）拿下关键中立区域后带来的回合胜率转化。  
* **default\_vs\_execute.py (默认 vs 爆弹胜率):** 通过分析同时间段内道具投掷密集程度区分慢速默认与快速爆弹一波流，并对比两者胜率。  
* **fake\_attack\_success.py (战术欺骗成功率):** 假打（在一区投大量道具最终在另一区下包）的频次、胜率，及骗出防守方提前回防的人数。  
* **plant\_position\_yield.py (残局下包收益):** 结合安放坐标，区分“开放包（Open Plant）”与“安全包（Safe Plant）”，统计不同位置带来的残局胜率差异。

## **4\. 模块开发通用契约规范 (Module Contract)**

**致 Cursor 的系统提示 (System Prompt for Cursor):** 在编写 metrics/ 目录下的**任何一个**指标文件时，请必须遵循以下开发契约：

1. **统一入口函数**: 每个脚本必须包含一个名为 analyze(parsed\_data: dict) \-\> dict 的主函数。  
2. **数据源约束**: parsed\_data 参数是一个字典，里面包含了由 awpy 提取的标准化 Pandas DataFrame (例如 parsed\_data\['kills'\], parsed\_data\['damages'\], parsed\_data\['rounds'\] 等)。  
3. **健壮性**: 函数内部必须包含 try-except 块。如果因为缺少数据导致无法计算，不得抛出异常导致程序崩溃，而应返回形如 {"metric\_name": null, "error": "missing data"} 的结果。  
4. **输出标准**: 函数的返回值必须是一个纯 Python 字典，且其内部的所有数值必须是原生的 Python 数据类型 (int, float, str)，**绝不能包含 NumPy 或 Pandas 的特有类型 (如 np.float64)**，以确保最终可以完美序列化为 JSON。

### **示例: 规范的代码骨架 (供 Cursor 参考)**

\# filepath: metrics/team/trade\_kill\_spacing.py  
import pandas as pd  
import numpy as np

def analyze(parsed\_data: dict) \-\> dict:  
    """  
    计算补枪空间流 (阵亡时最近队友的平均距离)  
    """  
    result \= {"trade\_kill\_spacing\_avg": None}  
      
    try:  
        kills\_df \= parsed\_data.get('kills')  
        ticks\_df \= parsed\_data.get('ticks') \# 假设包含玩家位置数据  
          
        if kills\_df is None or kills\_df.empty:  
            return result  
              
        \# ... 这里让 Cursor 填写具体的欧氏距离计算逻辑 ...  
          
        \# 必须转换为原生 float  
        result\["trade\_kill\_spacing\_avg"\] \= float(calculated\_avg\_distance)  
          
    except Exception as e:  
        result\["error"\] \= str(e)  
          
    return result

## **5\. 数据汇总与 LLM 报告生成**

### **5.1 聚合器 (core/aggregator.py)**

* **逻辑说明**: 该脚本需要遍历 metrics/ 目录下的所有子目录和 .py 文件（排除 \_\_init\_\_.py），动态导入并执行每个模块的 analyze(parsed\_data) 函数。  
* **输出**: 将所有模块返回的小字典深度合并为一个大字典，并保存至 outputs/full\_match\_data.json。

### **5.2 LLM 报告生成 (llm\_generator.py)**

* **核心逻辑**: 读取 full\_match\_data.json，构建发给大语言模型的 Prompt。  
* **Prompt 人设设定**: "你是一位拥有 Major 冠军执教经验的 CS 顶尖数据分析师。请仔细阅读以下基于 awpy 提取的极端详尽的 JSON 比赛数据，撰写一份专业的赛后复盘报告。报告需包含：1. 比赛宏观定调；2. 团队红黑榜（优势与致命弱点，需引用数据）；3. 关键选手点评（必须结合具体指标指出其战术意义，例如补枪空间流是否合理，突破首发成功率等）；4. 进阶道具与战术优化建议。请使用专业的 CS 电竞术语（如：控图、爆弹、默认、Trade、干拉等）。"

## **6\. Cursor 开发执行步骤 (开发者操作指南)**

由于架构细化，请采用**流水线式（Pipeline）的提示策略**：

1. **第一步 (环境搭建)**: 让 Cursor 创建上述所有文件夹结构和空的 .py 文件，并编写 requirements.txt。  
2. **第二步 (核心数据源)**: 让 Cursor 编写 core/parser.py。这是基石，必须确保它能正确输出包含 kills, rounds, grenades 等 DataFrames 的字典。  
3. **第三步 (核心聚合器)**: 让 Cursor 编写 core/aggregator.py，实现动态模块加载逻辑。  
4. **第四步 (指标批量生产 \- ★ 核心阶段)**:  
   * 不要一次性生成所有指标。  
   * 打开某一个指标文件 (例如 trade\_kill\_spacing.py)，按下 Ctrl+K 或在 Composer 中输入："*根据说明书的业务说明与契约规范，帮我完成当前这个指标的计算逻辑。请确保处理坐标转换并返回 Python 原生类型。*"  
   * 逐个文件击破，编写一个，测试一个。  
5. **第五步 (总装)**: 编写 llm\_generator.py 和 main.py，串联全流程跑通。