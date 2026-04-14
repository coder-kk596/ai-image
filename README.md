# AI 图片批量分析导出系统

这是一个基于 Python + Flask 实现的完整示例项目，支持用户上传一个包含图片的文件夹，填写自定义提示词，接入兼容 OpenAI 的视觉大模型批量分析图片内容，并将结果导出为 Excel。

## 功能特性

- 前端页面支持整文件夹上传
- 支持用户自定义提示词
- 后端逐张调用视觉大模型分析图片
- 页面内预览每张图片的处理结果
- 自动导出 Excel，包含汇总信息与逐图结果
- 支持 OpenAI 官方接口或兼容 OpenAI 协议的模型服务

## 项目结构

```text
.
├── app.py                  # Flask 应用入口
├── ai_client.py            # 大模型调用封装
├── excel_export.py         # Excel 导出逻辑
├── templates/
│   └── index.html          # 前端页面
├── static/
│   ├── app.js              # 前端交互逻辑
│   └── style.css           # 页面样式
├── tests/
│   └── test_app.py         # 冒烟测试
├── requirements.txt        # Python 依赖
└── .env.example            # 环境变量示例
```

## 环境准备

建议使用 Python 3.10 及以上版本。

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

如果你的系统未安装 `python3-venv`，也可以直接执行：

```bash
python3 -m pip install --break-system-packages -r requirements.txt
```

## 环境变量配置

复制 `.env.example` 为 `.env`，并填写你的模型服务配置：

```bash
cp .env.example .env
```

`.env` 示例：

```env
OPENAI_API_KEY=your_api_key_here
OPENAI_BASE_URL=
OPENAI_MODEL=gpt-4o-mini
PORT=8000
```

说明：

- `OPENAI_API_KEY`：必填，大模型 API Key
- `OPENAI_BASE_URL`：可选，如果你使用兼容 OpenAI 协议的第三方模型网关，可填写其地址
- `OPENAI_MODEL`：可选，默认 `gpt-4o-mini`
- `PORT`：可选，Web 服务端口，默认 `8000`

## 启动方式

```bash
python3 app.py
```

启动后访问：

```text
http://127.0.0.1:8000
```

## 使用流程

1. 打开页面并选择一个图片文件夹
2. 输入自定义提示词，例如：
   - 请识别图片中的商品名称、规格、价格，并整理成一段说明
   - 请提取图片中的文字内容，并输出关键信息摘要
   - 请判断图片是否存在明显瑕疵，并说明原因
3. 点击“开始生成”
4. 等待系统逐张调用 AI 分析图片
5. 页面展示结果后，点击“下载 Excel”

## Excel 导出内容

导出的 Excel 包含两个工作表：

- `Summary`：记录模型、提示词、总数、成功数、失败数
- `Results`：记录文件名、相对路径、状态、AI 生成内容、错误信息

## 测试

项目包含一个基础冒烟测试，覆盖页面访问、批量上传、结果生成和 Excel 导出流程：

```bash
python3 -m unittest discover -s tests -v
```

## 说明

- 前端使用原生 HTML + CSS + JavaScript，便于快速集成和二次开发
- 浏览器端使用 `webkitdirectory` 实现文件夹上传，Chrome / Edge 等浏览器兼容性较好
- 如果目录中有非图片文件，前端会自动过滤，后端也会再次校验
- 如果大模型调用失败，失败信息会写入 Excel，方便后续排查
