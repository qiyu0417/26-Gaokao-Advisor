# 河南高考志愿助手 🎓

面向 **2026 年河南省高考考生** 的志愿填报桌面应用。结合院校录取数据与张雪峰式决策咨询逻辑，帮助考生科学填报志愿。

## 功能

| 模块 | 说明 |
|------|------|
| 📊 分数线查询 | 输入分数，查询 2023-2025 年河南一分一段表、位次换算、等效分 |
| 🎯 志愿推荐 | 基于位次匹配，输出**冲/稳/保**三梯度院校+专业推荐，含学历绑定分析 |
| 🤖 AI 咨询 | 内置张雪峰认知模型（5 大心智模型 + 8 条决策启发式），本地规则引擎，完全离线 |
| 🏫 院校浏览 | 按层次/科类筛选院校，查看 2025 年真实录取分数和位次 |
| 📋 志愿导出 | 一键导出 Excel 志愿表，带冲稳保分层样式 |

## 🚀 快速使用

下载 `dist/河南高考志愿助手.exe`（约 67MB），双击运行。无需安装 Python 或其他依赖，完全离线可用。

## 📊 数据来源

- 2023-2025 年河南省一分一段表（河南省教育考试院）
- 2025 年河南省本科批院校投档分数线（官方公布数据）
- 院校专业库 + 学历绑定指数（教育部阳光高考平台 + 自主整理）

## 🏗 开发

### 技术栈

- **GUI**: PySide6（Qt for Python）
- **数据库**: SQLite（本地存储，零配置）
- **打包**: PyInstaller → 单文件 .exe
- **数据**: 2023-2025 河南省高考真实数据

### 本地运行

```bash
pip install -r requirements.txt
python main.py
```

### 打包

```bash
python build.py
# 输出: dist/河南高考志愿助手.exe
```

## 📁 项目结构

```
├── main.py                  # 应用入口
├── build.py                 # PyInstaller 打包脚本
├── requirements.txt
├── app/
│   ├── ui/                  # GUI 层
│   │   ├── main_window.py   # 主窗口（侧边导航）
│   │   └── pages/           # 5 个功能页面
│   ├── services/            # 业务逻辑层
│   │   ├── score_service.py       # 位次换算
│   │   ├── recommend_engine.py    # 冲稳保推荐
│   │   ├── advisor_engine.py      # 张雪峰规则引擎
│   │   └── export_service.py      # Excel 导出
│   └── data/                # 数据层
│       ├── database.py      # SQLite
│       ├── models.py        # 数据模型
│       └── loader.py        # 数据导入
├── data/
│   ├── schools.db           # 院校专业数据库
│   └── rules/               # 张雪峰规则
│       ├── mental_models.json
│       ├── heuristics.json
│       └── golden_quotes.json
└── seed_all_data.py         # 数据导入脚本
```

## ⚙️ 张雪峰认知引擎

基于 [zhangxuefeng-skill](https://github.com/alchaincyf/zhangxuefeng-skill) 的思想框架，实现为纯本地规则引擎：

**5 大心智模型**: 社会筛子论、选择＞努力、就业倒推法、阶层现实主义、争议即传播

**8 条决策启发式**: 灵魂追问法、中位数原则、不可替代性检验、500 强测试、家庭背景分流、城市优先原则、10 年后压迫测试、认态度不认事实

## 📝 学历绑定指数

系统为每个专业标注了"学历绑定指数"（1-10 分）：

| 分值 | 含义 | 示例专业 |
|------|------|---------|
| 1-3 | 低绑定：任何学历都可就业 | 市场营销、电子商务 |
| 4-6 | 中绑定：本科有优势 | 会计、土木工程 |
| 7-8 | 高绑定：需名校背景 | 法学、金融学 |
| 9-10 | 极高绑定：建议 985/211 或极度热爱 | 计算机、临床医学 |

## 🔒 隐私

所有数据存储在本地，无需联网，不收集任何用户信息。

## 📄 License

MIT

## 🙏 参考

- [gaokao-zhiyuan](https://github.com/Jsoneft/gaokao-zhiyuan) — 高考志愿填报辅助系统
- [zhangxuefeng-skill](https://github.com/alchaincyf/zhangxuefeng-skill) — 张雪峰认知操作系统
