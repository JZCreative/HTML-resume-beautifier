# HTML Resume Beautifier

一个可复用的简历美化 SKILL，用来把结构化简历内容转换成可编辑、可打印、适合本地交付的 A4 HTML 简历，并提供浏览器端 PNG / PDF 导出能力。

这个仓库的目标不是保存某个人的真实简历，而是提供一套可公开发布的工作流、规范和脚本：

- 从原始简历中提取事实信息
- 归一化为统一 JSON 结构
- 选择风格主题
- 生成单页 A4 HTML 简历
- 在浏览器中导出 PNG / PDF
- 发布前审计并移除隐私信息

## 仓库内容

- `SKILL.md`: SKILL 主说明，定义能力边界、工作流和隐私要求
- `agents/openai.yaml`: SKILL 的名称、展示文案和默认调用提示词
- `scripts/build_resume_html.py`: 从简历 JSON 生成自包含的 A4 HTML
- `scripts/audit_pii.py`: 发布前扫描邮箱、电话、证件样式字符串和敏感词
- `assets/themes.json`: 主题色板和视觉 token
- `references/resume_schema.md`: 简历 JSON 结构约定
- `references/theme_tokens.md`: 主题命名与 token 规范
- `references/export_workflow.md`: HTML / PNG / PDF 导出与验收流程
- `SpongeBob/`: 虚构示例数据，用于演示输入格式和输出流程

## 这个 SKILL 能做什么

- 把 Markdown、已有简历内容或人工整理结果转换成统一 JSON
- 基于 JSON 生成单页 A4 HTML 简历
- 将头像嵌入为 data URI，便于 `file://` 本地打开
- 在 HTML 中提供主题切换、打印、PNG 导出和 PDF 导出
- 用公开示例替代真实个人信息，降低开源发布风险

## 快速开始

1. 准备一份符合 `references/resume_schema.md` 的简历 JSON。
2. 执行构建脚本生成 HTML：

```bash
python3 scripts/build_resume_html.py SpongeBob/resume.json --out SpongeBob/resume.html
```

3. 在浏览器中打开生成后的 HTML。
4. 使用右上角工具栏执行：

- `Theme`: 切换主题
- `Export PNG`: 导出 A4 PNG
- `Export PDF`: 导出 A4 PDF
- `Print`: 使用浏览器打印

## 示例数据

仓库内置 `SpongeBob/` 目录作为公开示例：

- `resume_draft.md`: 虚构角色的草稿简历
- `resume.json`: 按 schema 归一化后的结构化数据
- `demo.html`: 示例输出
- `Avatar.png`: 示例头像

这些内容用于演示工作流，不代表真实候选人。

## 数据结构

标准输入格式见 `references/resume_schema.md`，核心字段包括：

- `meta`: 语言、主题、页面规格
- `basics`: 姓名、标题、摘要、联系方式、代表性指标
- `photo`: 头像路径
- `sidebar`: 侧栏信息
- `highlights`: 核心亮点
- `sections`: 主体经历内容

建议把真实个人内容只保存在你的输入文件中，不要写进 SKILL 本身或公开模板。

## 导出原则

这个仓库默认采用 HTML 作为设计源文件，导出逻辑在浏览器侧执行。使用时请注意：

- HTML 应该是最终视觉真相源，而不是先做 HTML 再另做一套 PDF 布局
- 头像等本地资源应嵌入到输出文件中，避免本地打开时丢失
- 如果最终交付场景是 `file://` 本地 HTML，导出依赖也应尽量自包含
- 在交付前应做一次人工视觉检查，确认没有裁切、重叠、分页异常或导出控件泄漏

详细流程见 `references/export_workflow.md`。

## 主题系统

主题定义存放在 `assets/themes.json`，包含多套品牌风格灵感色板。当前脚本会把 token 转成 CSS 变量，并支持在浏览器中即时切换主题。

如果你要新增主题，直接在 `assets/themes.json` 中增加一组 token 即可。

## 隐私与开源发布

这个仓库特别强调隐私安全。发布到 GitHub 前请确认：

- 不提交真实姓名、手机号、邮箱、住址、头像或履历细节
- 示例内容必须是虚构的或匿名化的
- 任何从真实简历抽离出来的可复用模板都要去身份化
- 发布前运行一次 PII 审计

示例命令：

```bash
python3 scripts/audit_pii.py .
```

## 适用场景

- 把个人简历整理成统一、可维护的结构化数据
- 批量试验不同视觉主题
- 交付本地可打开、可打印的 HTML 简历
- 将简历设计工作流打包成可公开复用的 SKILL 或模板仓库

## 当前实现边界

当前仓库已经包含：

- JSON 到单页 A4 HTML 的生成能力
- 浏览器端 PNG / PDF 导出按钮
- 主题 token 和主题切换
- 基础隐私扫描脚本

当前仓库不负责：

- 自动从任意格式文档完整解析所有简历字段
- 服务端渲染或云端存储
- 多页复杂排版系统

## 发布建议

如果你要把这个仓库作为 GitHub 上的公开模板，建议保留以下文件：

- `SKILL.md`
- `agents/openai.yaml`
- `scripts/`
- `assets/`
- `references/`
- 一套明确标注为虚构示例的演示数据

这样既能展示完整工作流，也能避免把真实用户数据误传到公开仓库。
