"""Hand-written, 100% original synthetic scenarios for longform-continuity-bench-v0.

Every scenario yields two samples that share the same context chapters:
  * a *consistent* target passage   -> has_contradiction = False
  * a *contradicting* target passage -> has_contradiction = True
All characters, places and events are invented for this benchmark.
"""

EN = [
    dict(
        slug="mara-eyes", category="character_attribute",
        chapters=[
            "Chapter 1 — The Salt Ledger\nMara Voss kept the harbor accounts in a room that smelled of tar and wet paper. She was thirty-one, narrow-shouldered, and had the grey eyes of her mother, the kind sailors called 'fog-glass'. When the customs inspector leaned over her desk, she did not look up.",
            "Chapter 2 — Ledger Lines\nThree crates from the Halvard shipment had been logged twice. Mara traced the double entry back to a clerk who had left the city in spring, and she began to suspect the mistake had been paid for.",
        ],
        consistent="Chapter 3 — Fog-Glass\nThe inspector finally met her stare. 'You have your mother's eyes,' he said, and Mara let the grey of them go cold and flat as the morning harbor.",
        contradiction="Chapter 3 — Fog-Glass\nThe inspector finally met her stare. Mara's bright green eyes, the same green as the bottle-glass in her window, did not waver.",
        ctype="eye_color_drift",
        evidence="had the grey eyes of her mother, the kind sailors called 'fog-glass'",
        explanation="Chapter 1 establishes Mara's eyes as grey; the target passage describes them as bright green with no in-story explanation.",
    ),
    dict(
        slug="harbor-fire", category="timeline",
        chapters=[
            "Chapter 1 — Ash Season\nTheo was nine years old when the harbor fire took the east docks. He remembered the smell of burning rope and his father carrying him on his shoulders above the crowd.",
            "Chapter 4 — Return\nEleven years after the fire, Theo came back to the rebuilt docks with a surveyor's licence and a borrowed coat.",
        ],
        consistent="Chapter 5 — The Surveyor\nAt twenty, Theo was the youngest surveyor the harbor office had ever hired, and the old dock-master still called him 'the fire boy'.",
        contradiction="Chapter 5 — The Surveyor\nIt had barely been five years since the harbor fire, and at fourteen Theo was already the harbor office's licensed surveyor.",
        ctype="elapsed_time_conflict",
        evidence="Eleven years after the fire, Theo came back to the rebuilt docks",
        explanation="Theo was nine at the fire and returns eleven years later (age twenty). The target claims only five years have passed and that he is fourteen.",
    ),
    dict(
        slug="iron-rule", category="world_rule",
        chapters=[
            "Chapter 2 — The First Law of Veyl\nEvery apprentice in Veyl learns the first law before they learn their letters: cold iron drinks spellwork. A mage in iron shackles is no more dangerous than a baker.",
            "Chapter 6 — The Cells\nThe tribunal locked Seren in iron cuffs. She tested the old words under her breath and felt nothing answer, as the law promised.",
        ],
        consistent="Chapter 7 — Breaking Out\nWith the cuffs still on, Seren had no magic to reach for, so she reached for the guard's keyring instead, slowly, while he slept.",
        contradiction="Chapter 7 — Breaking Out\nStill wearing the iron cuffs, Seren whispered a single word and a spear of white fire blew the cell door off its hinges.",
        ctype="magic_system_violation",
        evidence="cold iron drinks spellwork. A mage in iron shackles is no more dangerous than a baker",
        explanation="The world's established rule is that iron fully blocks magic, and chapter 6 confirms it on Seren. The target has her casting while cuffed without any justification.",
    ),
    dict(
        slug="okafor-voice", category="voice_drift",
        chapters=[
            "Chapter 1 — Bridge Watch\nCaptain Ada Okafor spoke the way she navigated: short, exact, no wasted heading. 'Report.' 'Depth.' 'Hold course.' The crew joked that she rationed words like fresh water.",
            "Chapter 3 — Squall\n'Reef sails. Now,' Okafor said. When the mate argued, she only repeated it, quieter. Nobody argued twice.",
        ],
        consistent="Chapter 4 — After the Storm\nOkafor surveyed the split mast. 'Damage?' The mate listed it. She nodded once. 'Fix the mast first. Then sleep.'",
        contradiction="Chapter 4 — After the Storm\nOkafor surveyed the split mast. 'Well, gosh, folks, honestly that was a total nightmare, huh? Like, I kind of want to just chill and grab a snack and maybe we can fix all this stuff later, yeah?'",
        ctype="dialogue_register_shift",
        evidence="Captain Ada Okafor spoke the way she navigated: short, exact, no wasted heading",
        explanation="Okafor's established voice is terse and commanding; the target gives her rambling, casual, slang-heavy dialogue inconsistent with her characterization.",
    ),
    dict(
        slug="bram-death", category="character_status",
        chapters=[
            "Chapter 3 — The Long Winter\nUncle Bram died in the last week of January. They buried him under the rowan tree because the ground in the churchyard was frozen solid.",
            "Chapter 5 — Inheritance\nNell found Bram's reading glasses in the drawer of the kitchen table and could not bring herself to move them.",
        ],
        consistent="Chapter 6 — Spring Thaw\nIn April the rowan tree put out its first leaves over Bram's grave, and Nell brought two cups of tea out to the garden out of habit before she remembered.",
        contradiction="Chapter 6 — Spring Thaw\nIn April Uncle Bram poured Nell a cup of tea in the kitchen and complained, as always, that she never visited enough.",
        ctype="dead_character_reappears",
        evidence="Uncle Bram died in the last week of January",
        explanation="Bram dies in chapter 3; the target has him alive and speaking in April with no resurrection, flashback or dream framing.",
    ),
    dict(
        slug="lighthouse", category="setting",
        chapters=[
            "Chapter 1 — Kestrel Point\nThe lighthouse stood alone on the north cliff, a full hour's walk above the town, and from the lantern room you could see the whole bay curl south toward the marshes.",
            "Chapter 2 — The Keeper\nEvery evening Ilse climbed the north path to the lighthouse with oil and bread, the town lights shrinking behind her.",
        ],
        consistent="Chapter 3 — Signal\nFrom the top of the north cliff Ilse watched the storm crawl in over the southern marshes and lit the lamp an hour early.",
        contradiction="Chapter 3 — Signal\nIlse walked down to the lighthouse on the southern edge of the marshes, just a few steps from the town square.",
        ctype="location_conflict",
        evidence="The lighthouse stood alone on the north cliff, a full hour's walk above the town",
        explanation="The lighthouse is established on the north cliff an hour from town; the target relocates it to the southern marshes beside the town square.",
    ),
    dict(
        slug="sisters", category="relationship",
        chapters=[
            "Chapter 1 — Two Lamps\nLena and Iris Marlow were sisters, two years apart, who had shared a bedroom and a single reading lamp until Iris left for the conservatory.",
            "Chapter 4 — Letters\nLena wrote to her sister every Sunday. Iris answered every third letter, in pencil, always apologizing.",
        ],
        consistent="Chapter 5 — The Conservatory\nWhen Lena finally visited, Iris ran down the marble steps and hugged her so hard their foreheads knocked together, just like when they were girls.",
        contradiction="Chapter 5 — The Conservatory\nLena had never met Iris before. She introduced herself politely and asked the young violinist where she was from.",
        ctype="relationship_conflict",
        evidence="Lena and Iris Marlow were sisters, two years apart, who had shared a bedroom",
        explanation="Lena and Iris are sisters who grew up together; the target treats them as strangers meeting for the first time.",
    ),
    dict(
        slug="river-key", category="object_continuity",
        chapters=[
            "Chapter 7 — The Bridge\nThere was only one key to the archive vault. Corin held it over the railing for a long moment, then let it fall into the black river.",
            "Chapter 8 — Locked\nThe archivists spent two days trying to drill the vault lock and gave up. Without the key, they said, the door would have to be cut out of the wall.",
        ],
        consistent="Chapter 9 — The Cutters\nThe stonemasons arrived on the third morning to cut the vault door from the wall, since the only key was somewhere at the bottom of the river.",
        contradiction="Chapter 9 — The Cutters\nCorin took the archive key from his coat pocket, turned it twice in the lock, and the vault door swung open.",
        ctype="object_reappears",
        evidence="There was only one key to the archive vault. Corin held it over the railing for a long moment, then let it fall into the black river.",
        explanation="The only vault key was thrown into the river; the target has Corin producing it from his pocket without explanation.",
    ),
    dict(
        slug="tuesday", category="timeline",
        chapters=[
            "Chapter 10 — Tuesday Night\nThe gallery robbery happened on Tuesday night, a few minutes after the cathedral bells struck eleven.",
            "Chapter 11 — Statements\nDetective Rhee took statements until three in the morning and slept in her car outside the station.",
        ],
        consistent="Chapter 12 — Wednesday\nOn Wednesday morning, still wearing Tuesday's shirt, Rhee knocked on the curator's door with a coffee in each hand.",
        contradiction="Chapter 12 — The Morning After\nEarly on Monday morning, the day after the robbery, Rhee knocked on the curator's door with a coffee in each hand.",
        ctype="day_sequence_conflict",
        evidence="The gallery robbery happened on Tuesday night",
        explanation="The robbery is on Tuesday night, so the next morning is Wednesday; the target calls the day after the robbery Monday.",
    ),
    dict(
        slug="jonah-water", category="ability",
        chapters=[
            "Chapter 2 — Dry Land\nJonah had never learned to swim. Since the ferry accident that drowned his brother he would not even wade past his knees.",
            "Chapter 5 — The Lake House\nWhile the others raced to the raft, Jonah stayed on the dock, gripping its edge with both hands.",
        ],
        consistent="Chapter 6 — The Capsized Canoe\nWhen the canoe flipped, Jonah couldn't go in after Mira; he shoved the long oar out across the water and screamed for her to grab it.",
        contradiction="Chapter 6 — The Capsized Canoe\nWhen the canoe flipped, Jonah dove in without a second thought and swam the length of the lake with powerful, practiced strokes.",
        ctype="ability_conflict",
        evidence="Jonah had never learned to swim",
        explanation="Jonah cannot swim and is afraid of deep water; the target shows him swimming expertly with no setup for the change.",
    ),
    dict(
        slug="ship-name", category="naming",
        chapters=[
            "Chapter 1 — Papers\nThe ship was registered as the Halcyon Drift, a three-masted trader with a cracked figurehead and a captain who owed money in four ports.",
            "Chapter 3 — Crew\nEvery hand aboard the Halcyon Drift had signed on for one reason: nobody else would hire them.",
        ],
        consistent="Chapter 4 — Harbor Master\n'Halcyon Drift,' the harbor master read from the papers, and sighed. 'Your captain still owes us for last year.'",
        contradiction="Chapter 4 — Harbor Master\n'The Morning Gale,' the harbor master read from their papers. 'Your three-master, with the cracked figurehead.'",
        ctype="name_conflict",
        evidence="The ship was registered as the Halcyon Drift",
        explanation="The crew's ship is registered as the Halcyon Drift; the target gives the same ship's papers a different name with no renaming event.",
    ),
    dict(
        slug="pov", category="pov_drift",
        chapters=[
            "Chapter 1 — I Remember the Orchard\nI was twelve the summer the orchard burned. I remember the bees most of all, and how my grandmother never once raised her voice.",
            "Chapter 2 — Grandmother\nI did not understand then what she had sold to rebuild it. I understand now, and I wish I didn't.",
        ],
        consistent="Chapter 3 — The Deed\nI found the deed years later, folded inside her hymn book, and I sat on the cellar stairs and read it twice.",
        contradiction="Chapter 3 — The Deed\nYears later, the narrator's cousin Pell finds the deed inside the hymn book while the narrator, unknown to anyone, is asleep three towns away; Pell decides to keep it secret forever.",
        ctype="narrative_perspective_shift",
        evidence="I was twelve the summer the orchard burned. I remember the bees most of all",
        explanation="The book is a retrospective first-person narration; the target abruptly switches to a third-person omniscient present tense describing events the narrator could not know.",
    ),
]

ZH = [
    dict(
        slug="scar-brow", category="character_attribute",
        chapters=[
            "第一章 雪夜来客\n沈清禾左眉上有一道寸许长的旧疤，是十岁那年从马上摔下来留下的。她习惯用碎发遮住它，只有在练剑时才会露出来。",
            "第二章 剑庐\n剑庐里的老匠人看了她一眼，道：“左眉那道疤，倒像是我当年打的那把短刀留下的。”沈清禾没有接话。",
        ],
        consistent="第三章 对镜\n夜里她对着铜镜拆下发带，左眉的旧疤在烛光里泛着淡淡的白。",
        contradiction="第三章 对镜\n夜里她对着铜镜拆下发带，右眉那道自幼便有的旧疤在烛光里泛着淡淡的白，左眉光洁如初。",
        ctype="外貌特征漂移",
        evidence="沈清禾左眉上有一道寸许长的旧疤",
        explanation="前文多次交代疤痕在左眉，目标段落改为右眉并强调左眉光洁，属于人物外貌设定前后矛盾。",
    ),
    dict(
        slug="ten-years", category="timeline",
        chapters=[
            "第一章 离乡\n林骁十七岁那年背着一只旧包袱离开了青石镇，从此再没回过家。",
            "第五章 归途\n离家整整十年后，二十七岁的林骁站在镇口那棵老槐树下，几乎认不出自家的院门。",
        ],
        consistent="第六章 旧识\n卖豆腐的王婶眯着眼看了他半天：“是骁娃子？十年了，都长成这样了。”",
        contradiction="第六章 旧识\n卖豆腐的王婶眯着眼看了他半天：“骁娃子？你走了才三年，怎么就老成这样了？”林骁笑道自己今年刚满二十。",
        ctype="时间跨度冲突",
        evidence="离家整整十年后，二十七岁的林骁站在镇口那棵老槐树下",
        explanation="前文明确林骁离家十年、现年二十七岁；目标段落改为离家三年、年满二十，时间线自相矛盾。",
    ),
    dict(
        slug="sword-flight", category="world_rule",
        chapters=[
            "第二章 门规\n青岚宗门规第一条：弟子未至筑基，不得御剑。炼气期灵力不足以撑起飞剑，强行御剑者轻则坠伤，重则经脉尽断。",
            "第四章 外门\n外门弟子许小满刚入炼气二层，每天最大的心愿，就是早日筑基，好飞上后山看日出。",
        ],
        consistent="第五章 后山\n许小满仍是炼气二层，只得沿着三千级石阶一步一步爬上后山，到山顶时日头已经老高。",
        contradiction="第五章 后山\n炼气二层的许小满祭出飞剑，轻轻一跃便御剑而起，片刻就飞上了后山之巅，全程气息平稳，毫无异样。",
        ctype="修炼体系违例",
        evidence="弟子未至筑基，不得御剑。炼气期灵力不足以撑起飞剑",
        explanation="世界观规定炼气期无法御剑，目标段落中炼气二层的许小满毫无代价地御剑飞行，且未给出任何特殊解释。",
    ),
    dict(
        slug="butler-voice", category="voice_drift",
        chapters=[
            "第一章 周伯\n周伯在沈府做了四十年管家，说话永远是不紧不慢的一句“少爷请”“少爷且慢”，连老爷都说他比读书人还讲礼数。",
            "第三章 夜归\n少爷醉醺醺翻墙回府，周伯提着灯笼候在墙下，只低声道：“少爷，夜露重，老奴扶您回房。”",
        ],
        consistent="第四章 账本\n周伯将账本双手奉上：“少爷，这几处亏空，老奴已一一标出，请少爷过目。”",
        contradiction="第四章 账本\n周伯把账本往桌上一摔：“沈三你个败家玩意儿，老子跟你说多少回了，再乱花钱看老子不抽死你！”",
        ctype="人物语气失真",
        evidence="说话永远是不紧不慢的一句“少爷请”“少爷且慢”，连老爷都说他比读书人还讲礼数",
        explanation="周伯的人设是恭敬守礼、称“少爷”的老管家；目标段落中他粗口辱骂、直呼其名，语气与人设严重不符且无铺垫。",
    ),
    dict(
        slug="master-passing", category="character_status",
        chapters=[
            "第二章 坐化\n云鹤真人于腊月初八在静室中坐化，留下一柄拂尘和半卷未写完的经书。",
            "第三章 守灵\n弟子们为师父守灵七日，第七日夜里，大师兄将那半卷经书供在了灵位前。",
        ],
        consistent="第四章 开春\n开春后，大师兄每日清晨都会去静室打扫一遍，拂尘仍挂在原处，仿佛师父只是出门云游。",
        contradiction="第四章 开春\n开春后，云鹤真人亲自打开山门，笑呵呵地考校起新入门弟子的功课。",
        ctype="已故人物复现",
        evidence="云鹤真人于腊月初八在静室中坐化",
        explanation="云鹤真人已于第二章坐化，目标段落中他又亲自开山门考校弟子，且无回忆、梦境或复活的交代。",
    ),
    dict(
        slug="ferry", category="setting",
        chapters=[
            "第一章 落霞镇\n落霞镇坐落在大江南岸，唯一的渡口却在对面的北岸，镇上人过江都要先坐摆渡船。",
            "第二章 摆渡人\n老艄公每天卯时从北岸渡口撑船过来，接南岸的镇民过江赶集。",
        ],
        consistent="第三章 赶集\n阿蛮天不亮就在南岸江边等船，坐着老艄公的摆渡船到了北岸渡口，才算真正上了官道。",
        contradiction="第三章 赶集\n阿蛮出了家门，在落霞镇北头步行片刻便到了渡口，根本不用过江。",
        ctype="地理方位冲突",
        evidence="落霞镇坐落在大江南岸，唯一的渡口却在对面的北岸",
        explanation="前文设定小镇在南岸、渡口在北岸需坐船过江；目标段落写成步行即达且不必过江，地理方位矛盾。",
    ),
    dict(
        slug="twins", category="relationship",
        chapters=[
            "第一章 双生\n苏念与苏砚是一对龙凤胎，同年同月同日生，苏砚只比妹妹早出生半个时辰。",
            "第三章 生辰\n每年生辰，母亲都会煮两碗长寿面，一碗多放葱，一碗不放葱，兄妹俩从小就分得清清楚楚。",
        ],
        consistent="第四章 及笄\n苏念及笄那日，苏砚也恰好行了冠礼前的小礼，兄妹俩同一天长大成人。",
        contradiction="第四章 及笄\n苏念及笄那年，比她年长六岁的哥哥苏砚早已在京城做了三年官。",
        ctype="亲属关系冲突",
        evidence="苏念与苏砚是一对龙凤胎，同年同月同日生",
        explanation="苏念与苏砚是龙凤胎，同年出生；目标段落称苏砚比她大六岁，与亲属设定矛盾。",
    ),
    dict(
        slug="jade", category="object_continuity",
        chapters=[
            "第六章 断玉\n那块祖传玉佩在打斗中摔成了两半。林晚把其中一半塞进阿蛮手里：“以后凭这个来找我。”",
            "第七章 分别\n阿蛮把半块玉佩用红绳穿了，贴身挂在胸口，再没摘下来过。",
        ],
        consistent="第八章 相认\n三年后，阿蛮从怀里掏出那半块玉佩，林晚手中的另一半与它严丝合缝地拼在了一起。",
        contradiction="第八章 相认\n三年后，阿蛮从怀里掏出那块完好无损、毫无裂痕的祖传玉佩，林晚一眼就认了出来。",
        ctype="道具状态冲突",
        evidence="那块祖传玉佩在打斗中摔成了两半。林晚把其中一半塞进阿蛮手里",
        explanation="玉佩已摔成两半，阿蛮只持有一半；目标段落中阿蛮拿出的却是完整无裂痕的玉佩，且无修复情节。",
    ),
    dict(
        slug="winter", category="timeline",
        chapters=[
            "第九章 大雪\n时值隆冬，京城连下了三天大雪，护城河都冻得能走人。",
            "第十章 围炉\n当晚众人在客栈围炉夜话，约定次日一早出城去西山踏雪。",
        ],
        consistent="第十一章 踏雪\n次日清晨，西山白茫茫一片，众人踩着没过脚踝的积雪上山，呵出的气都是白的。",
        contradiction="第十一章 踏雪\n次日清晨，西山脚下荷花盛开，蝉鸣聒噪，众人热得脱了外衫，在溪边纳凉。",
        ctype="季节冲突",
        evidence="时值隆冬，京城连下了三天大雪",
        explanation="故事时间是隆冬大雪，目标段落为次日，却出现荷花盛开、蝉鸣、酷热等盛夏景象。",
    ),
    dict(
        slug="illiterate", category="ability",
        chapters=[
            "第二章 镖师\n陆归是个粗人，自幼在镖局长大，一个大字不识，连自己的名字都只会画个圈。",
            "第五章 押镖\n每回签押镖单，都是账房先生替他念一遍，他再按个手印了事。",
        ],
        consistent="第六章 密信\n陆归截下那封密信，翻来覆去看不懂，只好连夜揣着它去找账房先生念给他听。",
        contradiction="第六章 密信\n陆归截下那封密信，就着灯火一目十行地读完，冷笑一声：“好一手借刀杀人的笔法。”",
        ctype="能力设定冲突",
        evidence="一个大字不识，连自己的名字都只会画个圈",
        explanation="陆归被设定为不识字，目标段落中他却能快速阅读并点评密信的笔法，且无习字的铺垫。",
    ),
    dict(
        slug="inn-name", category="naming",
        chapters=[
            "第三章 听雨楼\n镇东头唯一的客栈叫听雨楼，掌柜是个独眼的老妇人，楼后有一株两人合抱的老桂树。",
            "第四章 夜宿\n众人在听雨楼落脚，掌柜给他们开了二楼临街的三间上房。",
        ],
        consistent="第五章 再访\n半年后再路过镇东，听雨楼的招牌已经褪了色，楼后的老桂树却开得正好。",
        contradiction="第五章 再访\n半年后再路过镇东，众人又住进了那家掌柜独眼、楼后种着老桂树的望月楼，仿佛它一直就叫这个名字。",
        ctype="名称冲突",
        evidence="镇东头唯一的客栈叫听雨楼",
        explanation="同一家客栈前文名为听雨楼，目标段落在无改名情节的情况下称其为望月楼。",
    ),
    dict(
        slug="first-person", category="pov_drift",
        chapters=[
            "第一章 我与老宅\n我十二岁那年随父亲搬进城西的老宅。很多年后我才明白，那年夏天发生的一切，都与阁楼上那只樟木箱有关。",
            "第二章 阁楼\n我第一次爬上阁楼时，樟木箱上落满了灰。我没敢打开它，只记得箱角刻着一个“秦”字。",
        ],
        consistent="第三章 樟木箱\n直到父亲出殡后，我才终于撬开那只樟木箱。里面只有一叠泛黄的信，落款都是一个“秦”字。",
        contradiction="第三章 樟木箱\n此刻，远在千里之外的秦姓女子正对着烛火落泪，而那个名叫“我”的少年对此一无所知；全知的叙述者冷眼看着这一切。",
        ctype="叙事视角突变",
        evidence="我十二岁那年随父亲搬进城西的老宅。很多年后我才明白",
        explanation="全书为第一人称回忆视角，目标段落突然切换为第三人称全知视角，描写叙述者不可能知晓的场景，属于叙事视角漂移。",
    ),
]
