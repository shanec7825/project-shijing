"""Written by hand. A slot is a metrical category, never a whole line.
Delivery features are drawn from a small inventory of semantic arguments.
a c e | b d f | g h i | j l k. Plan k and l, then choose j.
"""
SCENES="""春 桃杏柳燕暖芳莺花草蝶絮笋
夏 荷莲暑蝉凉萤
秋 枫菊雁砧霜落芦黄
冬 雪梅冻冰腊寒
山 山寺僧岭峰泉谷崖岩岚径松樵石溪
江 水岸渡潮河湖浦海渔帆舟船棹浪沙鸥滩泊湾津
村 村田农桑篱舍炊犬田野牛鸡麦稻
庭 园宅窗门帘院阶巷屋斋楼檐墙书灯烛竹井琴家
夜 更月夕宵睡梦星灯烛漏眠
晓 早晨曙旦鸡朝
暮 夕晚斜归昏
雨 雨湿滴涨润阴檐
风 吹飘动卷叶飒凉
雪 白冻冰寒冷霜
声 听闻笛箫琴钟鼓砧啼鸣响语歌铃
光 影照明日月星色灯烛霞辉
客 驿旅愁孤乡远路羁宿泊关塞梦人独
别 离故旧归寄信友思怀忆望送去辞人
静 寂闲空清隐幽僧禅无人深
行 路桥径过马驿尘帆归船游"""
TOPIC={s[0]:s[1] for s in (x.split(' ',1) for x in SCENES.splitlines())}
TAGS='春夏秋冬山江村庭夜晓暮雨风雪声光客别静行'
METER='仄仄平平仄 平平仄仄平 平平平仄仄 仄仄仄平平'
ORDER='acebdfghiklj'
def words():
    from pathlib import Path
    import json
    return json.loads(Path(__file__).with_name("lexemes.json").read_text(encoding="utf-8"))
