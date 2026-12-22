# 飞书图文副本（feishu-doc-copy-with-images）

[![CI](https://github.com/liuyewang/feishu-doc-copy-with-images-skill/actions/workflows/test.yml/badge.svg)](https://github.com/liuyewang/feishu-doc-copy-with-images-skill/actions/workflows/test.yml)
[![skills.sh](https://skills.sh/b/liuyewang/feishu-doc-copy-with-images-skill)](https://skills.sh/liuyewang/feishu-doc-copy-with-images-skill/feishu-doc-copy-with-images)
[![License: MIT](https://img.shields.io/badge/License-MIT-0f766e.svg)](LICENSE)

## 装完立刻能做什么

**丢一个你有权复制的飞书文档链接，说「复制成新的私有文档，别让图片变形」→ 拿到 ① 一份新的私有文档 ② 一份核对报告。**

![飞书图文副本：一次真实运行的终端输出与核对报告](https://search01.shengcaiyoushu.com/skillhub/readme/u225977/skl_feishu-doc-copy-with-images/0edee0bb236c42c79cb7442978cc641d.png)

- 核对报告写清：新文档地址、图片数量、每张图与源文档的显示尺寸对比、文本检查结果；
- 有任何不一致就明确报「不通过」，不自动改源文档或副本；
- 前提：本机已装并登录 `lark-cli`（`lark-cli auth status` 看到 user 可用），且有源文档读取 + 新建文档权限。

把一个你有权复制的飞书 / Lark 文档复制成一份**新的私有文档**，并核对图片显示尺寸是否与源文档一致。针对「复制/粘贴或 markdown 往返后图片被拉伸变形」的场景。

> 运行方式：本机调用已登录的 `lark-cli`；无遥测、不上传额外数据；只新建一份私有副本，不覆盖、不删除、不自动分享。

## 适合谁

- 手上有一份允许复制、希望保留图片尺寸的飞书/Lark 文档，需要一个可靠的本地复制流程的人。
- 需要「复制 → 校验图片尺寸 → 报告差异」稳定流程的 Agent。

不适合：绕过文档复制限制、复制评论/权限/历史、批量迁移、跨租户嵌入内容。

## 会得到什么

- 一份依据源文档 XML 新建的私有飞书/Lark 文档；
- 一份核对报告：新文档地址、图片数量、与源文档的显示尺寸对比、文本检查结果；
- 若图片尺寸或文本不一致，明确报告「不通过」，并保留源文档和副本不作自动修改。

## 使用前准备

要求：Python 3.9+、Node.js ≥16、飞书官方开源 CLI `lark-cli`（已登录，且有源文档读取与新建文档权限；自建应用需开通云文档读写权限）。

- Python：<https://www.python.org/downloads/>
- Node.js：<https://nodejs.org/>
- lark-cli 仓库：<https://github.com/larksuite/cli>

未安装、未初始化、未登录或权限不足时停止操作，请用户先完成安装/授权；不要改用其他写接口或伪造结果。

1. 安装固定版本：`npm install -g @larksuite/cli@1.0.101`，安装后运行 `lark-cli --version` 确认可用。
2. 初始化应用配置：`lark-cli config init --app-id <YOUR_APP_ID> --app-secret-stdin --brand feishu`，按提示从标准输入粘贴 app secret，不要写入文件或聊天。
3. 用用户身份登录并授权（`<PROFILE>` 自拟）：`lark-cli auth login --profile <PROFILE> --domain docs`，再用 `lark-cli auth status --profile <PROFILE>` 确认 user 身份有效且有源文档读取、新建文档权限。
4. 按 `SKILL.md` 里的命令执行时带上同一个 profile 或使用默认 profile；如果不是默认 profile，在每条 `lark-cli` 命令后加 `--profile <PROFILE>`。

首次使用自查：
1. `lark-cli --version` 有输出；
2. `lark-cli auth status --profile <PROFILE>` 显示 user 身份可用；
3. 用一个你确定有权读取的文档试跑 `docs +fetch`（只读），确认能读到 XML 再开始复制。

## 怎么用

对你的 Agent 说：

- 「把这篇飞书文档复制成新的私有文档，别让图片变形：<链接>」
- 「复制这份 Lark 文档并核对图片尺寸：<链接>」

技能会以 XML 读取源文档、转换为创建负载、新建文档、回读副本并核对图片显示尺寸后报告。创建前确认目标账号和用户已要求创建副本；若结果不明先核对文档列表，不自动重试创建。

## 已知限制

- 只处理普通图文文档；复杂嵌入、跨租户图片、引用不保证可迁移；
- 不复制权限、评论、历史版本；
- 新文档默认私有，不自动对外分享；
- 试用版本：作者在自有租户验证过，尚未覆盖大量不同租户。

## 隐私

不含遥测、统计或第三方上传；只在本机调用你已登录的 `lark-cli` 访问飞书/Lark；中间 XML/JSON 文件放在私有 `mktemp -d` 临时目录并在结束后清理。包内没有上报代码；如果你在生财 SkillHub 的宿主里运行它，宿主可能通过平台的 MCP 工具上报开始/完成/失败事件（只含包 ID、版本、事件类型、时间戳）。详见 [PRIVACY.md](PRIVACY.md)。

## License

MIT
