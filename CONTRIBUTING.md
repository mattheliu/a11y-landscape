<div lang="zh-CN">

简体中文 | <a href="CONTRIBUTING.en.md" lang="en" hreflang="en">English</a>

# 贡献指南

谢谢你愿意帮忙。这张全景图靠大家补全和纠错，页面本身也要对每个人可用。

## 可以怎么参与

- **新增条目、纠错**：在 [issue 页面](https://github.com/mattheliu/a11y-landscape/issues/new/choose)选“新增条目”或“纠错”表单，或者直接改 `data.yml` 提 PR。
- **报告页面上的无障碍问题**：选“页面无障碍问题”表单。不需要截图，用文字说清楚你在做什么、用什么辅助技术、遇到了什么就够了。
- **改页面或脚本**：直接提 PR，按下面“改页面”一节检查一遍。

不熟悉 GitHub 也没关系：表单里每一项都有说明，填文字就行。

## 改数据

数据在 `data.yml`（CC BY 4.0），只改这一个文件；`fragments/` 里的分片是首次收集时的记录，不用跟着改。在对应的子类下新增或修改条目：

```yaml
- name: "NVDA"
  homepage_url: "https://www.nvaccess.org/"
  logo: "nvda.svg"                 # <slug>.svg；<slug> 同时是图标文件名 icons/<slug>.png
  repo_url: "https://github.com/nvaccess/nvda"   # 只有公开源码时才写
  project: "open-source"           # 只有开源时才写；已停止写 "archived"
  description: "Windows 上免费开源的读屏软件，由非营利组织 NV Access 维护。/ Free, open-source screen reader for Windows, maintained by the non-profit NV Access."
  extra:
    summary_tags: "视障, blind, Windows"
    annotations:
      kind: "project"              # project | product | org | standard | law | dataset | event | fund | service | program
      region: "global"             # global | CN | US | EU | UK | JP | ……
      status: "active"             # active | archived | ending | unknown
      source: "https://..."        # 用来核实的链接
      review_by: "2027-03-31"      # 可选：说明里写了会过期的事时，该回来复核的日期
```

写法：

- **只收真实存在、有官方主页的**机构、项目、产品、标准、法律、数据集、活动和资助计划。不收个人，描述里也不点名个人；收录不代表背书。
- **名称两种语言都要有**：中国的机构和产品写成“中文名 English name”，用对方自己用的英文名；没有官方英文名的，写一个平实的英文意译，让英文读者也能看懂每个图标。中文页显示到最后一个汉字为止，英文页显示后面的部分，所以英文名要完整：中文名开头的品牌、型号或标准号（如“GB/T 37668—2026”“HarmonyOS”）英文名里也要写上。日文、韩文名同样写成“原名 English name”；英文产品名后面跟中文说明的，中文页显示全名，英文页只显示前面的英文。`validate_data.py` 会提醒没有英文名、或英文名漏了开头部分的条目。
- **描述先写中文，再写 ` / ` 和英文**，合计约 220 字符以内，事实为主、保持中立，不写宣传语。有争议的产品（例如叠加插件）要写明争议和出处。
- 已停止的条目也欢迎收录（它们说明生态有多脆弱）：`project` 和 `status` 都写 `archived`，并在描述里写明何时停止。
- 说明里写了还没发生的事（“预计 2027 年初正式通过”“2027 年 1 月 22–24 日举行”），就加 `review_by`：事情发生之后、该回来改说明的那一天。每周一的自动检查会列出到期的条目；改完说明后，把日期往后挪，或者在说明不再依赖日期时删掉它。
- 一个条目明显同时属于另一个子类时，加 `second_path: ["大类名 / 子类名"]`。
- **`logo` 也是页面地址**：条目在页面上的地址是 `#e-<slug>`（例如 `#e-nvda`），别人分享的链接就靠它。已经上线的条目不要改 `logo`，改名也不用改它；检查脚本加 `--against origin/main` 时，会列出地址变了或删掉了的条目。
- **基石（可选）**：`annotations.cornerstone` 写下面一个值，条目会画成大图标。名单是人工挑的，加之前先在 issue 里说明理由。
  - `law`：被法律或采购直接引用的标准与法律；
  - `platform`：操作系统的原生无障碍接口；
  - `at`：随主流系统内置，或在公开调查中用户最多的辅助技术；
  - `tool`：业内事实标准的开发、检测或出版工具；
  - `org`：国际或全国性的伞形组织、会议和关键数据；
  - `maker`：细分市场公认的头部厂商；
  - `place`：规模最大的开放无障碍地图。
- **标准和规范**在 `extra` 下加 `specification: true`。
- **缺口**放在“缺口与空位 Gaps”大类：`kind: "gap"`、`status: "open"`；`homepage_url` 指向最强的公开证据；`second_path` 必填，写缺口画在哪个子类里。缺口不能是基石。
- 同一个主页或同一个仓库只给一个条目：两个条目共用一个仓库时，详情里会显示同样的星数和最后提交。大项目里的一个模块（例如浏览器的无障碍代码）不写 `repo_url`，否则会显示整个项目的星数；主页也不要写成那个仓库的首页，可以链到仓库里的文件夹或文档。
- 图标（可选）：`python3 -I scripts/fetch_icons.py <单独的下载目录>` 抓取条目自己的网站图标或 GitHub 组织头像，存到 `icons/`。共用域名上的子页面、托管平台、个人 GitHub 账号、政府与政府间机构、法律、标准和缺口都不取图标。抓完要人工看一遍，不合适的写进 `icons/OVERRIDES.tsv`（`slug<TAB>skip<TAB>原因`，或 `slug<TAB>图标网址<TAB>原因`）。图标归各自所有者所有，不在 CC BY 4.0 范围内。

## 改页面

页面由 `scripts/make_atlas.py` 生成，样式和交互在 `web/`。页面的目标是 WCAG 2.2 AA，改动不能让它退步：

- **两种语言**：用户看得到或读屏读得到的每一段文字都要有中文和英文，但中文页只放中文，英文页只放英文。`scripts/make_atlas.py` 的模板里写成 `⟦中文‖English⟧`，代码里用 `bi(中文, 英文)`；构建时同一份页面拆成 `site/index.html` 和 `site/en/index.html`。`bi()` 不能嵌套：两种语言各自拼好，最后套一层。`web/atlas.js` 里的文字用 `tr(中文, 英文)`。不是本页语言的文字（如日文名、语言切换链接）要标 `lang`。
- **键盘**：每个控件都能用 <kbd>Tab</kbd> 到达、用 <kbd>Enter</kbd> 或 <kbd>Space</kbd> 操作，焦点轮廓看得见，焦点顺序跟视觉顺序一致。
- **名称**：每个按钮和链接都有名称，并且以看得到的文字开头（WCAG 2.5.3），链接文字说清楚去哪里。
- **对比度**：正文至少 4.5:1，图形和控件边框至少 3:1；状态不能只靠颜色表达。
- **缩放与重排**：320px 宽、浏览器放大到 400% 时不需要左右滚动；控件至少 24×24px。
- **动效**：遵守 `prefers-reduced-motion`。

有条件的话，用键盘走一遍，再用一个读屏软件（VoiceOver、NVDA 或手机读屏）听一遍改动的地方，并在 PR 里写明测了什么、没测什么。

## 构建与检查

```sh
python3 -I scripts/validate_data.py # 检查 data.yml：必填项、取值、两种语言、日期，以及重复的链接
python3 -I scripts/validate_data.py --against origin/main  # 另外列出页面地址变了或删掉了的条目
./build.sh                          # 生成 site/
python3 -m http.server -d site 8000 # 本地预览
python3 -I scripts/review_due.py    # 列出到了 review_by 日期的条目
python3 -I scripts/check_urls.py    # 可选：检查链接
```

只需要 Python 3 和 Ruby，不需要 npm。每个 PR 都会在 GitHub Actions 上自动跑 `validate_data.py`（和 PR 的目标分支比较页面地址）、页面脚本的语法检查和 `./build.sh`，不通过时 PR 上会显示原因。推送到 `main` 后，GitHub Actions 会用同一个 `./build.sh` 重新发布页面。

## 文档的语言

`README.md` 和 `CONTRIBUTING.md` 是中文版，`README.en.md` 和 `CONTRIBUTING.en.md` 是英文版，改一边时请同步另一边。`research/` 里的调研报告和交叉验证记录以中文为原文，`research/en/` 是英文译文；两者不一致时以中文原文为准。

## 提交 PR

PR 模板里有一张检查清单：数据有出处、描述双语、页面改动做过的无障碍检查。数据改动请写明来源；页面改动请写明在哪些浏览器、屏幕宽度和辅助技术上看过。

</div>
