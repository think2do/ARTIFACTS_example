# 项目 Brief：自建 Artifacts 式「成果实时展示页」脚手架

> 本文件是一次讨论的整理，用于在**新文件夹 / 新 session** 里冷启动开发。
> 读这份文档的人（或 AI）没有上下文，请直接以此为准。

---

## 1. 背景与目标

复刻 Anthropic「Claude Code Artifacts」(2026-06-18 上线) 的**核心机制**：
把开发/工作的**成果**渲染成一个网页，**每次有更新就自动推上线**，团队/老板/客户打开链接就能看到最新版。

不追求 100% 复刻官方，只要**最简、够用**的自建版。

### 官方 Artifacts 是什么（一句话）
> 把 AI/工程师的「工作成果」变成一个会自动更新、人人能看的实时网页。
> 成果包括四类：①任务进度 ②改动/PR 讲解 ③可点原型/软件 ④数据看板。

### 协作模型（重要认知，别搞错）
- Artifacts 是**「一人产出、多人只读观看」**，不是多人协同编辑。
- 真·协同编辑 PRD → Notion/飞书；真·代码协作 → Git/PR。
- Artifacts 坐在它们**下游的「成果层」**，负责把做出来的东西**实时广播**给人看。
- 想参与的人只能：①看 + 异步反馈 ②Remix 成自己的副本（fork），不能改你的源头。

---

## 2. 本项目的需求（已明确收窄）

| 需求 | 取舍 |
|---|---|
| 每次更新都能自动反映到页面上 | ✅ **核心，必须有** |
| 公网可访问、别人能看 | ✅ 要 |
| 权限 / 私有 / 密码保护 | ❌ **不需要**（公开即可） |
| 秒级真实时 | ❌ **不需要**（部署 30~60s 延迟可接受） |

> 因为砍掉了「权限」和「真实时」，方案大幅简化：**不需要 KV / serverless / 轮询**，
> 一个静态文件 + Vercel git 自动部署就够。

---

## 3. 架构（最简方案）

```
我(Claude Code)干完一轮活
        │  ← Stop hook 自动触发
        ▼
重新生成 HTML  →  git commit  →  git push
        │
        ▼
Vercel 检测到 push  →  自动重新部署(30~60s)
        │
        ▼
公网 URL 更新  →  别人刷新就看到最新版
```

**关键点**：用「git push 触发 Vercel 自动部署」作为更新通道；用「Stop hook」把这条链路**全自动化**，人不用手动 commit/push。

---

## 4. 组成部件（要做的东西）

| 文件 | 作用 |
|---|---|
| `index.html` | 展示页本体（成果渲染在这；可内联 CSS/JS，自包含） |
| `generate.(py/js)` | 生成脚本：把最新成果数据写进 `index.html` |
| `deploy.sh` | 部署脚本：跑 generate → `git add/commit/push`；**内容没变就跳过** |
| `.claude/settings.json` 的 `Stop` hook | 每次我回答结束自动跑 `deploy.sh` |
| Vercel 项目 | 连 git 仓库，开启 push 自动部署 |

### Stop hook 配置示例
```json
{
  "hooks": {
    "Stop": [
      { "hooks": [ { "type": "command", "command": "bash /绝对路径/deploy.sh" } ] }
    ]
  }
}
```
- `Stop` = 「我一轮回答结束时」触发，由 Claude Code 程序执行命令（不是 LLM）。
- 用 `update-config` skill 改 settings.json，比手改安全。

---

## 5. 落地步骤

1. 新建 git 仓库，放 `index.html` 模板
2. 仓库连 Vercel，开启 git 自动部署
3. 写 `generate` 脚本：把最新内容写进 `index.html`
4. 写 `deploy.sh`：generate → commit → push（加「无变化则跳过」判断）
5. 配 `Stop` hook 指向 `deploy.sh`
6. 本机先跑通（模拟「每次更新→自动 commit」），再连 Vercel 真部署

---

## 6. 坑 / 注意点 ⚠️

1. **Stop hook 触发很勤**：我**每一轮**回答结束都触发，哪怕只回「好的」。
   → `deploy.sh` 必须判断「内容有没有真变化，没变就不 push」，否则狂刷 Vercel 部署。
2. **防死循环**：Stop hook 能「拦住不让停」，本项目不需要，脚本正常 `exit 0`，别返回 block。
3. **Vercel 免费版有每日部署次数限制**：勤更新可能撞额度 → 攒几步再 push / 防抖。
4. **公网全开**：免费版无私有，**绝不要把密钥/.env/敏感信息生成进 HTML 或推上去**（最大的坑）。
5. **部署非实时**：30~60s 延迟，本项目已接受。

---

## 7. 已定 / 待定

### ✅ 已定：页面展示「开发进度 / 清单」
- 页面本体 = 一个**开发进度 / 任务清单**，随工作推进自动勾选、更新进度条。
- 形态参考第 8 节本机复现里的「发布检查清单」（`artifacts-clone/`），那就是这个场景的样子。
- `index.html` 模板 = 标题 + 进度百分比 + 进度条 + 可勾选条目列表。
- `generate` 脚本 = 把「当前各步骤的完成状态」渲染进 `index.html`。

### ⏳ 待定（开发时再定）
- [ ] **进度数据从哪来？**（决定 `generate` 怎么取数）
  - 选项：①手填一个 `tasks.json` ②读 git log / commit ③读测试结果 ④Claude 每轮工作后写入
- [ ] 部署目标确认是 Vercel（也可换 Netlify / GitHub Pages，机制一样）

---

## 8. 可复用的「先验」：本机已做的复现

之前在 `artifacts-clone/` 里做过一个本机复现，验证了「shell 轮询 + 沙箱 iframe 热更新」机制，可参考其思路（但本项目走的是更简单的「push→重部署」路线，不需要轮询）：
- `artifacts-clone/index.html`：外层 shell（轮询 manifest.json，热替换沙箱 iframe）
- `artifacts-clone/simulate.py`：模拟 session 推进，逐步生成 HTML 快照
- `artifacts-clone/server.py`：带 CORS 的本地静态服务

> 注意：本机复现用的是「轮询 manifest.json」（为了演示秒级实时）；
> 本项目已砍掉真实时，改用「git push → Vercel 自动部署」，更简单，无需轮询/CORS/server。

---

## 9. 参考链接

- Claude Code Artifacts 官方博客：https://claude.com/blog/artifacts-in-claude-code
- VentureBeat 报道：https://venturebeat.com/data/anthropics-claude-code-artifacts-update-brings-live-shared-dashboards-and-interactive-workspaces-to-enterprises

---

## 一句话总览
> 自建一个「成果展示页」：内容放静态 `index.html`，用 Stop hook 在每次工作结束后自动
> `generate → commit → push`，Vercel 自动部署，别人刷新链接看到最新版。
> 砍掉了权限和真实时，所以方案极简——核心就是「自动 push 触发自动部署」。
