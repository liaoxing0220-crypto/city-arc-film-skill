# 5 乐章 18 镜城市叙事公式与提示词指南

## 一、 为什么“城市弧度”会爆火？

观众在 19 秒内获得强烈爽感的底层结构由 3 个要素叠加而成：
1. **几何强迫症锚点**：18 个跨度极大、完全无关的物体（湖堤、水果、瓷器、石拱、雨伞、建筑、汤圆、蟹盘、立交、渔网、滑轮、船头、夜色穹顶）全部锁死在画面下方**同一条圆弧**上。
2. **极致尺度跳切（Aerial ↔ Macro）**：不要连续放 5 个航拍。用「百米航拍 → 毫米微距特写 → 千年器物 → 街头烟火 → 工业硬核」制造持续的视觉多巴胺。
3. **家乡暗号共鸣**：每个城市都有本地人秒懂、外地人好奇的文化暗号（美食、非遗、地标建筑），天然驱动评论区讨论与家族群转发。

---

## 二、 通用 5 乐章 18 镜城市填表公式

把任意城市按以下结构填入 `storyboard.json`：

| 乐章 | 镜号 | 建议节奏 | 镜头角色与选材模板 | 宁波示范案例 |
| :--- | :---: | :---: | :--- | :--- |
| **一、入画立规** | `#01` | ~2.3s | **宏观水景/自然航拍**：弧形堤岸、山脊、河湾，慢入建立弧线规则 | 东钱湖陶公堤晨雾航拍 |
| | `#02` | ~1.0s | **极致微距物产**：带露珠/绒毛的本地名果或花卉顶部圆弧 | 慈溪荸荠杨梅 100mm 微距 |
| | `#03` | ~1.1s | **极简工艺/博物馆器物**：瓷器、漆器、玉器、青铜器曲面特写 | 越窑秘色青瓷莲瓣釉面 |
| **二、历史人文** | `#04` | ~1.3s | **古建虚实前景**：前景石雕抱鼓石/古桥拱，虚化后景经典古建与灯笼 | 天一阁石雕前景 + 飞檐暖灯 |
| | `#05` | ~0.9s | **市井老街意象**：前景油纸伞/灯笼/古门拱，后景老街夜景或细雨运河 | 南塘老街桐油纸伞 + 马头墙 |
| | `#06` | ~1.2s | **大师建筑/文化地标**：有辨识度的当代博物馆/书院/特色外立面 | 宁波博物馆（王澍瓦爿墙） |
| | `#07` | ~0.9s | **现代穹顶/艺术地标**：大剧院、体育馆、科技馆的流畅弧形屋顶 | 宁波大剧院白色贝壳穹顶 |
| **三、舌尖乡愁** | `#08` | ~1.0s | **国民辨识度美食微距**：热气袅袅的标志性点心/主食顶部弧面 | 宁波黑芝麻桂花汤圆微距 |
| | `#09` | ~0.9s | **本地硬菜/瓷盘构图**：白瓷圆盘上弧边盛装最具代表性的本地菜肴 | 红膏呛蟹（白瓷盘弧边） |
| | `#10` | ~0.9s | **街头酥香小吃**：刚出炉的酥饼、麻花、糕点堆叠弧面 | 宁波海苔芝麻油赞子 |
| | `#11` | ~0.7s | **农耕/渔村丰收**：竹编晒匾/竹簸箕弧边盛满海货/稻谷/茶叶 | 象山渔村竹匾晒海鱼 |
| **四、山海加速** | `#12` | ~0.7s | **蓝调摩登城景**：历史洋楼、钟楼、江岸复古石拱栏蓝调灯火 | 宁波老外滩江北岸天主教堂 |
| | `#13` | ~0.8s | **高能交通光轨**：航拍暮色盘山公路发卡弯或城市环形立交车流光轨 | 四明山秋日红枫盘山发卡弯 |
| | `#14` | ~0.4s | **极简几何闪切**：纯白拱桥、摩天轮弧段、体育场钢拱（纯蓝天底） | 三江口琴桥纯白钢拱 |
| | `#15` | ~1.0s | **诗意动态高潮**：渔民凌空撒网剪影、龙舟船头或舞龙抛物线 | 象山开渔晨雾东海撒网 |
| | `#16` | ~0.9s | **硬核工业/现代实力**：港口红滑轮钢索、高铁车头、巨型风电/厂区弧线 | 宁波舟山港红滑轮 + 桥吊巨轮 |
| | `#17` | ~1.2s | **留白开阔过渡（音乐静默呼吸段）**：船头白弧护栏/观景台对称远眺大桥或地标 | 船头护栏远眺杭州湾跨海大桥 |
| **五、夜景定版** | `#18` | ~2.0s+ | **璀璨夜景大弧顶 + 终版字标与印章**：暖金灯光穹顶 + 城市核心天际线 | 三江口璀璨夜色 + `中国·宁波` + `甬城`红印 |

---

## 三、 高吻合度生图 Prompt 黄金模板

生图时务必同时传入 `guide/arc_composition_template.png`，并套用以下英文结构（英文对 Nano Banana 3 / Flux / Imagen 几何遵循最精准）：

```text
Using the attached image as a strict composition blueprint, replace the dark lower dome silhouette with the exact matching curved shape in a photorealistic 16:9 <lens & genre, e.g., aerial drone / 100mm macro / 85mm telephoto architectural> photograph of <Specific City Landmark/Food> in <City>, China.
<Detailed description of the physical object forming the EXACT symmetrical lower convex circular arc from bottom-left to bottom-right, peaking cleanly at horizontal center, 48% down from top>.
Above the arc is <clean, uncluttered atmospheric background leaving calm negative space in the upper-center for typography>.
Shot on ARRI Alexa 35mm film, refined low-saturation poetic cinema color grading, authentic natural lighting.
Completely replace all gray template areas. NO text, NO letters, NO readable signs, NO watermarks, NO borders.
```

## 四、 锁机位图生视频（I2V）Prompt 黄金模板

```text
Static locked-off <lens> tripod camera, zero camera movement, zero zoom, zero pan.
<Describe ONLY 1-2 gentle environmental/subject motions: drifting morning mist, shimmering water ripples, rising steam ribbons, swaying lanterns, flowing traffic light trails, slow-motion net settling, twinkling skyline lights> while the curved foreground arc remains completely stationary.
Photorealistic 35mm cinema film.
```

## 五、 抖音发布爆款包装要点

1. **封面**：首选 `#18` 片尾璀璨夜景 + 书法大字与朱红印章帧（或 `#13` 航拍光轨弧线帧）。
2. **自主声明**：发布页「高级设置」勾选 **「内容由 AI 生成」**，合规且防限流。
3. **神级置顶评论**（拉高转发和评论率）：主动抛出 3–4 个没放进来的本地热门地标或小吃，让老乡在评论区“点名催更第二弹”。
4. **音画双方案**：既可直接发带乐版，也可传 `master_1080p_nosound.mp4` 并在抖音点选挑战赛「同款音乐」，蹭热榜算法池。
