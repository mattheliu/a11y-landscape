<a href="../缺口红蓝队交叉验证_2026-12-14.md" lang="zh-CN" hreflang="zh-CN">简体中文</a> | English

# Red/blue team cross-check of the 22 gaps

> Translated from the Chinese original; where the two differ, the Chinese original prevails. Where the original gave an English-language source's words in Chinese, they are translated back here: such quotations are not the source's exact wording, so follow the link for the original.

> Date: 2026-12-14
> Scope: the 22 entries in the landscape's "Gaps" zone (`fragments/00-gaps.yml`, `data.yml`), and [the research report](accessibility-ecosystem-and-gaps_2026-12.md) they are based on.
> Result: all 22 gaps are kept. Every description was rewritten (mostly narrowing claims or updating numbers); 10 got new main evidence and 4 were renamed. For 1 of them (long-term funding for open-source AT), both teams overturned the core claim, and it was rewritten around only the parts that still hold. In addition, 14 factual errors were found in the report; they have been corrected in place and marked [Rechecked].

---

## 1. Method

- **Grouping:** The 22 gaps were split into 5 batches, and each batch was given to two independent agents that could not see each other's results.
  - **Red team:** looks only for counter-evidence, outdated information, misreadings and exaggeration, and gives a judgment of "holds / overstated / does not hold".
  - **Blue team:** looks only for supporting evidence, reopens every cited source to check it against the original, and recommends the strongest single piece of public evidence.
- **Requirements:** Read-only, no changes to project files; every piece of evidence notes whether "the original was opened" or "only a search snippet was seen"; any number that can be recomputed through an API is recomputed (GitHub, GitLab, Maven, npm).
- **Ruling:** Once both teams' reports were in, I ruled on each entry. Where the two teams conflicted or the evidence came only from snippets, I checked again myself (see section 4). Every newly added evidence link was actually visited.
- **Limitations:**
  - Several agents ran out of search quota partway through. The Chinese-language searches in batches 2 and 3 and the Gitee and arXiv searches in batch 5 are all incomplete, so conclusions of the "found nothing" kind are weaker as a result.
  - Evidence marked "snippet" was not opened in the original and can only serve as a lead.
  - This is still one round of checking, not peer review. The agents' reports are model output; I accepted only the parts that could be traced to a specific original source or API result.
  - Three sources are unfriendly to scripted access: the Internet Society of China (<span lang="zh-CN">中国互联网协会</span>) evaluation PDF (timed out from this machine), ITI's VPAT page (403) and the Supreme People's Procuratorate (<span lang="zh-CN">最高检</span>) website (405). The first two were opened by agents; for the law text from the Supreme People's Procuratorate, the version on the Chinese government portal (<span lang="zh-CN">中国政府网</span>) was used instead.

## 2. Summary table

Evidence strength is the post-recheck judgment of the rewritten claim: **Strong** = directly supported by a primary source; **Medium** = the core holds, but part of it rests on "found nothing" or secondhand material; **Weak** = the evidence is currently insufficient.

| # | Gap | Red team | Blue team | Ruling | Strength |
|---|---|---|---|---|---|
| 1 | Automated screen-reader output testing | Holds; wording overstated | Holds | Kept, rewritten: "no standard, vendor-implemented way" | Strong |
| 2 | Checkers beyond one engine, with ground truth | Overstated | Holds; evidence needs replacing | Rewritten, main evidence replaced (2017 GDS → 2025 study) | Medium–strong |
| 3 | Accessible-by-default AI coding | Holds; causation overstated | Holds | Kept, narrowed | Medium–strong |
| 4 | Reliable AI visual description | Holds; numbers need updating | Holds | Kept, numbers and sources updated | Strong |
| 5 | Rules for agents sharing the accessibility tree | Holds; needs updating | Holds | Kept, 2026 developments added | Medium |
| 6 | Canvas & self-drawn UI | Overstated (partly outdated) | Holds; recent developments need adding | Kept, narrowed to "no cross-engine standard path" | Strong |
| 7 | A conformance method & measurement for native apps | The "standards" half is overstated | The "standards" half is overstated | Rewritten, renamed: conformance method & measurement | Medium |
| 8 | Linux & Wayland accessibility stack | Overstated; needs narrowing | Holds | Kept, narrowed to the Newton architecture | Strong |
| 9 | Single-maintainer core AT | Holds; NVDA does not fit | Holds; NVDA does not fit | Kept, NVDA removed | Strong |
| 10 | Long-term funding for open-source AT (formerly "funding gap") | **Original claim does not hold** | **Original claim does not hold** | Rewritten, renamed: long-term funding for open-source AT | Medium–weak |
| 11 | Verifiable conformance reports | Overstated; needs a regional limit | Holds; two points to change | Kept, limited to the US and EU | Strong |
| 12 | Barrier feedback loop & open data | Holds; needs narrowing | Half strong, half rests on "found nothing" | Kept, wording corrected | Medium |
| 13 | PDF & scholarly document remediation | Holds; several figures misframed | Holds | Kept, main evidence replaced (US Department of Justice) | Strong |
| 14 | Charts & audio-description tooling | **Original claim outdated** | Half holds | Rewritten | Medium |
| 15 | Captions & ASR for low-resource languages | Holds; needs narrowing | Holds | Kept, limited to "same-language live captions" | Strong |
| 16 | Sign-language data with Deaf-led governance | **Misreading** | Misreading; the governance part holds | Rewritten, focus moved from "number of datasets" to "consent and governance" | Medium–strong |
| 17 | Open atypical-speech data | Holds; evidence did not match | Holds | Kept, main evidence replaced (CANDOR) | Strong |
| 18 | Cognitive accessibility standards & evaluation (formerly "tools & evaluation") | Overstated | Overstated | Rewritten, renamed: standards & evaluation | Medium |
| 19 | Open-source Chinese screen reader & TTS | Overstated | Medium | Rewritten | Medium |
| 20 | Chinese a11y dataset & benchmark | One error | One error | Rewritten, corrected "the surveys stop in 2019" | Medium |
| 21 | Platform-level barriers in China | Holds; the new standard needs adding | The barriers hold; "can't be fixed" is overstated | Kept, renamed (self-drawn UI → secure keypads) | Strong / Medium |
| 22 | An open Chinese a11y landscape | Holds | Holds | Kept, second source replaced | Strong |

## 3. Per-gap rulings

Each entry lists: the reason for the ruling, what changed, the new evidence ("original" = opened and checked; "snippet" = seen only in search results), and what remains uncertain.

### 1. Automated screen-reader output testing

- **Reason:** The original wording said "no mature method", but open-source drivers (such as Guidepup) do exist; they just haven't reached 1.0. What is really missing is a standardizable interface implemented by the screen-reader vendors themselves.
- **Changes:** The wording changed to "no standard, vendor-implemented way"; added "ARIA-AT commits fell from 251 to 20, and it lost its main funder". The second source was replaced with the ARIA-AT meeting minutes of 2026-05-06.
- **Evidence:** AT Driver is still an Editor's Draft (2026-11-26), with no FPWD and no implementation report (original); commit counts for the ARIA-AT main app (recomputed with the GitHub API); the minutes' record of the funder leaving and of staff shortages (original).
- **Uncertain:** None.

### 2. Checkers beyond one engine, with ground truth

- **Reason:** "Most tools are built on axe-core" is overstated: IBM Equal Access, Alfa and QualWeb are all independent engines. What holds is that "the most-used free tools" (Lighthouse, Accessibility Insights) are all based on axe-core. The main evidence, GDS, dates from 2017.
- **Changes:** The main evidence was replaced with a 2025 study in the UAIS journal (automated checkers together cover only about one sixth of WCAG success criteria, and it calls for a benchmark). "No benchmark" became "no continuously maintained, independent benchmark covering all of WCAG". GDS was demoted to background.
- **Evidence:** The UAIS paper (original, DOI accessible); the axe-core rule table (original). Counter-evidence: ACT test cases and a 2026 benchmark on arXiv exist, but neither covers all of WCAG (snippet).
- **Uncertain:** The "continuously maintained" judgment rests on finding nothing, so it is of medium strength.

### 3. Accessible-by-default AI coding

- **Reason:** The core holds, but the original wording "baseline runs never do accessibility checks" is easily read as "all agents", and the causation implied behind "the first regression in six years" is also overstated.
- **Changes:** Changed to "coding agents don't run accessibility checks by default"; "none fully accessible" changed to the more accurate "none passed three automated checkers". WebAIM considers AI-generated code "possibly" one of the causes; that is WebAIM's speculation, not a measured finding.
- **Evidence:** arXiv 2611.29822 (original); WebAIM Million 2026 (original); axe's MCP server has to be enabled manually (original).
- **Uncertain:** The main evidence is a preprint.

### 4. Reliable AI visual description

- **Reason:** Holds. "About 60%" refers to GPT-4o-era models; a new 2026 benchmark that includes GPT-5 still shows a clear gap.
- **Changes:** Now states "the best of 16 models, GPT-4o, at 59.3%; humans at 87.4%"; the second source was changed from an 8-person qualitative study to VIABench.
- **Evidence:** EgoBlind (original); VIABench, arXiv 2607.14660 (original, title checked).
- **Uncertain:** "Blind users often find it hard to verify for themselves" comes mainly from a small-sample study (8 people) and a user survey (60.1% use AI to generate image descriptions); it remains in the entry.

### 5. Rules for agents sharing the accessibility tree

- **Reason:** Holds, but 2026 brought new developments: the Agentic Web Working Group charter is in W3C Advisory Committee review (until 2027-01-15), and APA opposes WebMCP in its current form. Where there is no dedicated description, WebMCP's declarative API uses label and aria-description directly as tool parameter descriptions, which is a concrete example of "sharing the accessibility tree".
- **Changes:** The entry now uses the W3C discussion paper's own words ("Accessibility for people comes first", "guidance against prompt injection via ARIA"); the second source was replaced with WebMCP issue #286. "No empirical research yet on collateral harm from anti-scraping measures" changed to "has been pointed out, but no one has measured it".
- **Evidence:** The W3C discussion paper (original, checked word for word); WebMCP #286 (original, GitHub API); a related paper in MDPI Electronics, 2026 (snippet).
- **Uncertain:** The positions on the charter and on WebMCP are still shifting and need rechecking in six months.

### 6. Canvas & self-drawn UI

- **Reason:** The core holds, but three points are overstated or outdated:
  - Flutter has `ensureSemantics()`, which developers can turn on in code, so the accurate statement is "off by default".
  - Chrome 157 (2026-11) enables HTML-in-Canvas by default, so DOM drawn into a canvas enters the accessibility tree.
  - The web target of Compose Multiplatform 1.9 already has accessibility on by default.
- **Changes:** Narrowed to "no cross-engine standard path", stating that HTML-in-Canvas covers only DOM drawn into a canvas and only in Chromium; added that AccessKit's web prototype branch has been stalled since 2024.
- **Evidence:** Flutter documentation (original, updated 2026-10-23); flutter#197346 triaged as P3 (original); AccessKit README (original); AOM status page (original); Chrome blog (original); Compose 1.9 release notes (original, red team).
- **Report correction:** The first draft said "AccessKit's only visible funding source is one person's GitHub Sponsors". That is wrong: Google funded it starting in 2021 (the AUTHORS file and the commit history from 2021-09).

### 7. A conformance method & measurement for native apps

- **Reason:** Both teams agreed that the "standards" half is overstated: the ADA Title II rule and EN 301 549 already require apps to meet WCAG. What is missing is a normative conformance method for native apps at the W3C level (WCAG2ICT is a Working Group Note; WCAG2Mobile is still a 2025-05 draft). The "measurement" half holds, but "only manual audits of a few dozen apps" is wrong: a one-off academic scan covered about 10,000 Android apps (ACM TACCESS 2020).
- **Changes:** Renamed and rewritten; the main evidence was replaced with WCAG2Mobile and the second source with WCAG2ICT, so the two are no longer the same link.
- **Evidence:** WCAG2ICT, WCAG2Mobile, ada.gov (original); Accessibility Insights for Android discontinued (microsoft/accessibility-insights-web#6744, original); the study of about 10,000 apps (UW CREATE abstract page, original).
- **Report correction:** The first draft said "Google ATF has no official release", which is inaccurate: there are no releases on GitHub, but Google Maven has 3.1 through 4.1.1, last updated 2024-03-29.

### 8. Linux & Wayland accessibility stack

- **Reason:** Holds, but needs narrowing: Orca, relying on AT-SPI and the KeyboardMonitor interface available since GNOME 48, already works on Wayland. What is missing is Newton, the new sandbox-oriented architecture, which is still out of tree.
- **Team conflict and ruling:** The red team said "the three forks were still being updated in 2026-08"; the blue team said "the three forks stopped in mid-2024". I opened the experimental Orca's README to check: it points to three forks on GNOME GitLab and freedesktop, and the last commit on the `accessibility` branch of wayland-protocols is from 2024-05-30 (checked via the API). What was still being updated in 2026-08 is the experimental Orca itself. The blue team was right.
- **Changes:** Now states "the three forks stopped in mid-2024"; the second source was replaced with the notes from GTK's 2026 hackfest ("concerned about the state of AccessKit"; AT-SPI is still the default on Linux).
- **Evidence:** The experimental Orca on Codeberg (original); the GTK hackfest notes (original); the Sovereign Tech Agency page: its 2023–24 investment in GNOME has ended, and separately €176,400 goes to Igalia in 2026–27 to improve Orca, not including Newton (original).
- **Uncertain:** The milestones of STA's investment in KDE (2026–27) have not been published and may include accessibility.

### 9. Single-maintainer core AT

- **Reason:** Holds for Orca, at-spi2-core and eSpeak NG; NVDA does not fit: its 2026 commits are spread across several authors, and its problem is money, not a single person.
- **Recomputed (2026-12-14):**
  - Orca: of 2,420 commits since 2025-01, 1,967 (81.3%) come from one person; the two teams recomputed this independently and got the same result; excluding about 400 translation commits, it is 97.5%.
  - at-spi2-core: 65 of the last 100 commits come from one person, matching the first draft.
  - eSpeak NG: the figure of about 53% holds only for 2026 (the two teams got 53.4% and 54.2%; the difference comes from when they counted); over the full history, the largest share, about 43%, belongs to a different author who is no longer active. There has been no release since 1.52.0 (2024-12-12), and issue #2329 asking for a new release has been open since 2025-12.
- **Changes:** Removed NVDA (moved to entry 10) and stated the counting windows; the second source was replaced with eSpeak NG #2329. The entry says "over half" rather than giving an exact percentage.
- **Uncertain:** Commit counts are only an approximate measure: habits around splitting commits affect the ratios. Orca's main maintainer is employed by Igalia; this is a concentration risk, not an abandoned project.
- **Report correction:** The first draft said "no public financial reports found" for NV Access, which may be wrong: it is a registered Australian charity, so its annual reports should be public in the charity register (the register page returned 403 to scripts and was not opened).

### 10. Long-term funding for open-source AT (formerly "open-source accessibility funding gap")

- **Reason:** Both teams overturned the original claim. The first draft said "the successor programs don't mention accessibility", but NLnet's Restack page states that it offers "accessibility scans and security audits", and the service table of the Open Internet Stack also includes WCAG audits by HAN University of Applied Sciences. The first draft had looked only at Restack's press release.
- **What still holds:**
  - Funding has shrunk: Restack offers €7 million in total through 2030 (the press release says €10 million), whereas Commons Fund had previously committed 21.6 million and Entrust 9.6 million.
  - Accessibility is offered only as an audit service; there is no grant line dedicated to assistive technology.
  - Other funding is mostly for single projects over one or two years, such as STA's 2026–27 funding for Orca; NVDA relies on grants and donations.
- **Changes:** Renamed and rewritten, and the region changed from EU to global (NVDA and STA added); the main evidence was replaced with the Restack page, and the second source is the NGI0 Review page (Review ended on 2026-07-31 and had included WCAG audits).
- **Uncertain:** This is the weakest of the 22 entries. "No dedicated funding" rests on finding nothing, and the search was cut off partway. The 21.6 million and the 7 million cover different time spans and cannot simply be subtracted. Merging it into entry 9 was considered, but it was finally kept as a separate entry, because "money" and "people" are two different problems. If the evidence seems too thin, removing it would be a reasonable choice.

### 11. Verifiable conformance reports

- **Reason:** The core holds, but three points need changing:
  - It holds only in the US and EU: South Korea's WA certification mark and China's information accessibility mark are third-party certifications.
  - "The only VPAT accuracy study is from 2015" is wrong: there were at least two more in 2020, in Code4Lib and ITAL.
  - "GAO found 53%" is a misattribution: that figure comes from GSA's FY2023 self-assessment.
- **Changes:** Limited to the US and EU; the main evidence was replaced with the Section 508 FY2026 assessment (only 26% of agencies almost always verify deliverables, and 26% rarely or never do), and the second source is ITI's VPAT page ("does not review, approve or certify").
- **Evidence:** The FY2026 assessment (original; I checked the original sentence with the 26% myself); the ITI page (original, opened by the blue team; returns 403 to scripts); the OpenACR format repository's last commit was on 2024-03-12 and it has not been updated for VPAT 2.5Rev (2025-04), while its companion editor still had toolchain updates in 2026-04 (GitHub API).
- **Report correction:** For Slovakia's "only 2 of 156 accurate", the sample was actually 237 websites; 156 is the number that had a statement in the prescribed format.

### 12. Barrier feedback loop & open data

- **Reason:** The GAO half is accurate, but the English "never replied" is overstated: GAO's framing is "no human reply as of 2026-05", and automated replies don't count. The "no public database" half rests on finding nothing, and Section508.gov publishes agencies' complaint totals as CSV/JSON (9,581 in FY26), so the claim can only be "no issue-level, cross-vendor format or database for user barrier reports".
- **Changes:** The wording was rewritten, adding "what exists is only aggregate complaint counts". The region stays global: GAO is a US example, but "no shared format" is a global judgment.
- **Evidence:** GAO-27-107934 (original): of 23 agencies, 14 fixed the problem (7 of them only after a second submission), and only 4 replied. Section508.gov data (original, red team). In 2018, academics proposed a public barrier-tracking system; no sign of it being put into practice (snippet).
- **Uncertain:** The two fields still point to the same link; no independent second source was found.

### 13. PDF & scholarly document remediation

- **Reason:** Holds, but three figures were framed inaccurately:
  - 85.6% is "very likely" (46.7%) plus "somewhat likely" (38.9%), not "very likely to have serious problems".
  - 9.5% comes from a vendor study whose sample is 69,944 PDFs from 76 websites, not "the German public sector"; it also only means passing PAC's machine checks.
  - "PDF/UA-2 tooling lags behind" holds only for PAC: veraPDF already has UA-2 validation.
- **Changes:** The main evidence was replaced with the US Department of Justice interim final rule of 2026-04-20 ("generative AI, does not yet reliably automate the remediation of inaccessible content at scale"), which is the regulator's own statement; the second source is the scholarly PDF study (under 3.2% meet all six criteria). Added "automatic tagging tools exist, but don't guarantee correctness".
- **Evidence:** The full text in the Federal Register (original); arXiv 2410.03022 (original, preprint); the PAC FAQ (original); WebAIM's 11th Screen Reader User Survey (original).

### 14. Charts & audio-description tooling

- **Reason:** The original claim is outdated:
  - Cross-library chart solutions already exist: MAIDR (v5.0.0 released 2026-12-07), Data Navigator (v3.3.1) and Olli. The real problem is very low adoption and no unified standard.
  - AI audio description is already commercially available (Brightcove 2026-10-30, Youku).
  - The `<track>` statistics exclude iframe and HLS players, so they cannot represent caption coverage.
- **Changes:** Rewritten; the main evidence was replaced with a 2026-11 multilingual expert evaluation (AI audio description "still falls short of professional quality"), and the second source is the MAIDR repository; added an npm download comparison (MAIDR about 4,600 downloads a month, Highcharts about 14.8 million). Removed the `<track>` figure.
- **Evidence:** arXiv 2611.29658 (original, abstract page); npm download counts (original, 2026-11-14 to 12-13); MAIDR and Data Navigator versions (GitHub API). W3C DAPT has reached Candidate Recommendation (snippet).
- **Uncertain:** The chart half has no strong primary source and relies mainly on adoption as indirect evidence.

### 15. Captions & ASR for low-resource languages

- **Reason:** Holds, but needs to be limited to "same-language live captions": Windows' translated captions include Somali, and Live Transcribe supports some African languages (snippet). Open data and models have been appearing one after another in 2025–26 (WAXAL, African Next Voices, Omnilingual), so the gap is narrowing.
- **Changes:** The wording was narrowed; added the fine-tuned WER of 31.5 and "open data only appeared in 2025–26".
- **Evidence:** arXiv 2606.02375 (original); the Android Live Caption help page (original); iOS supports 8 languages (18 regional variants) and Windows 10 (21) (original).

### 16. Sign-language data with Deaf-led governance

- **Reason:** The first draft's "only 35 of more than 300 sign languages have datasets" is a misreading: 35 is the coverage of one 2026 review (120 resources, concentrated in ASL, DGS and CSL); JWSign alone covers 98, but only with Bible translations. "Digital avatars criticized for distorting information" came from a Sixth Tone article, not a WFD statement.
- **Changes:** The focus moved from "number of datasets" to "consent and governance": Deaf organizations (WFD, EUD) call for paid, revocable-consent, Deaf-led data collection, and oppose replacing interpreters with digital avatars. The second source was replaced with the European Union of the Deaf's AI policy recommendations of 2026-11-26.
- **Evidence:** arXiv 2606.19352 (original); the EUD page (original, domain checked); the WFD–WASLI statement (original). The report's item about the 2025 Spring Festival Gala (<span lang="zh-CN">春晚</span>) switching to human sign-language interpreters was upgraded from secondhand to verified (website of the China Disabled Persons' Federation (CDPF), 2025-02-05).

### 17. Open atypical-speech data

- **Reason:** This is one of the best-evidenced of the 22 entries, but the original evidence did not match the claim: "SAP recruits only in the US and Canada" and "Project Relate has paused new users" are about recruitment and product status, not about how open the data is. Relate is an app, not a dataset.
- **Changes:** The main evidence was replaced with CANDOR (arXiv 2611.28930: open licenses cover only 8.2% of dysarthric speech hours, counted across 17 languages); SAP's roughly 1,500 hours of data require signing a data use agreement (a hurdle, but about 65 institutions use it); Euphonia's FAQ states that the data is "not open to external teams or companies". Removed Relate.
- **Evidence:** CANDOR (original, title checked); the SAP data request page (original); the Euphonia FAQ (original; upgraded in the report from secondhand to verified).

### 18. Cognitive accessibility standards & evaluation (formerly "tools & evaluation")

- **Reason:** Overstated: "plain language has no A/AA success criterion" holds, but the standards level is moving: clear language in WCAG 3 is being drafted, and ISO 23859 and ISO 24495-1 have been published. "Easy-to-read text generation only got its first shared task in 2025" is too broad; the accurate statement is that there was one Spanish-language shared task in 2025 (IberLEF CLEARS, 5 teams). The entry's content is about standards and evaluation, not tools.
- **Changes:** Renamed and rewritten; the main evidence was replaced with the WCAG 2.2 Understanding page for 3.1.5 (Reading Level).
- **Evidence:** The WCAG 2.2 Understanding page (original); COGA (original); CLEARS (snippet).

### 19. Open-source Chinese screen reader & TTS

- **Reason:** Overstated:
  - "Chinese-made screen readers are all closed source" largely holds, but "the AI depends on vivo" applies only to a few products such as Zhengdu Screen Reader (<span lang="zh-CN">争渡读屏</span>).
  - Open-source routes do exist: NVDA and its Chinese community; TalkBack is also open source.
  - Open-source Chinese speech models already exist (for example, the Android system TTS engine provided by sherpa-onnx, with about 20 Mandarin voices).
  - The implementation date of the national screen-reader standard does not prove this gap.
- **Changes:** Rewritten as "mainstream Chinese-made screen readers are all closed source, and official evaluations also use closed-source screen readers; the open-source route relies mainly on NVDA's Chinese community, whose commonly used Chinese voice add-on still wraps a closed-source engine; there is not yet any open-source Chinese TTS built for screen-reader use (high speech rates, polyphonic characters, character-by-character explanations)". The main evidence was replaced with the Zhengdu website, and the second source is nvdacn/AiSound5.
- **Evidence:** The Zhengdu website: annual payment, a license dongle, built-in iFlytek (<span lang="zh-CN">讯飞</span>) and Langsheng (<span lang="zh-CN">朗声</span>) voices, based on vivo's large model (original); AiSound5 is a GPL wrapper around a precompiled `aisound.dll` (original); the Internet Society of China's official evaluation uses Zhengdu as its PC testing tool (original, blue team; timed out from this machine).
- **Uncertain:** "Open-source Chinese TTS built for screen readers does not exist" still rests on finding nothing. Open-source screen-reader prototypes have existed in China and are currently stalled; by convention, links to personal repositories are not given here.

### 20. Chinese a11y dataset & benchmark

- **Reason:** There is one factual error: the first draft said "surveys of visually impaired users with hard numbers stop in 2019", but the same knowledge base contains the 2023 Information Accessibility Survey Report (<span lang="zh-CN">《2023 年信息无障碍调研报告》</span>), with 2,828 valid questionnaires and 58 in-depth interviews. The report also cites Tencent CDC's 2022 survey of people with disabilities (visually impaired N=2,268). In addition, "no public dataset found" does not hold literally: there is a scan dataset of 145 Chinese museum websites published in 2023 (MIT license).
- **Changes:** Narrowed to "no continuously maintained, issue-level, reproducible open evaluation data on Chinese websites, apps or mini-programs"; corrected the survey year, and stated that the 2023 report did not publish its raw data. The second source was replaced with the 2023 report page.
- **Evidence:** The knowledge base of the Academy of Accessibility Research (<span lang="zh-CN">信息无障碍研究院</span>) and the 2023 report page (original); the Internet Society of China's 2025 single-site evaluation PDF (original, blue team); the "Information Accessibility Updates" (<span lang="zh-CN">《信息无障碍动态》</span>) from CAICT (<span lang="zh-CN">信通院</span>) is only a news digest (original).
- **Uncertain:** Gitee and HuggingFace were not searched thoroughly.

### 21. Platform-level barriers in China

- **Reason:** The evidence for the barriers themselves is strong. But "developers can't fix it" is overstated: developers can switch to SMS or voice verification codes; what they can't fix are the CAPTCHA vendors' SDKs and the mini-program framework components themselves. For the "self-drawn UI" in the name, no sufficiently solid case was found in China. The first draft also missed the recommended national standard GB/T 45395—2025 (in effect since 2025-03-28).
- **Changes:** Renamed (self-drawn UI → secure keypads); stated that "app developers can only work around them"; added GB/T 45395—2025 and procuratorial public-interest litigation (more than 6,000 cases since 2023-09, with the typical cases all targeting government services and public services). The main evidence was replaced with the CDPF's reply to suggestion No. 6596 of the National People's Congress (<span lang="zh-CN">全国人大</span>), and the second source with the law text on the Chinese government portal (the Supreme People's Procuratorate website returns 405 to scripts).
- **Evidence:** The CDPF reply (original); a Guangzhou Municipal People's Congress (<span lang="zh-CN">广州市人大</span>) suggestion (original, blue team); a People's Daily report (original); a CCTV News report on public-interest litigation (original, blue team); the national standard announcement (original, blue team).
- **Uncertain:** "HarmonyOS NEXT (<span lang="zh-CN">纯血鸿蒙</span>) blocks third-party screen readers" appears only on forums and Weibo; it has not been verified and was not put into the entry.

### 22. An open Chinese a11y landscape

- **Reason:** Holds. The Chinese awesome list's last commit was on 2021-03-30 (GitHub API). The Academy of Accessibility Research's knowledge base is still being updated, but it collects only documents, with no open data. Qianzhan's (<span lang="zh-CN">前瞻</span>) map exists only as images, and its data sources are mislabeled.
- **Changes:** "Digital accessibility takes up only one cell" changed to "mainly about physical products and industry, images only, no open data"; the second source was replaced with Qianzhan's map page.
- **Uncertain:** Once this site is published, this entry becomes partly self-fulfilling. Its status stays open, and the description already says "This landscape is an attempt."

## 4. What I checked again myself

Where the two teams conflicted or the evidence came only from snippets, I checked it myself before ruling:

- Every new main evidence link and second source was actually visited. ITI (403), the Internet Society of China evaluation PDF (timeout) and the Supreme People's Procuratorate (405) are unfriendly to scripts; see section 1.
- **arXiv titles:** I checked 2607.14660 (VIABench), 2611.28930 (CANDOR), 2611.29658 (the AI audio description evaluation) and the DOI of the UAIS paper, and confirmed that the titles match the uses they are put to.
- **Section 508 FY2026 assessment:** I checked the original sentence "only 26% almost always verify that delivered products meet those requirements".
- **WebMCP #286:** Its content is "also include aria-label as a source for toolparamdescription", and it states that the API currently falls back to label and aria-description.
- **The forks Newton depends on:** I opened the experimental Orca's README to see the dependency URLs, and used the API to look up the last commit of one of the forks (2024-05-30). See entry 8.
- **The English quotations from the W3C discussion paper (correcting a claim of my own):** Midway through the session I said that the two W3C quotations in the report were paraphrases. On recheck, comparing them word for word with the original, "Optimizing ARIA for agents may break the human experience." and "Semantics, alt text and author intent are not to be repurposed for machines to the detriment of humans." both match the original, so these two sentences were kept unchanged. The entry's original Chinese summary ("people first; don't rewrite ARIA for agents") also stands; it now simply uses the original words instead.

## 5. Factual errors corrected in the report

The table in Appendix 1 of [the research report](accessibility-ecosystem-and-gaps_2026-12.md) also lists these, and the changes in its body are marked [Corrected on recheck]:

1. "The successor Restack doesn't mention accessibility": it offers accessibility scanning and audit services.
2. "Only 35 of more than 300 sign languages have datasets": a misreading of a review's coverage.
3. "Chinese surveys of visually impaired users with hard numbers stop in 2019": there was one in 2023.
4. "The only VPAT accuracy study is from 2015": there were at least two more in 2020.
5. "GAO found that 53% of agencies don't verify": this is a figure from GSA's FY2023 self-assessment.
6. "AccessKit's only funding source is GitHub Sponsors": Google has funded it.
7. "Only 9.5% of German public-sector PDFs are compliant": both the sample scope and the meaning of "compliant" are wrong.
8. "NV Access has no public financial reports": as a registered charity, its annual reports should be public (not opened to check).
9. "Google ATF has no official release": there are releases on Maven, just none since 2024-03.
10. "19 agencies didn't reply": more precisely, they sent no human reply.
11. "Only 2 of 156 accurate in Slovakia": the sample was 237.
12. "axe-core is almost the only checking engine": there are several independent engines; it is just that the most-used free tools are all based on axe.
13. "Newton needs four forks installed": it is three forks plus one Python package.
14. "The AOM status page was last updated in 2022": the page is labeled 2022-04, but the git history shows edits as late as 2023-10.

A few other points that were outdated or overstated (canvas, charts, audio description, app measurement, cognitive evaluation) are described in section 3.

## 6. Left for the next round

- Entry 10 (long-term funding for open-source AT) has the weakest evidence and deserves a dedicated scan of funders: foundations outside the EU, national governments, operating-system vendors.
- The "found nothing" conclusions in entries 12, 19 and 20 need more searching: Chinese platforms (Gitee), HuggingFace, and data from regulators in the EU member states.
- Whether third-party screen readers can run on HarmonyOS NEXT is still unverified.
- The W3C Agentic Web Working Group charter and the positions on WebMCP are changing quickly; entry 5 should be rechecked in the first half of 2027.
- The items marked "snippet" (Live Transcribe's African languages, DAPT's stage, the EqualOcean (<span lang="zh-CN">亿欧</span>) 2025 map, the full text of the 2020 VPAT studies) should be opened in the original before being formally cited.

## 7. Addendum, 2026-12-16: page wording changed to match the verdicts

After launch the gap sentences on the page were checked once more, and every one that said more than its verdict was changed, in `data.yml`, `fragments/00-gaps.yml` and `guide.yml` alike.

- Entry 1: a new fact. The AT Driver specification was funded by the Sovereign Tech Agency in 2026 (w3c/aria#2915, 2026-09-24). That money is for the specification and does not mean ARIA-AT testing itself is funded, so the gap stands.
- Entry 2: "no independent benchmark exists" became "we found no", because the evidence is a search that found nothing.
- Entry 3: "coding agents don't run accessibility checks by default" became what the preprint actually tested: three coding agents never ran a check unprompted in their baseline runs. "Likely" became "possible", matching WebAIM's own tentative wording.
- Entry 8: the GTK hackfest notes speak of GTK's own AccessKit backend not moving, while upstream AccessKit is maintained; "Newton has no named funding" became "we found no".
- Entry 10: "Restack is smaller" was removed, since the two sums cover different spans and cannot simply be compared; "no grant line for assistive technology" became "we found no"; awarded Commons Fund grants run into 2027. This is still the weakest of the 22 entries; see section 6.
- Entry 11: the two 2020 studies were only seen second-hand, so only the 2015 study, read in full, is cited.
- Entry 13: PAC's "best effort" applies to PDF 2.0; PDF/UA-2 validation is planned.
- Entry 16: "the largest public index" became "a 2026 survey". The call for paid, revocable-consent data collection comes from the European Union of the Deaf (2026), and the position against avatars replacing human interpreters from WFD and WASLI (2018); the two are now attributed separately.
- Category notes: the sentences on sign language, screen-reader testing, funding and investment were changed to match; "most companies work on vision" now adds that the data source itself leans towards vision.
