# 实际进度

## 研究首页分支与导航主线整合（2026-12-03）

- 将包含导航 PR #4 的 main 合入研究分支，保留两边的进度记录。首页研究来源放在右侧
  内容流顶部，保留原侧栏、搜索、排序和筛选。
- 合并结果通过前端 47 项测试和 build、Django check、Ruff lint/format、隔离
  PostgreSQL 312 passed（2 deselected）以及 Chrome（1 passed，313 deselected）。
  测试使用供应商替身。

## 手动刷新全部启用信源（2026-12-03）

- 19:35（北京时间）运行 `uv run --locked python manage.py import_feeds`，尝试全部
  16 个启用信源。15 个成功，ESA Space Science 失败。禁用的演示信源未参与。
- 成功结果合计新增 6、更新 30、无变化 694、按导入规则跳过 20 条。新增全部来自
  GitHub Active Open Source，更新来自两个 GitHub 集合。这次成功抓取的 RSS 源没有
  新增文章。非演示内容总数从 7,789 增至 7,795。
- ESA 单独重试一次仍失败。诊断为 TLS `CERTIFICATE_VERIFY_FAILED`，本机 Python
  无法找到颁发者证书以完成验证。上次成功是 11 月 4 日，原有 16 条记录保留。
  保持 HTTPS 验证和信源允许列表。
- 通过本机 Vite 代理核对，数据库健康、信源列表、首页文章列表及 GitHub 星数排序接口
  均返回 HTTP 200。信源列表显示仅 ESA 失败。此次导入无需 Brave 或模型调用。

## 研究来源接入首页与真实请求验收（2026-12-03）

- 新增登录读者专属的 Latest web research。研究返回来源后，数据库保存这一组的标题、
  网址、来源和时间。下次有来源的结果替换它，空结果保留上一组。首页读取只访问本地
  数据库，不重复调用供应商。来源与公共资讯库分开，研究片段和 AI 正文不进入首页记录。
- 本机已应用 `assistance.0002_latestresearch`。确认新进程读取 Groq
  `openai/gpt-oss-120b`、Groq/Brave 凭证已填写、最多输出 1200 token，
  `.env` 权限为 `0600` 且被 Git 忽略。
- 首次真实验收的自动审批未识别付费授权，运行被拒绝。收到用户明确授权后，通过
  临时本地账号提交一条公开 MolmoWeb 2 研究问题。HTTP 200、complete、未命中缓存，
  返回 5 个来源和 3 段带引用回答。使用记录为 Brave 1 次、模型 1 次、输入 1284 token、
  输出 331 token。首次获授权的执行成功，无需重试。未核对供应商账单。
- 真实 Chrome 登录后从研究结果跳回首页，看到 5 条来源，刷新后仍显示同一组。
  临时验收账号及其来源副本随后清理。正式用户登录并提交研究后可查看自己的来源。
- 自动检查：前端 41 passed、构建通过，Django check、Ruff lint/format 通过，
  隔离 PostgreSQL 311 passed、2 deselected，Chrome 1 passed、312 deselected。
  自动化供应商响应为测试替身，与上述单次真实验收分开。

## 复核模型配置与首页信源链路（2026-12-03）

- 新进程读取 `.env` 中的 `groq` / `openai/gpt-oss-120b`。Groq 和 Brave 凭证均已填写，
  所查设置与生效环境一致，凭证保持 `0600` 且被 Git 忽略。本机 AI 状态报告三项能力已配置。
- 本机 Vite 首页 HTTP 200，代理健康接口确认 PostgreSQL 已连接，文章列表实际返回记录及
  来源信息。Django check 无问题，Groq 模拟专项 **3 passed**。未验证供应商密钥权限或真实推理。
- Brave 的搜索摘要和来源链接由 `/research` 展示。首页只读取既有文章库，没有接入研究结果。
  因本次付费授权以首页展示新信源为条件，未发送 Groq 或 Brave 请求，未导入或写入文章。

## 接入 Groq 模型（2026-12-03）

- 新增 `groq` provider，固定使用 Groq 官方 HTTPS Chat Completions 地址。复用证据、引用校验
  与传输策略。严格 JSON Schema 保持开启，GPT-OSS 使用低推理强度和 Groq 的输出额度字段。
  OpenAI、LM Studio 和 AnyXML 的完整请求与缓存配置指纹回归通过。
- 本机 `.env` 选择 `groq`，迁移现有模型和密钥到 `GROQ_*` 字段，凭证文件权限为 `0600` 且被
  Git 忽略。环境模板和 M3 运维说明已同步。Groq 输出额度包含推理 token。
- Django check、Ruff lint 与 format 通过。Groq 与现有 provider 合同专项 **15 passed**。
  完整后端默认套件使用隔离 PostgreSQL，**310 passed、2 deselected**。模拟 HTTP 验证了
  Groq 路由、严格结构化请求与无效引用拦截。
- 临时 Django 进程读取新配置，实际 PostgreSQL 健康检查通过，AI 状态接口 HTTP 200 并报告
  网页搜索、AI 回答和阅读辅助已配置。临时进程已停止。已打开的开发终端需完整重启 Django
  以清除旧进程环境。未发送 Groq 或 Brave 请求，真实密钥权限和推理未验证。

## 新模型 API 配置检查（2026-12-03）

- `.env` 解析通过，无重复键或本次检查进程中的同名覆盖。新 Django 进程读取到
  `AI_ENABLED=true` 和 `AI_MODEL_PROVIDER=relay`，但现有 relay 适配只允许 AnyXML 主机，
  因此在发出 HTTP 请求前拒绝新 Groq 地址。新进程能力为网页搜索开启、AI 回答和阅读辅助关闭。
- 核对 Groq 官方文档，配置使用其官方 base URL，所选模型支持严格 JSON Schema。
  现有 `openai` 适配使用固定 OpenAI URL，切换环境变量中的 provider 不能转到 Groq。
- Django check 通过。当前运行的本机服务健康接口返回 PostgreSQL 已连接。其启动早于
  `.env` 最新修改，现有 AI 状态接口返回开启，不能作为新 Groq 配置的证据。
- 检查期间未修改 `.env`、重启服务或发出 Groq/Brave 请求。新密钥的有效性与真实推理未验证。

## 本地启动故障排查（2026-12-03）

- 当前检出 `main` / `d24b30b`。排查前唯一未提交的源码改动是 `backend/news/views.py`。
  该文件移除了路由仍引用的 `SourceStatusList`、`BookmarkList` 和 `BookmarkDetail`。
  `manage.py check` 在导入 `news/urls.py` 时复现 `AttributeError: module 'news.views' has no
  attribute 'SourceStatusList'`。检查时默认 Vite 和 Django 端口均无服务监听。
- 当前前端 `npm test` **41 passed**，`npm run build` 通过。将 `HEAD` 的后端解包至
  临时目录，使用本机现有配置和 PostgreSQL 只读验证：Django check 无问题，待应用迁移
  **0**，健康、文章分页和来源接口均返回 HTTP 200。临时运行 Django 和当前 Vite 后，
  验证首页 HTTP 200、Vite 代理健康接口返回 `database: connected`、文章列表 HTTP 200。
- 保留 `views.py` 的工作区改动，临时服务已停止。未执行迁移、数据导入或完整后端测试。
## 分界线 SVG 折叠按钮与闲置滑块（2026-11-11）

- 按用户纠正，移除可见 Hide/Show filters 文字按钮；改用左右分界线垂直中部的 SVG
  箭头，随折叠状态切换方向。同一个按钮保持键盘焦点，保留英文 aria-label/expanded。
- ReadingSidebar 分为 sticky 外框、独立滚动内容与分界线按钮；折叠仅隐藏内容，保留
  窄轨和展开箭头，筛选 URL 与滚动位置不丢失。首页其他业务、导航和 API 未变。
- 原生滑块在侧栏指针移动、滚动、键盘及焦点操作时显示，约 1.4 秒无操作后透明隐藏；
  拖动时保持显示。保留 scrollbar gutter，隐藏时不改变内容宽度，也不隐藏折叠箭头。
- npm test **47 passed**、build 通过；Chrome 隔离浏览器验收 **1 passed、309 deselected**
  （内部 39 passed，手机跳过桌面专属滑块用例）。增加 SVG 无文字、分界线中心坐标、
  闲置透明/交互恢复颜色断言；原拖动/键盘/筛选/登录流程仍通过。
- 已目视检查实际 Chrome 展开、折叠、闲置及 390px 手机截图；不改后端，无真实付费请求，
  未部署或推送。Firefox/Safari 原生滚动条和物理触控板未单独验收。


## 首页左右分区与侧栏隐藏（2026-11-11）

- 延续 refactor/navigation-explore，基线 694fb16，开始时工作区干净。
  上次侧栏修复已独立提交 694fb16：只增加可用视口高度测量，使首屏内部滑块可见。
- 本次按截图反馈将首页网格提升到标语/搜索层：左侧栏从顶栏下方开始占用可用高度；
  右侧标语、搜索、内容流、来源与名句共用同一列。顶栏、API、筛选排序和搜索逻辑未变。
- 新增 Hide filters / Show filters；隐藏后内容扩展，重新展开保留 URL 筛选，键盘焦点
  交接到对应按钮。显隐为当前页面状态，刷新恢复展开；未新增持久化偏好。
- 手机保留标语 → 搜索 → 筛选 → 内容顺序；侧栏使用原生滚轮/键盘/可拖动滑块。
- 实测 npm test **47 passed**，npm run build 通过；Chrome 隔离验收 **1 passed、309
  deselected**（内部 39 passed，手机跳过 1 个桌面专属滑块场景）。新增对齐、隐藏展开、
  焦点和筛选保留检查。初次浏览器运行两个旧布局断言失败，更新为结果流边界并等待
  resize 完成后全套通过。320/390/1280px 与隐藏状态截图已目视检查，无横向溢出。
- 未更改后端，未重跑后端默认/Ruff/Redis 套件；无真实模型调用、部署、push 或远端 CI。
  物理 iPhone/Safari 与触控板仍未验证。ARCHITECTURE 已同步侧栏与首页布局职责。


## 导航与 Explore 重构（2026-11-11）

- 基线核实：干净 main / d24b30b。从当前基线创建 refactor/navigation-explore；普通沙箱
  .git 写入受限，经正式 require_escalated 授权成功。本轮按 API、前端、文档阶段提交，
  未 push、创建远程 PR、合并或部署。未修改 .env、忽略规则、依赖、模型与迁移。
- 全站 Layout 统一业务导航，Saved stories 从账号区移出，Web research 独立强调且手机首屏
  可见。AccountNav 保留账号加载、重试、登录注册、标识和退出；原登录返回流程保持。
- 首页默认 Stories，只展示资讯；Projects 默认 Most stars，单独提供 Star growth。
  SearchStories 随模式标注站内范围；研究页仍显式提交，不自动外部检索。
- 新增可选 API type，在主题/关键词搜索及分页前筛选 Repository 是否存在；省略 type
  仍兼容原混合 API。旧 sort=stars/growth URL 恢复 Projects，显式 stories 优先。
  查询键包含 type；筛选/排序回第一页，保留 topic/q/page_size；刷新与历史导航恢复状态。
- 首页移除 Stories per page 调用，保留分页、page_size 链接和收藏页控件。侧栏 DOM 顺序为
  Explore、项目排序、主题；桌面保留独立原生滚动与清晰滑块，手机控件在结果前排列。
- 使用 design-taste-frontend 的现有界面审查流程，按用户要求保留字体、深色和内容卡片。
  已检查本地实际运行页面的改造前/后截图；320/390/1280px 无横向溢出。未访问「读满280」。
  实际库只作只读页面检查，隔离 browser fixture 和模拟供应商响应不冒充实际内容。
- 最终验证：npm test **47 passed**；npm run build 通过；Django check 0 issues；Ruff
  check/format（85 文件）通过；默认 pytest **308 passed、2 deselected**，真实隔离 PostgreSQL。
  E2E_BROWSER_CHANNEL=chrome uv run pytest -m browser -q **1 passed、309 deselected**；
  内部 **37 passed、1 skipped**（手机项目跳过桌面专属滚动条测试）。覆盖访客/登录、收藏、
  两种站内搜索、研究入口、Projects 两种排序及增长空状态、键盘、滚轮、滑块拖动、分页、
  旧链接、刷新和浏览器前进后退；原模拟研究流程继续验证引用与失败，不发生真实付费调用。
- 开发中首次 Vitest 因旧空状态文字断言失败，更新对应预期后通过；浏览器前两轮仅滑块
  拖动失败，定位到 Playwright 默认 --hide-scrollbars，配置移除此无头参数后完整通过。
  手机截图发现旧样式覆盖筛选布局，已修正作用域优先级并复核；没有通过跳过失败来交付。
- 环境边界：普通沙箱 localhost 监听受限，正式授权后发现现有前后端已运行，复用现有
  页面并使用隔离测试服务验收。CUA Chrome 连接超时，改用 Playwright Chrome 检查截图。
- 未验证：物理触控板、真实 iPhone/Safari、真实 AI/Brave 质量与费用、生产部署和远端 CI。
  Redis/Celery 未重跑，本轮没有任务调度变更。设置系统中的分页偏好属于下一版本。
  历史记录保留，架构和 PR 草稿见 ARCHITECTURE.md / NAVIGATION_EXPLORE_REVIEW.md。


## 重构阶段提交恢复完成（2026-11-01）

- 用户要求重试 Git 权限后，普通沙箱写 .git/refs 仍失败；通过正式 require_escalated
  授权已成功创建 `refactor/modularize-frontend-backend`，并能暂存与提交。未绕过权限。
- 恢复时核实 HEAD=`bd0274d`：前端 `a183b57` 和 AI `bd0274d` 已提交；新闻 15 个文件
  已暂存。保留这些状态，从中断位置续做，没有重新创建分支或重复前两个提交。
- 新闻阶段完成为 `9635dd7`（refactor(news): clarify query and ingestion dependencies）。
  README、架构说明、入门指南、进度和交付记录随本次文档提交保存；完整 Hash 以 git log 为准。
- 本次重新执行：前端 npm test **41 passed**、npm run build 通过；后端 manage.py check、
  Ruff lint/format（85 文件）通过，真实隔离 PostgreSQL 默认套件 **307 passed、2 deselected**。
  git diff --check / 暂存 diff 检查通过。供应商测试禁止真实 HTTP，没有收费调用。
  无业务源码新增修改，未重复浏览器、Redis/Celery、迁移及 Docker 验证；此前通过记录保留在下方。
- 恢复时另发现 `docs/CONTENT_EXPANSION.md`、`docs/M2_PLAN.md`、`docs/M3_PLAN.md` 的
  未暂存删除，不属于本次重构提交分组。按用户要求保留原状态，不恢复、不暂存、不提交。
  因此任务文件提交完成后，工作区仍有这三项独立删除，不能称整个工作区干净。
- 四阶段提交均在专用分支；main 保持 `9b513dc`。未 push、创建远端 PR、合并或部署。


## 前后端业务边界重构（2026-10-31，代码验证完成，Git 写入受限）

- 开始时重新核实：工作区干净、`main`、HEAD=`9b513dc`，无子目录补充 AGENTS。
  先读进度/上下文、源码、CI、内容源及 M2/M3/Relay 运维说明；历史状态未覆盖本轮证据。
- 前端按 app、reading、account、bookmarks、assistance、quotes、sources、lib、ui 组织。
  App 只组合原路由与布局；文章卡片/元信息、分页/搜索/Star 控件复用原实现。
  收藏从认证模块移出；登录/注册共用相同 safeNextPath 规则；AI 两类显式 Mutation
  共用不重试、gcTime=0、结束刷新额度策略。名句独立于普通 AI 与账号状态。
- 保留原 query keys、账号切换先 cancel/remove 私人查询再更新 Session、Research 按账号、
  Reading Help 按账号/文章 ID 重挂载、失败时隐藏旧答案。main.tsx、三个 CSS 文件内容、
  QueryClient/Router 生命周期不变；构建 CSS 哈希与基线一致。未重新设计界面或升级依赖。
- 后端 providers 拆为配置、HTTP、Brave、提示/Schema、证据/严格校验、Chat 和 Responses；
  generate 只做调度。debug_relay 继续共用真实网页请求构造/校验，无旧路径兼容转发。
  20 个搬迁定义经 AST 对比除导入限定名外一致，12 个三供应商/四任务完整请求与配置摘要
  均与重构前相同；prompt version、HMAC 输入、错误类别、token 和日志语义不变。
- services 只更换依赖路径，保留锁/连接、全局后用户额度锁定顺序、用户隔离缓存及 UsageEvent。
  news 查询移到 queries，保留近似标志、筛选/排序/分页；DatabaseErrorMixin 移到 config/api。
  import_support 承载 RSS/GitHub/图片署名的共享文本规则与导入类型，消除 feeds 与 repositories/
  images 的反向局部导入。Feed allowlist、安全下载/XML、幂等身份与任务名均保留。
  模型、历史迁移、设置、依赖锁文件和 .env 均未改动。
- 清理仅限迁移后无调用方的旧前端承载文件、旧 providers.py、重复 next 校验与 Mutation
  策略及无用 import。未删动态注册对象、安全分支、受支持 provider、原测试或历史资料。
  具体调用关系、删除依据、扩展规则见 ARCHITECTURE.md / REFACTOR_REVIEW.md。
- 本轮基线：前端 **18 passed**、build 通过；授权执行后后端 **289 passed、2 deselected**，
  Chrome **1 passed、290 deselected**（34 场景）；Redis/Celery **1 passed、290 deselected**。
  首次沙箱默认后端为 198 passed / 91 PostgreSQL 初始化 errors，browser/integration 也因
  localhost 权限失败；通过正常 require_escalated 授权后成功，未用 SQLite/mock DB 代替。
  uv 使用允许写入的 `UV_CACHE_DIR=/tmp/worldline-uv-cache`，未修改用户全局配置。
- 阶段验证：前端 **41 passed**、build/浏览器通过；AI 专项 **207 passed**；新闻专项
  **94 passed、2 deselected**。开发中提取函数引用和测试模块名称冲突已被原测试捕获并修正，
  没有降低断言。新增 provider HTTP 自动防护 fixture，未 mock 的请求立即使测试失败。
- 最终验证：前端 **41 passed**（5 文件）、TypeScript/Vite build、改动前端文件 Prettier
  通过；后端 **307 passed、2 deselected**，Django check、迁移检查 No changes detected、
  Ruff lint/format（85 文件）全部通过；Chrome **1 passed、308 deselected**，内部 **34 个
  桌面/手机场景**；真实 Redis/Celery **1 passed、308 deselected**。数据库套件顺序执行。
  CI 的 Docker web target 在本机成功构建（未启动/部署容器）；git diff --check 通过。
- 新增边界回归包括安全 next、账号切换取消在途私人查询、Reading Help 跨文章/账号重置、
  AI 失败隐藏旧答案/刷新额度/不重试、完整 provider 请求/config 指纹、三个 API 面的 DB/Redis
  安全 503。既有浏览器覆盖 URL/刷新/分页/All、CSRF/管理会话、图片失败、键盘和 reduced-motion。
  目视复核本轮首页与 Research 截图；测试内容均明确 fixture，截图/日志留系统临时目录。
- 验证边界：使用真实隔离 PostgreSQL/Redis 服务；模型/Brave 和导入内容仍为 synthetic mock/
  原创 fixture，不是真实内容或模型质量验收。本轮没有真实模型/Brave/收费调用、真实 --send、
  手动更新线上来源、生产数据内容验收或真机 iPhone 测试；没有 push、远程 PR、合并或部署。
- Git 限制：创建 `refactor/modularize-frontend-backend` 时 .git/refs 写入被拒绝，按用户
  要求不绕过。**截至首次交付时仍 main / 9b513dc，0 Commit，所有任务改动未暂存**；
  后续正式授权与完成记录见上方 2026-11-01 条目。
  前端、AI、新闻、文档四组精确暂存/提交命令及英文 PR 草稿见 REFACTOR_REVIEW.md。
  不能把工作区实现完成说成阶段提交完成；有权限终端创建专用分支后再提交与评审。
- 剩余：真实 Relay/质量/费用、公开部署、生产 AI 环境变量/超时和 iPhone 真机验收保持原边界；
  未运行远端 CI。没有额外数据库结构、业务需求或视觉变更。


## Relay 显式输出契约改进（2026-10-27，仅模拟验证通过）

- 用户补充真实 `debug_relay --send` 证据：stop、正文是带 Markdown JSON 围栏的
  summary/limitations 对象，缺 evidence_sufficient、paragraphs 及 source_ids；
  诊断为 invalid_json，位置 0。即使删围栏仍不符合字段结构。已知平台日志显示 system
  被覆盖为 GBK/ASCII 指令，但不能据此确认唯一根因或认定具体哪一层忽略 Schema。
  此处仅记录用户提供的脱敏结论，不保存供应商原始正文，不冒充本轮亲自调用。
- 开始时当前 feature/claude-relay、HEAD=bbcb094；保留已有 12 个未提交文件，
  包括此前新建的 debug_relay 及测试。按“提示/测试 → 运维文档”两阶段推进，
  没有恢复旧版本覆盖工作区，也没有修改 `.env`、Key、模型、分组或额度。
- Relay system/user 消息均加入完整输出契约、正确字段类型、长度约束、动态允许的
  非空证据整数 ID、合法/证据不足示例与明确禁止围栏/前后说明/额外字段。
  四任务原始含义、任务语言、数字/否定/不确定性规则也出现在 user 消息中。
  证据和问题仍仅作为 JSON 数据，不插入可信提示；示例注明不能用作事实依据。
- Relay 翻译提示说明可用标准 JSON Unicode 转义兼容 ASCII 输出，解码一次后必须是
  实际中文；USD $12 million=1200 万美元，limitations 仍要求英文。未增加二次解码、
  围栏删除、结构转换、局部 JSON 截取或补引用。原有严格解析/引用/完成状态/长度/
  用量校验及脱敏拒绝类别保持，response_format 与 strict=true 保留，无自动重试。
- 新增 Relay 专用 prompt_version=relay-evidence-v2-explicit-contract 到既有配置
  指纹；服务真实 HMAC 构造路径测试确认新旧 Relay key 不同，而 OpenAI/LM Studio
  不变。该测试在获取数据库锁前停止，不是实际数据库缓存命中验收。
  未改 services 的全局提示版本或清空缓存；官方/本地请求提示保持原样。
- 调试工具沿用原实现，共享新请求构造；默认不联网、--send 单次调用、本机显式
  调试才显示脱敏正文。新增回归确认 unfenced summary 也明确失败、正文不进普通日志，
  四任务调试请求确实携带与网页相同的完整契约。没有把 raw 输出加入 API 或 Git。
- 阶段 1：Relay/local/debug 非数据库 **153 passed、7 deselected**，官方 OpenAI
  相关契约 **10 passed、22 deselected**，共 **163 passed**。新增 20 个回归用例，
  包括两种围栏/错误字段层次、缺失/非法引用、证据不足状态、中文/Unicode 解码、
  动态证据 ID、两角色四任务契约、缓存指纹及调试工具失败日志边界。
  Django check、Ruff lint/format 通过。全部模型响应为 synthetic mock，非真实修复验收。
- 阶段 2：实际本机配置运行默认 debug_relay 预览，确认新契约存在、网络函数零调用、
  配置凭证不在输出；仅报告检查结论，没有输出完整预览。运行说明更新后
  `git diff --check` 通过。`.env` 未修改，未执行任何 `--send`。
- 阶段检查后尝试显式暂存相关后端/测试/配置文件，仍因 `.git/index.lock` 写权限
  被拒绝而失败；**0 个 Commit、无新 Hash**，不绕过限制、不 push 或部署。
  文档独立更新保留在工作区。无前端/数据库结构变更，本轮未重跑数据库、浏览器、
  Redis/Celery 或前端套件，不能以历史结果称本轮全量通过。
- 剩余：用户只运行一次 `uv run python manage.py debug_relay --send` 检查新摘要。
  本轮不消耗中转余额。通过格式/引用后仍需人工核对事实；另外三任务、真实网页缓存、
  平台路由和费用仍未验收。提示重复会增加输入 token，Unicode 转义可能增加输出 token，
  输出上限仍是 1200；若再次失败应停止并保留脱敏类别，不自动重复收费请求。

## 本机 Relay 返回正文调试工具（2026-10-27）

- 用户希望直接调试模型并查看返回值。复核现有代码已有 system 与四任务提示词、
  temperature=0.2、输出上限和 strict JSON Schema；这些随请求发送，不需先训练模型或
  在中转站设置单独“预设”。本轮未调整提示词、模型、分组或 JSON/引用验收规则。
- 新增 `uv run python manage.py debug_relay`：默认只预览脱敏请求和虚构测试片段，
  不联网；显式 `--send` 才发出一次可能收费的请求，`--mode` 可选四类任务。
  仅 relay 且现有本地 DEBUG=true 时允许发送，不修改 DEBUG/Key/其他设置。
- 正文仅在该命令中显示：输出选定字段 content、finish_reason、model 标签、token，
  JSON 解析位置；转义终端控制字符、隐藏配置凭证与 reasoning 文本。
  不写普通网页日志或 API，不保存响应文件，不追回已丢弃的旧响应；长正文明确标记显示截断。
- 请求构造和响应验证抽取为共用函数，调试命令复用网页的严格 Schema 与验证路径。
  失败退出非零，不截取/修复/自动重试，不自动切组。测试片段不是数据库文章；
  命令不连接数据库、不使用缓存、不记录 UsageEvent 或应用额度，供应商仍可计费。
- 验证：新增命令测试 **15 passed**；合并 Relay/local 非数据库专项
  **133 passed、7 deselected**；官方 OpenAI 共享校验专项 **10 passed**，合计
  **143 passed**。覆盖默认不发送、四任务同请求体、失败正文可见、凭证/思考文本不泄漏、
  终端控制转义、不满足配置时零请求、单次失败无重试。模型回复均为 synthetic mock。
  实际本机配置执行默认预览成功，并断言所有配置凭证不在输出中；没有真实模型请求。
  Django check、Ruff lint/format、git diff --check 通过；无前端改动，未跑数据库/浏览器套件。
- 待用户在本机选择一次 `--send` 获取真实 content 后，再确定兼容修复；
  当前尚未证明平台透传 Schema，也未宣称模型真实验收通过。未新增费用、公开部署、push 或 Commit。

## Relay 响应校验失败排查与脱敏诊断（2026-10-27）

- 用户已完整重启 Django；Chrome 实际文章页显示可操作的摘要表单、当天剩余 98/100，
  错误变为 `invalid_answer` 对应的 “The answer could not be verified against its sources”。
  当前已进入模型响应校验阶段，与上一轮的未配置提示不同。
- 只读核对中转站两条 Worldline 调用日志：请求模型标签均为 `claude-sonnet-5`，
  分组均为“claude性价比”，有输出 token 和费用记录。两条详情均显示参数覆盖：
  平台设置 `system` 为 Windows GBK 终端 / 仅允许标准 ASCII 的指令。
  这是供应商声明的参数覆盖，与项目阅读助手提示及中文翻译要求冲突；本轮未修改分组或平台设置。
  日志未展示原始回答，不能断言这两次具体失败于 JSON、引用或其他字段。
- 项目确实发送 `response_format=json_schema`、`strict=true`；平台是否透传/执行
  Schema 尚未验证。现有 `invalid_answer` 统一覆盖格式、引用及用量结构错误，
  不代表系统做过逐句事实/语义比对。不能把服务商计费成功当作输出契约通过。
- 新增安全 warning：`model_response_rejected reason=<固定类别>`，区分 invalid_json、
  answer_shape、evidence_consistency、paragraph_shape、invalid_citations、answer_length、
  invalid_usage、response_shape、scope_language。原有英文 API 错误、严格校验、
  无自动重试/回退/截取 JSON/补引用、失败 token 统计均保留。
  不记录回答、问题、Key、供应商异常文本或完整响应；无迁移、依赖、提示或 `.env` 改动。
- 验证：Relay + local 非数据库 **118 passed、7 deselected**；共享校验的官方 OpenAI
  专项 **10 passed**，合计 **128 passed**。新增 10 项模拟诊断/日志隐私/失败 token
  回归；Django check、Ruff lint/format、git diff --check 通过。
  此为 synthetic mock 契约测试，尚未用新诊断取得真实失败类别或真实修复通过证据。
- 本轮未触发网页提交、模型生成或 Brave 搜索，没有新增付费请求；没有重置额度、
  修改账号/文章/收藏、运行全量数据库/前端/浏览器驱动或公开部署。此前的本机网络限制保留。
- 下一步：核实/取消该中转路由的 system 覆盖，并确认完整透传 system 消息及 strict
  JSON Schema；如需换分组，应先核对倍率。使用更新代码的一次摘要请求读取新诊断，
  精确区分实际失败环节，再决定兼容方案；不得在未见正文或失败类别时声称已定位唯一根因。
- 当前 `.git` 只读，本轮未创建 Commit 或 push；既有未提交实现保留。

## Relay 不可用排查（2026-10-27，填 Key 后）

- 先读取进度与项目上下文；当前仍为 `feature/claude-relay`，此前 10 个未提交
  代码/测试/文档文件保留。本轮没有覆盖既有实现、修改 `.env`、切模型或重置额度。
- 仅输出 Key 存在性，不输出内容：根 `.env` 的 Relay Key 已非空且无首尾空白；
  AI 已启用，provider=relay、模型 `claude-sonnet-5`、实际端点
  `https://code.anyxml.com/v1/chat/completions`、超时 60 秒、输出上限 1200。
  新 Django 进程读取当前配置后，三项 capabilities 均为 true。
- Chrome 实际访问正在运行的 `http://127.0.0.1:8000/api/ai/status/`，返回
  web_search=true、answers=false、reading_help=false；真实文章页也显示
  “Reading assistance is not configured”。这是运行服务与当前文件的配置不一致，
  提示在供应商调用前产生；最可能尚未完整重启 Django，不能据此判断 Key 无效或余额不足。
  `load_dotenv` 不覆盖继承的环境变量，若完整重启后仍不同，还需检查启动终端的导出变量。
- 浏览器只读核对中转站模型广场，当前列出 `claude-sonnet-5`、OpenAI Chat 端点。
  目录声明不等于当前 Key 的模型权限、实际模型身份或 strict Schema 支持验证。
- 命令行访问本机状态接口受限（NewConnectionError），访问中转模型列表 DNS 失败
  （NameResolutionError），业务用量查询受 PostgreSQL 连接限制（OperationalError）。
  浏览器能访问本机和中转站，不能将上述工具环境限制归因于用户机器断网。
  本轮没有成功发出模型生成请求，没有真实付费/余额/数据库/端到端验收。
- 验证：Django check、Ruff lint/format、git diff --check 通过；
  relay 非数据库契约 **82 passed、6 deselected**，
  使用 synthetic mock，不代表真实服务可用。仅运维文档更新，无前端或业务代码改动，
  不重复前端、浏览器驱动、全量数据库和 Redis 测试。
- 下一步：用户在原后端终端 Ctrl+C 完整退出，再运行
  `cd /Users/a11/Desktop/worldline/backend && uv run python manage.py runserver 127.0.0.1:8000`；
  刷新状态确认 reading_help/answers，再进行一次真实摘要验证。
  当前会话无法替代原终端完成服务重启，尚未宣称修复已生效。
- 另发现公网部署待处理项：`compose.production.yaml` 的显式 environment 未传入 AI/Relay/Brave
  变量，`--env-file` 只提供 Compose 插值，不能自动向容器注入这些未引用的变量；
  Gunicorn timeout=45 秒，小于 Relay 默认 60 秒，Research 还需另计检索耗时。
  这些不解释当前宿主机开发服务的提示，但部署前必须处理；本轮未公开部署或修改生产配置。
- 本轮无 Commit、push 或公开发布；已有 `.git` 只读限制未绕过。

## Relay Sonnet 5 配置与阶段提交尝试（2026-10-27）

- 用户要求续做并按阶段立即提交，目标模型改为 `claude-sonnet-5`。开始时核对当前
  分支仍为 `feature/claude-relay`、HEAD 为 `bbcb094`；上轮 10 个代码/测试/文档文件
  的未提交改动完整保留，没有发现需覆盖的其他变更。
- 原计划：阶段 1 复核适配器及测试并提交；阶段 2 准备 Sonnet 5 配置及文档并提交。
  阶段 1 检查完成后显式 `git add` 相关文件，但创建 `.git/index.lock` 被当前会话
  权限拒绝，未成功暂存，无法创建 Commit。没有绕过权限、伪报 Hash、重写历史或 push。
  为完成用户已授权的独立配置工作，继续修改工作区；阶段提交节奏未能完成。
- 根目录已忽略 `.env` 已按字段修改：`AI_ENABLED=true`、`AI_MODEL_PROVIDER=relay`、
  `RELAY_BASE_URL=https://code.anyxml.com/v1`、`RELAY_MODEL=claude-sonnet-5`、
  `RELAY_TIMEOUT_SECONDS=60`、revision=1，`RELAY_API_KEY` 留空待用户本机填写。
  逐项验证无关字段保留；没有输出密钥，没有修改 Brave、本地模型、额度或数据库设置。
- 源码默认模型、`.env.example` 和运行说明同步为 Sonnet 5。契约测试同时覆盖
  Sonnet 4.6 / 5 的四任务请求；严格 Schema、安全端点和无自动回退行为不变。
- 阶段 1 重跑 relay + local：**104 passed、7 errors**（PostgreSQL 初始化连接受限）。
  阶段 2 relay 非数据库专项：**82 passed、6 deselected**；完整后端：
  **153 passed、91 errors、2 deselected**，91 项仍被 PostgreSQL 访问权限阻止。
  Ruff lint/format、Django check 通过；数据库全量验收仍未完成。
- 实际加载 `.env` 确认 provider/model/端点正确，空 Key 时不会生成答案；用进程内
  synthetic Key 与 mocked HTTP 验证只补 Key 即可构造 Sonnet 5 请求。
  这是配置和 mock 契约验证，不是真实模型/数据库/浏览器验收。
- 无前端改动，未重复上轮前端 18 项/构建；未重复 browser/Redis 集成测试。
  没有真实付费请求，没有重启服务或停止 Bionic。当前有效次数限额仍为 100/50，
  输出上限 1200，建议的 10/20 次没有擅自覆盖。填 Key 后需重启 Django。
- `.git` 写权限限制导致本轮 **0 个 Commit**；代码/配置/测试与运维文档的两组精确
  提交命令见 `CLAUDE_RELAY.md`。`.env` 本身不提交。待补齐数据库测试、真实 Key
  分组/模型/Schema/费用验收，再由用户决定合并；归档/main 分支未改动。

## Claude 中转适配器（2026-10-26，本轮实现完成，验收受限）

- 开始时实际分支为 `feature/claude-relay`，工作区干净；feature 和
  `archive/local-llm` 同为 `bbcb094`，`main` 为 `09aff1c`。所有本轮变更留在 feature
  工作区，未提交、改写归档/main、merge、push、创建 PR 或公开部署。
- 新增独立 `relay` 配置与 Chat Completions 适配，保留官方 OpenAI Responses 和
  LM Studio。本地网络限制未放宽；relay 仅允许两个明确的 HTTPS anyxml 域名及 `/v1`，
  统一生成端点，拒绝异常路径/用户信息/查询串/fragment，关闭重定向和自动重试。
  API 额外配置字段明确返回 400，不能用客户端字段指定模型或目标地址。
- 四种任务复用原有提示/证据/引用验证；非流式、严格 JSON Schema，无静默降级、
  自动换组/模型/供应商、截取 JSON、移除思考或补引用。认证、限流、网络、拒答、
  截断、空内容、非法 JSON/引用仍返回安全英文错误。Brave 仍独立负责真实搜索。
- 缓存包含 provider、模型、规范化实际端点、输出设置、密钥、timeout/revision 和
  v7 提示契约版本，仅保存 HMAC。Chat 失败若带合法 token 用量则保留到统计；
  缺失用量仍为未知。登录/CSRF、原子额度、并发锁及现有业务数据流程保留，无迁移。
- 只检查根 `.env` 的非敏感字段和密钥存在性，没有输出密钥，也没有修改 `.env`。
  当前仍选 lmstudio，有 Brave Key，无 Relay Key。未重启/停止本地模型应用或删除权重。
  实际用户/全局/输出限额为 **100/50/1200**（未在 `.env` 覆盖）；归档提交携带的
  100 次默认值保留。建议 relay 初期显式设 **10/20/1200**，待用户决定；次数不是美元预算。
- 浏览器只读核对当前中转模型广场：候选 `claude-sonnet-4-6`、OpenAI Chat 路径、
  Bearer 及 `response_format` Schema 参数仍在，Response 端点数为 0；localhost:3000
  仍是模板。分组/倍率与自动路由需按实际 Key 核对，不以模型或分组标签证明底层身份。
  页面声明不等于调用成功；本轮**真实付费请求 0 次**，没有余额或收费验收。
- relay 新增 **84** 个自动化用例：非数据库专项 **78 passed、6 deselected**；6 个
  数据库用例覆盖缓存/额度、失败用量和 API 配置注入，但未能执行数据库断言。
  首轮 relay + local 为 **95 passed、7 errors**；其中数据库建立连接时报
  `Operation not permitted`，不是断言失败。测试 fixture 导入 lint 问题已修正。
- 最终完整后端 `uv run pytest --tb=no -rN -q`：**149 passed、91 errors、2 deselected**，
  91 项均在 PostgreSQL 连接/测试库初始化阶段受沙箱网络限制；因此**全量后端验收未通过**。
  没有替换 SQLite/mock 数据库、重置数据或把历史通过结果当作本轮通过。
  数据库套件顺序运行；未成功创建隔离测试库，正常业务数据库未做本轮成功读写核验。
- 前端 **18 passed**、TypeScript/Vite 构建通过；Django system check（包括进程级
  `AI_MODEL_PROVIDER=relay`）、Ruff lint/format、`git diff --check` 通过。
  uv 默认缓存不可写，改用临时 `UV_CACHE_DIR=/tmp/worldline-uv-cache`。
  未修改前端源码/浏览器布局/调度，本轮未重复 browser 或 Redis/Celery 验收。
- 更新 `.env.example`、README、M3_OPERATIONS；新增 `CLAUDE_RELAY.md` 记录数据流、
  配置、测试限制、预算提议、分支计划、提交/PR 文案及回退。分支不保存 `.env`、
  权重、数据库；回退需要显式切配置、确认本地模型和端口、重启 Django。
- 剩余：在允许连接本机 PostgreSQL 的环境补跑测试；用户在本机填写 Relay Key，
  确认其分组/倍率与费用预算后，按最小 Schema、三项阅读、Brave/证据不足顺序验收，
  核对 token/扣费/缓存，不重置额度或自动重试。建议最多 6 次模型、2 次检索、US$1，
  这是待授权计划而非硬性预算保证；Schema 实际不支持时暂停并记录脱敏结论。

## Brave 真实联网接入（2026-10-26 21:53 UTC）

- 用户提供已有 Brave 密钥并授权配置、重载和真实搜索。仅更新根目录已忽略的 `.env`
  对应字段，保留所有其他配置；密钥不写入 Git、文档、截图或运行输出。
- 触发原生 Django 自动重载，确认后端仍只监听 127.0.0.1:8000；实际状态接口
  web_search=true、answers=true、reading_help=true。本地模型参数未变。
- 使用现有登录账号，从真实 `/research` 页面提交
  `What are Agent Skills in GitHub Copilot?`，Page age=Any time。Brave 返回 **5 个真实来源**，
  包括 GitHub Docs、Microsoft Learn、GitHub Copilot Learning Hub；本地 Spark 生成带引用
  英文答案。不是 mock，也不是缓存结果。
- 后端 UsageEvent：outcome=complete，search_calls=1，model_calls=1，耗时 **15.409 秒**，
  模型 input/output tokens **1045/320**。本轮消耗 1 次用户额度，网页显示剩余 4/10；
  不重设计数，不修改账号、文章或收藏。搜索缓存仍保持默认关闭。
- 人工核对：核心定义与返回片段相符，来源链接和片段可见，缺少发布日期如实展示；
  第三段使用 “in contrast” 概括两个相近定义，片段并未支持该对比，仍需人工判断。
  此次确认配置、搜索、模型和网页链路通畅，不代表广泛事实准确性或稳定性验收。
- Django system check、git diff --check 通过。无业务代码变更，未重复全量自动化；
  前一阶段 18 项前端测试、构建、34 个浏览器场景的结果保留为独立历史记录。
- 结果页保留供用户复核，截图 `/tmp/worldline-brave-live-search.png`。
  更新运行说明以替换“当前未配置 Brave”的过时结论。未购买服务、push 或公开部署。

## 辅助功能按钮排查与状态修复（2026-10-26）

- 起点 `9ef4d40`，工作区干净。实际接口 reading_help=true、web_search/answers=false，
  本机模型列表包含 spark-x2.6-4b；没有重设模型、密钥或账号。
- 当前用户打开的 Hugging Face《Does Your Model Run on AWS Trainium? Look It Up》
  没有来源摘要。原按钮因缺少文本被禁用，不能据此判断全部阅读功能失效。
  Brave 密钥尚未配置，模型服务本身不能代替搜索服务。
- 修复：无摘要（含全空白）显示明确原因与原文入口，移除不可提交的任务选择和按钮；
  未配置服务解释所缺连接，提供 Check availability again；未登录保留登录跳转；
  状态请求失败提供 Retry status，恢复后显示可操作表单。共享同一次状态查询，防止
  提示与表单使用不同状态。提交中仍禁止重复请求，保留真实错误、额度和证据展示。
- 自动化：前端 **18 passed**，TypeScript/Vite 构建通过；隔离 PostgreSQL + Chrome
  浏览器驱动 **1 passed、157 deselected**（**34 个桌面/手机场景**）。新增无摘要、
  配置恢复/状态请求失败、未登录场景；未配置及结果布局在 320/390/768/1440px 检查。
  配置恢复和错误返回使用明确的 UI fixture，不冒充实际供应商结果。
- 真实网页：现有 NASA《RS-25 Engine Tests at NASA Stennis》三种请求均成功，
  后端 UsageEvent 确认每项 model_calls=1、outcome=complete，非缓存：
  摘要 **10.917s / 645+214 tokens**；翻译 **6.763s / 713+184**；
  简单英文 **7.990s / 713+235**。保留日期、500 秒、111% 和原文引用；
  翻译术语仍有生硬之处，说明文字仍可能引用元数据，不代表全面质量验收。
- 真实无摘要页已刷新验证，提交按钮被原因说明/原文链接替代。
  正常账号、文章、收藏不变；只新增正常使用对应的三次额度/缓存/用量记录。
  截图和浏览器报告位于系统临时目录；无新依赖、迁移或忽略规则。
- 用户表示已有 Brave 密钥、将自行填写本地 .env；真实联网搜索仍待配置后验收。
  未购买服务、公开部署或 push。

## M3 本地模型接入（2026-10-24 完成本轮交付）

- 用户授权接入已加载 Spark 模型，保留现有参数，不购买服务或公开接口。计划见
  `LOCAL_MODEL_PLAN.md`。开始时检查确认只有 OpenAI Responses 固定调用；Git 起点干净。
- 已核实 Bionic 1.1.9+6（提供 LM Studio API/CLI）、GGUF Q4_K_M 4.4B、实际模型 ID
  `spark-x2.6-4b`。下载记录来源 XHToken/Spark-X2.6-4B-GGUF，经 LM Studio HF 代理，
  文件大小 3,543,441,312；GGUF 选中引擎 llama.cpp 2.64.0。上下文 300544、parallel 4，
  保存温度 0.2、上限 1200、思考关闭，均保留。应用实际 API 端口是 1235，不是常见的 1234。
- 已用官方 CLI 启动并确认只监听 127.0.0.1:1235，CORS false；无认证请求模型列表和
  生成成功。Django 为宿主机原生运行，Docker 仅承载数据服务和定时任务。
- 首轮三个真实模型 fixture 请求 4.473/2.116/2.277 秒，正常 stop、有 token 用量、
  reasoning_content 为空。无答案样例出现 false+非空段落，属于真实失败，不能算契约通过。
- 阶段 1：新增可选 LM Studio Chat Completions 适配，保留 OpenAI；服务器端地址限定、
  可选本地认证、60 秒默认/180 秒上限超时、严格停止原因/引用/JSON 校验及思考文本隔离。
  增加中文金额和证据不足提示；缓存区分 provider、模型、端点、输出上限和配置版本。
  登录/CSRF、原子额度和并发锁保留。本地模式不依赖 OpenAI 密钥。
- 阶段 1 验证：assistance **60 passed**（其中新增本地适配 25 项），Ruff lint/format
  通过；这些是自动化契约测试，真实模型与网页验收继续进行。Brave 仍无密钥。
- 阶段 2（2026-10-24）：按任务拆分提示，修复中文示例干扰英文任务、简单英文遗漏后半段
  和翻译 scope note 使用中文的问题；本地翻译只对说明字段加 ASCII 约束并二次校验。
  缓存提示版本升至 v6，原失败结果记录保留，不靠改写输出冒充成功。服务关闭时实际发现
  urllib3 的连接拒绝被当作超时，已区分为 unavailable，并真实停服/恢复复验。
- 最终提示真实模型七个原创样例通过本轮事实/语言/引用检查，耗时 **1.958–6.605 秒**；
  实际强制截断为 incomplete/502、1 秒超时为 timeout/504。真实 NASA 详情页三种操作
  分别约 **7.9/7.6/8.1 秒**，缓存不扣额度，错误后旧答案隐藏，恢复后重试成功。
  详细输入、token、早期失败与术语质量限制见 `LOCAL_MODEL_ACCEPTANCE.md`。
- 阶段 2 自动化：assistance **62 passed**；前端 **18 passed**、构建通过；浏览器驱动
  **1 passed、157 deselected**（**28 个桌面/手机场景**），含明确的 502/504 错误 fixture。
  真正模型和网页调用与 mock 测试分别记录；未测试冷模型重载，未宣称大范围质量稳定。
- `.env` 仅增改本地模型相关字段，其他内容保留且不入 Git。当前阅读辅助已启用；
  Brave 尚未配置，真实联网问答未完成。
- 阶段 3：更新 README、M3_OPERATIONS 与计划，区分源代码默认关闭和本机已启用，给出
  保留现有模型参数的日常启动步骤，以及宿主机/Docker 地址区别；未扩大监听范围。
  全量后端 **156 passed、2 deselected**；Redis/Celery **1 passed、157 deselected**；
  前端 **18 passed**、构建通过，浏览器 **28 场景通过**；Django check、迁移一致性、
  Ruff lint/format、git diff --check 通过。所有数据库套件顺序运行，没有新迁移。
- 最终实查：health connected/M3；reading_help=true，web_search/answers=false；
  本地服务运行于 127.0.0.1:1235，恢复原加载模型。`.env` 仍被 Git 忽略；原数据保留。
  临时测试材料/截图均位于系统临时目录，权重未进入项目，无需新增忽略规则。
- 本轮本地接入完成，未 push、未公开部署或购买服务。保留限制：Brave 实时检索未验收，
  冷模型加载未计时，小样例不代表模型普遍稳定；NASA 术语翻译、说明文字自然度仍需人工核对。

## M3：AI 搜索与英语辅助，本地开发（2026-10-23）

- 用户确认暂时没有供应商密钥，本轮只完成本地功能与接入准备，不购买服务或部署。
  三阶段计划、设计与范围见 `M3_PLAN.md`；真实模型效果和费用验收仍需密钥。
- 阶段 1 完成：独立 assistance 模块接入 Brave 搜索与 OpenAI Responses 固定端点，
  以实际片段为证据、服务端生成引用 ID，校验模型引用，保留搜索结果中的真实 URL。
  无网页任意抓取或模型工具；摘要/翻译/简单英文仅处理已保存的来源文本。
- 调用需要用户登录与 CSRF；输入/输出及响应大小受限，网络超时、无自动重试；
  PostgreSQL 原子每日额度和每用户并发锁，缓存按用户、文本、配置与提示版本隔离。
  阅读缓存 24h；Brave 网页缓存默认关闭，确认套餐存储权限后可设最多 1h。
  用量记录只包含耗时、结果类别、调用数及可获得的 token 数，不保存问题/密钥到日志。
- 验证：新增 M3 契约与安全测试 **32 passed**，完整后端 **126 passed、2 deselected**；
  Ruff lint/format、Django check、迁移一致性通过。`assistance.0001` 已应用本机，
  仅新增三张表，原账号/收藏/文章保留。供应商响应均为明确的测试 fixture，未调用付费 API。
- 阶段 2 完成：新增 `/research`，与站内关键词搜索独立；答案、证据链接、实际检索时间、
  页面年龄筛选、额度及未配置/失败状态均有明确显示。详情页可按需摘要、翻译或简单英文解释；
  账号切换清除当前问题/结果，避免首次账号查询使输入表单重新挂载。每日名句为五条已核对
  Gutenberg 原文的公开领域摘句，按 UTC 轮换，显示作品、作者、章节及出处。
- 阶段 2 验证：M3 后端 **33 passed**、前端 **18 passed**、构建/Ruff 通过；浏览器驱动
  **1 passed、128 deselected**，内含 **26 桌面/手机场景**。新增 320/390/768/1440 宽度、
  引用布局、失败后旧答案隐藏及剩余额度刷新。正常页面验证真实未配置状态；成功回答仅为
  明确的隔离测试 fixture。视口截图复核无溢出；长页截图曾出现拼接伪影，改用视口截图。
  design-taste-frontend 新组件源码检查 0 FAIL / 0 WARN，未将截图检查称为真实模型验收。
- 阶段 3 完成：`M3_OPERATIONS.md` 记录按需启用、密钥与存储权限、数据流、费用边界、
  清理/用量命令及固定真实验收样例。新增保留期与统计隐私测试；健康接口代码阶段改为 M3，
  仍仅通过实际 SQL 检查数据库，不以此宣称模型或搜索服务正常。
- 最终验证（2026-10-23）：后端 **129 passed、2 deselected**；前端 **18 passed**，
  TypeScript/Vite 构建通过；浏览器 **26 场景通过**（驱动 1 passed、128 deselected，
  在新增两个运维单测前运行）；真实 Redis/Celery **1 passed、130 deselected**。
  Django check、迁移一致性、Ruff lint/format、git diff --check 均通过。数据库套件顺序运行。
- 本机真实接口复核：health 为 connected/M3；三项 assistance capability 全部 false；
  今日名句返回真实出处与 2026-10-23 UTC 日期。未配置任何密钥或调用付费服务。
- 本地开发与接入准备完成。尚未完成：真实供应商访问、事实与引用语义一致性、时效、
  翻译质量、实际费用；按用户确认等待密钥。未公开部署、未 push，也未更改原账号/文章/收藏。
  测试截图与报告位于系统临时目录；无新增需忽略的产物，`.gitignore` 未修改。

## 管理端会话隔离与错字搜索修复（2026-10-23）

- 本轮拆分为两个独立提交：先隔离管理端登录，再改进单词内部错字匹配。
- 阶段 1 完成：`/admin/` 使用独立 session/CSRF Cookie，保留 Django 原生验证、
  轮换、过期与安全属性；用户端保持既有 Cookie。两端登录、退出不会替换另一端账号，
  管理端登录不会使用户端已加载页面的收藏 CSRF 凭证失效。无数据库迁移或数据清理。
- 验证：认证相关后端 **14 passed**；浏览器驱动 **1 passed、79 deselected**，
  内含 **22 桌面/手机场景**，新增同浏览器双标签页登录、收藏、刷新及独立退出；
  Ruff lint/format 和前端构建通过。测试使用隔离数据库和测试账号。
- 升级后后台需要单独登录一次；旧版已将用户端切为管理员的会话不会猜测恢复，
  请在用户端退出并重新登录自己的账号，原收藏保留。
- 阶段 2 完成：保留 pg_trgm 相似度匹配，增加有边界的完整单词单字符编辑匹配，
  覆盖任意位置的替换、漏输、多输和相邻字母颠倒；不执行用户提供的正则表达式。
  精确结果优先、所有词共同匹配、分类/分页/私人收藏范围、URL 和近似结果提示保持。
  无新依赖或数据库迁移。搜索/仓库针对性回归 **35 passed**。
- 最终验证：后端 **94 passed、2 deselected**；浏览器驱动 **1 passed、95 deselected**，
  内含 **22 场景全部通过**，包括桌面与手机输入 cjatgpt / cahtgpt 找到 ChatGPT；
  前端 **10 passed**、TypeScript/Vite 构建通过；Django check、迁移一致性、Ruff
  lint/format 全通过。数据库测试顺序运行，未修改正常账号、收藏或内容。
- 本机真实 API 只读复核：ChatGPT / chatgpd / cjatgpt / cahtgpt 均返回 **30 条**，
  仅错字查询标记 approximate_search；单次本机请求约 82–94ms，不作为性能保证。
  本轮两阶段完成，无公开部署或 push；测试报告位于系统临时目录，无需新增忽略规则。

## Modern Obsidian 与阅读体验优化（2026-10-22）

- 分阶段计划与设计决策见 OBSIDIAN_PLAN.md；保留账号、收藏、内容与既有路由。
- 阶段 1：PostgreSQL pg_trgm 拼写近似回退，仅在当前筛选范围没有正常匹配时启用；
  4–40 字符英文词、最多八词，所有词均须匹配，页面标明 similar spellings。普通匹配
  顺序不变，短查询不扩展，不自动修改 URL 或用户输入，不涉及 AI。
- 阶段 1 验证：搜索与仓库测试 19 passed，前端 10 passed，构建通过；0006 迁移
  已应用、Django check 通过。覆盖 chatgpd → ChatGPT、组合词、分类、分页和私人收藏。


- 阶段 2：新增可选来源图片 URL 与署名，四个已核对 RSS 的媒体字段按域名/路径允许列表
  提取；API 再次校验，不抓正文、不代理任意图片、不改变文章身份。29 项图片/RSS/API
  测试通过，0007 迁移已应用，check 与迁移一致性通过。图片 UI 在阶段 3 接入。

- 阶段 3（2026-10-23 完成）：Modern Obsidian 黑白银界面覆盖首页、详情、收藏、登录、
  注册、404 和错误状态；本地字体换为 DM Serif Display italic / Geist Mono / Inter 并保留
  许可。桌面侧栏独立滚动、排序与数量前移，来源状态移至分页后；手机分类独立横滑。
  图片与文字采用独立网格列，保留来源署名、原始颜色；缺图/加载失败恢复纯文字布局。
- 真实图片导入已完成：DeepMind 64、Google AI 19、MIT 47、Cloudflare 20 条更新，四源
  新建均为 0，文章身份与收藏保留。真实页面已核实图片加载、chatgpd 得到 28 条近似结果。
  Linux Docker worker/Beat 已重建并运行，后续定时导入使用新图片规则。
- 最终验证：后端 **75 passed、2 deselected**；Django check、迁移一致性、Ruff lint/format
  通过；前端 **10 passed**、TypeScript/Vite build 通过。浏览器驱动 **1 passed、76 deselected**，
  内含 **20 桌面/手机场景通过**，包括四宽度、三字体、独立侧栏滚动、图片失败回退、
  错字提示、键盘、减弱动效、分页及既有账号/私人收藏流程。
- 恢复记录：上次因额度使自动审批未完成的浏览器测试已重新正常执行；修复字体导入路径。
  综合测试曾并发争用同一临时测试库，改为顺序运行后全部通过，未触及正常数据库。
  自动生成的 0007 迁移仅补齐 Ruff 格式，无历史改写。
- 使用 design-taste-frontend 的 app-screen 流程；方向 True-black flat，seed 1754154410，
  按用户明确要求保留三字体、银色渐变与玻璃。实际 CUA 四宽度复查与设计取舍详见
  OBSIDIAN_PLAN.md。未运行技能 inspect.mjs，不宣称其通过；源码 lint 0 FAIL / 5 WARN，
  警告均对应来源标签及用户指定视觉元素。正式页面未加入假数据、营销入口或 AI 功能。
- 本轮完成，未 push 或公开部署。截图及报告保存在系统临时目录，未新增项目垃圾文件；
  .gitignore 无需修改。拼写回退范围与图片源限制见 README / CONTENT_SOURCES.md；
  HTTPS 公开部署和真机 Safari 验收仍待服务器、域名及设备环境。

## 内容覆盖扩展（2026-10-22）

- 本轮按 `CONTENT_EXPANSION.md` 分为来源、GitHub 数据、界面与综合验收三阶段。
- 阶段 1：分类目录扩展至十类，保留已有来源和管理员设置；新增十个官方 RSS，
  项目真实安全下载器逐个解析通过，仍保留大小、公开 IP、TLS 和 XML 防护。
  来源范围与不可用候选见 `CONTENT_SOURCES.md`。
- 阶段 1 验证：来源初始化及 RSS 回归 16 passed，新增种子可重复且保留停用设置。
  当前先提交来源目录；实际数据库扩展与首次导入在综合验收阶段进行。
- 阶段 2：增加两个 GitHub 官方 API 采样源、仓库元数据和每小时 Star 快照；
  只有实际存在 24–26 小时前的基线才计算净增长，超过两小时未观测则不进入增长排序。
  不完整 API 结果明确失败并复用 M2 重试；无明确许可证的候选跳过。保留文章/收藏身份。
  搜索支持来源名称，新增 stars/growth 排序；项目创建、push、观测时间分离。
- 阶段 2 验证：完整后端首次 62 passed，补充排序和下载断言后相关测试 16 passed；
  check、迁移一致性通过，0005 已安全应用。实际下载 Skills 30 个候选、28 个通过过滤，
  一般开源项目 30 个候选、17 个通过；范围与查询取舍见 `CONTENT_SOURCES.md`。

- 阶段 3：页面接入十领域导航、项目总 Star / 实测增长排序，支持分类、关键词与分页
  组合并保留 URL。手机分类在独立横向区域滚动，排序入口前移；指标说明默认收起。
  仓库详情区分创建、push、收录及观测时间，展示许可证与基线，不将缺失增长显示为零。
- 浏览器验收发现仓库路径中的斜杠/连字符影响 PostgreSQL 分词，已独立修复名称片段
  匹配并提交；相关搜索/仓库测试 18 passed。未重做前两阶段或改写既有提交。
- 最终验证：后端 **64 passed、2 deselected**；Django check、迁移一致性、Ruff lint/format
  全通过；前端 **10 passed**、TypeScript/Vite 构建通过。浏览器驱动 **1 passed、65 deselected**，
  内含桌面/手机 **16 场景通过**，覆盖既有注册收藏、搜索分页、十分类、Star 排序、
  增长等待/过期/负数等状态（负数另由单元测试覆盖）、仓库详情和 URL 刷新。
  实际页面另检查 390/768/1440px 布局；测试数据库、账号和仓库均为明确的隔离 fixture。
- 真实导入与复核：2026-10-22 18:36 UTC 数据库有 **10 分类、16 个活跃来源、779 条
  非样例内容，其中 73 个仓库**（Skills 28 / Open Source 45）。各领域均有内容，活跃
  来源没有最近失败。连续两次 Skills 导入新建均为 0；第二次 28 unchanged、2 skipped，
  未产生重复文章。新来源初始化保留已有来源设置、文章、账号及收藏。
- Linux Docker worker/Beat 已重建并运行，继续每小时更新；无需新增密钥或付费服务。
  RSS 来源 14 个，GitHub 集合 2 个。来源明细、采样限制和不可用候选见 CONTENT_SOURCES.md。
- 当前限制：真实 Star 历史尚未满一天，增长排序暂时为空；只能比较采样内且具有有效
  基线的仓库，不是 GitHub 全站热门榜。公司与模型消息来自已发布公告；没有直接
  Anthropic 新闻源，不提供未经公布的发布时间预测；普通关键词搜索不等于 M3 AI 问答。
- 清理：本次探测/目录生成临时脚本从系统临时目录移除；截图和测试报告位于系统
  临时目录，项目内未新增需忽略的生成文件，因此无需修改 .gitignore。未 push 或公开发布。
  本轮内容扩展完成；M2 的公开 HTTPS 部署与真机 Safari 验收仍待服务器和域名。

## M2：每天可用的 Web 版本（2026-10-22）

- 用户确认服务器和域名尚未准备，本轮范围为本地开发与部署准备；HTTPS 公开部署、
  iPhone Safari 真机验收待环境就绪。分阶段计划见 `M2_PLAN.md`。
- 阶段 1：接入 Celery/Redis/Beat，每小时按来源分派任务，失败最多重试三次
  （60/120/240 秒）；手动与后台共用导入路径。PostgreSQL 来源锁跨抓取和写入防重叠，
  失败记录、导入计数、最后尝试/成功时间可在 admin 查看；中断记录在下次尝试时标记。
- 阶段 1 验证：导入与调度测试 19 passed；Django check、Ruff lint/format、迁移
  一致性通过；0003 已应用本机数据库，保留原数据。真实 broker/worker 联调留待综合验收。
  若数据库本身不可用，失败无法写入数据库，控制台日志保留失败类型；旧内容时间不变。
- 阶段 2：PostgreSQL 英文全文搜索（标题权重高于摘要，GIN 表达式索引），首页与私人
  收藏按关键词检索，保留 URL 条件和分页。来源状态区显示最后成功检查、失败或延迟；
  M1 没有留下成功记录的来源显示未记录，不反推历史时间。新增断网提示与恢复重试。
- 阶段 2 验证：后端 46 passed，前端 6 passed、构建通过；桌面/手机浏览器 14 场景
  通过，覆盖搜索/分类/翻页/刷新、空结果、断网/503 后重试及既有账号收藏流程。
  Django check、Ruff lint/format 通过，0004 索引迁移已应用。实看真实 moon 搜索
  命中 NASA 文章，390px 搜索布局正常；浏览器 503 场景是明确的错误视图模拟。

- 阶段 3：提供 Gunicorn/Caddy 多阶段镜像与独立生产 Compose、安全 Cookie/CSRF、
  HTTPS 与共享 Redis 限流；新增 GitHub Actions、真实 broker/worker 集成测试、
  日志轮转、备份恢复与部署操作说明。CI 配置已写入，尚未推送，未宣称云端 CI 已运行。
- 阶段 3 验证：后端 **48 passed**，Redis/Celery 集成 **1 passed**（真实队列与
  worker，RSS 为明确的原创测试 fixture），Django check、迁移一致性、Ruff lint/format
  通过。沿用阶段 2 的前端 6 passed、构建及桌面/手机 14 场景结果，前端此阶段未修改。
  API 与 Web 镜像均构建成功。
- 隔离生产容器验收：Caddy 本地 CA 严格校验证书，未忽略 TLS 错误或修改系统信任；
  HTTPS 健康检查真实查询 PostgreSQL，SPA 路由、静态资源、注册/登录/退出、Secure
  会话、CSRF 拒绝及私人收藏接口通过，worker ping 成功。pg_dump 恢复至新测试库，
  核实 1 个测试账号和 22 条迁移记录；未覆盖正常数据库。check --deploy 仅保留
  W005/W021：域名未定，尚未启用 HSTS 子域覆盖和 preload，操作文档已说明。
- 本机 macOS 原生 Celery prefork 在执行任务前报错；已停止本次启动的原生 worker/Beat，
  改用验证通过的 Linux Docker scheduler profile。现有前后端与数据库保持运行，
  单一 Beat 和 worker 已启用；电脑休眠、断网或 Docker 停止时不能持续更新。
- 真实后台抓取：2026-10-22 12:37 UTC 四个允许的官方来源均成功，新增 NASA 10 篇、
  LOC 1 篇，其余内容保持；正式文章数由 87 增至 **98**，BEA 一条无效原文 URL 仍跳过。
  实际数据库与页面均核实四来源成功时间；保留旧文章、样例和收藏，未用抓取时间替代发布日期。
- 清理：隔离 HTTPS 验收容器及其专属卷、临时凭据/CA/备份已移除；停用的原生 Beat
  临时状态库已删除。保留本机运行所需的数据卷。新增忽略 staticfiles/、backups/、
  *.dump（前一阶段已忽略 Celery 状态/PID），避免提交生成资源与私人备份。
- 当前结论：**M2 本地开发与部署准备完成；公开 HTTPS 部署及 iPhone Safari 真机验收
  未完成**，待用户准备服务器和域名。未 push、未公开发布，未进入 M3。
  后续步骤见 `OPERATIONS.md`；可尝试在首页组合关键词和领域，刷新后检查 URL 条件仍保留。

## 阅读页面重设计（2026-10-21）

- 使用 frontend-design 技能，先明确手机碎片阅读、来源核验与私人收藏任务；方案见
  `DESIGN.md`。选择冷白/深青的阅读索引台，Archivo 标题导航与 Literata 正文，字体
  本地打包并附许可。保留真实标题/摘要/文案、所有路由、API 与业务行为。
- 页面实现：桌面领域索引旁展示重点文章和信息流；手机导航回到上方，阅读提示移到
  列表后；移除行星插图及无实际排名意义的行号。详情、登录、注册、收藏及错误状态
  共用新的阅读面板。仅保留操作反馈动效，并提供 reduced-motion 样式。
- 实现阶段验证：前端 6 passed、构建通过；原有桌面/手机浏览器 6 场景通过。
  实看真实长标题首页并调整手机页眉空间；更完整的响应式/键盘回归在下一阶段。
- 最终验收：前端 6 passed，TypeScript/Vite 构建通过；浏览器驱动 1 passed（39
  deselected），内含 desktop/mobile 共 10 场景通过。新增 1440/768/390/320px
  的首页、详情、登录、注册及收藏入口检查，覆盖字体加载、标题不裁切、无横向溢出、
  键盘入口、焦点轮廓、404 返回、减少动态效果和真实注册 API 的弱密码错误。
- 截图复查修正手机注册错误状态下隐藏 skip link 的绘制问题：以透明度和指针状态
  隐藏，键盘聚焦时显示；补充焦点和透明度断言，重跑 10 场景全部通过。真实内容的
  首页、详情、注册页面另行目视检查，测试截图/报告留在系统临时目录。
- Vitest 更新到 4.1.12 修复开发依赖审计项；联网 npm audit 返回 0 vulnerabilities。
  本轮没有后端代码或数据库结构变更，未重复运行完整后端单元测试；浏览器使用隔离
  测试库。未修改真实账号/文章/收藏，未推送或公开部署；真机 iPhone 仍待验收。
- 2026-10-22 恢复核对：前两阶段提交已存在，剩余六个文件与中断前已通过测试的
  版本一致，无额外代码修改；保留上述测试结果，完成 Prettier 和 Git diff 检查
  （均通过），补齐最后阶段提交，未重复开发或覆盖已有修改。

## M1 验收反馈优化（2026-10-21）

- 阶段 1：新增独立 Register 页面和注册 API，收集用户名、邮箱、密码及确认密码；
  校验重复用户名、邮箱格式、密码强度与一致性，使用 Django 密码哈希、CSRF 和注册限流。
  注册只创建普通读者，成功后自动登录；邮箱验证、找回密码尚未实现。
- 阶段 1 验证：账号相关后端测试 11 passed，前端 6 passed，构建通过；真实浏览器
  desktop/mobile 阅读收藏及注册、刷新、重新登录共 4 个场景通过，使用隔离测试库。

- 阶段 2：收藏改为空心/实心星标，位于卡片右下角并与日期横向对齐；右上箭头
  直接跳转来源，标题仍打开站内详情。大卡片去掉 Explore the story，移除顶部 motto
  与 A place to begin。详情页操作使用独立布局，星标与原文按钮保留至少 44px 点击区域。
- 阶段 2 验证：前端 6 passed、构建通过；桌面/手机浏览器 4 个场景通过，新增
  星标与日期中心对齐、按钮尺寸、不重叠及原文 URL 检查；实看真实内容大卡片。

- 阶段 3：首页/收藏页新增数字页码、当前页高亮、首尾页/省略号；数量选项为
  10/20/50/100、自定义正整数或 All（不限）。URL 保存设置；领域/数量改变重置页码。
  后端返回页数及实际页码，收藏缩减后的越界页自动回到最后有效页；All 仍受领域与用户权限约束。
- 最终验证：后端 39 passed，前端 6 passed，TypeScript/Vite 构建通过；浏览器驱动
  1 passed，内含 desktop/mobile 各 3 场景共 6 passed。覆盖注册重新登录、阅读收藏、
  星标尺寸对齐、数字分页、自定义数量、刷新及 All。首次分页截图步骤早于请求完成，
  已改为等待当前页高亮后截图，重跑通过。实看真实首页、数字页码和手机详情页。
- 当前边界：All 会一次读取全部匹配条目，大数据量可能较慢；邮箱验证/密码找回、
  真机 iPhone 和公开部署尚未实现。本轮未新增真实账号、未修改已有文章或收藏，未推送。

## 中断恢复与最终复核（2026-10-21）

- 恢复时先读取进度、M1 范围与 Git 差异：工作区干净，M1 代码及文档已经位于
  现有提交 `a5e57ed510b68fae3790876c1fa079ea82a1fbe0`（`update stage M1`）。
  没有重新开发、回滚或拆分这条既有历史，也没有推送。
- 本次剩余工作分两步：先复核已提交功能，再独立提交恢复验收记录。未发现需修复
  的功能问题，因此没有为增加提交次数而制造代码修改；本次仅提交此文档。
- 实际重新执行：Django system check、迁移一致性检查、Ruff lint/format 全部通过；
  后端默认测试 24 passed（浏览器驱动测试另行运行），前端 6 passed，TypeScript
  和 Vite production build 通过。
- 独立 PostgreSQL 测试库的浏览器驱动测试 1 passed，内含 desktop / mobile 两个
  Playwright 场景，2 passed；验证阅读、筛选、登录、收藏刷新持久化、用户隔离与取消。
- 本机 API 实际返回 connected / M1，文章数 87，首页样例数 0；正常数据库中
  `browser-test-story` 为 0 条。实际浏览器确认详情页分别展示来源发布时间和收录时间。
- 重复导入的验收沿用 10 月 20 日已完成的结果；本轮没有再次抓取来源、重建数据库、
  新增真实账号或停止用户服务。M1 已完成；真实 iPhone、定时更新和公开部署仍属后续范围。

## M1 完成本地开发与验收（2026-10-20）

**当前阶段：M1 已完成本地验收；M0 的数据库待验收项也已补齐。** 下方较早的
“M0 未验收/环境缺失”记录保留为历史，不代表当前状态。未发布网站或 GitHub 仓库。

### 功能与实现

- 接入 NASA（Technology）、BEA（Economy）、Federal Reserve（Finance）、
  Library of Congress In the Muse（Music）四个官方 RSS。使用范围和限制见
  `CONTENT_SOURCES.md`，默认源属于美国官方机构，尚非全面、多地区新闻覆盖。
- 新增 `seed_sources` / `import_feeds` 手动命令；管理后台可维护来源、分类、
  启用状态和使用说明。已有配置不会被 seed_sources 覆盖。某来源失败时继续
  处理其余来源，并以非零退出码报告失败；现有文章保留。
- GUID/Atom ID + 规范化 URL + PostgreSQL 唯一约束去重；同源导入加数据库锁。
  更新保持文章 ID、slug、首次收录时间及收藏；身份冲突跳过，避免错归来源。
- 标题和 feed 简介转为纯文本，简介限 600 字符；不抓正文/图片/音频、不调用 AI。
  修正了解析库自动将 Atom content 回退为 summary、将 published 回退为 updated
  的行为；缺简介、缺日期时如实为空。DTD/外部实体、非公开地址、重定向被拒绝。
- 首页跨领域交替排序，领域内按原始发布时间降序；详情区分发布、来源更新和收录
  时间。正常信息流默认隐藏 M0 示例，但保留其数据和显式 samples=1 学习接口。
- Django 会话登录/退出，包含匿名登录 CSRF 防护、HttpOnly cookie 和基础登录限流。
  正式账号由本地管理员创建；未添加默认口令、自动创建真实账号或开放注册。
- 收藏/取消收藏/收藏列表保存到 PostgreSQL；服务端始终使用当前用户，前端账号
  切换清理个性化缓存。收藏和个性化文章响应禁用浏览器共享缓存。
- 新增迁移 `0002_bookmark_alter_article_options_and_more`，未重置既有数据库。
- Vite 升到兼容补丁 7.3.7，修复依赖审计报告的问题。新增 feedparser、urllib3、
  defusedxml 与 Playwright，更新锁文件。未换技术栈。

### 实际验证

- 当前 Node 24.21.0、Python 3.12.15、uv 0.12.22、Docker Engine 29.8.1；
  原 `worldline-db-1` PostgreSQL 17.9 容器健康。沙箱外数据库/网络访问通过审批执行。
- 原 M0 基线：迁移无待执行项，seed_demo 连续两次新增 0，原 4 项 pytest 通过。
- M1 迁移成功；真实导入 NASA 10、BEA 47、Federal Reserve 20、LOC 10，共 87 篇。
  首次后的第二次导入新增 0；BEA 一条无有效原文 URL 的条目被安全跳过。
  所有 87 篇都有来源发布时间。旧样例未删除。
- 后端默认测试：**24 passed**，覆盖 RSS/Atom、重复导入、HTML/日期处理、失败隔离、
  网络访问边界、登录/CSRF、限流、刷新会话、跨用户读取/取消收藏隔离及领域排序。
- 前端：**6 passed**，覆盖失败/空数据、登录并收藏/取消、退出后的私人缓存清理、
  请求失败不显示假成功及外链安全。
- 独立数据库浏览器验收：`E2E_BROWSER_CHANNEL=chrome uv run pytest -m browser -q`。
  **1 个 pytest 驱动测试通过，内含桌面和手机两个 Playwright 场景，2 passed**。
  实际操作登录、收藏、刷新、收藏列表、切换第二个账号、返回首账号取消收藏及刷新。
  无页面 JavaScript 错误；手机视口无页面级横向溢出。
- 测试账号和原创测试文章只存在于 Django 自动创建/销毁的测试库；实际核查正常
  数据库中 `browser-test-story` 为 0 条。浏览器截图/报告使用 OS 临时目录。
- 实际 `http://127.0.0.1:5173/api/health/` 返回 connected / M1；文章 API 返回 87 条，
  首页前四条覆盖四个领域且无样例。应用内浏览器已检查真实内容首页。
- Django system check、迁移一致性检查、Ruff、TypeScript/Vite build 通过。
  升级后 npm audit 报告 0 个已知漏洞。

### 使用与边界

- 当前本机前后端已运行，可打开 `http://127.0.0.1:5173`；没有重启或停止用户服务。
- 内容刷新：`cd backend` 后执行 `uv run python manage.py import_feeds`。
- 如尚无账号，运行 `uv run python manage.py createsuperuser`，然后在 Django admin
  创建普通 reader；已有 Django 账号可直接在网站登录。密码只在本地交互输入。
- 当前只有手动更新；没有定时任务、重试队列、最后成功时间面板、站内搜索、AI、
  公开部署或 iOS。基础登录限流为单进程本地缓存，公开部署前需要完善。
- RSS 只提供当前窗口，旧内容不会因某次 feed 缺失而删除。精细时间窗口、更多来源
  和跨来源事件聚合尚未实现。仅经过浏览器手机模拟，真实 iPhone Safari 未验收。
- 下一步按 M2 推进更新调度、搜索、CI、运行日志与 HTTPS 部署，先确定部署范围。
- 学习小任务：修改 `frontend/src/account.tsx` 的收藏按钮文案，观察相关前端与
  浏览器测试为何需要同步调整；不需要改数据库模型。

## Docker Desktop 窗口排查（2026-10-15）

- 本机安装 Docker Desktop 4.93.0（Apple Silicon）；实际查询引擎版本为 29.8.1，
  `docker desktop status` 返回 running。
- 实际 `docker ps` 显示 `worldline-db-1` 为 Up 13 days (healthy)。此前未找到
  Docker / 无数据库服务的环境记录已不代表当前状态；容器健康不等于 Django
  已连接数据库，也不代表迁移、样例导入或完整测试已验收。
- 成功打开并将 Containers 管理窗口置于前台，界面显示 Engine running 和
  worldline 容器组。本次未重启引擎、停止容器、清理数据或更新 Docker。
- 当日日志有 login.docker.com DNS 解析失败导致账号令牌刷新失败的记录，
  尚无证据证明其导致窗口不显示；窗口未自动出现的具体触发原因未确认。
- 本次仅检查 Docker 状态与窗口，未运行前后端测试、PostgreSQL 迁移、两次
  seed_demo 或完整 pytest；M0 数据库验收仍待执行。

### 同日补充：普通入口仍无法唤起窗口

- 用户确认菜单栏没有鲸鱼图标，关闭窗口后点击 Docker.app 仍不能显示界面；
  前述直接打开内部管理程序只是临时恢复窗口，不能视为普通入口已修复。
- 获得用户明确授权后执行完整 Docker Desktop 重启。重启命令成功返回，
  原数据库容器未自动运行，因此启动原有 `worldline-db-1`，随后实际确认
  status=running、health=healthy，Docker Desktop status=running。
- 重启后的 Electron 日志记录 `reason: open-tray`、`name: dashboard`、
  `Creating tray menu` 和 `Determined initial tray icon`；重启前持续运行的
  界面进程参数为 `name=new-license`。此差异提示界面初始化状态值得关注，
  但尚不足以断言具体根因。
- 用户实际复测确认：完整重启后普通 Docker.app 仍无法打开窗口；原入口
  故障未解决，菜单栏图标的可见性也未确认恢复。
- 直接打开内部 `Docker Desktop.app` 可正常唤起管理窗口；已实际关闭窗口
  并重新打开验证。随后在用户桌面创建 `Docker Dashboard.app` 符号链接，
  指向 `/Applications/Docker.app/Contents/MacOS/Docker Desktop.app`，再次
  关闭窗口并通过此快捷入口成功重新打开，显示 Engine running。
- 该快捷入口是已验证的绕行方案，不代表原 Docker.app 或菜单栏故障已根治。
  未清理数据、重装或升级 Docker；若未来更新改变内部程序路径，需重新检查入口。

### 菜单栏设置核查

- 用户补充鲸鱼图标此前被主动隐藏。实际 UI 核查确认：macOS 系统设置 →
  菜单栏 → 允许在菜单栏显示 → Docker 为 off；Docker General 中
  Open Docker Dashboard when Docker Desktop starts 为已勾选，Apply 为禁用。
- 鲸鱼图标不可见有明确的显示设置原因，不能作为 Docker 界面组件损坏的证据。
  该显示开关与再次点击 Docker.app 是否唤起窗口的因果关系未验证。
- 用户明确选择保持隐藏、仅解释检查结果；本轮未更改设置、未重启服务，
  也未执行项目测试。独立 Dashboard 快捷入口仍保留。

## 个人求职文件系统初始化（2026-10-09）

- 按用户要求创建独立的 `job-search/`：4 个子目录、14 个文件。
- README、CHECKLIST 与 ATS 提示已记录访谈顺序、事实约束、投递前审核、
  Applied 后冻结、发送日志、私人薪资和禁止自动提交规则。
- 9 个个人内容文件保持空白；两个 CSV 仅包含用户指定表头，无样例记录。
  尚未收集候选人资料，未生成任何雇主 CV，访谈 DONE 标记尚未设置。
- 实际验证：用 Python 核对目录文件数量、9 个空文件、两份 CSV 的完整列名
  和零数据行，均通过。这是文件结构检查，不是应用或数据库测试。
- 本次仅新增求职文档并记录进度，未运行前后端测试；此前 M0 数据库验收限制不变。
- `docs/PROJECT_CONTEXT.md` 在工作区已有删除改动，本次只读取 Git 中版本了解
  项目范围，未恢复该文件；未改动已有的 `frontend/src/main.tsx` 修改。
- 下一步：只收集第 1 批个人联系信息、目标市场和每日投递目标，然后等待用户继续。

更新：2026-10-02。

## 当前结论

**M0 代码骨架已实现，数据库验收受环境阻塞，M0 尚未完整验收。**
工作名称为 Worldline；未创建远程仓库、公开发布、部署或接入付费服务。

## 已实现

- React + TypeScript + Vite，React Router 首页/详情路由，TanStack Query API 请求。
- 英文界面：重点文章、四领域筛选、详情、参考资源外链，以及加载、空数据、404、错误和重试状态。
- 手机优先的 CSS 布局；原创 CSS 装饰图形，没有外部图片或字体依赖。
- Django 5.2 LTS + DRF；Topic、Source、Article 模型与初始迁移。
- 只读文章、详情、分类 API；Django admin；实际查询数据库的健康检查。
- PostgreSQL Compose 配置，数据库端口仅绑定回环地址，持久化 volume。
- 原创且明确标注的四篇样例；缺失发布日期保留 null；独立收录时间。
- `seed_demo` 使用唯一约束和 get_or_create，重复导入的 PostgreSQL 测试已编写。
- 前端 npm lockfile、后端 uv lockfile、环境变量示例、忽略规则与启动文档。
- 已初始化独立 Git 仓库，分支 `codex/m0-foundation`，避免继承用户主目录的 Git 仓库；尚未提交或发布。

## 环境与验证证据

已找到 VS Code、Git 2.54.0、Xcode 目录。常规 PATH 未找到 Node/npm、uv、Docker；
macOS 系统 Python 是 3.9.6。没有修改系统 Python 或 shell 配置。

本次验证临时使用应用附带的 Node 24.19.0、Python 3.12.14，以及 `work/` 内的
隔离 npm 12.2.0 和 uv 0.12.22。这些路径没有写入项目启动配置；日常开发仍需要
用户安装常规工具。

| 检查 | 实际结果 |
| --- | --- |
| TypeScript + Vite production build | 通过 |
| Frontend Vitest | 3 passed |
| npm dependency audit | 升级 Vitest 后 0 个已报告漏洞；生产依赖审计也为 0 |
| Django system check | 通过，0 issues |
| Ruff check / format check | 通过 |
| pytest 非数据库故障路径 | 2 passed |
| 完整 pytest | 2 passed / 2 setup errors：127.0.0.1:5432 connection refused |
| Vite → Django 实际 HTTP 请求 | 通过代理取得 health/articles 的真实 HTTP 503 和安全 JSON 提示 |
| 数据库成功连接、migrate、seed_demo | 未完成：没有可运行的 PostgreSQL 服务 |
| Docker Compose 启动 | 未运行：未找到 Docker CLI/Desktop；镜像标签已查询存在 |
| 浏览器页面检查 | 使用应用内浏览器检查真实错误页；用独立 UI fixture 检查首页、分类及详情 |
| 响应式检查 | 桌面 1280px 与手机 390px；手机页面宽度未超出视口，分类栏可横向滚动 |
| 真实 iPhone Safari | 未验证 |

尝试用 `work/` 内的临时 PostgreSQL 16.2 工具进行独立验证，但 initdb 因沙箱
禁止共享内存操作失败（`shmget: Operation not permitted`）。没有把数据库换成
SQLite，也没有将这次尝试报告为连接成功。正式本地配置仍使用 PostgreSQL 17.9。

正常 Django runserver 会先检查迁移，因此无数据库时无法启动。本次仅为检查错误
返回而用临时 WSGI 服务加载 Django；该临时启动方式不属于项目日常启动步骤。

完整页面的 UI 检查使用 `work/preview_fixture.py` 独立服务，来自相同的原创样例
文案，未连接数据库。它只验证渲染/交互，不验证 Django 查询、迁移或持久化；其
健康接口明确返回数据库不可用。前端应用本身没有在请求失败时切换样例的代码。
临时预览地址为 `http://127.0.0.1:5174`，仅在该进程运行期间有效。

## 开发产物清理（2026-10-02）

已停止上述临时预览服务，并删除工作区内的临时验证脚本、工具下载与缓存、
临时 PostgreSQL 工具环境、构建输出、TypeScript 增量缓存、Python 字节码、
pytest/Ruff 缓存和 Finder `.DS_Store`。`node_modules` 与 `.venv` 也已删除；
它们可分别通过 `npm ci`、`uv sync --locked` 从保留的锁文件恢复。

源码、正式测试、迁移、配置（含本地 `.env`）、锁文件、正式文档及 `.git` 均保留。
删除前后校验了全部 42 个保留文件的 SHA-256，内容一致；随后仅为记录此次清理
更新本进度文档。现有 `.gitignore` 已覆盖实际生成的项目内产物，无需新增规则。
项目仍无首次提交，正式文件仍显示为 `??`，并非清理遗漏。此次未重新构建或运行
测试，以免重新生成刚清理的产物；之前的验证结果和数据库阻塞状态保持不变。

## 用户需要准备

### 2026-10-02 再次环境诊断

- 确认源码、npm/uv 锁文件与根 `.env` 仍存在；未读取或输出本地密钥。
- 确认 `frontend/node_modules`、`backend/.venv` 缺失；当前 shell 找不到
  Node/npm、uv、Docker、Homebrew 和 code 命令。常见安装位置也未找到相应工具；
  这不排除用户在其他位置或其他 shell 中安装过。
- VS Code 应用存在；默认 `~/.vscode/extensions` 目录没有扩展文件夹，未核查其他
  VS Code 配置档。系统 Python 3.9.6 不满足项目 3.12 要求；Git 2.54.0 可用。
- 添加 `.vscode/settings.json` 与扩展推荐，配置后端解释器默认路径、模块搜索路径、
  pytest 工作目录和前端 TypeScript 路径；这些设置需先恢复依赖才能生效。
- 扩充中文配置指南；README 复制 `.env` 的命令改为仅在文件不存在时执行。
- 本次仅检查环境并补充编辑器配置/文档；未安装系统工具、恢复依赖或运行数据库。
  尚未直接读取编辑器 Problems，不能断言每条红线的来源。
- 本次没有重新执行构建、Django 检查或测试：所需运行工具与依赖缺失。
  上表是此前验证证据，不能当作当前环境已通过验证；M0 数据库验收仍未完成。

安装 Node.js 24 LTS（含 npm）、uv、Docker Desktop（Apple Silicon），启动 Docker
引擎。具体官方链接、版本检查和启动方法见 `GETTING_STARTED_ZH.md` 与根 README。
现有 VS Code 不需要重装。暂不需要 AI 密钥、域名或云服务器。

## 环境就绪后的下一步

1. 从项目根目录执行 `docker compose up -d --wait db`。
2. 从 backend 执行 `uv sync --locked`、`uv run python manage.py migrate`。
3. 执行两次 `uv run python manage.py seed_demo`，确认第二次新建 0 篇。
4. 执行完整 `uv run pytest` 和 `uv run python manage.py makemigrations --check --dry-run`。
5. 启动前后端，确认健康接口为 connected、浏览器能从实际数据库读取四篇样例。
6. 完成后将 M0 状态改为已验收，再进入 M1 的真实 RSS、登录和私有收藏。

## 设计取舍与边界

- 本阶段只有三种内容模型；User 使用 Django 自带模型，Bookmark 留到 M1。
- 样例唯一 URL / slug 保证基础结构；真正 RSS 的 source ID、URL 规范化和导入策略留到 M1。
- 暂无新闻抓取、产品账号/收藏、站内搜索、AI、翻译、定时任务或 iOS 包装。
- 本地开发配置不等于生产部署；生产密钥、安全设置、静态资源、HTTPS 和 CI 在后续阶段处理。
- 原始需求文档保留在本地 docs；公开仓库前需检查其中个人背景并选择许可证。
