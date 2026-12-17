# 日语单词卡片

[![CI](https://github.com/neweili/japanese-word-card/actions/workflows/ci.yml/badge.svg)](https://github.com/neweili/japanese-word-card/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/neweili/japanese-word-card)](https://github.com/neweili/japanese-word-card/releases/latest)

一个极简的 Windows 桌面日语单词卡片。卡片像桌宠一样悬浮在其他窗口上方，背景与文字使用独立透明度，只显示你希望看到的内容。

## 下载与运行

前往 [Releases](https://github.com/neweili/japanese-word-card/releases/latest) 下载 `JapaneseWordCard.exe`，双击即可运行。程序无需安装 Python，也不会联网或收集数据。

> Windows 可能会提示该程序来自未知发布者，因为当前构建没有购买代码签名证书。你可以下载源码后自行运行或构建。

## 功能

- 卡片背景与文字分别设置不透明度，背景最低可设为 0%
- 文字颜色可自由选择，文字不透明度可单独调整
- 拖动文字移动卡片，拖动右下角小三角调整大小
- 左键单击或滚动滚轮切换下一个单词
- 双击显示或隐藏罗马音，换词后自动恢复隐藏
- 可设置换词间隔、字号、假名、例句和暂停换词
- 右键或点击右上角 `···` 打开菜单和设置
- 内置 6610 条 N5–N2 日语词汇与中文释义

## 使用方式

| 操作 | 效果 |
| --- | --- |
| 拖动文字 | 移动卡片 |
| 拖动右下角小三角 | 调整卡片大小 |
| 左键单击 / 滚轮 | 下一个单词 |
| 双击 | 显示 / 隐藏罗马音 |
| 点击 `···` 或右键 | 打开设置或菜单 |

设置和卡片位置会自动保存到可执行文件同目录的 `settings.json`。

## 词库

| 等级 | 条目 |
| --- | ---: |
| N5 | 807 |
| N4 | 757 |
| N3 | 1818 |
| N2 | 3214 |
| 原词库补充 | 14 |
| **合计** | **6610** |

词库文件为 [words.csv](words.csv)，字段如下：

| 字段 | 内容 |
| --- | --- |
| japanese | 日语单词 |
| reading | 假名读音 |
| meaning | 中文释义 |
| example | 日语例句 |
| example_cn | 例句中文翻译 |
| level | JLPT 等级或空白的补充词 |

可以直接用 Excel 或其他文本编辑器修改 `words.csv`，保存为 UTF-8 CSV 后重启程序生效。

JLPT 官方自 2010 年起没有公布统一的词汇表，因此等级划分来自公开真题词表，属于常用参考分类。数据来源和许可见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

## 从源码运行

需要 Python 3.12 或更新版本，运行时只依赖标准库 Tkinter：

```powershell
python japanese_word_card.py
```

## 构建 Windows 单文件程序

```powershell
python -m pip install -r requirements-build.txt
.\build.ps1
```

生成文件位于 `dist\JapaneseWordCard.exe`。推送形如 `v1.0.0` 的 Git 标签后，GitHub Actions 会自动构建并发布 Release。

## 测试

```powershell
python -m unittest discover -s tests -v
```

## 项目结构

```text
japanese_word_card.py    桌面卡片主程序
words.csv                JLPT N5–N2 词库
import_jlpt_vocab.py     词库整理与导入脚本
tests/                   词库和罗马音测试
build.ps1                Windows 打包脚本
启动.bat                 本地启动脚本
```

## 许可

- 本项目代码采用 [MIT License](LICENSE)。
- `words.csv` 中包含基于公开词表转换的数据，适用 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) 非商业许可，详见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
- 内含词库的预编译程序仅用于非商业用途；MIT 许可不改变第三方词库数据的许可条件。
