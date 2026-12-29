"""B's semantic extension. Senses, selectional preferences and discourse.
Each entry is at most two characters. There are no lines, continuations or poem IDs.
"""
import numpy as np
def revise(rows,add):
    omit={
      'a':'杏雨 远火 岸火 暮浪 雁影',
      'b':'清流 归心 乡心 孤蟾 飞霙',
      'c':'生 横 摇 鸣 流 铺',
      'd':'闭 送 逐 带 动 度',
      'e':'舟背 征马 寒意 江岸 轻楫',
      'f':'小楼 素衣 碧流 麦田 画堂',
      'g':'迎风 凝神 移舟 低吟 回眸',
      'h':'窥 观 期 怀 随',
      'i':'旧服 远服 雁语 旧衲 过雁 去艇 旧梦 晚渡 客袂 远影 夜渡 落瓣 旧侣 旧客 旧事',
      'j':'又是 似有 忽有 尚有 静里 只剩 砌下 对岸 浦外 水外',
      'k':'悠 通 新',
      'l':'月钩 一星 一峰 小灯 一川 乱流 一人 径苔 麦苗 一枝 月痕 夜禽 雁行 晓星 水纹 一鸿 晓烟 一村 橹歌'
    }
    rows[:]=[x for x in rows if x['w'] not in omit.get(x['slot'],'').split()]
    for x in rows:
        if x['slot']=='e' and x['w'] in ('乡梦','归梦','孤枕'):x['take']=['wake']
        if x['slot']=='e' and x['w']=='荷叶':x['take']+=['cover','lit']
        if x['slot']=='i':
            if x['w'] in ('旧札','尺素','旧简','故纸'):x['turn']='letter'
            if x['w'] in ('故里','故国'):x['turn']='home'
            if x['w'] in ('故友','远客') and 'seek' in x['take']:x['turn']='wait'
            if x['w'] in ('雨脚','夜漏','夜雨','细雨','叶落'):x['turn']='night'
        if x['slot']=='h':
            if x['give']=='hear':x['take']=['open','still','by','out','pause']
            if x['give']=='miss':x['take']=['watch','by','still']
            if x['give']=='send':x['take']=['work']
            if x['give']=='wait':x['take']=['open']
            if x['give']=='read':x['take']=['work']
        if x['slot']=='c' and x['w']=='随':x['take']=['bird','leaf']
        if x['slot']=='c' and x['w']=='惊':x['take']=['sound']
        if x['slot']=='c' and x['w']=='临':x['take']=['ray','mist']
        if x['slot']=='c' and x['w']=='侵' and x['give']=='cover':x['take']=['mist','rain','snow']
        if x['slot']=='c' and x['w']=='笼':x['take']=['mist','snow','ray']
        if x['slot']=='c' and x['w']=='添':x['take']=['rain']
        if x['slot']=='d' and x['w']=='入':x['take']=['ray','sound','wind','mist']
        if x['slot']=='d' and x['w']=='起':x['take']=['wind']
        if x['slot']=='d' and x['w']=='过':x['take']=['boat','wind','man','bird']
        if x['slot']=='g' and x['w'] in ('扶筇','停杯'):x['give']='pause'
        if x['slot']=='l' and x['w']=='落花':x['take'].append('appear')
        if x['slot']=='k' and x['w']=='深' and x['give']=='bell':x['w']='清';x['r']='庚'
    for g,t,s in [
        ('sound','夜声客','戍鼓 远磬 夜柝'),('rain','雨','暮雨 阵雨'),
        ('sound','江暮声',' 橹响'),('sound','村晓声','犬吠'),
        ('mist','山静','薄雾 积翠'),('mist','江暮','暝色 暮色'),
        ('bird','秋别客','断雁 塞雁'),('bird','春庭村','乳燕 社燕'),
        ('shade','庭静','竹色 柳影'),('leaf','春风','落絮 堕粉'),
        ('snow','秋雪','白露 冷露'),('ray','夜光','片月 半月'),
        ('plant','春庭','野杏 细柳 岸柳'),('plant','冬雪',' 老树 古木'),
        ('tide','江','细浪 碧浪'),('stream','山江','石濑 碧水')
    ]:add('a',g,'',t,s)
    for g,t,s in [
        ('sound','江声','渔歌 歌声'),('sound','山声','钟声 松声'),
        ('sound','夜声客','笳声 更声'),('mist','江','寒烟 轻岚'),
        ('bird','春庭','黄鹂'),('bird','山行','归鸦 飞禽'),('stream','江','清波'),
        ('boat','江客','扁舟 渔舟'),('ray','光夜','明灯'),('shade','光庭','松阴'),
        ('lamp','庭夜光','青灯'),('plant','春庭','桃花 藤花'),
        ('wind','雨风',' 微风'),('wind','春风','和风'),
        ('frost','雪冬','新霜'),('man','客别','离人 游人')
    ]:add('b',g,'',t,s)
    for slot,g,a,s in [
        ('c','tap','rain leaf','敲'),('c','shine','ray','窥'),
        ('c','rim','plant mist stream','围 连'),('c','shore','tide stream','侵'),
        ('c','bend','plant shade','垂 欹'),('c','water','ray shade bird','临'),
        ('c','follow','ray bird','随'),('c','wake','sound','惊'),
        ('c','drifting','leaf snow','沾'),('c','through','sound','穿'),
        ('c','travel','bird sound','辞 离'),('c','path','bird stream sound','沿'),
        ('d','curtain','wind shade','动 拂'),('d','clear','ray lamp','照 映'),
        ('d','windguest','wind','送'),('d','bank','tide stream','绕'),
        ('d','border','sound mist','出 隔'),('d','nest','bird','入 下'),
        ('d','move','boat man','过'),('d','move','wind sound','度'),
        ('d','tie','boat','泊'),('d','home','man','向'),('d','inside','lamp','照'),
        ('d','hide','plant','掩'),('d','windguest','sound','送'),
        ('d','cover','plant','满'),('d','far','sound','出'),
        ('d','carry','wind','送'),('d','glint','ray shade','上'),
        ('d','lit','frost','白')
    ]:add(slot,g,a,'',s)
    for take,t,s in [
        ('shore water bend rim lit travel','江','沙岸 芦渚 芦岸 汀岸'),
        ('through travel distance lit rim','山静','松岭 孤嶂 千岭 深谷'),
        ('through travel cover rim','村','村墅 茅屋 村落'),
        ('shine cover bend lit','庭','书幌 纱幔 幽室 窗隙'),
        ('tap cover drifting lit','庭静','空砌 苔径 篱角'),
        ('through drifting hide cover lit','村春','花径 芳草'),
        ('drifting dew tap','客','衣袖 衣袂'),
        ('lit water tap','江','篷底 江树'),
        ('lit travel rim','客行','孤馆 边驿 关塞 长路'),
        ('path through cover','山静','深涧 林隙 松壑'),
        ('path travel lit','江行','沙路 烟浦'),
        ('increase','江','潮水 新涨'),
        ('wake','庭夜','残梦 幽梦 酣梦'),
        ('vessel','江','渔艇 孤楫')
    ]:add('e','',take,t,s)
    for take,t,s in [
        ('in border nest through hide on clear lit cover','庭静','小楼/尤 旧楼/尤 竹林/侵 短墙/阳'),
        ('distance lit bank border move home far','江','远津/真 钓台/灰 远滩/寒'),
        ('bank tie distance through lit clear move border','江行','柳津/真 野桥/萧 旧津/真'),
        ('in lit clear cover hide nest','庭','旧庭/青 药栏/寒 后园/元'),
        ('through cover lit clear nest border','山','竹阴/侵 故林/侵 远林/侵'),
        ('inside lit clear on','庭客',' 旧琴/侵 客衾/侵'),
        ('in carry','客别','别情/庚 旅情/庚'),
        ('windguest follow lit dew','客行','故人/真 客身/真 旅人/真'),
        ('move home distance cover far','客行','故城/庚 故关/删 远关/删 故乡/阳'),
        ('border through far clear nest','村暮','暮烟/先 夕烟/先'),
        ('glint curtain on clear','庭','小楼/尤 短墙/阳 竹扉/微'),
        ('on curtain clear lit','庭春','杏枝/支 柳丝/支'),
        ('cause','江','晚潮/萧 暮潮/萧'),
        ('glint in on clear','江客','钓舟/尤 短篷/东 客船/先'),
        ('carry','声','橹声/庚 笛声/庚 鸟声/庚'),
        ('move clear dew','村','野塘/阳 晚田/先')
    ]:add('f','',take,t,s)
    for g,t,s in [
        ('work','庭别','裁笺 开缄'),('still','夜客','孤眠 无言'),
        ('by','江别','江头 津头'),('watch','别','临歧 回身'),
        ('pause','静','停弦 停琴 收书'),('out','行','归途 归时'),
        ('human','村静','儿童 邻翁 山童'),('human','江','渔翁 舟人'),
        ('forward','别行','明朝 来年 明年'),('open','庭','开轩'),
        ('watch','山静','登台'),('work','庭别','灯前')
    ]:add('g',g,'',t,s)
    for give,take,t,s in [
        ('ask','human','别客','询'),('point','human','行','迎 携'),
        ('change','forward','别','重'),('return','forward','行','归'),
        ('hear','open pause by still','声','听 闻'),('seek','watch open out by','别','寻'),
        ('miss','still watch by','别','怀'),('count','by watch open','静','看'),
        ('write','work','别','题 书'),('read','work pause','别','看'),
        ('gaze','open by watch out','静','看'),('remember','still pause','别','思')
    ]:add('h',give,take,t,s)
    for take,t,s,z in [
        ('ask','别行','去路 去处 客姓 姓字','near'),
        ('point','客村','远客 旧友 幼子','near'),
        ('change','别','到此 过此 访旧','future'),
        ('return','别行','故里 旧隐 故国','future'),
        ('read','庭别','旧信 旧纸 旧句','letter'),
        ('write','庭别','别字 小字 短句','letter'),
        ('send','别','客服 旅袂','letter'),
        ('seek wait','别','远客 故旧 旧友','wait'),
        ('seek','庭别','旧巷 故宅 旧馆','loss'),
        ('seek','山行','古寺 旧寺 野寺','path'),
        ('gaze count seek','江别','去雁 远浦 远艇 去鹭','far'),
        ('count gaze','光静','落日 落照 远岭 晚岫','far'),
        ('gaze','春庭','落絮 落叶 柳色 落杏','loss'),
        ('gaze','庭夜','月色 竹影','night'),
        ('remember miss','客别','旧宅 旧隐 旧里 故国','home'),
        ('remember miss','客别','旧友 故旧 远客','person'),
        ('hear','夜声','漏断 夜鼓 夜柝 叶响 竹响','night'),
        ('hear','江声','远橹 水响','ear'),
        ('hear','声村','犬吠 笑语 马过','near')
    ]:add('i','',take,t,s,z)
    for give,t,s,z in [
        ('absent','别','不见 未见 不见','wait person future far'),
        ('query','别','几度 几日 甚日','future far wait'),
        ('near','庭',' 纸上 枕上','letter night'),
        ('far','江','隔水 渡口 岸上','near far'),
        ('frame','静','柳外 雾里 雨后 雪后 竹里','path far loss'),
        ('only','静','更见 剩有 尚有','far path loss wait'),
        ('find','声','忽听 又听 只听 但听','ear night near'),
        ('guess','别','尚有 似有','wait ear near'),
        ('deep','夜',' 夜半 梦里','letter home night'),
        ('when','客','此际 此夕 别后','letter home person future')
    ]:add('j',give,'',t,s,z)
    for give,t,s,z in [
        ('sail','江客','归/微 还/删 来/灰 回/灰 迟/支','wait person far future'),
        ('boat','江','移/支 斜/麻 横/庚 停/青','far ear loss'),
        ('state','静','寒/寒 空/东 凉/阳 深/侵 明/庚','home night letter'),
        ('earth','庭静','深/侵 生/庚 青/青 新/真 春/真','path loss future'),
        ('silent','夜静','迟/支 残/寒 微/微 清/庚 稀/微','night letter'),
        ('reply','别声','来/灰 传/先 闻/文 回/灰','wait home letter near'),
        ('bird','声','鸣/庚 飞/微 归/微 还/删','far path loss future'),
        ('dark','山静','昏/元 遥/萧 平/庚 低/齐 寒/寒','path far home'),
        ('time','夜','长/阳 深/侵 寒/寒 残/寒','night letter home'),
        ('person','客别','眠/先 归/微 还/删 来/灰 回/灰','person future letter wait home'),
        ('flower','庭春','开/灰 香/阳 稀/微 飞/微 红/东','loss future wait'),
        ('shine','光','明/庚 微/微 昏/元','letter night home near')
    ]:add('k',give,'',t,s,z)
    for take,t,s,z in [
        ('sail boat','江行','客帆 一帆 钓舟 小舟 短篷','far wait near'),
        ('boat','江','短桡 野舟','loss far'),
        ('state','庭别','客窗 一窗 半床 旧巢 小楼','night letter home'),
        ('earth','庭静',' 碧苔 绿苔 旧苔 草痕','loss future'),
        ('silent','夜声','漏声 磬声 鼓声 雁声 雨声','night letter'),
        ('reply','声江','橹声 笑声 笛声','near wait ear'),
        ('reply','别庭','足音 步声 语声','near wait letter'),
        ('reply','别','雁书 尺书 锦书','letter home person'),
        ('bird','庭春',' 一莺 乳莺 暮禽','loss future wait'),
        ('bird','江秋','断鸿 一鸿 暮鸦 一鸥','far person ear'),
        ('dark','山静','万山 远山 故山 暮山 一峰','path home'),
        ('dark','江','暮江 水天 远汀','far'),
        ('time','客夜','客宵 夜更','night letter home'),
        ('person','客别','故人 远人 那人 一人 故交','person wait letter future'),
        ('flower','庭春','一枝 野花 杏花 落花 柳花','wait loss future'),
        ('shine','客庭夜光','一灯 半窗 远灯 短檠','night letter home'),
        ('shine','江夜光','钓灯 一星','near ear far'),
        ('wide state','庭静','旧庭 小窗 半窗 故园','home loss wait'),
        ('rise','江静','晚潮 夜潮 白波','ear far'),
        ('grow','山庭','石苔 竹阴','loss path')
    ]:add('l','',take,t,s,z)
    # B3. A shift in time or a lack of news can motivate the last line.
    for t,s in [('别','明朝 如今 当年 从今'),('庭静','庭前 阶前'),('江暮','江头 津头')]:
        add('g','time','',t,s)
    add('g','long','', '别客','经年 多时 春来 秋来')
    add('h','traveller','time','客别','人 君')
    add('h','vanish','time','静','花 潮 云')
    add('h','lack','long','别','无')
    add('h','askagain','long','别','寻')
    add('h','hear','pause','声','闻')
    add('i','','traveller','别','去后 去远 欲别 已去','after')
    add('i','','vanish','静','散尽 落尽 退尽','after')
    add('i','','lack','别','尺素 雁信 客信 信息','lack')
    add('i','','askagain','客别','旧友 旧宅 故址','loss')
    add('i','','read','别','短札 一纸','letter')
    add('i','','write','别','数语 数字','letter')
    add('i','','send','客别','旅服 客袂','letter')
    add('j','only','','静','独有 但有 只见','after lack')
    add('j','absent','','别','未见 不见','person future')
    add('j','frame','','静','日暮 远处','path far')
    add('j','guess','','别','又有','ear')
    add('j','deep','','夜','坐久 夜久','letter night')
    add('j','far','','江','隔岸','far near')
    add('k','mark','','静','深/侵 新/真 青/青 平/庚','after loss path')
    add('l','','mark','庭静','草痕 野苔 石苔 绿苔','after loss')
    add('k','moon','','光夜','明/庚 低/齐 斜/麻 圆/先','after home night')
    add('l','','moon','光夜','一轮 素蟾 半轮 夜蟾','after home night')
    add('k','flow','','江','流/尤 寒/寒 平/庚 生/庚','after far')
    add('l','','flow','江','暮潮 一江 碧波 野塘 晚潮','after far')
    add('k','linger','','别','迟/支 归/微 还/删 飞/微 来/灰','after lack person')
    add('l','','linger','江秋别','断鸿 过鸿 雁群 暮鸦 一鸥','after lack person')
    add('k','bloom','','春庭','开/灰 香/阳 红/东','after lack future')
    add('l','','bloom','春庭','杏花 野花 一枝','after lack future')
    # Avoid senses without an expressive compatible target, or with a misleading modern reading.
    exclude={
     'a':'阵雨 冷露 积翠 细柳 野杏 竹色 细浪 碧浪 暮色',
     'b':'孤舟 青灯 藤花 花阴 明灯',
     'c':'欹 沿 离 辞 垂 催',
     'd':'出 白 断 冷',
     'e':'窗隙 书案 船尾 渔艇 孤楫 衣袂 潭水 千岭',
     'f':'古津 钓台 药栏 别情 旅情 客身 雨声',
     'g':'山童 邻翁 儿童 舟人 渔翁 归途 归时 寻幽 裁笺 开缄 临歧 凝眸 孤眠',
     'h':'询 携 迎 缝',
     'i':'旧纸 客服 旅服 短句 旧稿 叶落 落瓣 落杏 旧事 寒意 故旧 客姓 雨脚 旧信 一纸 别字',
     'j':'更见 渐觉 纸上 枕上 此际 此夕 夜半 几度 甚日 梦里 似有 又有 只听',
     'k':'通 春 闻',
     'l':'客宵 夜更 短檠 雁群 一鸿 一星 一人 乳莺 一峰 一庭 一枝 那人'}
    rows[:]=[x for x in rows if x['w'] not in exclude.get(x['slot'],'').split() and
             x['give'] not in {'send','point','ask','human','time-unused'} and not(x['slot']=='k' and (x['give']=='time' or x['give']=='person' and x['w']=='眠'))]
    for x in rows:
        if x['slot']=='i' and x['w']=='尺素':x['turn']='letter lack'
        if x['slot']=='k' and x['give']=='grow' and x['w']=='香':x['w']='凉'
        if x['slot']=='c' and x['w']=='沾':x['take']=['rain','snow']
        if x['slot']=='d' and x['w']=='绕':x['take']=['wind','mist','sound','stream']
        if x['slot']=='d' and x['w']=='满':x['take']=['mist','ray','snow','leaf','wind']
        if x['slot']=='d' and x['w']=='送' and x['give']=='windguest':x['take']=['sound']
        if x['slot']=='d' and x['w']in ('照','映') and x['give']=='lit':x['take']=['ray']
        if x['slot']=='h' and x['w']=='寻' and x['give']=='seek':x['take']=['watch','out','by']
        if x['slot']=='j' and x['w']in ('只见','但见'):x['tags']=''
        if x['slot']=='g' and x['w']in ('窗前','挑灯','灯前'):x['tags']='庭夜别'
        if x['slot']=='a' and x['give']=='plant':x['give']='shade'
        if x['slot']=='c' and x['w']=='随':x['take']=['leaf','bird']
    # B4. Refine discourse types where a lexical class has two incompatible readings.
    cutoff={'g':'秋来 春来 从今','h':'','i':'信息 旧里 去远 别字 退尽','j':'院外 竹里 雪后 雨后','k':'','l':'旧巢 一轮 半窗 远人 一窗 夜更 半床 纸窗 一人'}
    rows[:]=[x for x in rows if x['w'] not in cutoff.get(x['slot'],'').split() and x['give']!='askagain']
    for x in rows:
        if x['slot']=='g' and x['w']=='如今':x['give']='time'
        if x['slot']=='i' and x['w'] in ('旧宅','旧巷','故址','旧径','故宅'):x['turn']='loss'
        if x['slot']=='i' and x['w']=='尺素':x['turn']='letter lack'
        if x['slot']=='k' and x['give']=='appear':x['turn']='far near'
        if x['slot']=='g' and x['w']=='临风':x['give']='pause'
        if x['slot']=='k' and x['give']=='linger':x['turn']='letter lack person'
        if x['slot']=='j' and x['w'] in ('只有','独有','只见','但有'):x['turn']+=' lack after person wait'
        if x['slot']=='k' and x['give']=='wide':x['turn']='home loss'
        if x['slot']=='i' and x['w'] in ('故友','远客'):x['turn']='wait person'
        if x['slot']=='k' and x['give']=='mark' and x['w']=='平':x['r']='侵';x['w']='深'
        if x['slot']=='b' and x['w']=='山泉':x['tags']='山静'
        if x['slot']=='h' and x['w']=='看' and x['give']=='read':x['w']='翻'
    add('g','pause','','庭静','停梭')
    add('g','long','','客别','经春 经秋')
    add('i','','lack','别客','一字 远信 雁字','lack')
    add('i','','read','庭别','故纸 旧札 旧简 手札','letter')
    add('i','','write','别客','尺素 短札','letter')
    add('i','','hear','客庭声','扣户 夜笛','near')
    add('i','','seek','山静','寺路 寺址','path')
    add('i','','vanish','静','落后 尽处','after')
    add('l','','wide state','庭夜','小窗 旧楼 一庭 旧床','home letter night')
    add('k','answer','','声别','来/灰 回/灰 归/微 还/删','near wait letter')
    add('l','','answer','客行','故人 客舟 故交','near wait')
    add('j','absent','','别','不见 未见','wait near')
    add('j','only','','静','独有 只有','letter loss')
    add('a','rain','','庭雨','夜雨 细雨')
    add('a','plant','','庭春','细柳')
    add('b','shade','','庭光','疏阴')
    add('a','bird','','江夏','白鹭')
    add('a','ray','','光','落日')
    add('e','','lit cover tap through dew','庭夏','荷叶 池水 池面 荷浦')
    add('e','','through tap cover lit','庭冬雪','梅树 梅径')
    add('f','','lit cover on stir clear','庭冬','早梅/灰')
    add('l','','bloom','庭冬','早梅 腊梅','loss wait')
    add('e','','hide distance through lit cover','山静','禅院 禅寺')
    add('e','','through lit cover','庭静',' 西院 书阁 书室')
    add('e','','dew lit tap cover','客行','征袖')
    add('f','','distance lit clear through move tie','江客','野津/真 古台/灰 别舟/尤')
    add('f','','on lit clear cover curtain through','庭',' 短篱/支 旧墙/阳 竹阴/侵')
    add('f','','in distance clear lit cover','客庭','客房/阳 驿楼/尤')
    add('f','','lit cover nest on','山静','旧林/侵')
    add('f','','dew follow on lit clear','别客','客衣/微')
    # Resolve overbroad roles and rebalance late arrivals.
    rows[:]=[x for x in rows if x['w'] not in ('沙鸥','','石濑','野塘','故交','一庭','','一窗','此夕','夜深') and
             not (x['slot']=='a' and x['w'] in ('犬吠','夜柝','夜浪','')) and
             not (x['slot']=='k' and x['w'] in ('迟','飘') and x['give']in ('sail','linger','drift'))]
    add('a','mist','','江夜','暝霭')
    add('a','ray','','江夜光','水月')
    add('a','mist','','村夜','暝色')
    add('a','rain','','江夜雨','夜雨')
    add('b','sound','','客声','蝉声')
    add('g','still','','静',' 无言')
    add('e','','tap dew lit cover','庭','花槛 纱幕')
    add('f','','move through distance lit tie bank','江','小湾/寒 浅滩/寒')
    add('f','','lit stir dew cover on clear','夏江',' 小塘/阳')
    add('f','','follow clear lit on dew','客别','客衣/微')
    add('f','','lit on dew cover','庭春','落梅/灰')
    add('l','','flow','江','远滩 浅滩','far')
    add('l','','shine','庭光夜','烛光 一灯','letter night')
    add('l','','drift','风','片云 白云','far path')
    add('l','','grow','山庭','石阶','path loss')
    add('l','','state','客静','驿楼 客衾','home letter')
    add('l','','fly bird','山声','一禽 宿禽','path ear')
    add('l','','shine','夜庭','小灯 晚灯','night letter')
    add('l','','bird','村暮','暮禽 乳鸦','near path')
    add('l','','mark','山静','石苔 径苔','loss path')
    add('k','lamp','','夜光','明/庚 微/微 青/青 昏/元 红/东','letter wait home night')
    add('l','','lamp','庭夜','一灯 小灯 寸灯','letter wait home night')
    add('k','echo','','声夜',' 残/寒 迟/支 清/庚 长/阳 传/先','ear night near')
    add('l','','echo','声夜','漏声 鼓声 磬声 夜钟','ear night near')
    add('k','absent','','别','疏/鱼 稀/微 迟/支 来/灰 回/灰','letter wait lack')
    add('l','','absent','别','雁书 信音 远书','letter wait lack')
    add('k','gate','','静','开/灰 关/删 扃/青','after loss future wait')
    add('l','','gate','庭静','竹扉 旧扉 院门 故门','loss wait after')
    add('k','day','','静','斜/麻 低/齐 明/庚 红/东 昏/元','loss path after')
    add('l','','day','暮光','夕阳 落晖 暮霞','loss path after')
    add('k','mist','','山静','浮/尤 收/尤 遥/萧 深/侵 寒/寒 生/庚','far path after')
    add('l','','mist','山静','暮烟 白云 暮云 晚烟','far path after')
    add('k','year','','春','春/真 新/真','loss future after')
    add('l','','year','春庭','故园 故山 旧枝','loss future after')
    for x in rows:
        if x['slot']=='c' and x['w']=='穿':x['take']=['bird','ray','sound']
        if x['slot']=='c' and x['w']=='过':x['take']=['bird','sound','mist','rain','snow']
        if x['slot']=='d' and x['w']=='送':x['take']=['wind'] if x['give']=='carry' else ['sound']
        if x['slot']=='d' and x['w']=='入':x['take']=['wind','ray','sound','mist']
        if x['slot']=='d' and x['give']=='nest':x['take']=['bird']
        if x['slot']=='d' and x['give']=='through':x['take']=['wind','bird']
        if x['slot']=='j' and x['w']=='隔水':x['turn']='far near after'
        if x['slot']=='g' and x['w']=='停杯':x['give']='still'
        if x['slot']=='i' and x['w']=='一字':x['turn']='lack'
        if x['slot']=='i' and x['w']=='旧宅':x['turn']='loss'
        if x['slot']=='i' and x['w']=='远信':x['turn']='lack'
        if x['slot']=='l' and x['w']=='雪花':x['take']=['drift']
    # Where multiple senses are equivalent, union their types.
    merged={}
    for x in rows:
        key=(x['slot'],x['w'],x['give'],x['r'])
        if key not in merged:merged[key]=x;continue
        prev=merged[key]
        prev['tags']=''.join(sorted(set(prev['tags']+x['tags'])))
        prev['turn']=' '.join(sorted(set((prev['turn']+' '+x['turn']).split())))
        prev['take']=sorted(set(prev['take']+x['take']))
    rows[:]=merged.values()
    for a,b in zip('acbdghk','cedfhil'):
        args={x['give'] for x in rows if x['slot']==a}
        rows[:]=[x for x in rows if x['slot']!=b or args.intersection(x['take'])]

def order_scores(rows,slots,n):
    # Discourse head projections, with no token longer than two characters.
    motion='person appear sail bird'
    want={
       'wait':motion+' reply flower','person':motion+' silent time','letter':'reply silent shine time state person',
       'home':'state shine dark time person reply','near':'shine person boat appear reply',
       'far':'dark boat sail appear bird pass','future':'person sail flower earth',
       'loss':'earth flower grow wide state','path':'dark grow earth bird','night':'time silent shine state',
       'ear':'reply silent bell boat shine appear','lack':'linger bloom bird time flow','after':'mark bloom moon flow state grow'}
    scores=np.zeros((len(rows),n),'f')
    for a in slots[8]:
        prefs={p for t in rows[a]['turn'].split() for p in want[t].split()}
        if 'lack' in rows[a]['turn']:prefs.update(['linger','absent','lamp'])
        if 'night' in rows[a]['turn'] or 'letter' in rows[a]['turn']:prefs.update(['lamp','echo','silent'])
        if 'loss' in rows[a]['turn']:prefs.update(['gate','day','year','mark'])
        for b,k in enumerate(slots[9]):scores[a,b]=1.25 if rows[k]['give']in prefs else -.38
    # Predicates similar in meaning still require different arguments.
    avoid={'眠':'故人 故交 远人 那人 一人','寒':'夜更 客宵',
        '新':'竹阴','清':'步声','明':'客窗 一星 半窗 半轮 暮霞','低':'故山 远山 一峰 旧庭',
        '回':'一帆','迟':'一帆 一舟 客帆 钓舟','红':'绿苔 碧苔 一星',
        '青':'草痕 绿苔 碧苔','空':'万山 一庭 一窗 半床','昏':'草痕',
        '凉':'客窗','飞':'一枝 野花 杏花','香':'一枝 柳花','开':'落花 柳花',
        '深':'小窗 夜更 故园 客窗 客衾 石阶 一江 旧楼 故山','稀':'一枝 一灯 漏声','流':'野塘 浅滩 远滩','春':'碧苔 绿苔 草痕',
        '长':'鼓声 夜更','斜':'钓舟 短篷 野舟 小舟','圆':'半轮','生':'一江 野塘 暮江 绿苔 旧苔 草痕 浅滩 远滩','残':'鼓声 雁声 雨声'}
    for a in slots[9]:
        pred=rows[a]
        for b,k in enumerate(slots[10]):
            noun=rows[k]
            if noun['w'] in avoid.get(pred['w'],'').split():scores[a,b]=-5.
            if pred['give'] in ('bird','fly') and noun['w'] in ('一鸥','暮鸦','断鸿'):scores[a,b]+=.3
    for a in slots[10]:
        subj=rows[a];keys=set(subj['take'])
        sound=bool(keys.intersection(('bell','reply','silent','roll'))) and '书' not in subj['w']
        actor=bool(keys.intersection(('person','sail','appear')))
        letter='书' in subj['w']
        night=bool(keys.intersection(('time','state','shine','roll','silent','rest')))
        view=not (sound or letter or 'time' in keys)
        for b,k in enumerate(slots[11]):
            f=rows[k]; kind=f['give']
            yes={'absent':(actor and '人' in subj['w']),'query':actor and '人' in subj['w'],'find':sound,'when':night,
                 'only':view and ('人' not in subj['w']),'near':view,'frame':view,'far':view or sound,'deep':night or sound,
                 'guess':actor or sound or letter,'still':view or sound}.get(kind,True)
            if f['w']in ('忽觉','渐觉','始觉'):yes=night or sound or 'grow' in keys
            if f['w']in ('纸上','枕上'):yes=False
            if f['w']in ('雨后','雪后'):yes='earth' in keys or 'flower' in keys
            if f['w']in ('几度','几日','甚日'):yes=actor and '人' in subj['w']
            if kind=='near' and any(c in subj['w']for c in '万远江庭窗床园'):yes=False
            if kind=='far' and '庭' in subj['tags']:yes=False
            if kind=='frame' and ('庭' in subj['tags'] or '客' in subj['tags']):yes=False
            scores[a,b]=.25 if yes else -5.5
    return scores

