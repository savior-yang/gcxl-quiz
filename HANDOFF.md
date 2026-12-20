# 思政课题库（savior-yang.github.io/gcxl-quiz）交接文档

写给接手开发的工程师 / Agent。请先通读，尤其"兼容性红线"一节。

## 1. 项目概况

- 仓库：https://github.com/savior-yang/gcxl-quiz （Public，分支 `main`，GitHub Pages 部署在 `main` 根目录）
- 线上地址：
  - 思政课题库（主入口）：https://savior-yang.github.io/gcxl-quiz/tiku/
  - 同一份页面的旧入口（二维码历史链接，勿删）：https://savior-yang.github.io/gcxl-quiz/mayuan/
  - 工程训练习题集题库（另一个独立页面，勿动）：https://savior-yang.github.io/gcxl-quiz/
  - 两份对照 PDF：`files/mayuan_qa.pdf`（141 页）、`files/history_qa.pdf`（98 页）
- 技术栈：纯静态单页 HTML + 原生 CSS + 原生 JavaScript（无框架、无 npm 依赖、无后端）。
  题目数据在构建时以 JSON 内嵌进 `tiku/index.html`（约 870KB）。
- 本地持久化：浏览器 `localStorage`。
- 云同步：免费公共 KV 服务 kvdb.io（匿名云档案号，详见第 5 节）。

## 2. 仓库结构

```
/index.html              工程训练习题集题库（155 题，独立页面，勿动）
/tiku/index.html         思政课题库（马原+中国近现代史，构建产物）
/mayuan/index.html       同上，与 tiku/index.html 完全一致（旧二维码入口）
/files/mayuan_qa.pdf     马原题目与答案对照 PDF
/files/history_qa.pdf    中国近现代史题目与答案对照 PDF（第一至十章）
/src/template.html       思政课题库源码模板（含 __DATA__ 占位符）
/src/mayuan_questions.json   马原题库数据（1104 题）
/src/history_questions.json  中国近现代史题库数据（977 题）
/src/build.py            构建脚本（标准库 Python 3）
/HANDOFF.md              本文件
```

## 3. 构建与本地预览

```bash
# 修改 src/template.html 或题库 JSON 后，重新生成 tiku/index.html 与 mayuan/index.html
python src/build.py

# 本地预览（必须走 http，file:// 下 localStorage / fetch 行为不同）
python -m http.server 8000
# 浏览器打开 http://localhost:8000/tiku/
```

`src/build.py` 只做一件事：读 `src/template.html`，把 `__DATA__` 替换为
`{modules:[{id:"mayuan",...},{id:"history",...}]}` 的 JSON（`ensure_ascii=False`、无空格），
同时写入 `tiku/index.html` 和 `mayuan/index.html`。**改完务必运行 build.py，不要手改构建产物。**

## 4. 题目数据格式

`mayuan_questions.json`：

```json
{"chapters":["导论","第一章",...,"第七章"],
 "questions":[{"chapter":"导论","goal":"知识目标","type":"single","no":1,
               "stem":"马克思主义产生于（ ）",
               "options":[{"k":"A","t":"18世纪90年代"},...],
               "answer":"B","id":"导论-1","index":1}]}
```

`history_questions.json`：`{"chapters":["第01章",...,"第10章"],"questions":[...]}`
（每题 `id` 形如 `H-第01章-single-1`，`chapter`、`type`、`stem`、`options`、`answer`、`no`、`src_no`）。

- `type`：`single`（单选，answer 为单字母如 `B`）、`multi`（多选，answer 为有序字母如 `ACD`）、`judge`（判断，answer 为 `是` / `否`）。
- 运行时会把 `q.mod` 设为 `mayuan` / `history`，模块标题等从 `modules` 读取。
- 题库来源：马原来自 8 个 Word 文档（导论+第一至七章），历史来自 3 个 Excel 表；判断题答案原文为"是/否"；历史题库去掉了 1 道重复题（978→977）。

## 5. 功能清单（当前已实现）

开始页：
- 题库模块切换（马克思主义基本原理 / 中国近现代史纲要）
- 搜索框：输入即搜（150ms 防抖），只搜当前模块的题干+选项；归一化（去空格/标点、全半角、与/及/同→和），归一化子串命中；未命中时用二字组覆盖率≥0.8 做模糊匹配并按相关度排序；命中黄底高亮；点结果从该题开始（队列=全部命中）。
- 章节筛选、题型筛选（单选/多选/判断）、顺序（原序/随机）、练习方式（答题模式 / 背题模式）
- 今日任务：按数量生成（不限上限，按当前范围/顺序）；自主选题（章节下拉 + 起始/截止题号 → 加入任务，可跨章节、跨模块累加）；"只加入没做过的题"（默认不勾选，勾选则跳过有答题历史的题）；任务统计（已选/本次已做/对错/未做/以前做过可重练）；任务列表（每题状态）；开始今日任务；清空任务；"只加入没做过的题"未勾选时，以前做过的题照常可重做。
- 我的收藏（见下）
- 云同步（见下）
- 我的备注：列表 + 导出备注（JSON）/ 导入备注 + 单条删除
- 我的存档（最多 5 个）：列表/继续/删除
- 配套文档 PDF 链接

答题页（`tiku/index.html` 内 JS 逻辑，模板见 `src/template.html`）：
- 单选/判断点选项即判分；多选勾选后点"提交答案"（集合相等判分）；答对绿、答错红并显示正确答案全文；显示 正确/错误 计数、进度条、第 X / N 题、模块·章节·题型。
- 自动跳转下一题（AUTO_MS=1400ms，约 1.4 秒）；"暂停自动跳转/开启自动跳转"。
- 上一题 / 下一题；已答题保留作答与反馈。
- "跳到 [题号] 题 → 跳转"（当前队列序号 1..N）。
- 工具栏：今日任务进度徽标、跳到题号、☆ 收藏/★ 已收藏（切换）、存档、退出答题。
- 背题模式：题目+答案同时显示（正确项高亮、答案行），**备注框同时显示**（不用先点记住了）；可提前添加/编辑备注；"记住了/没记住"自评（计入对错、历史、任务）；同样支持自动跳转/暂停。
- 备注：答完题（答题模式）或打开题（背题模式）显示备注框；可添加/编辑/删除；再次答到/翻回时显示；**输入备注时暂停自动跳转**，保存/取消/删除后恢复（若此前开启了自动跳转且未手动暂停）；不写备注则正常自动跳转。
- 退出答题：保存"上次中断"快照（`sztiku_last_v1`），回开始页并提示；下次点开始若检测到同模块未完成会话，弹窗问"继续上次/重新开始"（"上次中断"不占 5 个存档名额）。
- 收藏：每题可切换；开始页"我的收藏"显示列表，"练习收藏"（队列=收藏题，按收藏顺序）、"清空收藏"、逐条"取消收藏"。
- 我的备注列表、导出/导入：开始页 "我的备注" 可直接查看全部备注及对应题目，逐条删除；"导出备注"下载 `思政课题库备注备份_YYYYMMDD.json`；"导入备注"合并导入。
- 云同步：见第 6 节。

结果页：得分 x/N、正确率、答错数、未作答数、今日任务进度（完成则标"已完成"）；错题列表（模块·章节·题型、题干、正确答案）；"再来一遍 / 只练错题 / 返回设置"。

## 6. localStorage 键与数据结构（**兼容性红线：键名与字段不要改**）

| 键 | 内容 |
|---|---|
| `sztiku_last_v1` | 上次中断会话快照 `{v,module,chapter,type,order,mode,task,ids[],idx,right,wrong,responses[],wrongIds[],at}` |
| `sztiku_saves_v1` | 存档数组（≤5），元素同上结构 |
| `sztiku_task_v1` | 今日任务 `{ids[],done:{qid:{picked,ok,at,fromHistory?}},created,updated}` |
| `sztiku_hist_v1` | 每题答题历史 `{qid:{c,w,lastOk,last}}` |
| `sztiku_notes_v1` | 备注 `{qid:"文本"}` |
| `sztiku_favs_v1` | 收藏 `["qid",...]`（新收藏在前） |
| `sztiku_cloud_v1` | 云档案配置 `{code:"10位档案号"}` |
| `sztiku_cloud_meta_v1` | `{lastSync: 时间戳}` |

- 题目 id 必须保持稳定：马原 `导论-1`、`第一章-1`…；历史 `H-第01章-single-1` 等。**不要重新生成 id**，否则用户已有备注/收藏/历史/存档全部对不上。
- 存档上限 `MAX_SAVES = 5`（存第 6 个时提示"最多只能存 5 个存档，请先删除部分存档"）。
- 若必须改结构：请写迁移代码（读取旧格式→转换→写回），不要直接清空。

## 7. 云同步协议（kvdb.io 公共桶）

- 服务：`https://kvdb.io/ShZKsVxhVuHfuVjea1Nzja/`（免费公共桶，非本仓库资产；CORS `*`；单值 ≤16KB；免费 key 默认 30 天有效期，每次写入会续期）。
- 云档案号 `code`：10 位随机大写字母数字（字符集 `ABCDEFGHJKLMNPQRSTUVWXYZ23456789`），由 `cloudCreate()` 生成；**号即密钥**，知道号即可读写。
- 存储键（`cloudKey(code, suffix) = base + "u_" + code + "_" + suffix`）：
  - `u_<code>_meta`：`{"n": 分块数, "at": 时间戳}`
  - `u_<code>_d0` … `u_<code>_d{n-1}`：每块 12000 字符
- 内容：`JSON.stringify(bundle)` → gzip（浏览器 `CompressionStream('gzip')`）→ base64 → 前面加 `gz1:`（无 CompressionStream 时用 `b64:` + base64 原文）；读取端 `gunzipB64` 兼容旧前缀 `gz:`。
- `bundle`（`localBundle()`）：
  ```json
  {"v":1,"updatedAt":...,"notes":{...},"favs":[...],"hist":{...},"saves":[...],
   "task":{...},"last":{...}}
  ```
- 合并（`mergeBundles(local, cloud)`）：
  - notes：`Object.assign({}, cloud.notes, local.notes)`（同 key 本地覆盖）
  - favs：并集（cloud 在前、local 在后去重）
  - hist：每个 qid `c=max,c/w 取大`；`lastOk/last` 取 `last` 较新的一方
  - saves：合并按 `at` 降序去重，最多 5 条
  - task：取 `updated` 较新者；last：取 `at` 较新者
- 触发：`cloudPushSoon()` 在备注/收藏/答题历史/存档/任务/上次进度变化后 6 秒防抖执行 `cloudSync(true)`；页面加载时若已配置云档案，1.5 秒后自动 `cloudSync(true)`；"立即同步"手动 `cloudSync(false)`；`cloudBusy/cloudAgain` 防重入。
- 读取流程 `cloudRead(code)`：GET `_meta` → 解析 `n` → 依次 GET `_d0..` 拼接 → 解码 → JSON。失败返回 null（此时 `cloudSync` 会把本地当全量上传，**注意**：这会在云档案暂时不可读时用本地覆盖云；若改造请改为失败即中止）。
- 创建 `cloudCreate()`：随机 code → `cloudRead` 查重 → 存 `sztiku_cloud_v1` → `cloudSync` 上传 → 提示"已创建云档案：XXXX（记下其他设备输入）"。
- 连接 `cloudConnect()`：输入 code 统一去空格/横线并转大写 → 存配置 → `cloudSync`。
- 断开 `cloudDisconnect()`：确认后删除 `sztiku_cloud_v1`（云端数据保留）。
- **如果要换后端（推荐生产化时换 Supabase / 自建 API）**：保持 `bundle` JSON 结构与云档案号概念不变，写一个 adapter 实现 `cloudRead/cloudWrite` 即可，并保留 kvdb 读取作为迁移来源。

## 8. 部署到 GitHub Pages

1. 把改动 push 到 `main`（或合并 PR）。
2. GitHub Pages 从 `main` 根目录自动构建，约 1–3 分钟；
3. 验证：`curl -s https://savior-yang.github.io/gcxl-quiz/tiku/ | grep 云同步` 或浏览器强刷（Pages 有缓存）。

写权限的几种方式（由站点所有者决定）：
- 把接手方的 GitHub 账号加为仓库 Collaborator（Settings → Collaborators），对方用自己的凭证 push；
- 或所有者为接手方新生成部署密钥（Settings → Deploy keys → Add deploy key，勾选 Allow write access），私钥只给对方；
- 或由所有者代为提交（接手方交付改动补丁/PR）。

注意事项：
- 本机 `work/gh-deploy-key`（不在仓库内）是旧部署私钥，仅对 `savior-yang/gcxl-quiz` 有写权限；**不要提交、不要公开**。交接时建议：仓库 Settings → Deploy keys 里**删除旧 key `codex-deploy`**，为新接手方重新生成一对密钥。
- 若 SSH 22 端口不通，可用 443：`git remote set-url origin "ssh://git@ssh.github.com:443/savior-yang/gcxl-quiz.git"`。
- 仓库是 Public：不要放任何用户数据/密钥/云档案号。
- `tiku/index.html` 与 `mayuan/index.html` 必须内容一致（build.py 同时生成）。

## 9. 测试清单（每次改动后）

1. 页面加载无 console 报错（`pageerror` 为空）。
2. 模块切换后章节列表、题量、搜索范围随之切换（马原 1104：单选 424/多选 352/判断 328；历史 977：375/239/363）。
3. 搜索："辩证法的实质与核心" 能搜到"唯物辩证法的实质和核心"；英文/数字/标点差异可命中。
4. 单选/多选（提交）/判断 判分正确；答错显示正确答案；自动跳转与暂停。
5. 背题模式：答案与备注同时显示（未点评"记住了"前 notebox 已可见）；可添加备注。
6. 跳题（含越界提示）、上一题/下一题、回看已答题。
7. 任务：按数量生成、跨章节/跨模块区间加入、去重、统计、只加没做过（勾选/不勾选）、重做、退出再进从第一道未答继续、完整题单不缩水。
8. 存档：存 5 个后第 6 个被拒；删除后可再存；继续存档。
9. 退出→再点开始：弹窗"继续上次/重新开始"。
10. 备注：答完显示、输入时不自动跳转、保存/取消/删除后恢复跳转、导出/导入 JSON、开始页"我的备注"列表。
11. 收藏：☆↔★、开始页列表、练习收藏、取消、清空。
12. 云同步（两个独立浏览器 context 测）：A 创建档案→生成 10 位号→改动数据→等 6 秒；B 输入号→连接并同步→备注/收藏/历史/存档/任务恢复。
13. 390px 手机竖屏：`document.documentElement.scrollWidth === clientWidth`（无横向滚动）。

## 10. 已知限制与后续建议

- 没有账号体系；数据在 `localStorage`（换浏览器/设备、清数据、iOS Safari 7 天规则都会影响），靠云档案号 + 自动同步兜底。
- kvdb.io 是免费公共桶：16KB/值（已分块）、30 天不访问会过期（每次同步续期）、共享 1000 ops/天上限，长期稳定性无保证。正式化建议迁移到 Supabase（邮箱/匿名登录 + `user_data` 表，行级权限）或自建 API；迁移时以现有 `bundle` 为导入源。
- 云档案号无鉴权（号即密码），且当前代码 `cloudSync` 在 `cloudRead` 返回 null 时会用本地覆盖云端（网络故障时可能覆盖）。改造建议：读取失败时直接报错不覆盖。
- GitHub 账号密码曾在早期对话中传递过，建议所有者改密并开 2FA；部署 key 建议轮换。
- 二维码图片与扫码页在所有者本机 `outputs/`（`思政课题库二维码.png`、`扫码访问_思政课.html`），未入仓库。
- 另一个独立页面：仓库根 `index.html` 是《工程训练习题集》题库（155 题：单选 80/填空 21/判断 20/简答 34，含背题模式、填空判分等），源码在本机 `work/quiz_template.html`、`work/build_quiz.py`、`work/questions.json`，**不在本仓库 src/**；如需一并维护可另行交接。
```
