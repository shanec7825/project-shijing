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
    rows=[]
    def add(slot, give, take, tags, text, turn=''):
        for s in text.split():
            w,_,r=s.partition('/')
            assert len(w)==(1 if slot in 'cdhk' else 2) and set(tags)<=set(TAGS),s
            rows.append(dict(slot=slot,w=w,give=give,take=take.split(),tags=tags,r=r,turn=turn))
    # Agents. Light, sound, vapour, weather and movement are distinct.
    for s,b,t,g in [
        ('晚照 落日','斜阳 残阳','暮光','ray'),('晓日 旭日','朝阳 晨光','晓光','ray'),
        ('淡月 冷月 素月 皓月','孤蟾 清辉','夜光静','ray'),
        ('岸火 远火','渔灯','江夜光','lamp'),('烛影','孤灯 残灯 寒灯','庭夜光客','lamp'),
        ('夜雨','','夜雨','rain'),('细雨 宿雨 骤雨','','雨静','rain'),
        ('暮霭','轻烟 苍烟','山暮静','mist'),('水雾','江烟','江静','mist'),
        ('晓雾','晨烟','晓村静','mist'),('晚雪 大雪 细雪','飞霙','冬雪','snow'),
        ('','清霜 严霜','秋雪晓','frost'),('木叶 落叶','','秋风静','leaf'),
        ('柳絮 杏雨','飞花 杨花','春风','leaf'),('竹影 树影 月影','花阴','庭光静','shade'),
        ('野水 涧水','清流 山泉','山静江','stream'),('夜浪 暮浪','江潮','江夜','tide'),
        ('暮鼓 晚磬','疏钟','山暮声静','sound'),('晓磬','晨钟','山晓声静','sound'),
        ('夜笛 远笛','箫声 砧声','客别夜声','sound'),('鸟语 燕语','莺声','村春声','sound'),
        ('雁影 旅雁','归鸿 孤鸿','客别秋行','bird'),('白鹭','沙鸥','江静','bird'),
        ('','秋风 西风','秋风','wind'),('','东风 春风','春风','wind'),
        ('','松风 山风','山声风','wind'),('','凉风 清风','夏风静','wind'),
        ('','寒风','冬风雪','wind'),('','归舟 孤舟 轻舟','江客行','boat'),
        ('','行人 征人','行客别','man'),('','乡心 归心','别客','soul')
    ]:
        for u,ss in [('a',s),('b',b)]:
            add(u,g,'',t,ss)
    # A verb maps from subject classes to one family of patient classes.
    for slot,data in [
    ('c',"""
明 ray lamp lit
临 ray mist bird distance
穿 sound bird rain ray through
过 bird sound mist rain snow distance
随 leaf shade bird follow
侵 rain snow frost mist ray cover
沾 rain snow dew
敲 rain leaf tap
遮 mist shade snow hide
笼 mist shade ray snow cover
浮 shade mist leaf water
摇 shade lamp light
铺 ray snow leaf cover
飘 snow leaf drifting
横 mist shade stream water
鸣 stream soundplace
通 stream distance
催 sound urge
摇 tide vessel
侵 tide shore
催 tide vessel
惊 sound leaf wake
添 rain snow increase
"""),('d',"""
入 wind ray mist sound bird rain stream in
到 wind ray mist sound boat man soul distance
落 ray frost leaf snow shade bird on
照 ray lamp lit
满 ray snow frost mist rain sound leaf wind cover
映 ray lamp shade lit
过 wind mist sound bird rain snow boat man distance
湿 rain mist frost dew
打 rain wind tide tap
拂 wind stir
动 wind tide stir
送 wind carry
起 wind tide cause
度 sound bird boat wind man through
绕 wind mist sound bird stream boat through
隔 mist rain snow hide
闭 snow mist hide
带 wind carry
趁 boat man chase
系 boat tie
忆 man remember
绕 tide stream bank
带 boat stream wakewave
向 boat man soul home
逐 soul bird home
动 tide wakewave
逐 bird chase
伴 lamp ray sound shade follow
冷 frost rain wind cold
断 sound rain wake
""")]:
        for line in data.strip().splitlines():
            w,*src,dst=line.split()
            add(slot,dst,' '.join(src),'',w)
    # First line: a level + oblique nominal.
    for take,t,ss in [
        ('lit distance cover hide drifting through','江暮客','荒渡 江岸 沙岸 津口'),
        ('lit distance cover through hide soundplace drifting','山静','孤寺 松径 山径 空谷 山馆'),
        ('lit cover hide drifting on','庭静','深院 空院 幽径 书案'),
        ('lit cover through hide drifting','村静','村舍 篱落 村巷'),
        ('lit cover light water','江光','江水 潭水 波面'),
        ('lit dew tap cover','庭雨','窗纸 帘幕 阶石 苔砌'),
        ('lit dew tap cover follow','客江','归艇 舟背 船尾'),
        ('follow dew lit','客行别','征袂 归客 行客'),
        ('cover wake','客夜','孤枕 归梦 乡梦'),
        ('through cover tap soundplace drifting','山庭声','疏竹 松竹 修竹 松杪'),
        ('through distance hide drifting','山静','云岭 千嶂 山路'),
        ('through cover hide','江秋','芦苇 芦荻'),
        ('water lit cover','江静','沙渚 汀渚 江面'),
        ('tap through dew','夏江','荷叶'),
        ('through distance lit follow','江行','归艇 孤艇'),
        ('follow urge wake','客行','征马 归鸟'),
        
        ('increase','江雨','湖水 江水'),
        ('vessel','江行','孤艇 归艇 轻楫'),('shore','江','沙岸 芦岸 津口'),
        ('increase','山夜','寒意')
    ]: add('e','',take,t,ss)
    # Second line: an oblique + level nominal, tagged by Pingshui rhyme.
    for take,t,ss in [
        ('in distance lit cover through on hide','庭静','小庭/青 画堂/阳 竹扉/微 小楼/尤'),
        ('in lit cover tap on dew stir','庭客','纸扉/微 小窗/江'),
        ('in distance lit cover through on hide home','山静','远峰/冬 翠微/微 石门/元 故山/删'),
        ('in distance through cover lit on hide home','村暮','远村/元 故园/元 野田/先 麦田/先'),
        ('distance lit cover through hide on tie bank home','江行','渡头/尤 古津/真 远汀/青 钓矶/微 断桥/萧'),
        ('in distance through hide lit cover bank home','江静','远洲/尤 浅滩/寒 碧流/尤 远帆/咸'),
        ('in dew lit cover on tap stir follow cold','客江','客舟/尤 钓舟/尤 短篷/东 画船/先'),
        ('dew lit on stir carry follow cold','客别行','客衣/微 征衣/微 素衣/微'),
        ('on cover lit dew tap stir carry','庭秋',' 落花/麻 碧苔/灰 败荷/歌'),
        ('on cover lit through tap stir','江秋','荻花/麻 柳梢/肴 苇丛/东'),
        ('in dew lit cover cold','庭静','石阶/佳 玉阶/佳 古墙/阳'),
        ('on stir through lit','庭春','柳枝/支 杏枝/支'),
        ('in lit cover on','庭光夜','旧书/鱼 素笺/先'),
        ('in cover through hide','山静','暮云/文 白云/文 乱峰/冬'),
        ('lit in on distance','客行','驿亭/青 古城/庚 驿楼/尤'),
        ('in wake cold','客别夜','梦魂/元 客心/侵'),
        ('cause wakewave','江风','细波/歌 浪花/麻 片帆/咸'),
        ('carry','声别暮','晚钟/冬 笛声/庚 雨声/庚 远钟/冬'),
        ('chase','江暮','夕晖/微 暮潮/萧'),
        ('remember','客别','故人/真 故乡/阳 旧游/尤'),
        ('follow','客行','客身/真 旅人/真')
    ]: add('f','',take,t,ss)
    for give,t,ss in [
        ('open','庭','开门 推窗 掀帘'),('watch','静别','回头 凝眸 回眸 凝神'),
        ('still','庭夜静','披衣 无眠'),('out','山行','穿林 沿堤 寻幽 登高'),
        ('by','江行','停舟 移舟 停桡 临流'),('watch','庭别','凭栏 登楼'),
        ('work','庭夜客别','挑灯 灯前 窗前'),('still','客静','停杯 扶筇'),
        ('out','村行别','归来'),('still','风别','临风 迎风')
    ]: add('g',give,'',t,ss)
    for give,take,t,ss in [
        ('hear','open watch still by out','声','听 闻'),('seek','open watch out by','别','寻'),
        ('miss','watch by still work','别客','思 怀'),('send','work','别客','缝'),
        ('read','work still','庭别','翻 开'),('look','watch open by out','静光','观 窥'),
        ('wait','open by watch still','别','期 迎'),('follow','out by','行','随')
    ]: add('h',give,take,t,ss)
    for take,t,ss,turn in [
        ('hear','庭夜声','夜雨 细雨 雨脚 夜漏 叶落','ear'),
        ('hear','江客声','远笛 夜笛 橹响','ear'),('hear','山静声','晚磬 暮鼓 鸟语','ear'),
        ('hear','村声','犬吠 笑语 客语','near'),('hear','秋声别','雁唳 雁语','far'),
        ('seek wait','别行','旧侣 故友 远客 旧客','person'),
        ('seek','村庭别','旧宅 旧井 旧径 故址','loss'),
        ('seek follow','山行','古道 石径 野径 鸟道','path'),
        ('seek look follow','江别','去艇 远影 过雁 雁影','far'),
        ('miss','客别','故里 故国 故友 旧侣 旧事 旧梦','person'),
        ('send','客别','客袂 远服 旧衲','person'),
        ('read','别庭','旧札 尺素 旧简 故纸','person'),
        ('look seek','庭春静','落瓣 杏萼 竹影 月影','loss'),
        ('look','山静','远岫 鹤影 晚照','path'),
        ('wait','江客','晚渡 夜渡','far')
    ]: add('i','',take,t,ss,turn)
    for give,t,ss,turn in [
        ('only','静','只见 但见 只有 独有','loss far path'),
        ('find','静','始觉 忽觉 渐觉','ear near'),
        ('guess','别','似有 忽有','ear person near'),
        ('far','江','隔岸 对岸 浦外 水外','far near'),
        ('near','庭静','槛外 户外 砌下 竹外 院外','ear loss person'),
        ('still','别','又是 只剩 尚有','person loss far'),
        ('deep','夜静','坐久 夜久 静里','ear person')
    ]: add('j',give,'',t,ss,turn)
    # k predicates, then l subjects: select tone group by an attention address.
    for give,ss,t,turn in [
        ('shine','明/庚 红/东 青/青 微/微 黄/阳 昏/元','光夜','ear near loss'),
        ('rise','生/庚 浮/尤','静','ear far'),
        ('appear','来/灰 归/微 回/灰 还/删','别行','person near far'),
        ('fly','飞/微 鸣/庚','声','ear far path'),
        ('hang','斜/麻 移/支 低/齐','光静','ear loss'),
        ('pass','流/尤 平/庚 悠/尤 深/侵','江','far loss'),
        ('wide','空/东 闲/删 寒/寒 凉/阳','静','loss person'),
        ('rest','眠/先 栖/齐','夜静','near path'),
        ('roll','长/阳 残/寒 稀/微 迟/支','夜声','person ear'),
        ('arrive','通/东 遥/萧 深/侵','山行','path'),
        ('bell','清/庚 深/侵 来/灰 传/先','声','ear near person'),
        ('grow','新/真 深/侵 香/阳','静','loss path'),
        ('drift','飘/萧 飞/微','风','far loss')
    ]: add('k',give,'',t,ss,turn)
    for take,t,ss,turn in [
        ('shine','庭夜光','一灯 小灯','person near ear'),
        ('shine hang','夜光山','月钩 晓星 一星','ear far path'),
        ('shine hang','江光暮','钓灯','far near'),
        ('shine grow','村庭春','一枝 杏花 麦苗','loss'),
        ('shine hang','庭夜光','烛花 月痕','person loss ear'),
        ('rise','秋夜','薄寒 暮寒 夜凉','ear person'),
        ('rise','山静','白云 暮烟 晓烟','path loss'),
        ('rise pass','江','暮潮 夜潮 水纹','ear far'),
        ('appear','客别','故人 故交 远人 一人','near person ear'),
        ('appear','江行','钓船 一舟 客帆','far near ear'),
        ('fly appear rest','江','白鸥 一鸥 暮鸦','far path'),
        ('fly appear','秋别','一鸿 断鸿 雁行','far person'),
        ('fly rest','山静','野禽 夜禽 宿鸦','path ear'),
        ('pass','江静','一江 一川 乱流','far loss'),
        ('wide','庭静','小庭 故园 半床 一窗 一庭','person loss'),
        ('wide','山静','万山 一峰 远山','loss path'),
        ('roll','声夜','漏声 夜钟 鼓声 磬声','ear person'),
        ('arrive','山行','石桥 故山 一村 远村','path near'),
        ('bell','江声','橹歌 水声 浪声','ear far'),
        ('bell','山声','磬音 涧声 寺钟','ear path'),
        ('bell','庭声','笑声 语声 步声','near person'),
        ('grow','庭静','绿苔 碧苔 径苔 野花','loss path'),
        ('drift','春风','落花 柳花','loss far'),
        ('drift','雪风','雪花','far loss')
    ]: add('l','',take,t,ss,turn)
    if __package__:from .poetics import revise
    else:from poetics import revise
    revise(rows,add)
    rhyme={x['r'] for x in rows if x['slot']=='k'}
    return [x for x in rows if x['slot']!='f' or x['r'] in rhyme]

