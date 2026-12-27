---
name: ui-design-verify
description: 依据已确认的 UI 原型和 PRD 对前端实现做高保真验收与回归。用于同条件截图对照、视觉差异分析、交互与状态验证、记录可接受的工程差异及交付复测报告。也可对候选原型进行明确标记的预检。
---

# UI 高保真验收

## 先建立可比条件

配合 `engineering-workflow` 时，从 `.scratch/<feature>/` 核对共享需求和适用的接口契约，再读取 `frontend/` 下的 `tech-design.md`、`spec.md` 与 `issues/`。按前端任务编号（如 `FE-01`）关联证据，供 `frontend/handoff.md` 引用。真实联调由联调流程另记在 `integration/verification.md`。单独验收可沿用项目既有路径。

1. 读取项目 `baseline/ui-design.md`、前端基线、PRD、`docs/design/design-manifest.md`、相关前端设计及已有的前端 Spec 和 Tickets。按需求 ID 和用例 ID 确认验证范围、实现版本和设计版本。核实快照内容与清单外记录的 SHA-256，可使用 `ui-design-handoff` 的 `snapshot.py verify`。存量系统页面变更还须核对 `design-manifest.md` 中已确认的现状对照与保留项。只有草稿、缺失确认记录、摘要不符、对照缺失或依赖不完整时，只做预检并指出阻塞项。
2. 业务正确性按 PRD 和确认决定判定，视觉与交互按确认版原型判定。两者发生实质冲突时给出证据并交回 `grill-with-docs` 澄清，不擅自变更预期。
3. 使用隔离浏览器和获准的测试环境。固定相同的业务场景、数据、时钟、语言、主题、字体、视口、DPR 和缩放。用合成数据或测试夹具，不能把个人资料、令牌或业务正文写入配置、截图与报告。确认操作只对隔离数据生效。无法对齐的动态区域写明原因与影响，不据此虚报通过。
4. 按交接清单建立场景，覆盖关键页面、断点两侧、长文案、滚动和弹窗。逐项核对正常、空、加载、失败重试、禁用、权限变化和重复提交。对每个场景记录前置条件、动作、期望、实际和证据。

## 获取证据

确认 `reference.url` 真正提供已核验的版本。对于静态原型，可在业务项目根目录用以下命令从核验过的目录启动本地预览，另开终端测试，结束后停止服务。远端预览需要能对应到冻结版的构建记录或资源清单。若页面来自滚动更新的草稿、无法证明来源或缺少关键资源，仅可预检。

```sh
python3 -m http.server 4174 --bind 127.0.0.1 --directory docs/design/prototype/v1
```

可用项目现有浏览器测试或下列可选脚本。示例依赖装在本地工具目录，不写入业务包。Node.js 22+，若已有兼容 Chromium，可通过 `CHROME_PATH` 指定可执行文件并省略安装浏览器步骤。

```sh
tools_dir="$HOME/.local/share/engineering-skills/ui-verify"
npm install --prefix "$tools_dir" playwright@1 pngjs@7
"$tools_dir/node_modules/.bin/playwright" install chromium
export NODE_PATH="$tools_dir/node_modules"
mkdir -p ".scratch/<feature>/frontend/ui-verification"
node "<技能目录>/scripts/compare.cjs" "<场景文件>.json" ".scratch/<feature>/frontend/ui-verification/<run>"
```

复制 [场景示例](assets/cases.example.json)，替换两个可访问的 HTTP(S) 测试地址、视口和唯一匹配的 CSS 选择器。配置的 `version` 是格式版本。每侧等待 `ready` 可见后依序执行 `click` 或 `visible`，最后截图，异步操作后应断言结果元素可见。场景 ID 唯一，使用字母、数字、连字符与下划线，以字母或数字开头。输出父目录须存在，运行目录须为新路径。

脚本使用独立上下文、浅色、zh-CN、Asia/Shanghai、DPR 1，等待字体并关闭截图动画。它只比较视口中的像素，不固定业务时钟、不模拟登录、不自动屏蔽动态区。其他主题、长页、文本断言、键盘、焦点、接口结果与埋点请另用浏览器或项目测试核验。若工具不可用，记录手工证据或标未验证。

## 判定与报告

- 打开两侧截图和差异图逐项检查。布局层级、导航、关键尺寸、色彩、字号、间距、可读性与交互结果均要对齐。工程实现可复用不同组件或 DOM；仅接受不改变体验的抗锯齿、亚像素舍入等细微差异，说明理由。漏操作、遮挡、错状态、权限或确认语义改变须修复或重新澄清。不得按全图差异比例自动放行。
- 存量系统页面变更按确认版现状对照核对实现：实现须匹配确认版原型，并相对变更前未丢失已确认的信息、操作和状态。保留项不回归的检查与证据写入验收记录；缺少确认版现状对照时不得判定通过。
- 每轮在 `.scratch/<feature>/frontend/ui-verification/<run>/` 保存 `reference/`、`actual/`、`diff/` 和 `report.md`。自动工具还写入 `results.json`。退出码 0 仅表示采集和比较完成，1 表示执行或页面异常，2 表示参数或输出问题。先诊断异常，不将无效截图当作产品差异。
- 按 [验收记录](assets/review.md) 补充到本轮报告，保留脚本生成的证据链接。每项给出通过、需修复或未验证及理由。必要项全部通过才能报告通过，关键证据缺失时标明验收未完成。修复后另开一轮，复查原问题、共享组件和受影响链路。未获修改授权时只报告差异。
