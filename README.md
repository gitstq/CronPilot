<div align="center">

# 🚀 CronPilot

**轻量级 AI 驱动 Cron 任务智能调度引擎**
**Lightweight AI-Powered Cron Job Intelligent Scheduling Engine**
**軽量 AI 搭載 Cron ジョブ インテリジェントスケジューリングエンジン**

[![Version](https://img.shields.io/badge/version-v1.0.0-blue.svg)](https://github.com/gitstq/CronPilot/releases)
[![Python](https://img.shields.io/badge/Python-3.9+-green.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Platform](https://img.shields.io/badge/platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey.svg)]()

[**简体中文**](#简体中文) | [**English**](#english) | [**日本語**](#日本語)

</div>

---

## 简体中文

### 📖 项目介绍

> 💡 **一句话概括**：用自然语言创建定时任务，让 Cron 表达式不再难写。

**CronPilot** 是一个零外部依赖的轻量级 Cron 任务调度引擎，内置离线 AI 规则引擎，支持用自然语言描述定时任务并自动生成 Cron 表达式。无需调用任何外部 API，无需安装数据库，开箱即用。

无论你是运维工程师、后端开发者还是 DevOps 从业者，CronPilot 都能帮你告别"背诵 Cron 语法"的痛苦，用最直觉的方式管理定时任务。

### ✨ 核心特性

| # | 特性 | 说明 |
|---|------|------|
| 🤖 | **AI 自然语言转 Cron** | 用自然语言描述定时任务，离线规则引擎自动生成 Cron 表达式，无需 API 调用 |
| 📊 | **TUI 可视化仪表盘** | 终端内实时查看任务状态、执行历史、成功率统计，一目了然 |
| 🔔 | **多通道通知** | 支持 Webhook / 终端通知，任务失败即时告警，不遗漏任何异常 |
| 💾 | **轻量级持久化** | SQLite 本地存储，零外部依赖，数据完全掌控在你手中 |
| 🛡️ | **内置沙箱执行** | 安全执行 Shell 命令，支持超时控制和输出捕获，杜绝恶意命令 |
| 🔗 | **任务依赖编排** | 支持任务链式执行和条件触发，构建复杂工作流 |
| ✅ | **Cron 表达式验证与解释** | 验证表达式有效性，生成人类可读的解释，再也不用猜含义 |
| 📦 | **任务导入导出** | 支持 JSON / YAML 格式导入导出，方便迁移和备份 |
| 📈 | **执行历史追踪** | 完整的执行记录和统计分析，任务运行状况尽在掌握 |
| 🌍 | **跨平台兼容** | Linux / macOS / Windows 全平台支持，一处编写到处运行 |

### 🚀 快速开始

**方式一：一键启动（推荐）**

```bash
git clone https://github.com/gitstq/CronPilot.git
cd CronPilot
chmod +x start.sh
./start.sh run
```

**方式二：直接运行**

```bash
git clone https://github.com/gitstq/CronPilot.git
cd CronPilot
PYTHONPATH=src python3 cronpilot.py run
```

> ⚠️ **环境要求**：仅需 Python 3.9+，无需安装任何第三方依赖。

### 📖 详细使用指南

#### 🤖 AI 创建任务

用自然语言描述你的定时需求，CronPilot 自动生成 Cron 表达式：

```bash
# 每30分钟执行一次
cronpilot ai 'every 30 minutes' -c 'echo hello'

# 每天早上9点执行
cronpilot ai 'every day at 9am' -c 'python /opt/scripts/daily_report.py' --name '日报生成'

# 每周一到周五下午6点执行
cronpilot ai 'every weekday at 6pm' -c '/opt/scripts/backup.sh' --name '工作日备份'
```

#### ➕ 添加任务

手动指定 Cron 表达式添加任务：

```bash
# 每5分钟执行一次
cronpilot add '*/5 * * * *' 'python script.py' --name 'My Task'

# 指定工作目录和环境变量
cronpilot add '0 9 * * 1-5' 'python report.py' --name '周报任务' --workdir '/opt/app'
```

#### 📋 任务管理

```bash
# 列出所有任务
cronpilot list

# 测试运行指定任务
cronpilot test <id>

# 查看执行历史
cronpilot history

# 查看统计信息
cronpilot stats
```

#### ✅ 表达式验证与解释

不确定 Cron 表达式是否正确？让 CronPilot 帮你检查：

```bash
# 验证表达式有效性
cronpilot validate '0 9 * * 1-5'

# 解释表达式的含义
cronpilot explain '*/15 9-17 * * MON-FRI'
# 输出：每隔15分钟，在 9:00 到 17:00 之间，周一到周五执行
```

#### 📦 导入导出

```bash
# 导出所有任务为 JSON
cronpilot export --format json -o tasks.json

# 导出为 YAML
cronpilot export --format yaml -o tasks.yaml

# 从文件导入任务
cronpilot import tasks.json
```

#### 🚀 启动仪表盘

```bash
# 启动 TUI 仪表盘和调度器
cronpilot run
```

### 🧠 设计思路与迭代规划

**设计哲学**：

- 🎯 **零依赖原则**：不依赖任何第三方库，标准库即全部武器
- 🔒 **安全至上**：沙箱执行、超时控制，确保每条命令都在可控范围内
- 🧩 **离线优先**：AI 规则引擎完全离线运行，无需网络连接和 API 密钥
- 📐 **简洁即美**：代码结构清晰，模块职责单一，易于理解和扩展

**迭代规划**：

| 阶段 | 内容 | 状态 |
|------|------|------|
| v1.0 | 核心调度引擎 + TUI 仪表盘 + AI 自然语言转换 | ✅ 已完成 |
| v1.1 | Webhook 通知增强 + 邮件通知支持 | 🔜 规划中 |
| v1.2 | Web 管理界面 + RESTful API | 📋 计划中 |
| v2.0 | 分布式调度 + 任务队列 + 高可用 | 🗺️ 路线图中 |

### 📦 打包与部署指南

**使用 PyInstaller 打包为可执行文件**：

```bash
# 安装 PyInstaller（仅打包时需要）
pip install pyinstaller

# 打包为单文件可执行程序
pyinstaller --onefile --name cronpilot cronpilot.py

# 打包完成后，可执行文件位于 dist/ 目录
./dist/cronpilot run
```

**使用 pip 安装（未来支持）**：

```bash
pip install cronpilot
cronpilot run
```

**Docker 部署**：

```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY . .
RUN chmod +x start.sh
CMD ["./start.sh", "run"]
```

```bash
docker build -t cronpilot .
docker run -d --name cronpilot cronpilot
```

### 🤝 贡献指南

我们欢迎并感谢每一位贡献者！参与贡献非常简单：

1. 🍴 **Fork** 本仓库
2. 🌿 **创建特性分支**：`git checkout -b feature/amazing-feature`
3. 💾 **提交更改**：`git commit -m 'Add some amazing feature'`
4. 📤 **推送到分支**：`git push origin feature/amazing-feature`
5. 🎉 **提交 Pull Request**

**贡献规范**：

- 📝 代码风格遵循 PEP 8
- 🧪 新功能请附带测试用例
- 📖 重要变更请更新文档
- 💬 提交前请在 Issue 中讨论重大改动

### 📄 开源协议

本项目基于 [MIT License](https://opensource.org/licenses/MIT) 开源。

```
MIT License

Copyright (c) 2024 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

## English

### 📖 About

> 💡 **In a nutshell**: Create scheduled tasks using natural language -- never memorize Cron syntax again.

**CronPilot** is a zero-dependency, lightweight Cron job scheduling engine with a built-in offline AI rule engine. Describe your scheduling needs in plain English (or Chinese, or Japanese), and CronPilot automatically generates the correct Cron expression for you. No external API calls, no database installation -- just run it.

Whether you're a DevOps engineer, a backend developer, or a sysadmin, CronPilot helps you say goodbye to the pain of "remembering Cron syntax" and manage scheduled tasks the intuitive way.

### ✨ Core Features

| # | Feature | Description |
|---|---------|-------------|
| 🤖 | **AI Natural Language to Cron** | Describe tasks in natural language; the offline rule engine generates Cron expressions automatically -- no API needed |
| 📊 | **TUI Visual Dashboard** | Real-time task status, execution history, and success rate statistics right in your terminal |
| 🔔 | **Multi-Channel Notifications** | Webhook and terminal notifications for instant failure alerts so you never miss an anomaly |
| 💾 | **Lightweight Persistence** | SQLite local storage with zero external dependencies -- your data stays under your control |
| 🛡️ | **Built-in Sandbox Execution** | Safely execute Shell commands with timeout control and output capture |
| 🔗 | **Task Dependency Orchestration** | Chain tasks together with conditional triggers to build complex workflows |
| ✅ | **Cron Expression Validation & Explanation** | Validate expressions and generate human-readable explanations -- no more guessing |
| 📦 | **Task Import/Export** | JSON/YAML format support for easy migration and backup |
| 📈 | **Execution History Tracking** | Complete execution logs and statistical analysis at your fingertips |
| 🌍 | **Cross-Platform Compatibility** | Full support for Linux, macOS, and Windows -- write once, run anywhere |

### 🚀 Quick Start

**Option 1: One-Click Launch (Recommended)**

```bash
git clone https://github.com/gitstq/CronPilot.git
cd CronPilot
chmod +x start.sh
./start.sh run
```

**Option 2: Direct Execution**

```bash
git clone https://github.com/gitstq/CronPilot.git
cd CronPilot
PYTHONPATH=src python3 cronpilot.py run
```

> ⚠️ **Requirements**: Only Python 3.9+ is needed. No third-party dependencies required.

### 📖 Detailed Usage Guide

#### 🤖 AI Task Creation

Describe your scheduling needs in natural language and let CronPilot generate the Cron expression:

```bash
# Run every 30 minutes
cronpilot ai 'every 30 minutes' -c 'echo hello'

# Run every day at 9 AM
cronpilot ai 'every day at 9am' -c 'python /opt/scripts/daily_report.py' --name 'Daily Report'

# Run every weekday at 6 PM
cronpilot ai 'every weekday at 6pm' -c '/opt/scripts/backup.sh' --name 'Weekday Backup'
```

#### ➕ Adding Tasks

Manually specify a Cron expression to add a task:

```bash
# Run every 5 minutes
cronpilot add '*/5 * * * *' 'python script.py' --name 'My Task'

# Specify working directory
cronpilot add '0 9 * * 1-5' 'python report.py' --name 'Weekly Report' --workdir '/opt/app'
```

#### 📋 Task Management

```bash
# List all tasks
cronpilot list

# Test-run a specific task
cronpilot test <id>

# View execution history
cronpilot history

# View statistics
cronpilot stats
```

#### ✅ Expression Validation & Explanation

Not sure if your Cron expression is correct? Let CronPilot check it for you:

```bash
# Validate expression
cronpilot validate '0 9 * * 1-5'

# Explain what the expression means
cronpilot explain '*/15 9-17 * * MON-FRI'
# Output: Every 15 minutes, between 9:00 and 17:00, Monday through Friday
```

#### 📦 Import & Export

```bash
# Export all tasks as JSON
cronpilot export --format json -o tasks.json

# Export as YAML
cronpilot export --format yaml -o tasks.yaml

# Import tasks from a file
cronpilot import tasks.json
```

#### 🚀 Launch Dashboard

```bash
# Start the TUI dashboard and scheduler
cronpilot run
```

### 🧠 Design Philosophy & Roadmap

**Design Principles**:

- 🎯 **Zero Dependencies**: No third-party libraries -- the standard library is all we need
- 🔒 **Security First**: Sandbox execution and timeout control ensure every command runs in a safe environment
- 🧩 **Offline First**: The AI rule engine works completely offline -- no network connection or API keys required
- 📐 **Simplicity is Beauty**: Clean code structure, single-responsibility modules, easy to understand and extend

**Roadmap**:

| Phase | Content | Status |
|-------|---------|--------|
| v1.0 | Core scheduler + TUI dashboard + AI natural language conversion | ✅ Done |
| v1.1 | Enhanced Webhook notifications + Email notification support | 🔜 Planned |
| v1.2 | Web management UI + RESTful API | 📋 Planned |
| v2.0 | Distributed scheduling + Task queues + High availability | 🗺️ Roadmap |

### 📦 Packaging & Deployment Guide

**Package as a Standalone Executable with PyInstaller**:

```bash
# Install PyInstaller (only needed for packaging)
pip install pyinstaller

# Build a single-file executable
pyinstaller --onefile --name cronpilot cronpilot.py

# The executable will be in the dist/ directory
./dist/cronpilot run
```

**Install via pip (coming soon)**:

```bash
pip install cronpilot
cronpilot run
```

**Docker Deployment**:

```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY . .
RUN chmod +x start.sh
CMD ["./start.sh", "run"]
```

```bash
docker build -t cronpilot .
docker run -d --name cronpilot cronpilot
```

### 🤝 Contributing

We welcome and appreciate every contributor! Getting involved is easy:

1. 🍴 **Fork** this repository
2. 🌿 **Create a feature branch**: `git checkout -b feature/amazing-feature`
3. 💾 **Commit your changes**: `git commit -m 'Add some amazing feature'`
4. 📤 **Push to the branch**: `git push origin feature/amazing-feature`
5. 🎉 **Open a Pull Request**

**Contribution Guidelines**:

- 📝 Follow PEP 8 code style
- 🧪 Include test cases for new features
- 📖 Update documentation for significant changes
- 💬 Discuss major changes in an Issue before submitting

### 📄 License

This project is licensed under the [MIT License](https://opensource.org/licenses/MIT).

```
MIT License

Copyright (c) 2024 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

## 日本語

### 📖 プロジェクト概要

> 💡 **一言でいうと**：自然言語でスケジュールタスクを作成。Cron 式を暗記する必要はもうありません。

**CronPilot** は、外部依存ゼロの軽量 Cron ジョブスケジューリングエンジンです。オフライン AI ルールエンジンを内蔵しており、自然言語でスケジュール要件を記述するだけで、自動的に正しい Cron 式を生成します。外部 API 呼び出しは不要、データベースのインストールも不要。すぐに使い始められます。

DevOps エンジニア、バックエンド開発者、システム管理者の皆さん、CronPilot が「Cron 構文を暗記する」という苦痛から解放し、最も直感的な方法でスケジュールタスクを管理するお手伝いをします。

### ✨ 主な機能

| # | 機能 | 説明 |
|---|------|------|
| 🤖 | **AI 自然言語→Cron 変換** | 自然言語でタスクを記述。オフラインルールエンジンが自動的に Cron 式を生成。API 不要 |
| 📊 | **TUI ビジュアルダッシュボード** | ターミナル上でタスクステータス・実行履歴・成功率統計をリアルタイム確認 |
| 🔔 | **マルチチャンネル通知** | Webhook / ターミナル通知に対応。タスク失敗時に即座にアラート |
| 💾 | **軽量データ永続化** | SQLite ローカルストレージ。外部依存ゼロでデータは完全にあなたの管理下に |
| 🛡️ | **内蔵サンドボックス実行** | Shell コマンドを安全に実行。タイムアウト制御と出力キャプチャに対応 |
| 🔗 | **タスク依存オーケストレーション** | タスクのチェーン実行と条件トリガーに対応。複雑なワークフローを構築可能 |
| ✅ | **Cron 式の検証と解説** | 式の有効性を検証し、人間が読める説明を生成。もう意味を推測する必要はありません |
| 📦 | **タスクのインポート/エクスポート** | JSON / YAML 形式に対応。移行やバックアップが簡単 |
| 📈 | **実行履歴の追跡** | 完全な実行ログと統計分析で、タスクの稼働状況を把握 |
| 🌍 | **クロスプラットフォーム対応** | Linux / macOS / Windows 全プラットフォーム対応。一度書いてどこでも動く |

### 🚀 クイックスタート

**方法 1：ワンクリック起動（推奨）**

```bash
git clone https://github.com/gitstq/CronPilot.git
cd CronPilot
chmod +x start.sh
./start.sh run
```

**方法 2：直接実行**

```bash
git clone https://github.com/gitstq/CronPilot.git
cd CronPilot
PYTHONPATH=src python3 cronpilot.py run
```

> ⚠️ **動作要件**：Python 3.9+ のみ。サードパーティ製依存ライブラリは不要です。

### 📖 詳細な使い方

#### 🤖 AI でタスクを作成

自然言語でスケジュール要件を記述するだけで、CronPilot が Cron 式を自動生成します：

```bash
# 30分ごとに実行
cronpilot ai 'every 30 minutes' -c 'echo hello'

# 毎日午前9時に実行
cronpilot ai 'every day at 9am' -c 'python /opt/scripts/daily_report.py' --name '日次レポート'

# 平日の午後6時に実行
cronpilot ai 'every weekday at 6pm' -c '/opt/scripts/backup.sh' --name '平日バックアップ'
```

#### ➕ タスクの追加

Cron 式を手動で指定してタスクを追加：

```bash
# 5分ごとに実行
cronpilot add '*/5 * * * *' 'python script.py' --name 'My Task'

# 作業ディレクトリを指定
cronpilot add '0 9 * * 1-5' 'python report.py' --name '週次レポート' --workdir '/opt/app'
```

#### 📋 タスク管理

```bash
# すべてのタスクを一覧表示
cronpilot list

# 指定したタスクをテスト実行
cronpilot test <id>

# 実行履歴を表示
cronpilot history

# 統計情報を表示
cronpilot stats
```

#### ✅ 式の検証と解説

Cron 式が正しいか不安？ CronPilot に確認させましょう：

```bash
# 式の有効性を検証
cronpilot validate '0 9 * * 1-5'

# 式の意味を解説
cronpilot explain '*/15 9-17 * * MON-FRI'
# 出力：15分ごと、9:00〜17:00の間、月曜〜金曜に実行
```

#### 📦 インポートとエクスポート

```bash
# すべてのタスクを JSON にエクスポート
cronpilot export --format json -o tasks.json

# YAML にエクスポート
cronpilot export --format yaml -o tasks.yaml

# ファイルからタスクをインポート
cronpilot import tasks.json
```

#### 🚀 ダッシュボードの起動

```bash
# TUI ダッシュボードとスケジューラを起動
cronpilot run
```

### 🧠 設計思想とロードマップ

**設計原則**：

- 🎯 **ゼロ依存**：サードパーティ製ライブラリは一切不要。標準ライブラリだけで完結
- 🔒 **セキュリティ第一**：サンドボックス実行とタイムアウト制御で、すべてのコマンドを安全な環境で実行
- 🧩 **オフラインファースト**：AI ルールエンジンは完全にオフラインで動作。ネットワーク接続や API キーは不要
- 📐 **シンプルは美**：クリーンなコード構造、単一責任のモジュール設計。理解と拡張が容易

**ロードマップ**：

| フェーズ | 内容 | ステータス |
|----------|------|-----------|
| v1.0 | コアスケジューラ + TUI ダッシュボード + AI 自然言語変換 | ✅ 完了 |
| v1.1 | Webhook 通知の強化 + メール通知サポート | 🔜 計画中 |
| v1.2 | Web 管理画面 + RESTful API | 📋 計画中 |
| v2.0 | 分散スケジューリング + タスクキュー + 高可用性 | 🗺️ ロードマップ |

### 📦 パッケージングとデプロイメントガイド

**PyInstaller でスタンドアロン実行ファイルにパッケージング**：

```bash
# PyInstaller をインストール（パッケージング時にのみ必要）
pip install pyinstaller

# シングルファイル実行可能プログラムをビルド
pyinstaller --onefile --name cronpilot cronpilot.py

# ビルド後、実行ファイルは dist/ ディレクトリに配置されます
./dist/cronpilot run
```

**pip でインストール（今後対応予定）**：

```bash
pip install cronpilot
cronpilot run
```

**Docker デプロイ**：

```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY . .
RUN chmod +x start.sh
CMD ["./start.sh", "run"]
```

```bash
docker build -t cronpilot .
docker run -d --name cronpilot cronpilot
```

### 🤝 コントリビューションガイド

すべてのコントリビューターを歓迎します！参加は簡単です：

1. 🍴 このリポジトリを **Fork** する
2. 🌿 **フィーチャーブランチを作成**：`git checkout -b feature/amazing-feature`
3. 💾 **変更をコミット**：`git commit -m 'Add some amazing feature'`
4. 📤 **ブランチにプッシュ**：`git push origin feature/amazing-feature`
5. 🎉 **Pull Request を作成**

**コントリビューションガイドライン**：

- 📝 PEP 8 コードスタイルに従うこと
- 🧪 新機能にはテストケースを含めること
- 📖 重要な変更はドキュメントを更新すること
- 💬 大きな変更は PR 前に Issue で議論すること

### 📄 ライセンス

このプロジェクトは [MIT License](https://opensource.org/licenses/MIT) の下で公開されています。

```
MIT License

Copyright (c) 2024 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

<div align="center">

**Made with ❤️ by [gitstq](https://github.com/gitstq)**

⭐ このプロジェクトを気に入ったら、ぜひ Star をお願いします！ / If you like this project, please give it a star! / 如果你觉得这个项目不错，请给个 Star 吧！

</div>
