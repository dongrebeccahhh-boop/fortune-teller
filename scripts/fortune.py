#!/usr/bin/env python3
"""
运势测评脚本
支持：每日运势、星座运势、塔罗牌、抽签
"""

import argparse
import hashlib
import random
from datetime import datetime

# 星座数据
ZODIACS = {
    "白羊座": {"element": "火", "ruler": "火星", "dates": "3.21-4.19"},
    "金牛座": {"element": "土", "ruler": "金星", "dates": "4.20-5.20"},
    "双子座": {"element": "风", "ruler": "水星", "dates": "5.21-6.21"},
    "巨蟹座": {"element": "水", "ruler": "月亮", "dates": "6.22-7.22"},
    "狮子座": {"element": "火", "ruler": "太阳", "dates": "7.23-8.22"},
    "处女座": {"element": "土", "ruler": "水星", "dates": "8.23-9.22"},
    "天秤座": {"element": "风", "ruler": "金星", "dates": "9.23-10.23"},
    "天蝎座": {"element": "水", "ruler": "冥王星", "dates": "10.24-11.22"},
    "射手座": {"element": "火", "ruler": "木星", "dates": "11.23-12.21"},
    "摩羯座": {"element": "土", "ruler": "土星", "dates": "12.22-1.19"},
    "水瓶座": {"element": "风", "ruler": "天王星", "dates": "1.20-2.18"},
    "双鱼座": {"element": "水", "ruler": "海王星", "dates": "2.19-3.20"},
}

# 塔罗牌
TAROT_CARDS = [
    {"name": "愚者", "meaning": "新的开始、冒险精神、无限可能", "reversed": "鲁莽、冲动、缺乏方向"},
    {"name": "魔术师", "meaning": "创造力、技能、自信", "reversed": "欺骗、操纵、才能浪费"},
    {"name": "女祭司", "meaning": "直觉、神秘、潜意识", "reversed": "隐藏的真相、表面化"},
    {"name": "皇后", "meaning": "丰饶、母性、创造", "reversed": "依赖、过度保护"},
    {"name": "皇帝", "meaning": "权威、结构、控制", "reversed": "专制、僵化"},
    {"name": "教皇", "meaning": "传统、信仰、指导", "reversed": "叛逆、打破常规"},
    {"name": "恋人", "meaning": "爱情、和谐、选择", "reversed": "不和谐、价值观冲突"},
    {"name": "战车", "meaning": "意志力、胜利、决心", "reversed": "失控、侵略性"},
    {"name": "力量", "meaning": "勇气、耐心、内在力量", "reversed": "自我怀疑、软弱"},
    {"name": "隐士", "meaning": "内省、寻找、智慧", "reversed": "孤独、退缩"},
    {"name": "命运之轮", "meaning": "变化、转折点、命运", "reversed": "厄运、抵抗变化"},
    {"name": "正义", "meaning": "公正、真理、因果", "reversed": "不公、逃避责任"},
    {"name": "倒吊人", "meaning": "牺牲、等待、新视角", "reversed": "拖延、无谓牺牲"},
    {"name": "死神", "meaning": "结束、转变、新生", "reversed": "抗拒改变、停滞"},
    {"name": "节制", "meaning": "平衡、耐心、适度", "reversed": "失衡、过度"},
    {"name": "恶魔", "meaning": "束缚、诱惑、物质", "reversed": "解脱、觉醒"},
    {"name": "塔", "meaning": "突变、毁灭、觉醒", "reversed": "逃避灾难、恐惧改变"},
    {"name": "星星", "meaning": "希望、灵感、平静", "reversed": "失去希望、绝望"},
    {"name": "月亮", "meaning": "幻觉、恐惧、潜意识", "reversed": "释放恐惧、真相显现"},
    {"name": "太阳", "meaning": "成功、活力、喜悦", "reversed": "暂时的挫折"},
    {"name": "审判", "meaning": "重生、觉醒、召唤", "reversed": "自我怀疑、拒绝改变"},
    {"name": "世界", "meaning": "完成、圆满、成就", "reversed": "未完成、延迟成功"},
]

# 签文
LOTS = [
    {"level": "上上签", "text": "龙腾四海显神威，万事如意福自来。贵人相助前程好，财源广进喜盈门。"},
    {"level": "上签", "text": "春风得意马蹄疾，一路顺风到天涯。只要努力终有报，前程似锦展宏图。"},
    {"level": "上中签", "text": "云开雾散见青天，守得花开自然香。耐心等待时机到，水到渠成事自成。"},
    {"level": "中签", "text": "平平淡淡才是真，稳扎稳打好前程。不必心急求速成，循序渐进最安心。"},
    {"level": "中下签", "text": "风雨过后见彩虹，坎坷过后是坦途。此刻虽有艰难事，否极泰来福将至。"},
    {"level": "下签", "text": "世事无常难预料，暂且蛰伏待时机。韬光养晦修自身，来日方长必有期。"},
]

# 幸运色
LUCKY_COLORS = ["红色", "橙色", "黄色", "绿色", "蓝色", "紫色", "粉色", "白色", "金色", "银色"]

# 运势建议
FORTUNE_ADVICES = [
    "今天适合开展新项目，把握机遇！",
    "贵人运旺盛，多与朋友交流。",
    "财运亨通，可适当投资。",
    "感情运势上升，适合表白。",
    "事业顺利，领导会赏识你。",
    "学习运势佳，适合充电提升。",
    "健康需注意，多休息少熬夜。",
    "出行顺利，适合短途旅行。",
    "桃花运旺，有望脱单。",
    "创意灵感爆发，适合创作。",
    "人际关系和谐，社交顺利。",
    "适合做重大决定，判断力强。",
]


def get_daily_seed(user_id: str = "") -> int:
    """获取每日固定种子"""
    date_str = datetime.now().strftime("%Y-%m-%d")
    seed_str = f"{date_str}{user_id}"
    return int(hashlib.md5(seed_str.encode()).hexdigest()[:8], 16)


def daily_fortune(user_id: str = "") -> dict:
    """每日运势"""
    seed = get_daily_seed(user_id)
    random.seed(seed)
    
    score = random.randint(60, 99)
    lucky_color = random.choice(LUCKY_COLORS)
    lucky_number = random.randint(1, 9)
    lucky_direction = random.choice(["东", "南", "西", "北", "东南", "西南", "东北", "西北"])
    advice = random.choice(FORTUNE_ADVICES)
    
    return {
        "score": score,
        "lucky_color": lucky_color,
        "lucky_number": lucky_number,
        "lucky_direction": lucky_direction,
        "advice": advice,
    }


def zodiac_fortune(sign: str) -> dict:
    """星座运势"""
    if sign not in ZODIACS:
        return {"error": f"未知的星座：{sign}"}
    
    seed = get_daily_seed(sign)
    random.seed(seed)
    
    zodiac = ZODIACS[sign]
    scores = {
        "综合": random.randint(60, 95),
        "爱情": random.randint(50, 99),
        "事业": random.randint(55, 95),
        "财运": random.randint(45, 99),
        "健康": random.randint(60, 90),
    }
    
    return {
        "sign": sign,
        "element": zodiac["element"],
        "ruler": zodiac["ruler"],
        "dates": zodiac["dates"],
        "scores": scores,
        "lucky_color": random.choice(LUCKY_COLORS),
        "lucky_number": random.randint(1, 9),
        "advice": random.choice(FORTUNE_ADVICES),
    }


def tarot_reading(question: str = "") -> dict:
    """塔罗牌占卜"""
    seed = get_daily_seed(question)
    random.seed(seed)
    
    cards = random.sample(TAROT_CARDS, 3)
    is_reversed = [random.random() > 0.7 for _ in range(3)]
    
    positions = ["过去", "现在", "未来"]
    reading = []
    
    for i, card in enumerate(cards):
        reading.append({
            "position": positions[i],
            "name": card["name"],
            "meaning": card["reversed"] if is_reversed[i] else card["meaning"],
            "reversed": is_reversed[i],
        })
    
    return {
        "question": question if question else "综合运势",
        "cards": reading,
        "summary": f"三张牌揭示了您{'关于' + question if question else '的运势'}：过去的影响、现在的状态和未来的趋势。",
    }


def draw_lot() -> dict:
    """抽签"""
    seed = get_daily_seed()
    random.seed(seed)
    
    lot = random.choice(LOTS)
    
    return {
        "level": lot["level"],
        "text": lot["text"],
        "interpretation": f"此签{'大吉大利' if lot['level'] == '上上签' else '平安顺遂' if '上' in lot['level'] else '需要耐心等待'}。",
    }


def format_daily(fortune: dict) -> str:
    """格式化每日运势输出"""
    return f"""
🌟 今日运势

综合评分：{fortune['score']}分
幸运色：{fortune['lucky_color']}
幸运数字：{fortune['lucky_number']}
幸运方位：{fortune['lucky_direction']}

💡 今日建议：{fortune['advice']}
"""


def format_zodiac(fortune: dict) -> str:
    """格式化星座运势输出"""
    if "error" in fortune:
        return fortune["error"]
    
    scores_text = "\n".join([f"  {k}：{v}分" for k, v in fortune["scores"].items()])
    
    return f"""
♈ {fortune['sign']} 今日运势

📅 日期范围：{fortune['dates']}
🔥 元素：{fortune['element']}
⭐ 守护星：{fortune['ruler']}

📊 运势评分：
{scores_text}

🎨 幸运色：{fortune['lucky_color']}
🔢 幸运数字：{fortune['lucky_number']}

💡 建议：{fortune['advice']}
"""


def format_tarot(reading: dict) -> str:
    """格式化塔罗牌输出"""
    cards_text = ""
    for card in reading["cards"]:
        status = "逆位 ↩️" if card["reversed"] else "正位"
        cards_text += f"""
🔮 {card['position']}：{card['name']}（{status}）
   含义：{card['meaning']}
"""
    
    return f"""
🃏 塔罗牌占卜

问题：{reading['question']}
{cards_text}
📖 解读：{reading['summary']}
"""


def format_lot(lot: dict) -> str:
    """格式化签文输出"""
    return f"""
🎋 {lot['level']}

📜 签文：
{lot['text']}

📖 解签：{lot['interpretation']}
"""


def main():
    parser = argparse.ArgumentParser(description="运势测评")
    parser.add_argument("--type", choices=["daily", "zodiac", "tarot", "lot"], 
                        default="daily", help="运势类型")
    parser.add_argument("--sign", type=str, help="星座（用于星座运势）")
    parser.add_argument("--question", type=str, default="", help="问题（用于塔罗牌）")
    parser.add_argument("--user", type=str, default="", help="用户ID")
    
    args = parser.parse_args()
    
    if args.type == "daily":
        result = daily_fortune(args.user)
        print(format_daily(result))
    
    elif args.type == "zodiac":
        if not args.sign:
            print("请指定星座，例如：--sign 白羊座")
            print("支持的星座：", "、".join(ZODIACS.keys()))
            return
        result = zodiac_fortune(args.sign)
        print(format_zodiac(result))
    
    elif args.type == "tarot":
        result = tarot_reading(args.question)
        print(format_tarot(result))
    
    elif args.type == "lot":
        result = draw_lot()
        print(format_lot(result))


if __name__ == "__main__":
    main()
