# ChatDev v1.0 复现 — Claude Code 协作约束

## 这个仓库是什么

OpenBMB/ChatDev 的 **v1.0 论文原版**（分支 `chatdev1.0`，commit `31fd994`），论文为 *Communicative Agents for Software Development*（arXiv 2307.07924）。核心要义：

- **ChatChain**：把软件开发流程拆成顺序的 phase，每个 phase 由一对角色（instructor / assistant）通过双人对话完成。
- **四大阶段**：Design（DemandAnalysis + LanguageChoose）→ Coding（Coding + CodeCompleteAll + CodeReview）→ Testing（Test）→ Documenting（EnvironmentDoc + Manual）。
- **Memory stream**：`ChatEnv` 在 phase 之间传递代码、文档、需求等产物，形成阶段间上下文。
- **Communicative Dehallucination**：指令方在 prompt 模板里被要求"先提澄清问题、再下指令"，降低 Programmer 编码时的幻觉。
- **Roles**：CEO / CTO / CPO / CHRO / Programmer / Reviewer / Tester / Counselor / CCO，角色对话的剧本在 `CompanyConfig/Default/RoleConfig.json` + `PhaseConfig.json`。

## Python 环境 — 硬规则（不可违反）

- **每次开新 bash 会话，先激活 venv**：
  ```bash
  source .venv/Scripts/activate
  ```
- **运行 pip / python 前必须确认**：
  ```bash
  which python
  # 必须返回 .../ChatDev/.venv/Scripts/python；否则 STOP，重新激活
  ```
- **禁止**对任何非 `.venv` 的 Python 执行 `pip install`（包括 `C:/Python312/python.exe`、`D:/app/anaconda/...`）。
- **当前实测 Python 版本**：3.12.9（venv 内）。本机同时存在 3.12.7、Anaconda 3.12.11 — 不要混用。
- requirements.txt **已因 Python 3.12 兼容性微调过**：
  - `numpy` 1.24.3 → 1.26.4（原版无 cp312 wheel）
  - `faiss-cpu` 1.7.4 → 1.9.0.post1（同上）
  - `pyyaml` 6.0 → 6.0.2（同上）
  - `regex` 2023.6.3 → 2024.11.6（原版无 cp312 wheel，避免本地编译）
  - 新增 `httpx==0.27.2`（修 openai 1.47.1 + httpx 0.28 的 `proxies` 参数不兼容）
  - 这些是**环境兼容修复**，不触碰论文实验变量（CompanyConfig/、camel/、chatdev/ 全部保持原样）。

## API 密钥 — 安全规则

- `.env` 文件已创建，**是 bash 可 source 的脚本**（`export VAR=...` 格式），不是标准 dotenv。原因：`camel/model_backend.py:33` 直接 `os.environ['OPENAI_API_KEY']`，不调 python-dotenv。
- 当前接入的是 **Kimi (Moonshot AI)** OpenAI-兼容端点，不是 OpenAI 原厂：
  - `OPENAI_API_KEY` = Kimi 的 sk-... key
  - `BASE_URL=https://api.moonshot.cn/v1`
  - `PYTHONIOENCODING=utf-8`（修 Windows GBK 控制台无法 print emoji 的问题）
- 每次开新 bash 会话运行任务前：
  ```bash
  source .venv/Scripts/activate
  source .env
  ```
- **禁止**：提交 `.env` / `.venv/` / `WareHouse/<run_dirs>/`（已在 `.gitignore`）。
- **禁止**：在终端输出、日志、commit message、对话回显里打印 API key。若 Claude Code 在 shell 中意外看到 key，不要输出、不要记进 memory。

## 运行一次复现任务

```bash
source .venv/Scripts/activate
source .env
python run.py --task "<自然语言需求>" --name "<ProjectName>" --org "<OrgName>" --config "Default" --model "MOONSHOT_V1_32K"
```

- `--config` 可选：`Default` / `Art`（需 DALL-E，Kimi 没有）/ `Human`（人在环）/ `Incremental`（增量开发）。**当前用 Default**。
- `--model` 可选：`MOONSHOT_V1_32K`（接 Kimi，**当前唯一可用**）/ `GPT_3_5_TURBO` / `GPT_4` / `GPT_4_TURBO` / `GPT_4O` / `GPT_4O_MINI`（后面几个需要真正的 OpenAI key）。
- 不带 `--task` 的默认任务是 "Develop a basic Gomoku game"（`run.py:77`）。
- **Smoke run 实测成功**：CLI 计算器任务，耗时 395s，24421 tokens，产物在 `WareHouse/Calc_Demo_20260420122806/`。Test phase 迭代 5 次发现并修复了 EOFError bug — 正是论文 §3.2 描述的 Test→Modification 循环。

**产物位置**：`WareHouse/<Name>_<Org>_<timestamp>/`，含生成的 `*.py`、`manual.md`、`requirements.txt`、`meta.txt`、运行日志、以及此次使用的 3 个 Config JSON（归档用）。

## 不要动的东西

- `CompanyConfig/Default/*.json` — 改一个字就偏离论文实验，除非任务明确是"调 prompt"。
- `camel/` — CAMEL 上游 fork。**已有的例外改动**（为支持 Kimi）：
  - `camel/typing.py:55` — 增加 `MOONSHOT_V1_32K = "moonshot-v1-32k"` enum
  - `camel/model_backend.py` — `num_max_token_map` 两处各加一条 `"moonshot-v1-32k": 32768`；tiktoken 用 `try/except` 回退到 `cl100k_base`；`ModelFactory.create` 集合里加 `ModelType.MOONSHOT_V1_32K`
  - `camel/utils.py:108` — `get_model_token_limit` 加 `elif MOONSHOT_V1_32K: return 32768`；`num_tokens_from_messages` 集合加 `ModelType.MOONSHOT_V1_32K`
  - `run.py` — `args2type` 加 `'MOONSHOT_V1_32K'` 映射
  - 若之后要加别的 OpenAI 兼容模型（DeepSeek / 智谱 / 通义），**照着这 4 处各抄一行**即可。
- 已完成的 `WareHouse/<Name>_<Org>_<ts>/` — 是复现产物证据，删除前先问用户。

## Paper → Code 映射表（复现证据）

| 论文概念 | v1.0 代码位置 | 看点 |
|---|---|---|
| ChatChain（编排器） | `chatdev/chat_chain.py` | `ChatChain.__init__` → `execute_chain()` 遍历 phases |
| Chain 配置（数据） | `CompanyConfig/Default/ChatChainConfig.json` | 9 个 phase：DemandAnalysis / LanguageChoose / Coding / CodeCompleteAll / CodeReview / Test / EnvironmentDoc / Manual |
| Phase（单次双角色对话） | `chatdev/phase.py` | `Phase.chatting()` 指令/助手回合 |
| Composed phase（迭代循环） | `chatdev/composed_phase.py` | CodeCompleteAll cycleNum=10、CodeReview cycleNum=3、Test cycleNum=3 |
| Phase prompts | `CompanyConfig/Default/PhaseConfig.json` | 每个 phase 的 instructor / assistant prompt 模板 |
| Roles 9 种角色 | `CompanyConfig/Default/RoleConfig.json` | CEO / CTO / CPO / CHRO / Programmer / Reviewer / Tester / Counselor / CCO 的 system prompt |
| Memory stream | `chatdev/chat_env.py` | `ChatEnv` 持有 codes / requirements / directory，跨 phase 流转 |
| Communicative Dehallucination | `CompanyConfig/Default/RoleConfig.json` 中 "ask clarifying questions before..." 模板 + `chatdev/phase.py` 的 chatting 循环 | prompt 级实现，无独立模块 |
| Code 工件 | `chatdev/codes.py` | 解析 LLM 输出、写盘 |
| Documents 工件 | `chatdev/documents.py` | 生成 manual.md |
| LLM 后端 | `camel/model_backend.py:33` | 读 `OPENAI_API_KEY`、`BASE_URL`，构造 `openai.OpenAI()` |
| 角色扮演基座 | `camel/agents/`、`camel/messages/` | CAMEL fork |
| 入口 | `run.py` | `pre_processing → make_recruitment → execute_chain → post_processing` |

## 参考

- 论文：https://arxiv.org/abs/2307.07924
- 原仓库：https://github.com/OpenBMB/ChatDev/tree/chatdev1.0
- 规划文档：`C:\Users\Jack\.claude\plans\communicative-agents-for-software-lively-sketch.md`
