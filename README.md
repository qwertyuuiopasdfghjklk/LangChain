# LangChain Test Framework

基于 LangChain 的 AI 辅助测试工具框架，提供三大核心功能：**日志分析**、**测试用例生成**、**知识库问答**。

## 功能概览

| 功能 | 说明 |
|------|------|
| 日志分析器 | 自动分析错误日志，定位失败类型、原因和修复建议 |
| 测试用例生成器 | 根据需求文档自动生成功能测试和接口测试用例 |
| RAG 知识库问答 | 基于本地文档的智能问答系统，支持自定义知识库 |
| Agent 工具调用 | 集成多种测试工具的 AI Agent，支持灵活组合 |

## 环境要求

- Python 3.11 或更高版本
- 操作系统：Windows / Linux / macOS
- 推荐配置：8GB+ 内存，20GB+ 磁盘空间

## 快速开始

### 1. 克隆项目

```bash
git clone <your-repo-url>
cd langchain-test-framework
```

### 2. 创建虚拟环境

**Windows：**
```bash
python -m venv .venv
.venv\Scripts\activate
```

**Linux / macOS：**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. 安装依赖

```bash
# 方式一：默认安装
pip install -r requirements.txt

# 方式二：国内镜像加速（推荐）
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 4. 配置环境变量

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件，填入 API Key
# 支持 OpenAI 兼容接口（DeepSeek、通义、智谱等）或本地 Ollama
```

### 5. 运行示例

```bash
# 一键运行所有示例
python examples/run_all.py

# 单独运行日志分析示例
python examples/run_log_analyzer.py

# 单独运行测试用例生成示例
python examples/run_test_generator.py

# 单独运行 RAG 问答示例
python examples/run_rag_qa.py

# 单独运行 Agent 示例
python examples/run_agent.py
```

### 6. 运行测试

```bash
# 运行所有测试
pytest

# 带覆盖率报告
pytest --cov=src --cov-report=term
```

## 项目结构

```
langchain-test-framework/
├── .env.example           # 环境变量模板
├── .gitignore             # Git 忽略配置
├── requirements.txt       # 依赖清单
├── pyproject.toml         # 项目配置
├── README.md              # 本文件
├── data/                  # 演示数据
│   ├── sample_logs.txt    # 示例日志文件
│   ├── knowledge_base.md  # 示例知识库
│   └── test_requirements.md # 示例需求文档
├── src/                   # 核心源码
│   ├── config.py          # 配置管理
│   ├── model_client.py    # 模型客户端封装
│   ├── log_analyzer.py    # 日志分析器
│   ├── test_case_generator.py # 测试用例生成器
│   ├── rag_qa.py          # RAG 知识库问答
│   ├── tools.py           # 自定义工具函数
│   ├── agent_demo.py      # Agent 演示
│   └── utils.py           # 通用工具函数
├── tests/                 # 单元测试
│   ├── conftest.py        # pytest fixtures
│   ├── test_log_analyzer.py
│   ├── test_case_generator.py
│   ├── test_rag_qa.py
│   └── test_tools.py
├── examples/              # 运行示例
│   ├── run_all.py         # 一键运行所有示例
│   ├── run_log_analyzer.py
│   ├── run_test_generator.py
│   ├── run_rag_qa.py
│   └── run_agent.py
└── scripts/               # 环境初始化脚本
    ├── setup_env.bat      # Windows 脚本
    └── setup_env.sh       # Linux/Mac 脚本
```

## 配置说明

### 模型选择

框架支持两种模型后端：

1. **OpenAI 兼容接口（推荐）**：支持 DeepSeek、通义千问、智谱 GLM 等国产平台
   - 设置 `OPENAI_API_KEY`、`OPENAI_BASE_URL`、`OPENAI_MODEL`
   - `OPENAI_BASE_URL` 需设置为对应平台的 API 地址

2. **Ollama 本地模型（备选）**：无需 API Key
   - 下载安装 Ollama：https://ollama.ai
   - 拉取模型：`ollama pull qwen2.5:7b`
   - 设置 `USE_OLLAMA=true` 和 `OLLAMA_MODEL`

### 参数说明

| 参数 | 默认值 | 说明 |
|------|--------|------|
| TEMPERATURE | 0 | 生成随机性（测试场景建议保持 0） |
| MAX_TOKENS | 4096 | 最大输出 Token 数 |
| TOP_K | 4 | RAG 检索返回的相关文档数 |
| CHUNK_SIZE | 500 | 文档切分的字符块大小 |
| CHUNK_OVERLAP | 50 | 文档切分的重叠字符数 |

## 扩展指南

### 添加新的分析器

1. 在 `src/` 下创建新模块（如 `performance_analyzer.py`）
2. 继承或复用 `ModelClient` 进行模型调用
3. 在 `tools.py` 中注册新的 `@tool`
4. 在 `agent_demo.py` 中将新工具加入工具列表
5. 在 `examples/` 下添加对应的运行示例

### 自定义知识库

将你的文档（Markdown / TXT / PDF）放入 `data/` 目录，然后使用 `RAGQA.load_documents()` 加载即可。支持的格式取决于你使用的文档加载器。

## 安全注意事项

1. **API Key 保护**：`.env` 文件已加入 `.gitignore`，请勿提交到版本控制系统
2. **文件访问限制**：所有文件读取操作限定在项目目录内，禁止读取 `.env`、`/etc/`、`~/.ssh/` 等敏感路径
3. **模型调用安全**：所有模型调用默认 `temperature=0`，保证输出确定性
4. **Agent 安全**：危险操作（写入、删除、执行命令）需要人工确认
5. **输出过滤**：输出内容自动过滤 API Key、密码、Token 等敏感信息

## 常见问题

### Q: 没有 API Key 能运行吗？

可以。设置 `USE_OLLAMA=true` 并使用本地 Ollama 模型即可。如果 Ollama 也不可用，框架会自动使用 Mock 模式运行。

### Q: 如何切换模型？

编辑 `.env` 文件中的 `OPENAI_MODEL` 或 `OLLAMA_MODEL` 配置项，然后重新运行即可。

### Q: 国内用户如何配置？

推荐使用 DeepSeek 或通义千问：
```env
OPENAI_API_KEY=your_deepseek_key
OPENAI_BASE_URL=https://api.deepseek.com/v1
OPENAI_MODEL=deepseek-chat
```

### Q: 运行报错 "ModuleNotFoundError"？

确保虚拟环境已激活并且依赖已安装：
```bash
pip install -r requirements.txt
```

### Q: 如何自定义 Prompt？

每个核心模块（如 `log_analyzer.py`）内部都有 Prompt 模板，直接修改对应模块的 `prompt_template` 即可。

## 许可证

MIT License
