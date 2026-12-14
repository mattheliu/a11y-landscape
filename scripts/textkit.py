"""Text helpers shared by the site generator: language tagging, bilingual splitting,
minimal markdown, and the item vocabularies (regions, who it serves, status)."""
import html
import re

CJK = re.compile(r"[㐀-鿿豈-﫿　-〿＀-￯]")
HANGUL = re.compile(r"[가-힯ᄀ-ᇿ]")
KANA = re.compile(r"[぀-ヿ]")

REGIONS = {
    "global": "全球 Global", "CN": "中国 China", "US": "美国 US", "EU": "欧盟 EU", "UK": "英国 UK",
    "JP": "日本 Japan", "KR": "韩国 Korea", "IN": "印度 India", "CA": "加拿大 Canada",
    "AU": "澳大利亚 Australia", "DE": "德国 Germany", "FR": "法国 France", "CH": "瑞士 Switzerland",
    "NL": "荷兰 Netherlands", "IL": "以色列 Israel", "SE": "瑞典 Sweden", "DK": "丹麦 Denmark",
    "IE": "爱尔兰 Ireland", "IT": "意大利 Italy", "ES": "西班牙 Spain", "BR": "巴西 Brazil",
    "HU": "匈牙利 Hungary", "AT": "奥地利 Austria", "NZ": "新西兰 New Zealand", "SG": "新加坡 Singapore",
    "HK": "中国香港 Hong Kong", "TW": "中国台湾 Taiwan", "FI": "芬兰 Finland", "NO": "挪威 Norway",
    "BE": "比利时 Belgium", "PL": "波兰 Poland", "KE": "肯尼亚 Kenya", "ZA": "南非 South Africa",
    "IS": "冰岛 Iceland", "TR": "土耳其 Türkiye", "PT": "葡萄牙 Portugal", "CZ": "捷克 Czechia",
}
WHO = [  # (key, label, keyword patterns found in summary_tags)
    ("blind", "视障 Blind", r"视障|blind|visual"),
    ("lowvision", "低视力 Low vision", r"低视力|low ?vision"),
    ("deaf", "听障 Deaf / hard of hearing", r"听障|deaf|hoh|hearing|聋"),
    ("mobility", "肢体 Mobility", r"肢体|mobility|motor|physical|wheelchair"),
    ("speech", "言语 Speech", r"言语|speech|aac|communication"),
    ("cognitive", "认知与学习 Cognitive & learning", r"认知|cognitive|learning|dyslexi|autis|neuro|intellectual"),
    ("aging", "老年 Ageing", r"老年|aging|ageing|older|适老"),
    ("cross", "通用 Cross-disability", r"通用|cross-disability|cross disability"),
]
STATUS = {
    "open-source": ("开源", "Open source"),
    "archived": ("已停止", "Discontinued"),
    "ending": ("即将停止", "Ending"),
    "unknown": ("状态待核实", "Status unverified"),
    "gap": ("缺口", "Gap"),
    "standard": ("标准规范", "Standard"),
}


def esc(s):
    return html.escape(str(s), quote=True)


def lang_of(text):
    if HANGUL.search(text):
        return "ko"
    if KANA.search(text):
        return "ja"
    if CJK.search(text):
        return "zh-CN"
    return "en"


def lang_span(text):
    lg = lang_of(text)
    return esc(text) if lg == "zh-CN" else f'<span lang="{lg}">{esc(text)}</span>'


def split_bilingual(text):
    """'中文 / English' -> (zh, en).

    Prefers the first ' / ' after which no CJK remains; otherwise accepts a split whose
    remainder starts with Latin text and is at most 15% CJK (e.g. an English sentence
    quoting a Chinese organisation name).
    """
    cands = [m for m in re.finditer(r"\s*/\s+", text) if CJK.search(text[:m.start()])]
    for m in cands:
        rest = text[m.end():]
        if rest.strip() and not CJK.search(rest):
            return text[:m.start()].strip(), rest.strip()
    for m in cands:
        rest = text[m.end():].strip()
        if re.match(r"[A-Za-z]", rest) and len(CJK.findall(rest)) <= 0.15 * len(rest):
            return text[:m.start()].strip(), rest
    return text.strip(), ""


def en_html(text):
    """Escape English text, tagging any embedded CJK runs as zh-CN."""
    out, pos = [], 0
    for m in re.finditer(r"[㐀-鿿豈-﫿　-〿＀-￯]+", text):
        out.append(esc(text[pos:m.start()]))
        out.append(f'<span lang="zh-CN">{esc(m.group(0))}</span>')
        pos = m.end()
    out.append(esc(text[pos:]))
    return "".join(out)


def name_html(name):
    # names look like '中文名 English name' or 'English name'
    cjk = list(CJK.finditer(name))
    if cjk and not HANGUL.search(name) and not KANA.search(name):
        idx = cjk[-1].end()
        rest = name[idx:]
        if rest[:1].isspace() and re.search(r"[A-Za-z]", rest):
            return f'{esc(name[:idx].strip())} <span lang="en">{esc(rest.strip())}</span>'
    return lang_span(name)


def inline_md(text):
    """Minimal inline markdown: `code`, **bold**, [text](url); escapes everything else."""
    out, pos = [], 0
    pattern = re.compile(r"`([^`]+)`|\*\*([^*]+)\*\*|\[([^\]]+)\]\(([^)\s]+)\)")
    for m in pattern.finditer(text):
        out.append(esc(text[pos:m.start()]))
        if m.group(1):
            out.append(f'<code lang="en">{esc(m.group(1))}</code>')
        elif m.group(2):
            out.append(f"<strong>{esc(m.group(2))}</strong>")
        else:
            out.append(f'<a href="{esc(m.group(4))}">{esc(m.group(3))}</a>')
        pos = m.end()
    out.append(esc(text[pos:]))
    return "".join(out)


def bilingual_block(text, tag="p"):
    zh, en = split_bilingual(text)
    zh_html = inline_md(zh)
    if en:
        return f'<{tag}>{zh_html} <span class="en" lang="en">{inline_md(en)}</span></{tag}>'
    lg = lang_of(zh)
    attr = "" if lg == "zh-CN" else f' lang="{lg}"'
    return f"<{tag}{attr}>{zh_html}</{tag}>"


def md_block(md):
    """Paragraphs and '- ' lists; headings (####) become strong paragraphs."""
    html_out, para, items = [], [], []

    def flush():
        if para:
            html_out.append(bilingual_block(" ".join(para)))
            para.clear()
        if items:
            html_out.append("<ul>" + "".join(bilingual_block(i, "li") for i in items) + "</ul>")
            items.clear()

    for raw in md.splitlines():
        line = raw.strip()
        if not line:
            flush()
        elif line.startswith("- "):
            if para:
                flush()
            items.append(line[2:])
        elif line.startswith("#"):
            flush()
            html_out.append(f'<p class="lead">{inline_md(line.lstrip("#").strip())}</p>')
        else:
            if items:
                flush()
            para.append(line)
    flush()
    return "\n".join(html_out)


def who_keys(tags):
    t = (tags or "").lower()
    return [k for k, _, pat in WHO if re.search(pat, t, re.I)]


def item_status(it, gap):
    a = (it.get("extra") or {}).get("annotations") or {}
    keys = []
    if gap:
        keys.append("gap")
    if it.get("project") == "open-source":
        keys.append("open-source")
    if it.get("project") == "archived" or a.get("status") == "archived":
        keys.append("archived")
    elif a.get("status") == "ending":
        keys.append("ending")
    elif a.get("status") == "unknown":
        keys.append("unknown")
    if (it.get("extra") or {}).get("specification"):
        keys.append("standard")
    return keys


def anchor(prefix, text):
    s = re.sub(r"[^a-z0-9]+", "-", text.encode("ascii", "ignore").decode().lower()).strip("-")
    return f"{prefix}-{s}" if s else prefix
