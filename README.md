# PRD 实时展示页 · Live PRD Page

一个极简的「自建 Artifacts」脚手架:把一份 **PRD 文档**渲染成排版漂亮的网页,**每次改动都自动推上线**,团队 / 老板 / 客户打开链接就能看到最新版,不用来回发文件。

> 灵感来自 Anthropic「Claude Code Artifacts」。这里只取最核心的机制:**改文档 → 自动部署 → 别人刷新就看到新版**。砍掉了权限和真·实时,所以方案极简——一份 markdown + git push 触发 Vercel 自动部署就够。

## 在线 Demo

部署后把你的 Vercel 链接贴在这里 👉 `https://<your-app>.vercel.app`

当前案例:**「扫码点餐」功能 PRD** —— 标题 / 版本号 / 用户故事表格 / 验收清单,内容随 `prd.md` 自动更新,顶部显示「最后更新时间」。

## 它是怎么工作的

```
改 prd.md（写 PRD，纯 markdown）
        │
        ▼
generate.py  →  渲染成排版好的 index.html（顶部盖上更新时间）
        │
        ▼
deploy.sh    →  prd.md 有变化才 git commit + push（无变化跳过）
        │
        ▼
Vercel 检测到 push  →  自动重新部署（约 30~60s）
        │
        ▼
公网 URL 更新  →  别人刷新就看到最新版 PRD
```

配上 Claude Code 的 `Stop` hook,以上全程自动:每轮工作结束自动跑 `deploy.sh`,人不用手动 commit / push。

## 文件结构

| 文件 | 作用 |
|---|---|
| `prd.md` | **内容源**——用 markdown 写 PRD,改这里就改页面 |
| `generate.py` | 内置轻量 markdown 渲染器,把 `prd.md` 渲染成自包含的 `index.html`(内联 CSS,无依赖) |
| `index.html` | 展示页本体(由脚本生成,**不要手改**) |
| `deploy.sh` | 以 `prd.md` 为准判断变化:有改动才 `generate → commit → push`(防刷 Vercel) |
| `.claude/settings.json` | Claude Code `Stop` hook,每轮答完自动跑 `deploy.sh` |

## 支持的 markdown 语法

标题 `#`~`######`、**粗体**、*斜体*、`行内代码`、代码块、列表、有序列表、复选框 `- [ ]` / `- [x]`、表格、引用 `>`、分隔线 `---`、链接。足够写 PRD。

## 本机使用

```bash
# 1. 改内容
$EDITOR prd.md

# 2. 生成并(在 git 仓库里)自动提交
bash deploy.sh

# 3. 本地预览
open index.html      # macOS;Linux 用 xdg-open
```

页面每 30s 自动刷新(`<meta http-equiv="refresh">`),开着不用手动刷。

## 部署到 Vercel(公网可访问)

1. 把本仓库推到 GitHub
2. 打开 [vercel.com](https://vercel.com) → **Add New → Project** → 选这个仓库
3. Framework Preset 选 **Other**,其余留空,直接 **Deploy**(纯静态,无需 build)
4. 拿到 `https://<your-app>.vercel.app` —— 以后每次 `git push` 自动重新部署

> 也可换 Netlify / GitHub Pages,机制一样(连仓库 + push 自动部署)。

## 开启全自动(可选)

`.claude/settings.json` 里已配好 `Stop` hook。把其中的绝对路径改成你本机的仓库路径,**重启 Claude Code session** 后生效:每轮工作结束自动 `generate → commit → push`。

```json
{
  "hooks": {
    "Stop": [
      { "hooks": [ { "type": "command", "command": "bash /你的/绝对路径/deploy.sh" } ] }
    ]
  }
}
```

## ⚠️ 注意

- **公网全开**:免费版无私有,**绝不要把密钥 / 内部敏感信息写进 `prd.md` 或推上去**。
- **防刷部署**:`deploy.sh` 以 `prd.md` 为准判断变化,内容没改不会触发部署。
- **非实时**:部署有 30~60s 延迟,本方案已接受。
- Vercel 免费版有每日部署次数上限,勤更新时注意。

## 自定义

- 改 PRD 内容:编辑 `prd.md`
- 改样式 / 布局:编辑 `generate.py` 里的 `HTML` 模板字符串(CSS 都在这)
- 换内容类型:`prd.md` 换成任何 markdown 文档即可(周报、设计稿说明、变更日志……)
