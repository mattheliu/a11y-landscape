<a href="../无障碍生态全景与缺口-深度调研_2026-12.md" lang="zh-CN" hreflang="zh-CN">简体中文</a> | English

# The Accessibility Ecosystem and Its Gaps: Is There an "Accessibility CNCF Landscape", and What Is Still Missing Along the Chain?

> Translated from the Chinese original; where the two differ, the Chinese original prevails. Where the original gave an English-language source's words in Chinese, they are translated back here: such quotations are not the source's exact wording, so follow the link for the original.

> Research date: 2026-12-13
> Method: four parallel search tracks — existing maps and the Chinese ecosystem; the development toolchain; assistive technology and AI; policy, market and collaboration. I then opened the original sources and spot-checked the key figures one by one.
> Confidence markers: **[Verified]** checked against the original source; **[Secondhand]** seen only in reports, vendor material or search snippets; **[Unconfirmed]** no reliable source found.
> Open-source maintainers mentioned in this document are identified only by their organization, never by name.
> **2026-12-14 recheck:** 22 gap entries went through a red/blue team cross-check (for each batch, one team looked for counter-evidence and the other for supporting evidence). Where a claim was overturned or overstated, the text has been rewritten in place, and each change is marked [Rechecked]; for the ruling on each entry, see [the red/blue cross-check record](gap-cross-check-red-blue_2026-12-14.md) in the same folder.

---

## 0. Conclusions first

1. **No.** The dozen or so existing maps each serve only one kind of audience, and they do not connect with one another:
   - Startup maps for investors: Perkins, AT2030, Tracxn
   - Vendor quadrants for buyers: Forrester, Gartner
   - Product databases for assistive product procurement: WHO APL, EASTIN
   - Tool lists for developers: W3C, awesome-a11y

   No single map covers the whole chain "standards → OS accessibility APIs → assistive technology → design and development → testing → content → AI", and none is both comprehensive and based on open data. On the Chinese side, the map by Qianzhan (<span lang="zh-CN">前瞻</span>) focuses on physical assistive products and industry, and is published only as images, with no open data [Rechecked]; the Chinese awesome list stopped being updated in 2021. CNCF's own landscape generator, `cncf/landscape2`, is licensed under Apache-2.0, is still maintained, and can be used as is. **"An open accessibility landscape" is itself a gap.**
2. **The biggest gap is not too few tools, but that results "cannot be verified".** There is currently no standardized automated way, implemented by screen reader vendors, to check what a screen reader actually reads out [Rechecked]:
   - AT Driver is still an Editor's Draft.
   - The main ARIA-AT app had only 20 commits in 2026, and the project lost its main funder [Rechecked].
   - Interop 2026 lists accessibility only as an "investigation area", on the grounds that the testing infrastructure is not yet good enough.

   Automated scanning also has a ceiling. A 2025 study found that automated checkers cover only about one sixth of WCAG success criteria; in a 2017 experiment by the UK's GDS, 29% of barriers were not found by any tool. The most-used free tools (Lighthouse, Accessibility Insights) are both built on axe-core, which has only one rule for the criteria added in WCAG 2.2, and that rule is off by default [Rechecked].
3. **AI is making the Web worse, not better.**
   - WebAIM Million 2026 shows the first regression in six years: 95.9% of home pages had detectable errors, compared with 94.8% in 2025. The report suggests "vibe coding" may be one of the causes; this is speculation, not a measured finding [Rechecked].
   - A 2026-11 paper had coding agents build 90 websites, and none of them passed the three automated checkers [Rechecked]. In the baseline runs, the agents never once ran an accessibility check on their own initiative.
   - With an accessibility Skill added, accessibility scores went up, but functional correctness fell from 97.44 to 78.43.
4. **Interfaces that do not go through the DOM are largely a blind spot.**
   - Flutter web does not enable accessibility by default; unless the developer turns it on in code, users first have to press an invisible button [Rechecked]. Chrome 157's HTML-in-Canvas helps only DOM that is drawn into a canvas, and only in Chromium [Rechecked].
   - AccessKit's Web/Canvas adapter is still only planned.
   - Mobile and native apps lack a normative method for determining conformance: ADA Title II and EN 301 549 already require apps to meet WCAG, but W3C's mobile guidance is all informative only; WCAG2ICT states itself that it is "not a standard", and WCAG2Mobile is still a 2025 draft. This area also has no ongoing large-scale measurement like WebAIM Million, only one-off academic scans [Rechecked].
   - Newton, the new accessibility stack for Linux/Wayland, is still an out-of-tree prototype; running it requires installing three forks (not updated since mid-2024) and a Python package. Orca itself already works on Wayland through AT-SPI [Rechecked].
5. **Core assistive technology and the companies around it are fragile.**
   - Orca, the Linux screen reader: 81% of commits since 2025 come from a single maintainer.
   - eSpeak NG, the speech synthesis engine: more than half of 2026 commits come from one person, and a new release has been pending since 2024-12 [Rechecked].
   - NVDA is sustained by donations and grants.
   - Envision has announced that it will stop development on 2026-12-31 if no one takes it over. (Update, 24 Dec 2026: Envision announced that it has found a partner and is arranging the handover; its apps and glasses keep working after 31 Dec. https://www.letsenvision.com/blog/good-news-envision-continues)
   - Google Project Relate no longer accepts new users.
   - NLnet's NGI0 family of grant programs (which included accessibility audits for open-source projects) came to an end one after another in 2026. The successor, Restack, still offers accessibility scanning and audit services, but its funding is smaller (€7 million through 2030) and it has no dedicated assistive technology track [Corrected on recheck: the first draft said "the successor program does not mention accessibility", which was wrong].
6. **Conformance claims cannot be verified, and the channel for user feedback is broken.**
   - In the US and the EU, VPATs/ACRs and accessibility statements are all vendor self-declarations; ITI, the owner of the VPAT template, states plainly that it does not review or certify them. Only 26% of US federal agencies almost always verify deliverables (2026 assessment) [Rechecked].
   - The machine-readable OpenACR has had no new commits since 2024-03.
   - The studies that tested VPAT accuracy (2015, 2020) all found that claims did not match test results [Corrected on recheck: the first draft said "the only one is from 2015", which was wrong].
   - The US GAO ran a covert test (2026-11): posing as ordinary members of the public, it submitted accessibility feedback to 23 federal agencies; as of 2026-05, 19 had not given a human reply [Rechecked].
7. **The language divide runs through every layer.**
   - The same-language live captions built into operating systems support only 8–15 languages, none of them African [Rechecked].
   - Authorized translations of WCAG 2.2 exist in only 5 languages.
   - The largest public index of sign language resources covers only 35 sign languages, and they are concentrated in a few [Corrected on recheck: the first draft said "of 300-plus sign languages, only 35 have datasets", which was a misreading].
   - Chinese: mainstream domestic screen readers are all closed source (Zhengdu Screen Reader (<span lang="zh-CN">争渡读屏</span>), for example, uses voices from vendors such as iFlytek and a vivo large model), and the open-source route relies mainly on the NVDA Chinese community; there is also no continuously maintained, issue-level open dataset of Chinese accessibility evaluations [Rechecked].
8. **China relies mainly on soft law, but 2027 opens a window.**
   - The Barrier-Free Environment Construction Law (<span lang="zh-CN">《无障碍环境建设法》</span>) only "encourages" the commercial sector. Failure to fulfill information and communication obligations leads only to an "order to correct within a time limit", with no fine.
   - The related national standards are all recommended (non-mandatory) standards.
   - On 2026-10-30, three national standards including GB/T 37668—2026 were published; they take effect on 2027-02-01. GB/T 37668—2026 draws on WCAG 2.2, covers web pages and mobile apps, and has three graded levels.
   - Developers cannot fix barriers at the platform layer themselves, for example the framework components of mini-programs (in-app apps on platforms such as WeChat), slider CAPTCHAs and secure keyboards; they can only work around them. The national standard for mini-programs, GB/T 45395—2025, is also a recommended standard [Rechecked].

---

## 1. Existing maps: what there is, and what each one lacks

### 1.1 Overview

| Name | Maintainer / date | Audience | Scale | Open data? | Status |
|---|---|---|---|---|---|
| Forrester *Digital Accessibility Platforms Landscape, Q2 2025* | Forrester, 2025-06-03 | Buyers | 15 vendors | Paid; $2,995 for a single copy | Exists, but covers only the "compliance platforms" segment [Verified] |
| Forrester Wave Q4 2025 | Forrester, around 2025-10 | Buyers | About 9 vendors | Paid | Leaders: Deque, Siteimprove, Level Access [Secondhand] |
| Gartner's first *Magic Quadrant for Digital Accessibility* | Gartner, early 2026-10 | Buyers | 19 vendors | Paid | accessiBe listed as a Challenger [Secondhand, from a vendor press release] |
| Sapphire Ventures vendor map | Venture capital firm, 2021-12-16 | Investors | 6 categories | A single PNG only | Outdated; the authors themselves call it only a "representative sample" [Verified] |
| Perkins *Defining DisabilityTech* Vol I / Vol II | Perkins innovation center; Vol I 2023, Vol II 2026 | Investors, founders | Vol II covers 3,300 companies | Must join the community to see the database | Explicitly excludes large companies; has no "testing/compliance/developer tools" category; the authors acknowledge the data skews toward visual impairment [Verified] |
| AT2030 AT Innovators Map | GDI Hub and Briter Bridges | Assistive technology startups in emerging markets | 400+ companies [Secondhand] | Calls itself open source, but the footer says CC BY-NC-ND 4.0 | Interactive; no update date shown [Verified] |
| The Gerontechnologist AgeTech Market Map, 9th edition | Compiled by an individual, one edition a year since 2018 | Age tech | 309 companies, 16 categories | Clickable PDF | Excludes FDA-regulated devices [Verified] |
| Tracxn Assistive Tech | Commercial database | Investors | 3,474 active companies worldwide | Paid | [Secondhand] |
| WHO Priority Assistive Products List (APL) | WHO | National health procurement | 50 items in the 2016 edition; revised to 66 items in 2025 | Public | Only 16 member states have a national list [Verified, WHA79 progress report] |
| AbleData | US NIDILRR | Assistive product search | About 40,000 products | — | **Closed on 2020-09-27** [Secondhand] |
| EASTIN | European assistive technology information network | Assistive product search | Federated search across about 7–8 national databases | Public | The visible entries stop at 2019–2020; semi-dormant [Secondhand] |
| W3C WAI Web Accessibility Evaluation Tools List | W3C | Developers | 119 tools | JSON on GitHub; **the repository has no LICENSE** | Submitted by the tool providers themselves; still being updated [Verified] |
| brunopulis/awesome-a11y | Community | Developers | About 440 links | CC0 | Flat Markdown, covers the Web only [Verified] |
| a11y-team/awesome-a11y-cn | Community | Chinese-speaking developers | — | — | **Last push was on 2021-03-30** [Verified] |
| Qianzhan *2025 China Accessibility Industry Panorama Map* (<span lang="zh-CN">《2025年中国无障碍行业全景图谱》</span>) | Qianzhan Industry Research Institute (<span lang="zh-CN">前瞻产业研究院</span>), 2026-01-04 | Investment, industry | Upstream, midstream and downstream | Images only | Mostly physical products; digital accessibility gets only one box; **the data sources are wrongly cited** [Verified] |
| China Academy of Information and Communications Technology (<span lang="zh-CN">中国信通院</span>, CAICT) *Information Accessibility White Paper (2022)* (<span lang="zh-CN">《信息无障碍白皮书（2022年）》</span>) | CAICT, 2022-05 | Industry, policy | Includes an "industry system map" | PDF | No new edition since; replaced by the bulletin *Information Accessibility Updates* (<span lang="zh-CN">《信息无障碍动态》</span>) [Secondhand] |

### 1.2 Coverage matrix: which layers of the chain each map covers

● = main coverage　◐ = partial coverage　blank = not covered

| Map | Standards & law | OS APIs/frameworks | Assistive technology | Design/components | Development/testing | Content/documents/media | Compliance services market | AI | Open data |
|---|---|---|---|---|---|---|---|---|---|
| Forrester / Gartner | | | | | ◐ | | ● | ◐ | |
| Sapphire 2021 | | | | ◐ | ◐ | ◐ | ● | | |
| Perkins / AT2030 / Tracxn | | | ● | | | | | ◐ | |
| WHO APL / EASTIN | | | ● (physical assistive products) | | | | | | ◐ |
| W3C tools list | | | | | ● | ◐ | | | ◐ (no license) |
| awesome-a11y | ◐ | | ◐ | ◐ | ● | ◐ | | ◐ | ● |
| Qianzhan / CAICT | ◐ | | ● (mostly physical products) | | | | ◐ | | |

**In the whole matrix, no one touches the "OS APIs/frameworks" column.** Yet this is precisely the layer that decides whether a screen reader can read an interface at all. The AI column, too, has only scattered coverage.

### 1.3 Why no one has covered it all

- **Different audiences.** Investors care about startups, buyers about vendors, developers about tools, and no one is responsible for piecing the maps together.
- **The data is locked away.** The most valuable maps all require payment or registration; the two open ones cover only the Web.
- **The infrastructure is decaying.** AbleData has closed, EASTIN is semi-dormant, the Chinese list has stopped being updated, and the W3C tools list has no license, so it is awkward for others to reuse.
- **Ready-made tooling that can be reused directly:** `cncf/landscape2` is licensed under Apache-2.0, and its most recent push was on 2026-12-02 [Verified]. Maintain the entries in YAML and it generates a searchable landscape.

---

## 2. Assembling a landscape (layered the CNCF way)

The table below is the layering I assembled from this research; the "Maturity" column is my own judgment.

| Layer | Main components (open source / commercial) | Maturity | The gap in one line |
|---|---|---|---|
| **L0 Standards & law** | WCAG 2.2 (= ISO/IEC 40500:2025), WCAG 3 (draft), WAI-ARIA 1.2/1.3, ACT Rules, WCAG2ICT, EN 301 549 V4.1.1, US ADA/508, EU EAA, China's Barrier-Free Environment Construction Law + GB/T 37668—2026 | Medium | Standards update slowly; mobile apps and cognitive accessibility lack binding provisions; enforcement is weak |
| **L1 OS accessibility APIs & UI frameworks** | Windows UIA, Apple AX, Android Accessibility, Linux AT-SPI / Newton, browser accessibility trees, AccessKit, Flutter, React Native, Compose, Qt, Godot, Unity, Unreal | Mature on the Web and mobile; weak for Canvas, Linux and games | No path from custom-drawn UI to screen readers; browsers' accessibility trees are inconsistent and cannot be tested |
| **L2 Assistive technology** | Screen readers: JAWS, NVDA, VoiceOver, TalkBack, Narrator, Orca; Zhengdu, Dianming (<span lang="zh-CN">点明</span>), Tiantan (<span lang="zh-CN">天坦</span>). Also braille displays, AAC (Proloquo2Go, Cboard, AsTeRICS Grid), eye gaze control, captions/ASR, sign language, AI visual assistants (Be My AI, Seeing AI) | Mature for English and wealthy countries; weak elsewhere | Expensive; open-source projects are held up by one or two people; data for minority languages, sign languages and atypical speech is lacking |
| **L3 Design & components** | Figma + plugins such as Stark; React Aria, Base UI, Radix, Reka UI (Vue); mini-program ARIA | Mature in the React ecosystem, weak in others | Outside React, good accessible component libraries are lacking; the React ecosystem itself is reshuffling |
| **L4 Development & testing** | axe-core, Lighthouse, WAVE, Pa11y, IBM Equal Access, Alfa, QualWeb, eslint-plugin-jsx-a11y; Android ATF, XCUITest audits; ARIA-AT, AT Driver; the user testing platform Fable | Static scanning is mature; the rest is weak | Screen reader output cannot be verified automatically; scanning engines are almost all axe; mobile tools are shrinking |
| **L5 Content, documents & media** | PDF/UA-2, veraPDF, PAC, DAISY Ace, EPUB, arXiv HTML/LaTeXML, MathML Core/MathCAT, charts (Highcharts, Olli), captioning and audio description tools | Weak | PDF is the format users rate worst; charts and audio description have almost no mature tools |
| **L6 Compliance, monitoring & services market** | Deque, Level Access (including UserWay), Siteimprove, TPGi/Vispero, Evinced, Allyant, overlay products; VPAT/ACR/OpenACR; evaluation and labeling by the Ministry of Industry and Information Technology (<span lang="zh-CN">工信部</span>, MIIT) | Commercially mature | Claims cannot be verified; consolidation under private equity; overlays still have a market |
| **L7 AI layer** | AI used as assistive technology; AI writing code; agents and screen readers sharing the accessibility tree | Emerging | Not reliable enough; produces inaccessible code by default; incentives are starting to diverge |
| **Cross-cutting** | Measurement data, talent and education, funding and open-source sustainability, user feedback loops, multilingual support | Weak | Covered item by item in Section 3 below |

---

## 3. Gaps and evidence, layer by layer

### 3.1 Standards & law (L0)

- **WCAG 3 is still a Working Draft.** Ten drafts have been published so far, the latest on 2026-09-10. W3C itself says it is "still several years" away from becoming a formal standard, and that WCAG 2 will not be deprecated for several years after WCAG 3 is finalized [Verified]. The working group's schedule has it entering Candidate Recommendation (CR) in Q4 2027 and becoming a Recommendation (Rec) around 2029 [Secondhand].
- **The contrast algorithm is still undecided.** APCA was removed from the draft in 2023-07, and in the 2026-09 draft this item still reads "@@[contrast measure to be determined]" (that is, the contrast algorithm is yet to be decided) [Secondhand].
- **ARIA 1.3 missed the "Q3 2026" target set in its charter**; so far there is only the FPWD (2024-01) and one WD (2026-06-04) [Verified].
- **WCAG2ICT, which mobile apps and documents mainly rely on, states plainly that it is "not a standard"**: "It is not a standard … not possible to conform to WCAG2ICT." (2025-12-11 version) [Verified]. However, ADA Title II and EN 301 549 already directly require apps to meet WCAG; what is missing is a normative method for determining conformance for native apps, and the dedicated WCAG2Mobile is still a draft dated 2025-05-06 [Verified, Rechecked].
- **The cognitive accessibility guidance (COGA's *Making Content Usable*) is not binding**; it is an informative document (Note) from 2021. "Clear language" appears in WCAG 2.2 only as the AAA-level 3.1.5 (Reading Level); COGA does not count toward conformance, and clear language in WCAG 3 is still being drafted [Verified, Rechecked].
- **EN 301 549 V4.1.1** was published on 2026-09-02. It now aligns with WCAG 2.2 AA and adds an annex mapping it to the EAA. It takes effect only after it is cited in the EU's *Official Journal*. Ireland's NDA says the citation is expected on 2026-12-16, and V3.2.1 (based on WCAG 2.1) remains in use until then [Verified]; a vendor blog says it has been postponed to 2027-01-22 [Secondhand].
- **Each checker implements only a small number of ACT rules** (counted as rules whose implementation results are "consistent"): axe-core 30, Alfa 27, QualWeb 23, IBM Equal Access 21, and the US Trusted Tester methodology 6 [Verified].

### 3.2 OS APIs & UI frameworks (L1)

- **The accessibility trees generated by different browsers are inconsistent, and there is currently no way to test this.** In Interop 2026's own words: it hopes browsers will generate consistent accessibility trees, "but before we can write tests, we first need to improve the testing infrastructure" [Verified].
- **AOM (Accessibility Object Model) virtual nodes are blocked in all three major engines**; the status page is dated 2022-04, and the git history shows a "blocked" status being added as late as 2023-10 [Verified, Rechecked]. `ariaNotify()` reached all three major engines in 2026-09, but its announcements are unreliable in Chrome on macOS [Secondhand].
- **Canvas and custom-drawn UI have no path.**
  - The Flutter web documentation states that "for performance reasons, accessibility is not enabled by default", so users must first press a hidden "Enable accessibility" button [Verified]. On 2026-11-24 an issue was filed asking for it to be on by default, on the grounds that voice control users will never be detected. The issue was given priority P3 and put in the backlog [Verified]. The same page also says developers can turn it on in code with `SemanticsBinding.instance.ensureSemantics()`, so strictly speaking it is "off by default", not "no path" [Verified, Rechecked].
  - Counter-evidence: Chrome 157 (2026-11) enables HTML-in-Canvas by default, so DOM drawn into a canvas enters the accessibility tree; but this is limited to Chromium, and it does not help engines that draw their own widgets. The Web target of Compose Multiplatform 1.9 already enables accessibility by default [Verified, Rechecked].
  - AccessKit already has adapters for Windows, macOS, Linux, Android and iOS; **the Web/Canvas adapter is still only "planned"**, and rich text is not supported. A prototype branch of a Web adapter existed in 2024 and then stalled [Verified, Rechecked]. On funding: Google has funded AccessKit since 2021, and Newton-related work has been funded by STF; the current funding situation is unclear [Corrected on recheck: the first draft said "the only visible source of funding is one person's GitHub Sponsors", which was wrong].
- **Linux/Wayland:** GNOME's Newton is still an out-of-tree prototype. The experimental Orca requires installing three forks — of GTK, wayland-protocols and Mutter — plus a pip package installed with `--break-system-packages` [Verified]. This experimental Orca is community-maintained and was still being updated in 2026-08, but the three forks it depends on stopped in mid-2024, and there are no related merge requests upstream [Verified, Rechecked]. Notes from the GTK 2026 hackfest mention "concerns about the state of AccessKit", and Linux still defaults to AT-SPI [Verified, Rechecked]. On the other hand, since GNOME 48 there has been a KeyboardMonitor interface, so Orca's keyboard shortcuts already work on Wayland; STA granted Igalia €176,400 for 2026–27 to improve Orca, but this does not include Newton [Verified, Rechecked]. Orca is the primary screen reader of 1.4% of screen reader users, and 1.6% of users use Linux (WebAIM's 11th Screen Reader User Survey) [Verified].
- **Game engines:**
  - Godot 4.5 (2025-09) supports screen readers through AccessKit, but it is still officially labeled "experimental" [Verified].
  - Unity supports native screen readers on mobile from 6.0 and on desktop from 6.3, but only for the main window [Secondhand].
  - Unreal's screen reader plugin is still experimental and provided "as is" [Secondhand].

### 3.3 Design & components (L3)

- **Figma's built-in checking amounts to little more than a contrast hint in the color picker.** Annotations, focus order and the like all depend on plugins [Secondhand].
- **The underlying component libraries of the React ecosystem are reshuffling.** Radix's maintenance slowed after it was acquired by WorkOS; in 2026-07 shadcn switched its default underlying component library to Base UI and added a React Aria option [Verified, only the headline was checked].
- **Outside React, accessible component libraries thin out noticeably.**
  - Vue's Reka UI is a port of Radix, without the depth of internationalization and accessibility work that React Aria has [Secondhand].
  - WeChat mini-programs have supported some ARIA since base library 2.7.1 (2019), and there has been essentially no updated documentation since. iOS and Android announce roles inconsistently, and developers cannot change some of the framework components [Secondhand, mostly community posts from 2019–2022].

### 3.4 Development & testing (L4)

- **How much automation can find:**
  - GDS's 2017 experiment: 143 barriers were planted in one page and tested with 10 tools. The best single tool found 41%, all the tools combined found 71%, and **the remaining 29% were not found by any tool** [Verified].
  - A 2025 study (UAIS) found that automated checkers combined cover only about one sixth of WCAG success criteria, and called for a public benchmark [Verified, Rechecked]. The existing benchmarks (the ACT test cases, a 2026 benchmark on arXiv) do not cover the whole of WCAG, and there is no continuously maintained independent benchmark [Secondhand, Rechecked].
  - Deque's often-cited "57%" refers to the "share of issues by count" among about 300,000 issues from 2,000+ first-time audits, using Deque's own tools; it is not coverage of WCAG success criteria [Verified].
- **The most-used free tools are all built on axe-core.** Its only rule for WCAG 2.2 is target-size, and that rule is off by default [Verified]. Tools such as Lighthouse, Accessibility Insights and DAISY Ace all use axe underneath [Verified/Secondhand]. Independent engines such as IBM Equal Access, Alfa and QualWeb also exist, so the first draft's "almost only one" was overstated [Rechecked].
- **Screen reader interoperability testing is thin:**
  - AT Driver (roughly the screen reader equivalent of WebDriver BiDi) is still an Editor's Draft (2026-11-26) [Verified].
  - The main ARIA-AT app had 251 commits in 2025 and only 20 in 2026, from 2 authors [Verified, GitHub API]; the minutes of the 2025-12-03 meeting record that the main funder withdrew, and the 2026-05 meeting said the project was short of people [Verified, Rechecked]. VoiceOver has only been tested on Safari [Secondhand].
  - Guidepup's setup-action repository was archived in 2026-09 [Secondhand]; Guidepup itself is still around, but has not yet reached 1.0 [Secondhand, Rechecked].
- **Mobile testing tools are shrinking:**
  - Microsoft retired Accessibility Insights for Android on 2023-06-01, citing "lower than expected usage" [Verified, Rechecked: microsoft/accessibility-insights-web#6744].
  - Google's ATF has no releases on GitHub, but Google Maven has versions 3.1 through 4.1.1, last updated on 2024-03-29; the accurate statement is "no new version since 2024-03" [Verified, Corrected on recheck].
  - XCUITest's `performAccessibilityAudit` requires iOS 17 or later and produces false positives on system and Maps UI [Secondhand].
- **User testing with disabled people is a paid niche service.** Fable's projects start at $3,750, and its testers come only from the US, Canada and the UK [Secondhand].

### 3.5 Content, documents & media (L5)

- **PDF is the format screen reader users rate worst.** 85.6% think PDFs are "very likely" or "somewhat likely" to cause significant problems (46.7% and 38.9% respectively) [Rechecked], compared with 75.1% in 2019 (WebAIM's 11th Screen Reader User Survey, 2026-07 to 08, n=1,780) [Verified].
- **Public-sector PDFs:**
  - axes4 analyzed 69,944 PDFs from 76 websites (2018–2025): only 9.5% passed PAC's machine checks, and 37.4% had no tags at all (2026-04, vendor data) [Verified, Corrected on recheck: the first draft said "German public sector", which misstated the scope of the sample].
  - Of 3,348 US government PDFs, 50.5% had no tags [Secondhand].
- **Academic papers:** of about 20,000 papers (2014–2023), 74.9% met none of six accessibility criteria, fewer than 3.2% met all of them, and things have been getting worse since 2019 [Verified].
- **arXiv HTML:**
  - 97% of submissions can be rendered as HTML, but only about 75% are free of errors; the target is 90%.
  - Since 2025 about 6,000 user reports have been received, and about half have been dealt with.
  - The Rust port of LaTeXML has only one developer [Verified].
- **Tooling has not kept up with PDF/UA-2 (ISO 14289-2:2024).** PAC supports PDF 2.0 only on a "best effort" basis, and UA-2 is still planned; veraPDF already has a UA-2 validation profile [Secondhand]. So what lags behind is the most-used free checker and the remediation step, not every validation tool [Rechecked].
- **Automatic remediation:** auto-tagging tools already exist (Adobe, the ASU/AWS open-source solution, OpenDataLoader and others), but none of them guarantees that the tags are correct; the US Department of Justice's interim final rule of 2026-04-20 states that generative AI "cannot yet reliably remediate inaccessible content automatically at scale" [Verified, Rechecked].
- **Charts:** cross-library solutions now exist (MAIDR released v5 in 2026-12, and there are also Data Navigator and Olli), but they are still research projects with few users: MAIDR gets about 4,600 npm downloads a month, compared with about 14.8 million for Highcharts; and there is no common standard [Verified, Corrected on recheck: the first draft said "locked inside each tool", which is out of date]. Line charts and scatter plots are hard to do well in any form of presentation [Secondhand].
- **Video captions and audio description:** Web Almanac 2025 finds that fewer than 1% of pages use the native `<track>` element (0.4% on desktop), but this excludes iframe embeds and HLS players, so it does not represent caption coverage [Verified, Rechecked]. AI audio description is already commercially available (for example Brightcove, 2026-10), but a 2026-11 multilingual expert evaluation found its quality still below professional description, with hallucinations and errors in referring to characters [Verified, Rechecked]. W3C's DAPT has reached Candidate Recommendation [Secondhand, Rechecked].
- **Math is getting better:** MathML Core is usable across browsers, and NVDA has bundled MathCAT since 2026.1 [Secondhand].

### 3.6 Assistive technology (L2)

- **The global gap (WHO):** more than 2.5 billion people need assistive products, and nearly 1 billion do not get them; in some low-income countries coverage is as low as 3% of need (the range across 35 countries is 3%–90%); about two thirds of people pay for them out of pocket [Verified]. Hearing aid production meets less than 10% of global need; of the 80 million people who need a wheelchair, only 5%–35% have one [Verified]. In the second round of national data collection in 2025, only 59 member states had responded by the end of the year [Verified].
- **Screen reader prices and market:**
  - JAWS Home perpetual license (with maintenance) costs $1,572, and the Professional edition $2,316.50 [Verified, Vispero US website].
  - Primary desktop screen reader in the 2026 survey: JAWS 55.0%, NVDA 32.9%. But 54.1% of respondents are from North America, so conclusions about trends need caution [Verified].
  - Only 74.6% think free or low-cost screen readers are adequate, compared with 78.1% in the previous survey [Verified].
  - 83.9% think "better websites" would help more than "better assistive technology" [Verified].
- **Braille:**
  - The APH/HumanWare Monarch (10 lines × 32 cells) sells for $15,500 [Verified].
  - Single-line braille displays cost roughly $45–112 per cell [Secondhand].
  - The open-source Canute 360 (9 lines × 40 cells) sells for £2,495 (excluding tax) [Secondhand].
  - The often-cited "fewer than 10% of blind people can read braille" rests on very thin sources: a 2022 systematic review found that such figures all trace back to a 1979 report, and **there is currently no reliable data on braille literacy** [Secondhand].
- **AAC (augmentative and alternative communication):**
  - Dedicated communication devices cost about $6,000–8,500 [Secondhand].
  - The open-source Cboard claims to support 46 languages, but they are all machine-translated and rely on volunteers for proofreading [Verified].
  - AsTeRICS Grid's default boards are available in only four languages: English, Spanish, Italian and Portuguese [Secondhand].
- **Sign language:**
  - An ACL 2026 survey catalogs 120 resources covering 35 sign languages, concentrated on ASL, DGS and CSL [Verified]. JWSign covers 98, but its content is only Bible translations [Secondhand, Rechecked]. So "of 300-plus sign languages, only 35 have datasets" was a misreading [Corrected on recheck].
  - The 2018 statement by the World Federation of the Deaf and the World Association of Sign Language Interpreters (WFD–WASLI) is still the main position: signing avatars should not replace human interpreters [Verified]. The European Union of the Deaf's AI policy recommendations of 2026-11-26 call for data collection that is paid, based on revocable consent, and led by Deaf people [Verified, Rechecked].
- **Captions and speech recognition:**
  - Android Live Caption supports up to 15 languages, and is available only on some devices [Verified]. iOS supports 8 languages (18 regional variants) and Windows 10 (21) [Verified, Rechecked]. None of the three supports any African language in same-language live captions; Windows' translated captions include Somali, and Live Transcribe supports some African languages [Secondhand, Rechecked].
  - On 19 African languages, the best zero-shot model has a macro-average word error rate (WER) of 52.3, falling to 31.5 after fine-tuning [Verified]. Open data and models only began to appear in 2025–26 (for example WAXAL, African Next Voices, Omnilingual) [Secondhand, Rechecked].
- **Atypical speech data is locked away or geographically restricted:**
  - UIUC's Speech Accessibility Project recruits only in the US and Canada, and excludes the three states of Illinois, Texas and Washington because of state privacy laws [Verified].
  - The project's roughly 1,500 hours of data can be used only under a data use agreement, and about 65 institutions are using it; openly licensed data accounts for only 8.2% of the hours of dysarthric speech (CANDOR, 17 languages) [Verified, Rechecked].
  - Euphonia's FAQ states that the data is "not available to external teams or companies", and it no longer collects new samples [Verified, Rechecked: the first draft marked this as Secondhand]. Google Project Relate is "not accepting new users for now" [Verified], but it is an app, not a dataset.
- **Cognitive accessibility lacks shared evaluation.** ISO 23859 and ISO 24495-1 have been published, but there are no shared automated checks or benchmarks; Easy-to-Read text generation got a Spanish-language evaluation task only in 2025 (IberLEF CLEARS, 5 teams) [Verified, Rechecked: the first draft said "the first", which overstated the scope]. In WebAIM's survey, respondents with cognitive or learning disabilities make up only 3.0%.
- **Travel data:** of Wheelmap's roughly 21 million places in 2021, 94.5% had no wheelchair accessibility rating [Secondhand].
- **Company sustainability:** Envision (2026-10-05) announced that if it cannot find someone to take over by the end of the year, it will "stop active development of the product on 2026-12-31". The reasons: the glasses can only be sold once, with no recurring revenue, and only about one million users worldwide are willing to pay [Verified]. (Update, 24 Dec 2026: Envision announced that it has found a partner and is arranging the handover; its apps and glasses keep working after 31 Dec. https://www.letsenvision.com/blog/good-news-envision-continues)

### 3.7 AI layer (L7)

**AI used as assistive technology is not yet reliable enough:**
- EgoBlind (NeurIPS 2025) tested 16 multimodal models; the best, GPT-4o, scored 59.3%, compared with 87.4% for humans [Verified]. VIABench in 2026, which includes GPT-5, still shows a clear gap [Verified, Rechecked].
- When 8 blind users tried ChatGPT's live video (ASSETS 2025), they ran into these problems: the model assumes by default that the user can see, it hallucinates, it goes along with whatever the user says, and its spatial and distance information is inaccurate [Verified].
- About 1% of Whisper transcriptions contain fabricated content, 38% of which includes explicitly harmful content, and speakers with aphasia encounter it at a higher rate [Verified].
- In the 2026 survey, 60.1% of screen reader users use AI to generate image descriptions, and only 8.2% do not use AI at all [Verified]. In other words, users already depend on a tool whose output they often cannot verify themselves.

**AI coding produces inaccessible UI by default:**
- arXiv 2611.29822 (2026-11-22): 3 coding agents and 4 models built 90 websites, and none of them was fully accessible (as judged by three automated checkers), with an average of 80.43 violating elements per site; not one baseline run carried out accessibility-specific verification. A general accessibility Skill raised the score by 4.07, but functional correctness fell from 97.44 to 78.43, and token consumption rose by 53% [Verified].
- WebAIM Million 2026: an average of 56.1 errors per page (51 in 2025); pages that use ARIA averaged 59.1 errors, and pages that do not, 42 [Verified].

**Agents and screen readers share one accessibility tree, and incentives are starting to diverge:**
- Some agents read the accessibility tree; Playwright MCP, for example, uses accessibility snapshots [Secondhand]. Others look directly at pixels: OpenAI's computer-use agent "processes raw pixel data" [Verified]. Pixel-based agents weaken the incentive to "write semantic markup".
- OpenAI once advised websites in the documentation for its Atlas browser to "add ARIA labels", but Atlas was shut down in 2026 [Verified].
- A discussion report by the W3C strategy team (2026-10-20, intended to gather discussion, not an official W3C position) says:
  - "Optimizing ARIA for agents may break the human experience."
  - "Semantics, alt text and author intent are not to be repurposed for machines to the detriment of humans."
  - The principles section says "Accessibility for people comes first"; the actions section recommends developing "guidance against prompt injection via ARIA", the roadmap table lists guarding against "prompts in aria-label", and it suggests researching anonymous credentials as an alternative to CAPTCHAs [Verified; checked word for word during the recheck: the two English quotations above match the original].
- **Rules are taking shape but are not yet settled:** the Agentic Web Working Group charter is under W3C Advisory Committee review (until 2027-01-15); APA objects to WebMCP in its current form; when no dedicated description is provided, the WebMCP declarative API uses label and aria-description directly as the descriptions of tool parameters, and issue #286 also proposes adding aria-label [Verified, Rechecked].
- **The collateral harm that anti-scraping measures and bot checks do to assistive technology users "has not yet been assessed"**: the interaction patterns of screen reader users can look like a bot's [Secondhand]. This has been pointed out (for example in a 2026 paper in MDPI Electronics), but no one has measured it [Secondhand, Rechecked].
- **Training data inherits the gap too.** In the Rico dataset, 82% of elements that should have labels lack them; in AndroidControl the figure is 43% [Verified].
- **Model bias:** AccessEval (EMNLP 2025) tested 21 large models; when the prompt contains disability information, the answers are more negative in tone, contain more stereotypes and more factual errors [Verified].

### 3.8 Compliance & market (L6)

- **Conformance claims cannot be verified:**
  - There is more than one study of VPAT accuracy: the 2015 study found that 16 of 17 VPATs did not match the scan results, and 19.6% of 189 checkpoints were reported wrongly [Verified, Rechecked]; two 2020 studies, in Code4Lib and ITAL, also found that vendor claims did not match test results [Secondhand, Rechecked]. [Corrected on recheck: the first draft said "the only one", which was wrong]
  - "53% of federal agencies do not consistently verify that the ICT they buy conforms to 508" is a figure from GSA's FY2023 self-assessment, relayed by GAO; it is not a new GAO finding [Corrected on recheck]. The latest FY2026 assessment: only 26% of agencies almost always verify deliverables, 26% rarely or never do, and agencies report that vendors' accessibility claims are inadequate [Verified, Rechecked]. GAO-27-107934 relays agencies' statements that the information vendors provide is "inconsistent or unreliable" [Verified].
  - GSA's OpenACR (a machine-readable ACR format) had its last commit on 2024-03-12 [Verified, GitHub API]. It has not yet caught up with VPAT 2.5Rev from 2025-04; the companion OpenACR Editor repository still had toolchain updates in 2026-04, and GSA's ACR library will not go live until FY27 [Verified/Secondhand, Rechecked].
  - Monitoring in EU member states: in Poland, 89 of 100 websites had an accessibility statement, and only 1 was correct; in Slovakia, 156 of 237 websites had a statement in the prescribed format, and only 2 were accurate [Secondhand, Rechecked: the first draft took 156 to be the sample size].
  - Neither the EU EAA nor US 508 has third-party product certification; everything rests on self-declaration. ITI, the owner of the VPAT template, states plainly that it does not review, approve or certify any VPAT or ACR [Verified, Rechecked]. South Korea's WA certification mark and China's information accessibility label are third-party certifications, so this gap is limited to the US and the EU [Rechecked].
- **Public enforcement in the US is retreating, and litigation is filling the gap:**
  - The ADA Title II website rule was delayed but not withdrawn: the interim final rule of 2026-04-20 moved the deadlines to 2027-04-26 (local governments with a population of 50,000 or more) and 2028-04-26, and the technical standard is still WCAG 2.1 AA [Verified].
  - 508 still references WCAG 2.0 [Verified].
  - Over the past year, federal agencies tested only about 37% of their public websites, 25% of documents, 5% of software and 4% of hardware; the Department of Homeland Security's 508 staff shrank by 7 people in a year [Verified, GAO-27-107934, 2026-11-19].
  - Litigation: in 2025, federal courts received 3,117 website accessibility lawsuits, up 27% on the previous year [Verified, Seyfarth]. Including New York and California state courts, there were more than 5,000; 64% of defendants had annual revenue under $25 million, and 70% were e-commerce businesses [Verified, UsableNet].
- **EAA enforcement in the EU is still soft:**
  - The only publicly reported fines are against four mid-sized companies in Czechia, €800–1,000 each, for lacking an accessibility statement [Secondhand].
  - On 2026-06-04 a court in Caen, France ordered Carrefour to make its website and app fully accessible within six months, or pay €500 per day; the court found that the 71% conformance Carrefour declared for itself was not enough [Verified].
  - Article 4(5) of the EAA completely exempts microenterprises that provide services; Article 32 allows existing products a transition period until 2030, and self-service terminals can stay in use for up to 20 years [Verified].
- **Overlays (one-click accessibility plugins):**
  - In 2025-04 the FTC issued a final order against accessiBe: a $1 million fine, and a ban on claiming, without evidence, that an automated product can make websites conform to WCAG [Verified].
  - Level Access acquired UserWay for $98.7 million in 2024-03; the press release speaks only of "auto-remediation", never "overlay" [Verified].
  - 2.1% of desktop websites have an overlay installed [Verified, Web Almanac 2025]; the Overlay Fact Sheet, which opposes overlays, has 1,048 signatories [Verified].

### 3.9 Cross-cutting: funding, talent, feedback loops, measurement, language

**Funding and open-source sustainability**

| Project | Evidence |
|---|---|
| Orca | Of 2,420 commits since 2025, 1,967 (81.3%) come from the same maintainer (Igalia); the red and blue teams recomputed this separately and got the same result; excluding about 400 translation commits, the figure is 97.5% [Verified, Rechecked, recomputed 2026-12-14] |
| eSpeak NG | About 53% of 2026 commits come from one person (this share holds only for 2026; across the full history the top contributor is a different author, no longer active, at about 43%); the last release is 1.52.0 (2024-12-12), issue #2329 asking for a new release has been open since 2025-12, and compatibility problems have already appeared downstream [Verified, Rechecked] |
| at-spi2-core | 65 of the last 100 commits come from one person [Verified] |
| ARIA-AT | 251 commits in 2025, 20 in 2026 (2 authors); the Windows AT Driver repository has been archived [Verified] |
| GNOME / Newton | The Sovereign Tech Fund invested €1 million in GNOME as a whole in 2023/24, not specifically in accessibility; Newton is "in some respects still a prototype"; no follow-up funding was found (this means we did not find any; the source does not say so) [Verified, Rechecked]. STA granted Igalia €176,400 for 2026–27 to improve Orca, not including Newton [Verified, Rechecked] |
| NLnet NGI0 | Entrust ended in 2026-01 (its last call had already closed in 2023-12); the last round of the Commons Fund closed on 2026-06-01 (with funds paid out through 2027); NGI0 Review (including WCAG audits) ended on 2026-07-31. The successor, Restack (the press release says €10 million, of which €7 million is grants, through 2030), **still offers accessibility scanning and audit services** (HAN University of Applied Sciences), but has no dedicated assistive technology track [Verified, Corrected on recheck: the first draft said "does not mention accessibility", which was wrong] |
| NVDA | "Mainly funded by grants and donations" [Verified]; NV Access is a registered Australian charity, so its annual reports should be public on the charity register (the register page returned 403 to the script and was not opened) [Secondhand, Corrected on recheck: the first draft said "no public financial reports found"]; 2026 commits are spread across several authors, so it is not single-maintainer; 2,213 open issues (2026-12-14) [Verified, Rechecked] |

**Talent**
- Fewer than 3% of course descriptions in US engineering and computing programs mention accessibility (Teach Access, 2020); about 2.6% of computing faculty teach accessibility (2018). Papers from 2025 still cite the 2018 data, which means there is no newer measurement [Secondhand].
- IAAP says it has "issued more than 11,400 certifications", but this is a count of certificates, not people, and expired ones are included [Secondhand].
- WebAIM 2026 salary survey: an average of $101,688, compared with $109,542 last time; 60.7% of respondents have a disability themselves [Verified]. There is currently no time-series data on hiring for accessibility roles.

**User feedback loops**
- GAO's covert test: between 2025-09 and 2026-02 it submitted accessibility feedback to 23 federal agencies; as of 2026-05, 19 had not given a human reply and 9 had not fixed the problem [Verified].
- Germany's federal conciliation body for disability equality (Schlichtungsstelle BGG) received 436 applications in 2025, and only about 4% concerned the BFSG (the German law implementing the EAA) [Secondhand].
- **There is no public cross-vendor database of barrier reports, and no common format for barrier reports.** In the US, litigation has in effect become the main feedback channel ["Not found"]. What exists is only aggregate figures: Section508.gov publishes per-agency complaint statistics as CSV/JSON (9,581 in total in FY26), and some EU countries publish the number of EAA complaints; in 2018 academics proposed a public barrier-tracking system, but no implementation has been seen [Verified/Secondhand, Rechecked].

**Measurement data**
- Native apps have no ongoing large-scale measurement like WebAIM Million. There are one-off academic scans (about 10,000 Android apps, ACM TACCESS 2020), and vendor reports are mostly manual audits of a few dozen apps [Verified/Secondhand, Corrected on recheck: the first draft said "only manual audits of a few dozen apps"]. Apple's "accessibility nutrition labels" are self-reported by developers, and voluntary [Secondhand].
- No public dataset collects barriers reported by assistive technology users themselves. The existing corpora all come from developers or tools, such as GitHub issues and Chromium bugs [Secondhand].

**Language**
- Authorized translations of WCAG: 14 languages for 2.0, 11 for 2.1, and **only 5 for 2.2** (Catalan, Dutch, French, Italian, Brazilian Portuguese), none of them African. A Hindi translation has been "planned" since 2009 [Verified].
- Many of eSpeak NG's minority languages were built from pronunciation rules found on Wikipedia, without the involvement of native speakers [Secondhand].

---

## 4. China in focus

### 4.1 Law and standards

- **The Barrier-Free Environment Construction Law** (in force since 2023-09-01; 8 chapters, 72 articles) [Verified]
  - Article 32: websites and apps built with public funds "shall **gradually** conform" to the standards; commercial sectors such as news, social media, shopping, healthcare, finance, education and transport are only "**encouraged**".
  - Article 66: for failure to fulfill information and communication obligations, "an order to make corrections within a time limit shall be issued; if corrections are not made by the deadline, a notice of criticism shall be circulated", **with no fine**.
  - Article 67: only telecommunications business operators are fined, in amounts of 10,000 to 100,000 yuan.
- **Announcement No. 46 of 2026-10-30 by the Standardization Administration of China (<span lang="zh-CN">国家标准委</span>)**: all three standards are recommended standards, and they take effect on 2027-02-01 [Verified]:
  - **GB/T 37668—2026** *Information technology — Technical requirements and testing methods for accessibility of Internet content* (<span lang="zh-CN">《信息技术 互联网内容无障碍可访问性技术要求与测试方法》</span>), replacing the 2019 edition. It "fully references" ISO/IEC 40500:2025 (WCAG 2.2), covers web pages and mobile apps, and has three levels, "basic — enhanced — extended" [Verified, The Paper (<span lang="zh-CN">澎湃</span>) government affairs account].
  - **GB/T 36353—2026** *Technical requirements for screen reader software* (<span lang="zh-CN">《读屏软件技术要求》</span>), revised after 8 years.
  - **GB/T 48554—2026** *Accessible publishing — General technical specification for audio and video* (<span lang="zh-CN">《无障碍出版 声频视频通用技术规范》</span>), newly developed.
- **GB/T 46070-2025** *General specification for information accessibility of mobile intelligent terminals* (<span lang="zh-CN">《移动智能终端信息无障碍通用规范》</span>), in force since 2026-03-01 [Verified]. There are also the association standards T/TAF 278–281-2025, covering accessibility and age-friendly adaptation for payment and map navigation [Verified].
- **No mandatory national standard for information accessibility was found** [Unconfirmed: this only means none turned up in searches].
- **"Information accessibility engineer" is not an occupation published by the Ministry of Human Resources and Social Security (<span lang="zh-CN">人社部</span>).** It does not appear in any of the batches of new occupations published in 2019–2026; it is only a term used in the industry [Secondhand].

### 4.2 Screen readers and platforms

- **Mainstream domestic screen readers are all being updated, but all are closed source** (the PC screen reader used in the official evaluations by the Internet Society of China (<span lang="zh-CN">中国互联网协会</span>) is also Zhengdu) [Verified, Rechecked]:
  - Zhengdu: Windows only; four license types (annual subscription, hardware dongle, free public-welfare edition and LAN edition); bundles iFlytek and Langsheng (<span lang="zh-CN">朗声</span>) voices; AI features based on a vivo large model [Verified].
  - Dianming for Android: continuously updated, already adapted for Android 17 [Secondhand].
  - Tiantan: continuously updated; image Q&A now uses vivo's BlueLM (<span lang="zh-CN">蓝心</span>) large model [Secondhand].
  - Baoyi Yueting (<span lang="zh-CN">保益悦听</span>) and Sunshine Screen Reader (<span lang="zh-CN">阳光读屏</span>): records can be found only on download sites, and the latest visible version of Sunshine Screen Reader is from 2023-10 [Unconfirmed].
- **The open-source route is mainly NVDA** (developed in Australia, GPL-2.0), with Chinese support maintained by the nvdacn community [Verified]; NVDA has had native Chinese word segmentation since 2026.3 [Secondhand, Rechecked]. AiSound5, the Chinese voice add-on commonly used in the community, is a GPL wrapper around a precompiled closed-source engine [Verified, Rechecked]. There have also been open-source screen reader prototypes in China, which are now stalled [Secondhand, Rechecked]. Open-source Chinese speech models already exist (for example the Android system TTS engine provided by sherpa-onnx, with about 20 Mandarin voices), but none is designed for screen reader use (high speech rates, characters with multiple readings, character-by-character explanation) [Verified, Rechecked]. TalkBack itself is also open source (Apache-2.0) [Verified, Rechecked].
- **Mini-programs:** developers cannot fix problems in the framework components themselves (such as the picker on Android) [Secondhand, sources somewhat dated]. The recommended national standard GB/T 45395—2025 *Information technology — Accessibility technical requirements for mini-program applications* (<span lang="zh-CN">《信息技术 小程序应用无障碍技术要求》</span>) has been in force since 2025-03-28, but there is no measurement of how well it is met [Verified, Rechecked]. A GitHub issue in 2026-11 reported that the accessibility tree of WeChat mini-programs on HyperOS is empty; but this was an observation by an AI phone agent, not a test with a screen reader, so it counts only as weak evidence [Verified].
- **HarmonyOS:** problems commonly mentioned in developer articles are the screen reader announcing "unknown control" and scrambled focus order [Secondhand]. Whether third-party screen readers can run on HarmonyOS NEXT (<span lang="zh-CN">纯血鸿蒙</span>) **could not be verified in time this round**.
- **CAPTCHAs and payment:**
  - *People's Daily* reported in 2024-04 that slider verification prevents screen reader users from completing operations on their own, and that some apps shuffle the keyboard layout and disable the screen reader, so users cannot enter their passwords [Verified].
  - Fixes mentioned in the same report: Beijing's banking sector has ruled that transactions under 50,000 yuan are exempt from graphic CAPTCHAs; a ride-hailing platform recruited 25 visually impaired testers in 9 cities [Verified].
  - The China Disabled Persons' Federation (<span lang="zh-CN">中国残联</span>, CDPF), in its 2025-09 reply to Suggestion No. 6596 of the National People's Congress (<span lang="zh-CN">全国人大</span>), mentions difficulties with "CAPTCHA" operations and secure password keyboards not being adapted for screen readers; in 2021–2024 MIIT pushed 3,051 websites and apps to complete retrofits [Verified, Rechecked]. A 2025-07 suggestion by the Guangzhou Municipal People's Congress names apps such as the individual income tax app and Yuemiao (<span lang="zh-CN">粤苗</span>), whose slider or graphic CAPTCHAs visually impaired people cannot complete [Verified, Rechecked].
  - Alternatives do exist (voice CAPTCHAs, SMS verification), so strictly speaking what developers cannot fix is the CAPTCHA vendors' SDKs and the framework components themselves, not the whole flow [Rechecked].
  - Enforcement: the law allows procuratorates to bring public-interest litigation; since 2023-09 more than 6,000 accessibility public-interest cases have been handled, and the typical cases that have been published all concern government and public services [Verified, Rechecked].
  - For the widely circulated claim that "90% of visually impaired users run into CAPTCHA problems", no original survey was found [Unconfirmed].

### 4.3 Sign language, age-friendly adaptation and data

- **Signing avatars:** in a 2025-07 article in Sixth Tone, a Deaf scholar at Beijing Normal University pointed out that the Winter Olympics signing avatar lost or distorted a large amount of information, so Deaf people could not understand it; the developers did not deeply involve Deaf people and sign language linguists, and also "polluted the sign language corpus" [Verified]. The 2025 Spring Festival Gala had originally planned to use an avatar, but switched to human sign language interpretation after objections from Deaf people [Verified, Rechecked: CDPF website, 2025-02-05].
- **Age-friendly adaptation:**
  - The relevant standards are still recommended, "neither mandatory nor backed by penalties"; as of 2026-02, only 28 device models had received the broadcasting sector's "Easy TV Viewing" (<span lang="zh-CN">便捷看电视</span>) certification [Verified, Jiemian News (<span lang="zh-CN">界面新闻</span>) 2026-08-18].
  - Only 5.6% of older users actively use the age-friendly versions of apps [Secondhand].
  - Problems named in the blue book include "absence of a certification and assessment mechanism", "emphasis on retrofitting, neglect of operation and maintenance" and "shortage of interdisciplinary talent" [Verified, summary page].
- **Data:** user surveys with concrete numbers did not stop in 2019 [Corrected on recheck]: the *2023 Information Accessibility Survey Report* (<span lang="zh-CN">《2023 年信息无障碍调研报告》</span>; Tencent, CAICT, the China Association of the Blind (<span lang="zh-CN">中国盲协</span>) and others, 2023-05) has 2,828 valid questionnaires and 58 in-depth interviews, and cites Tencent CDC's 2022 survey of people with disabilities (visually impaired N=2,268), but none of the raw data has been made public [Verified, Rechecked]. Earlier surveys are from 2018 (1,200 responses) and 2019 (942 responses) [Secondhand]. The knowledge base of the Information Accessibility Research Institute (<span lang="zh-CN">信息无障碍研究院</span>) has no documents whose subject is CAPTCHAs, mini-programs, open-source tools or datasets [Verified]. Official evaluations are one PDF per site (Internet Society of China, several in 2025), with no aggregated data [Verified, Rechecked]. Public data consists only of scattered academic crawls, such as scan data for 145 Chinese museum websites (MIT license, 2023) [Verified, Rechecked].

### 4.4 China-specific gaps

1. There is no open Chinese accessibility landscape. Qianzhan's map focuses on physical products, and its data sources are wrongly cited; the Chinese awesome list has not been updated for five years.
2. Mainstream domestic screen readers are all closed source and depend on vendors' voices and large models; the open-source route relies mainly on the NVDA Chinese community, and there is still no open-source Chinese speech designed for screen reader use [Rechecked].
3. There is no continuously maintained, issue-level, reproducible open dataset or benchmark of Chinese accessibility evaluations, only scattered academic crawls. Official evaluation results are one PDF per site, not a dataset [Rechecked].
4. Platform-layer barriers (mini-program framework components, slider CAPTCHAs, secure keyboards) have to be fixed by the platforms or the CAPTCHA vendors; individual developers can only work around them. For HarmonyOS adaptation and custom-drawn UI, no sufficiently solid Chinese cases were found this time [Rechecked].
5. Mainly soft law: the law requires only "gradual conformance", with no fines, and the standards are all recommended. There is a gap between compliance and real usability.
6. Disabled people are not involved enough, and user data is not open. Signing avatars are the most typical example; the latest large-sample survey is from 2023, and its raw data has not been made public [Rechecked].

---

## 5. Ranking the gaps

Ranking basis: breadth of impact × strength of evidence × whether the gap can be closed.

| # | Gap | Impact | Evidence | Who can close it | Small entry point |
|---|---|---|---|---|---|
| 1 | **No standard way to automatically verify screen reader output** (AT interoperability testing) | All Web and app users | Strong | W3C BTT Working Group, browser vendors, screen reader vendors, funders | An open-source tool that runs NVDA/Orca in CI and asserts on the spoken text |
| 2 | **AI coding produces inaccessible UI by default** | More and more new code is written by AI | Strong (WebAIM 2026, arXiv 2611.29822) | Coding agent vendors, benchmark authors | Agents include accessibility checks by default; build an accessibility benchmark that does not sacrifice functional correctness |
| 3 | **Interfaces that do not go through the DOM have no path** (Canvas, custom-drawn UI, games, mini-programs) | Flutter web, online document apps, games, Chinese super-apps | Strong | WICG/browsers, the Flutter team, AccessKit, platforms | AccessKit's Web adapter; an evaluation of mini-program accessibility trees |
| 4 | **Core open-source assistive technology and infrastructure depend on single maintainers and lack long-term funding** | Linux users, everyone who depends on eSpeak/AT-SPI | Strong | STF/STA, NLnet, operating system vendors | A maintainer health dashboard (can be built together with the landscape) |
| 5 | **Conformance claims cannot be verified, and the feedback loop is broken** | Buyers, users | Strong | GSA/ITI, the EU, W3C | An open barrier report format and public, issue-level barrier data |
| 6 | **Document accessibility** (PDF, academic papers) | Education, research, government | Strong | Open-source auto-tagging tools, publishers, arXiv | PDF auto-tagging and UA-2 validation |
| 7 | **Mobile and native apps lack a normative method for determining conformance and ongoing measurement** | Users who mainly use phones | Medium-strong | Academia, app stores, standards bodies | An open crawl: "a Million for apps" |
| 8 | **Multilingual support and low-resource languages** (including open-source Chinese screen reader voices and OCR) | Most people in the world | Strong | Regional NLP communities, governments, vendors | Open-source speech and OCR components for Chinese screen readers |
| 9 | **Atypical speech and sign language data is locked away or scarce** | People with speech disabilities, Deaf people | Strong | Research institutions, Deaf-led organizations | Deaf-led dataset governance |
| 10 | **Cognitive accessibility lacks norms and shared evaluation** | People with cognitive disabilities, older people | Medium | Academia, W3C COGA | An evaluation set for Easy-to-Read text generation |
| 11 | **The landscape itself is missing** (an open-data accessibility landscape) | Everyone who wants to enter this field | Strong | Communities, foundations | A bilingual Chinese–English version built with `cncf/landscape2` |
| 12 | **China: soft law, platform-layer barriers, stale data** | Disabled people in China (commonly cited as about 85 million) and older people [Secondhand] | Medium-strong | Platforms, research associations, standards bodies | Release evaluation tools and datasets before GB/T 37668—2026 takes effect |

---

## Appendix 1: Claims corrected during fact-checking

| Common claim | What is actually the case |
|---|---|
| "APCA is the contrast algorithm of WCAG 3" | It was removed in 2023-07; the 2026-09 draft says "to be determined" |
| "WCAG 3 comes out in 2026" | Still a Working Draft; expected to enter Candidate Recommendation in Q4 2027 and become a Recommendation around 2029 |
| "Automation can find 57% of WCAG issues" | That is the "share of issues by count" from Deque's own tools, not coverage of success criteria; in the GDS experiment the best single tool found 41% |
| "Web accessibility is getting better year by year" | It regressed in 2026 (95.9%, compared with 94.8% the year before) |
| "The ADA Title II deadline is April 2026" | Extended to 2027-04-26 and 2028-04-26; the rule was not withdrawn, and the standard did not change |
| "accessiBe settled in January 2025" | What was announced in January was a proposed order; the final order came on 2025-04-21 |
| "The EAA requires every website to provide a feedback mechanism" | That is a requirement of the Web Accessibility Directive for the public sector; what the EAA provides for is complaint procedures and standing to bring proceedings |
| "Japan made website accessibility mandatory in 2024" | What became mandatory is "reasonable accommodation"; website accessibility is still only an obligation to make efforts [Secondhand] |
| "Germany, Spain and France have issued the first EAA fines" | Very likely fabricated; public reports mention only small fines in Czechia |
| "NVDA has overtaken JAWS" | In the 2026 survey, JAWS has 55.0% and NVDA 32.9%, but the sample over-represents North American users |
| "Level Access acquired UserWay in 2026" | It was completed back in 2024-03 |
| "STF invested €1 million in GNOME accessibility" | That €1 million covered all of GNOME's work in 2023/24 |
| "Information accessibility engineer is an official occupation" | It is not; it is only a term used in the industry |
| "CAICT publishes an information accessibility white paper every year" | There has been no new edition since 2022; it now publishes a bulletin instead |
| "The HarmonyOS screen reader covers 30 million visually impaired users" | There is no source, and it contradicts the commonly cited figure of "17 million visually impaired people" |
| "Envision glasses can still be bought" | Sales have stopped; if no one takes over, development stops on 2026-12-31 |
| "Accessibility Insights supports Android" | It was retired in 2023 |
| "The successor Restack does not mention accessibility" (this document's first draft) | Restack still offers accessibility scanning and audit services; it just has no dedicated funding for assistive technology [Rechecked] |
| "Of 300-plus sign languages, only 35 have datasets" (this document's first draft) | 35 is the scope of one survey; JWSign alone covers 98 (Bible translations only) [Rechecked] |
| "Chinese surveys of visually impaired users with numbers stopped in 2019" (this document's first draft) | There is a 2023 survey report with 2,828 questionnaires [Rechecked] |
| "The only study of VPAT accuracy is from 2015" (this document's first draft) | There are at least two more from 2020 [Rechecked] |
| "GAO found that 53% of agencies do not verify" (this document's first draft) | 53% is a figure from GSA's FY2023 self-assessment; in FY2026, 26% almost always verify [Rechecked] |
| "AccessKit's only source of funding is GitHub Sponsors" (this document's first draft) | Google has funded it since 2021 [Rechecked] |
| "Only 9.5% of German public-sector PDFs conform" (this document's first draft) | The sample is PDFs from 76 websites, and 9.5% refers to passing PAC's machine checks [Rechecked] |

---

## Appendix 2: Main sources

**Existing maps**
- Forrester Landscape Q2 2025: https://www.forrester.com/report/the-digital-accessibility-platforms-landscape-q2-2025/RES183701
- Gartner MQ 2026 (vendor press release): https://www.prnewswire.com/news-releases/level-access-named-a-leader-in-the-2026-gartner-magic-quadrant-for-digital-accessibility-platforms-302899955.html
- Sapphire Ventures: https://sapphireventures.com/blog/digital-accessibility-series-part-3-vendor-landscape/
- Perkins Vol I: https://hpod.law.harvard.edu/wp-content/uploads/2026/07/20230913_DisabilityTechWhitepaper_vF.pdf
- Perkins Vol II: https://hpod.law.harvard.edu/wp-content/uploads/2026/07/DisabilityTech_research_Volume2_a11y.pdf
- AT2030 map: https://at2030.org/at-innovators/map/
- AgeTech Market Map: https://thegerontechnologist.com/
- Tracxn: https://tracxn.com/d/sectors/assistive-tech/__1thMI1y-lLgapPWHy5m686FoqmHcuv5UQtZUM--KqgE
- InkludX: https://www.inkludx.com/en/knowledge/article/who-invests-in-disability-tech-work-inclusion
- W3C tools list: https://www.w3.org/WAI/test-evaluate/tools/list/ (the data is on GitHub in `w3c/wai-evaluation-tools-list`)
- awesome-a11y: https://github.com/brunopulis/awesome-a11y
- Qianzhan panorama map: https://www.qianzhan.com/analyst/detail/220/251231-40768315.html
- Qianzhan industry chain: https://www.qianzhan.com/analyst/detail/220/251215-d5c54775.html
- CAICT white paper 2022: https://pdf.dfcfw.com/pdf/H3_AP202205251567788107_1.pdf
- CNCF landscape2: https://github.com/cncf/landscape2

**Standards, platforms and testing**
- WCAG 3 history: https://www.w3.org/standards/history/wcag-3.0/ ; introduction: https://www.w3.org/WAI/standards-guidelines/wcag/wcag3-intro/
- ARIA 1.3: https://www.w3.org/standards/history/wai-aria-1.3/
- ACT implementations: https://www.w3.org/WAI/standards-guidelines/act/implementations/
- WCAG2ICT: https://www.w3.org/TR/wcag2ict-22/
- EN 301 549 V4.1.1: https://nda.ie/news/en301549-published
- Interop 2026: https://hacks.mozilla.org/2026/02/launching-interop-2026/
- Newton/Orca: https://codeberg.org/WaylandNewton/orca
- AccessKit: https://github.com/AccessKit/accesskit
- Flutter web accessibility: https://docs.flutter.dev/ui/accessibility/web-accessibility ; issue: https://github.com/flutter/flutter/issues/197346
- Godot 4.5: https://godotengine.org/releases/4.5/
- shadcn changelog: https://ui.shadcn.com/docs/changelog
- GDS tools experiment: https://accessibility.blog.gov.uk/2017/02/24/what-we-found-when-we-tested-tools-on-the-worlds-least-accessible-webpage/
- Deque 57%: https://www.deque.com/blog/automated-testing-study-identifies-57-percent-of-digital-accessibility-issues/
- axe-core rules: https://github.com/dequelabs/axe-core/blob/develop/doc/rule-descriptions.md
- AT Driver: https://w3c.github.io/at-driver/
- WebAIM Million: https://webaim.org/projects/million/
- Web Almanac 2025: https://almanac.httparchive.org/en/2025/accessibility
- Screen Reader User Survey #11: https://webaim.org/projects/screenreadersurvey11/
- Academic PDFs: https://arxiv.org/abs/2410.03022 ; arXiv HTML: https://arxiv.org/html/2605.16562v1

**Assistive technology and AI**
- WHO 2022 report: https://www.who.int/news/item/16-05-2022-almost-one-billion-children-and-adults-with-disabilities-and-older-persons-in-need-of-assistive-technology-denied-access--according-to-new-report
- WHO fact sheet: https://www.who.int/news-room/fact-sheets/detail/assistive-technology
- WHA79 progress report: https://apps.who.int/gb/ebwha/pdf_files/WHA79/A79_26-en.pdf
- Vispero prices: https://store.vispero.com/collections/all
- APH Monarch: https://www.aph.org/product/monarch/
- Cboard: https://www.cboard.io/en/
- WFD–WASLI statement: https://wfdeaf.org/news/wfd-wasli-issue-statement-signing-avatars/
- Survey of sign language resources: https://arxiv.org/abs/2606.19352
- Android Live Caption: https://support.google.com/accessibility/answer/9350862
- ASR for African languages: https://arxiv.org/abs/2606.02375
- Speech Accessibility Project: https://speechaccessibilityproject.beckman.illinois.edu/
- Project Relate: https://sites.research.google/relate/
- Envision: https://www.letsenvision.com/blog/all-we-had-as-far-as-we-could
- EgoBlind: https://arxiv.org/abs/2503.08221
- ChatGPT live video study: https://arxiv.org/abs/2508.03651
- Whisper hallucinations: https://arxiv.org/abs/2402.08021
- Vibe coding accessibility study: https://arxiv.org/abs/2611.29822
- Missing labels in GUI datasets: https://arxiv.org/abs/2611.16107
- W3C report on the AI era: https://www.w3.org/2026/10/w3c-and-state-of-web-in-ai-era.html
- OpenAI CUA: https://openai.com/index/computer-using-agent/ ; Atlas: https://openai.com/index/introducing-chatgpt-atlas/
- AccessEval: https://arxiv.org/abs/2509.22703

**Policy, market and collaboration**
- ADA Title II: https://www.ada.gov/resources/2024-03-08-web-rule/
- Seyfarth analysis: https://www.adatitleiii.com/2026/04/doj-extends-ada-title-ii-website-accessibility-deadlines-for-governmental-entities-but-litigation-and-compliance-risks-remain/
- Seyfarth on 2025 lawsuits: https://www.adatitleiii.com/2026/03/federal-court-website-accessibility-lawsuit-filings-bounce-back-in-2025/
- UsableNet: https://blog.usablenet.com/ada-web-lawsuit-trends-2026 ; https://blog.usablenet.com/inside-the-2026-midyear-numbers-where-digital-accessibility-litigation-is-going
- Section 508: https://www.access-board.gov/ict/ ; FY25 assessment: https://www.section508.gov/blog/understanding-fy25-assessment/
- GAO-27-107934: https://files.gao.gov/reports/GAO-27-107934/index.html
- EAA text: https://eur-lex.europa.eu/eli/dir/2019/882/oj/eng
- Carrefour case: https://www.faire-face.fr/2026/06/11/pour-le-tribunal-judiciaire-de-caen-laccessibilite-des-sites-de-e-commerce-doit-etre-totale/
- FTC accessiBe: https://www.ftc.gov/news-events/news/press-releases/2025/04/ftc-approves-final-order-requiring-accessibe-pay-1-million
- Overlay Fact Sheet: https://overlayfactsheet.com/en/
- Level Access acquisition of UserWay: https://www.levelaccess.com/news/level-access-completes-acquisition-of-userway-signaling-the-next-evolution-of-digital-accessibility/
- WebAIM salary survey: https://webaim.org/projects/salary2/
- GNOME STF: https://blogs.gnome.org/tbernard/2025/04/11/gnome-stf-2024/
- NLnet: https://nlnet.nl/entrust/index.html ; https://nlnet.nl/NGI0/review/ ; https://nlnet.nl/news/2026/20260131-restack.html
- WCAG translations: https://www.w3.org/WAI/standards-guidelines/wcag/translations/
- German conciliation body: https://kobinet-nachrichten.org/2026/12/02/10-jahre-schlichtungsstelle-bgg-bilanz-und-entwicklung/

**China**
- Barrier-Free Environment Construction Law: https://www.spp.gov.cn/spp/fl/202306/t20230628_618991.shtml (returned 405 to the script); version on the Chinese government website: https://www.gov.cn/yaowen/liebiao/202306/content_6888910.htm
- The three national standards (the Institute's monthly report): https://www.aar.org.cn/news_content?id=1060 ; The Paper: https://www.thepaper.cn/newsDetail_forward_34588340
- GB/T 46070-2025: https://www.aar.org.cn/news_content?id=991
- Information accessibility joint conference, top ten developments of 2025: https://capa.run/news_content?id=314
- The Institute's knowledge base: https://www.aar.org.cn/knowledge
- Zhengdu Screen Reader: https://zdsr.com/
- People's Daily report (republished): http://news.iqilu.com/china/gedi/2024/0429/5643811.shtml
- Sixth Tone on signing avatars: https://www.sixthtone.com/news/1017316
- Jiemian News on age-friendly adaptation: https://www.jiemian.com/article/14940343.html
- CAICT *Information Accessibility Updates*: http://www.caict.ac.cn/kxyj/qwfb/qwsj/202509/P020250904598564528044.pdf

**Added in the 2026-12-14 recheck**
- Study of automated testing coverage (UAIS 2025): https://doi.org/10.1007/s10209-025-01263-x
- ARIA-AT meeting minutes (2026-05-06): https://www.w3.org/2026/05/06-aria-at-irc
- VIABench: https://arxiv.org/abs/2607.14660
- WebMCP issue #286: https://github.com/webmachinelearning/webmcp/issues/286
- Chrome HTML-in-Canvas: https://developer.chrome.com/blog/html-in-canvas
- WCAG2Mobile: https://www.w3.org/TR/wcag2mobile-22/
- GTK 2026 hackfest: https://blogs.gnome.org/gtk/2026/02/06/gtk-hackfest-2026-edition/
- eSpeak NG release issue: https://github.com/espeak-ng/espeak-ng/issues/2329
- NLnet Restack: https://nlnet.nl/restack/
- Section 508 FY2026 assessment: https://www.section508.gov/manage/section-508-assessment/2026/reading/
- ITI on the VPAT: https://www.itic.org/policy/accessibility/vpat (returned 403 to the script)
- US Department of Justice interim final rule (2026-04-20): https://www.federalregister.gov/documents/2026/04/20/2026-07663/extension-of-compliance-dates-for-nondiscrimination-on-the-basis-of-disability-accessibility-of-web
- Expert evaluation of AI audio description: https://arxiv.org/abs/2611.29658
- MAIDR: https://github.com/xability/maidr
- European Union of the Deaf AI policy recommendations: https://www.eud.eu/ai-policy-recommendations-artificial-intelligence-and-deaf-communities/
- CANDOR dysarthric speech corpus: https://arxiv.org/abs/2611.28930
- WCAG 2.2 Reading Level: https://www.w3.org/WAI/WCAG22/Understanding/reading-level.html
- nvdacn AiSound5: https://github.com/nvdacn/AiSound5
- *2023 Information Accessibility Survey Report*: https://www.aar.org.cn/knowledge/accessibility-survey-2023
- CDPF reply to Suggestion No. 6596: https://www.cdpf.org.cn/ztzl/lhycwqzt/qglhjytafw/2025nlhjytablfwgk/qgrdjyblfw2025/e3a788f133194e959a7e8ea2aee93c41.htm

---

**Not verified in time this round** (another round can be run if needed):
- Whether third-party screen readers can run on HarmonyOS NEXT (the recheck found only claims on forums and Weibo; still unverified)
- The latest survey by the China Association of the Blind (the recheck found the 2023 survey report in which the China Association of the Blind took part; the raw data has not been made public)
- What exactly CAICT's "industry system map" contains
- The number of entries on the AT2030 map
- ARIA-AT's funders: rechecked; the main funder withdrew in 2025-12
- Whether Newton was merged upstream in 2026: rechecked; it was not
- Details of the regulations in South Korea and Brazil
