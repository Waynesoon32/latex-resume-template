#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
build_resume.py —— 从 content/*.md 生成 LaTeX 内容文件
用法：
    python build_resume.py            # 生成两个 tex 片段 + 编译简历
    python build_resume.py --gen-only # 只生成 tex 片段，不编译

设计：
    content/*.md 是唯一内容源，本脚本解析后生成：
      content/preamble.gen.tex  —— 个人信息字段设置（放 \begin{document} 前）
      content/body.gen.tex      —— 各模块正文（放 \begin{document} 后）
    resume-main.tex 只保留骨架，用 \input 引入这两个片段。
"""
import sys
import os
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONTENT = HERE / "content"

# ------------------------------------------------------------------
# LaTeX 特殊字符转义（值文本里常见 _ & % # $ { } ~ ^ \ ）
# 注意：不要转义中文标点；反斜杠最先处理
# ------------------------------------------------------------------
SPECIAL = {
    "\\": r"\textbackslash{}",
    "&": r"\&",
    "%": r"\%",
    "#": r"\#",
    "$": r"\$",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
    "_": r"\_",
}


def esc(s: str) -> str:
    return "".join(SPECIAL.get(c, c) for c in s)


def read_lines(name: str, preserve_indent: bool = False):
    """读 md，返回去注释、去空行的行列表（保留原始顺序）。

    preserve_indent=False（默认，其他模块用）：返回 strip() 后的行，行为与旧版一致。
    preserve_indent=True（经历模块用）：保留行首缩进（去掉行尾空白），
      以便根据 @ 标题行是否缩进来决定整段经历的显示/隐藏。
    注意：无论哪种模式，空行和 # 注释行都被过滤；判断"空/注释"用 strip() 后的结果，
      这样缩进的注释行（如 "   # xxx"）同样被识别为注释。
    """
    p = CONTENT / name
    if not p.exists():
        return []
    out = []
    for raw in p.read_text(encoding="utf-8").splitlines():
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if preserve_indent:
            out.append(raw.rstrip())   # 保留行首缩进，仅去行尾空白
        else:
            out.append(stripped)
    return out


def split_kv(line: str, sep: str = "："):
    """按分隔符切键值，只切第一个。返回 (key, value)；无分隔符返回 (line, '')"""
    if sep in line:
        k, v = line.split(sep, 1)
        return k.strip(), v.strip()
    return line.strip(), ""


# ------------------------------------------------------------------
# 1. 个人信息 -> preamble.gen.tex
# ------------------------------------------------------------------
FIELD_MAP = {
    "姓名": "name",
    "求职意向": "intent",
    "学历": "degree",
    "电话": "phone",
    "邮箱": "email",
    "城市": "city",
    "期望城市": "city",      # 用户改用的字段名
    "政治面貌": "politics",
    "照片": "photo",
}


def gen_preamble() -> str:
    lines = []
    for line in read_lines("个人信息.md"):
        k, v = split_kv(line)
        macro = FIELD_MAP.get(k)
        if macro and v:  # 空值跳过
            lines.append(rf"\{macro}{{{esc(v)}}}")
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------
# 2. 配置开关 -> preamble.gen.tex（追加）
# ------------------------------------------------------------------
SWITCH_MAP = {
    "教育背景": "arShowEducation",
    "专业技能": "arShowSkills",
    "科研经历": "arShowResearch",
    "实习经历": "arShowInternship",
    "项目经历": "arShowProjects",
    "个人荣誉": "arShowHonors",
    "校园经历": "arShowCampus",
}


def gen_switches() -> str:
    lines = []
    for line in read_lines("配置.md"):
        k, v = split_kv(line)
        flag = SWITCH_MAP.get(k)
        if flag and v.lower() in ("true", "false"):
            lines.append(rf"\setboolean{{{flag}}}{{{v.lower()}}}")
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------
# 3. 教育背景 -> \education{时间}{学校}{专业}{学历}{绩点}{排名}
# ------------------------------------------------------------------
def gen_education() -> str:
    lines = []
    for i, line in enumerate(read_lines("教育背景.md")):
        cols = [c.strip() for c in line.split("|")]
        cols += [""] * (6 - len(cols))  # 补足 6 列
        cols = cols[:6]
        # tabularx 要求 & 与 \\ 字面出现在环境体内，不能藏在宏里，
        # 因此这里直接生成表格行（学校列由环境的 >{\bfseries} 自动加粗）
        row = r"\small\textbullet\normalfont\ " + esc(cols[0])
        for c in cols[1:]:
            row += " & " + esc(c)
        row += r" \\" + "\n"
        lines.append(row)
    return "".join(lines)


# ------------------------------------------------------------------
# 4. 专业技能 -> itemize，每行 \item \textbf{类别}：内容
# ------------------------------------------------------------------
def gen_skills() -> str:
    lines = []
    for line in read_lines("专业技能.md"):
        k, v = split_kv(line)
        if v:
            lines.append(rf"  \item \textbf{{{esc(k)}}}：{esc(v)}")
        else:
            lines.append(rf"  \item {esc(k)}")
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------
# 5. 科研/项目/实习/校园 -> @ 标题 | ~ 副标题 | > 负责 | - 要点
# ------------------------------------------------------------------
# 经历类文件共用此函数。@ 标题行按"是否顶格"决定整段经历显示/隐藏：
#   顶格 @        -> 显示；行首有空格/Tab/混合缩进的 @ -> 隐藏整段。
# 无论 @ 是否缩进，都视为新经历块的边界（隐藏块同样开启新边界）。
# 隐藏块内的 ~ > - 等内容一律不生成 LaTeX；块边界遇下一个 @ 或文件末尾。
def gen_experience(name: str, stats: dict | None = None) -> str:
    """解析经历类 md；结果写入 lines。stats 可选，用于收集显示/隐藏统计（供日志）。"""
    lines = []
    in_items = False          # 当前是否已在 itemize 内
    current_enabled = None    # 当前经历是否启用：None=尚未遇到 @, True=显示, False=隐藏
    shown, hidden = 0, 0
    detail = []               # [(标题, 是否显示)]，供日志逐条输出

    def close_items():
        nonlocal in_items
        if in_items:
            lines.append(r"\end{itemize}")
            in_items = False

    def add_item(text_line: str):
        nonlocal in_items
        if not in_items:
            lines.append(r"\begin{itemize}")
            in_items = True
        label, content = split_kv(text_line)
        if content:
            lines.append(rf"  \item \textbf{{{esc(label)}}}：{esc(content)}")
        else:
            lines.append(rf"  \item {esc(label)}")

    # 保留原始行首缩进，才能在 @ 上判断显示/隐藏
    for raw in read_lines(name, preserve_indent=True):
        line = raw.strip()
        if line.startswith("@ "):
            # 每个 @ 都是新块边界：先关闭上一个可见经历的 itemize。
            # 必须先识别边界再判断启用状态，否则隐藏块会吞掉后续 @。
            close_items()
            # 用原始行判断：顶格书写才显示；任何行首缩进（空格/Tab/混合）都隐藏。
            current_enabled = raw.startswith("@ ")
            title, time = split_kv(line[2:].strip(), "|")
            detail.append((title, current_enabled))
            if current_enabled:
                shown += 1
                lines.append(r"\jobhead{" + esc(title) + "}{" + esc(time) + "}")
            else:
                hidden += 1
            continue
        if current_enabled is True:
            # 仅解析当前启用经历的内容。内容行自身是否缩进不影响启用状态。
            if line.startswith("~ "):
                close_items()
                sub = line[2:].strip()
                # 统一技术栈分隔符：英文逗号+空格 -> " / "（技术名称本身不改）
                sub = sub.replace(", ", " / ")
                lines.append(r"\jobsub{" + esc(sub) + "}")
            elif line.startswith("> "):
                close_items()
                lines.append(r"\resp{" + esc(line[2:].strip()) + "}")
            elif line.startswith("- "):
                add_item(line[2:].strip())
            else:
                add_item(line)  # 非标记行：当作普通要点
        else:
            # 尚未遇到任何 @，或当前经历被隐藏：整行不生成任何 LaTeX。
            # 注释行与空行已由 read_lines 过滤，不会解除隐藏状态。
            continue
    close_items()  # 文件结束时关闭尚未结束的 itemize

    if stats is not None:
        stats.update(shown=shown, hidden=hidden, detail=detail, exists=(CONTENT / name).exists())
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------
# 6. 个人荣誉 -> \honor{名称}{时间}
# ------------------------------------------------------------------
# 重点荣誉关键词：匹配到的荣誉名称适度加粗（仅样式，不改文字）
KEY_HONORS = ("国家奖学金", "学业特等奖学金")


def gen_honors() -> str:
    lines = []
    for line in read_lines("个人荣誉.md"):
        name, when = split_kv(line, "|")
        name = name.strip()
        when = when.strip()
        shown = esc(name)
        if any(kw in name for kw in KEY_HONORS):
            shown = r"\textbf{" + shown + "}"
        lines.append(r"\honor{" + shown + "}{" + esc(when) + "}")
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------
# 组装 body.gen.tex（用 \ifthenelse 包模块，与 cls 开关联动）
# ------------------------------------------------------------------
def read_switches() -> dict:
    """读配置.md 的模块开关，返回 {模块名: bool}"""
    sw = {}
    for line in read_lines("配置.md"):
        k, v = split_kv(line)
        flag = SWITCH_MAP.get(k)
        if flag and v.lower() in ("true", "false"):
            sw[flag] = v.lower() == "true"
    return sw


def log_experience(label: str, stats: dict, module_enabled: bool) -> None:
    """输出某经历模块的筛选日志（仅控制台，不写入简历正文）。"""
    if not module_enabled:
        print(f"[{label}] 模块已关闭")
        return
    if not stats.get("exists", False):
        print(f"[{label}] 文件不存在，模块已跳过")
        return
    print(f"[{label}] 显示 {stats['shown']} 项，隐藏 {stats['hidden']} 项")
    for title, enabled in stats["detail"]:
        print(f"  [{'显示' if enabled else '隐藏'}] {title}")


def gen_experience_module(label: str, file_name: str, enabled: bool, parts: list) -> None:
    """生成一个经历模块：两级开关（配置.md 模块开关 -> @ 缩进）。
    全部经历被隐藏或文件为空时，不输出任何模块标题/横线/正文。"""
    if not enabled:
        # 模块关闭：不解析文件，日志明确标记"模块已关闭"
        log_experience(label, {}, False)
        return
    stats = {}
    body = gen_experience(file_name, stats)
    log_experience(label, stats, True)
    # gen_experience 无可见经历时返回 "\n"，必须用 strip() 判空
    if body.strip():
        parts += [
            f"% ===== {label} =====\n",
            r"\sectiontitle{" + label + "}" + "\n",
            body,
        ]


def gen_body() -> str:
    r"""生成正文。模块开关在 Python 层决定输出与否，避免 tabularx 嵌在
    \ifthenelse 参数内导致扫描失败；生成的 tex 无 \ifthenelse 包裹。"""
    sw = read_switches()
    parts = [r"% 本文件由 build_resume.py 自动生成，请勿手动编辑" + "\n"]

    if sw.get("arShowEducation", True):
        parts += [
            r"% ===== 教育背景 =====" + "\n",
            r"\sectiontitle{教育背景}" + "\n",
            r"\par\vspace{0.05em}\fontsize{\arBodySize pt}{\arBodyLead pt}\selectfont" + "\n",
            r"\noindent\begin{tabularx}{\textwidth}{@{}l@{\quad}>{\bfseries}X@{\quad}l@{\quad}l@{\quad}l@{\quad}l@{}}" + "\n",
            gen_education(),
            r"\end{tabularx}" + "\n",
            r"\par\vspace{0.05em}" + "\n",
        ]
    if sw.get("arShowSkills", True):
        parts += [
            r"% ===== 专业技能 =====" + "\n",
            r"\sectiontitle{专业技能}" + "\n",
            r"\begin{itemize}" + "\n",
            gen_skills(),
            r"\end{itemize}" + "\n",
        ]
    gen_experience_module("科研经历", "科研经历.md", sw.get("arShowResearch", True), parts)
    gen_experience_module("实习经历", "实习经历.md", sw.get("arShowInternship", False), parts)
    gen_experience_module("项目经历", "项目经历.md", sw.get("arShowProjects", True), parts)
    if sw.get("arShowHonors", True):
        parts += [
            r"% ===== 个人荣誉 =====" + "\n",
            r"\sectiontitle{个人荣誉}" + "\n",
            gen_honors(),
        ]
    gen_experience_module("校园经历", "校园经历.md", sw.get("arShowCampus", False), parts)
    return "".join(parts)


# ------------------------------------------------------------------
# 主流程
# ------------------------------------------------------------------
def main():
    preamble = (
        "% 本文件由 build_resume.py 自动生成，请勿手动编辑\n"
        + gen_preamble()
        + gen_switches()
    )
    (CONTENT / "preamble.gen.tex").write_text(preamble, encoding="utf-8")
    (CONTENT / "body.gen.tex").write_text(gen_body(), encoding="utf-8")
    print("[OK] 已生成 content/preamble.gen.tex 和 content/body.gen.tex")

    if "--gen-only" in sys.argv:
        return

    # 编译两遍（xelatex 交叉引用稳定）
    for i in (1, 2):
        print(f"[编译] xelatex 第 {i} 遍 ...")
        res = subprocess.run(
            ["xelatex", "-interaction=nonstopmode", "resume-main.tex"],
            cwd=HERE,
            capture_output=True,
            text=True,
            # Windows 下 text 模式默认按系统 GBK 解码，而 xelatex 输出是 UTF-8，
            # 会导致读线程抛 UnicodeDecodeError。显式指定 UTF-8 + errors='replace'
            # 兜底个别非法字节，避免误报且保证失败时能看到错误信息。
            encoding="utf-8",
            errors="replace",
        )
        if res.returncode != 0:
            print("[错误] xelatex 失败：")
            print((res.stdout or "")[-3000:])
            print((res.stderr or "")[-3000:])
            sys.exit(1)
    print("[OK] 编译完成：resume-main.pdf")


if __name__ == "__main__":
    main()
