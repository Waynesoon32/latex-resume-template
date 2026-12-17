#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""经历缩进显示/隐藏功能的自动化测试（Python 标准库 unittest）。

运行： python -m unittest -v test_experience_indent
所有测试在临时目录中进行，读写的是临时 md，绝不修改正式 content/*.md。
"""
import tempfile
import unittest
from pathlib import Path

import build_resume as br


def block(title: str, tag: str = "X", indent: str = "", sub_indent: str = "",
          with_sub: bool = True, with_resp: bool = True, with_items: bool = True) -> str:
    """构造一个经历块。indent 只作用于 @ 标题行，sub_indent 作用于内容行。"""
    s = f"{indent}@ {title} | 2026.01 -- 2026.03\n"
    if with_sub:
        s += f"{sub_indent}~ 个人项目 · Python, FastAPI\n"
    if with_resp:
        s += f"{sub_indent}> 负责部分总述 {tag}\n"
    if with_items:
        s += f"{sub_indent}- 要点{tag}：技术内容{tag}\n"
    s += "\n"
    return s


class ExperienceIndentTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self._orig = br.CONTENT
        br.CONTENT = Path(self._tmp.name)

    def tearDown(self):
        br.CONTENT = self._orig
        self._tmp.cleanup()

    def write(self, name: str, text: str):
        (br.CONTENT / name).write_text(text, encoding="utf-8")

    def gen(self, text: str, name: str = "测试经历.md", stats: dict | None = None) -> str:
        self.write(name, text)
        return br.gen_experience(name, stats)

    # 测试1：所有 @ 顶格 —— 全部生成，与旧版本行为一致
    def test_01_all_visible(self):
        text = block("项目A", "A") + block("项目B", "B") + block("项目C", "C")
        out = self.gen(text)
        for t in ("项目A", "项目B", "项目C"):
            self.assertIn(r"\jobhead{" + t + "}", out)
        self.assertEqual(out.count(r"\jobhead{"), 3)

    # 测试2：第一个经历隐藏
    def test_02_first_hidden(self):
        text = block("隐藏A", "A", indent="  ") + block("显示B", "B") + block("显示C", "C")
        out = self.gen(text)
        self.assertNotIn("隐藏A", out)
        self.assertNotIn("要点A", out)
        self.assertIn(r"\jobhead{显示B}", out)
        self.assertIn(r"\jobhead{显示C}", out)

    # 测试3：中间经历隐藏
    def test_03_middle_hidden(self):
        text = block("显示A", "A") + block("隐藏B", "B", indent="  ") + block("显示C", "C")
        out = self.gen(text)
        self.assertIn(r"\jobhead{显示A}", out)
        self.assertNotIn("隐藏B", out)
        self.assertNotIn("要点B", out)
        self.assertIn(r"\jobhead{显示C}", out)

    # 测试4：最后一个经历隐藏
    def test_04_last_hidden(self):
        text = block("显示A", "A") + block("显示B", "B") + block("隐藏C", "C", indent="  ")
        out = self.gen(text)
        self.assertIn(r"\jobhead{显示A}", out)
        self.assertIn(r"\jobhead{显示B}", out)
        self.assertNotIn("隐藏C", out)
        self.assertNotIn("要点C", out)

    # 测试5：连续多个经历隐藏，后续可见经历正常恢复
    def test_05_consecutive_hidden(self):
        text = (block("显示A", "A") + block("隐藏B", "B", indent=" ")
                + block("隐藏C", "C", indent="\t") + block("显示D", "D"))
        out = self.gen(text)
        self.assertIn(r"\jobhead{显示A}", out)
        self.assertNotIn("隐藏B", out)
        self.assertNotIn("隐藏C", out)
        self.assertIn(r"\jobhead{显示D}", out)
        self.assertEqual(out.count(r"\jobhead{"), 2)

    # 测试6：所有经历隐藏 —— 不生成任何内容，模块标题也不生成
    def test_06_all_hidden_no_module(self):
        text = block("隐藏A", "A", indent="  ") + block("隐藏B", "B", indent="\t")
        out = self.gen(text)
        self.assertEqual(out.strip(), "")
        # gen_body 中该模块应不输出 \sectiontitle
        self.write("配置.md", "项目经历：true\n")
        body = br.gen_body()
        self.assertNotIn(r"\sectiontitle{项目经历}", body)
        self.assertNotIn("隐藏A", body)

    # 测试7：Tab 缩进被识别为隐藏
    def test_07_tab_indent(self):
        text = block("Tab隐藏", "T", indent="\t") + block("显示B", "B")
        out = self.gen(text)
        self.assertNotIn("Tab隐藏", out)
        self.assertIn(r"\jobhead{显示B}", out)

    # 测试8：空格与 Tab 混合缩进被识别为隐藏
    def test_08_mixed_indent(self):
        text = (block("混合隐藏1", "M1", indent=" \t ") + block("混合隐藏2", "M2", indent="\t  ")
                + block("显示B", "B"))
        out = self.gen(text)
        self.assertNotIn("混合隐藏1", out)
        self.assertNotIn("混合隐藏2", out)
        self.assertIn(r"\jobhead{显示B}", out)

    # 测试9：只有 @ 标题行缩进，后续内容全部顶格 —— 整个经历隐藏
    def test_09_only_title_indented(self):
        text = block("标题缩进", "S", indent="    ", sub_indent="")
        out = self.gen(text)
        self.assertNotIn("标题缩进", out)
        self.assertNotIn("要点S", out)
        self.assertNotIn("负责部分总述 S", out)
        self.assertNotIn("个人项目", out)

    # 测试10：整个经历块均缩进 —— 整个经历隐藏
    def test_10_whole_block_indented(self):
        text = block("整块隐藏", "W", indent="  ", sub_indent="  ") + block("显示B", "B")
        out = self.gen(text)
        self.assertNotIn("整块隐藏", out)
        self.assertNotIn("要点W", out)
        self.assertIn(r"\jobhead{显示B}", out)

    # 测试11：@ 顶格，但 ~ > - 内容行存在缩进 —— 经历仍正常展示
    def test_11_content_lines_indented(self):
        text = block("顶格显示", "C", indent="", sub_indent="    ")
        out = self.gen(text)
        self.assertIn(r"\jobhead{顶格显示}", out)
        self.assertIn(r"\jobsub{", out)
        self.assertIn(r"\resp{", out)
        self.assertIn(r"\item \textbf{要点C}", out)

    # 测试12：隐藏经历内部含空行和注释 —— 不会解除隐藏状态
    def test_12_blank_and_comment_in_hidden(self):
        text = ("  @ 隐藏A | 时间\n~ 辅助A\n\n   # 这是注释\n\t# 另一个注释\n- 要点A：内容A\n\n"
                + block("显示B", "B"))
        out = self.gen(text)
        self.assertNotIn("隐藏A", out)
        self.assertNotIn("要点A", out)
        self.assertNotIn("辅助A", out)
        self.assertIn(r"\jobhead{显示B}", out)

    # 测试13：模块配置开关为 false —— 即使顶格经历也不展示
    def test_13_module_switch_false(self):
        self.write("配置.md", "项目经历：false\n")
        text = block("顶格项目", "P")
        self.write("项目经历.md", text)
        parts = []
        br.gen_experience_module("项目经历", "项目经历.md", False, parts)
        self.assertEqual("".join(parts), "")
        body = br.gen_body()
        self.assertNotIn(r"\sectiontitle{项目经历}", body)
        self.assertNotIn("顶格项目", body)

    # 测试14：经历文件为空或不存在 —— 不生成空模块标题、不报错
    def test_14_empty_or_missing_file(self):
        # 情况一：文件存在但只有注释/空行 -> 内容为空，exists=True
        self.write("空文件.md", "# 只有注释\n\n")
        stats = {}
        out = br.gen_experience("空文件.md", stats)
        self.assertEqual(out.strip(), "")
        self.assertTrue(stats["exists"])   # 文件确实存在，只是无可见经历
        # 情况二：文件根本不存在 -> exists=False
        stats2 = {}
        out2 = br.gen_experience("不存在.md", stats2)
        self.assertEqual(out2.strip(), "")
        self.assertFalse(stats2["exists"])
        self.write("配置.md", "项目经历：true\n")
        parts = []
        br.gen_experience_module("项目经历", "不存在.md", True, parts)
        self.assertEqual("".join(parts), "")
        body = br.gen_body()
        self.assertNotIn(r"\sectiontitle{项目经历}", body)

    # 测试15：LaTeX 列表环境完整性 —— begin/end itemize 始终配对
    def test_15_itemize_balanced(self):
        cases = [
            block("A", "A") + block("B", "B", indent="  ") + block("C", "C"),
            block("A", "A", indent=" ") + block("B", "B"),
            block("A", "A") + block("B", "B") + block("C", "C", indent="\t"),
            block("A", "A", indent="  ") + block("B", "B", indent="\t"),
        ]
        for text in cases:
            out = self.gen(text)
            self.assertEqual(out.count(r"\begin{itemize}"), out.count(r"\end{itemize}"))

    # 测试16：其他模块兼容性 —— read_lines 默认行为不变，其他模块解析不引入缩进逻辑
    def test_16_other_modules_unchanged(self):
        self.write("技能.md", "  编程：熟悉 Python  \n# 注释\n\n  英语：CET-6  ")
        self.assertEqual(br.read_lines("技能.md"), ["编程：熟悉 Python", "英语：CET-6"])
        # preserve_indent=True 保留行首缩进
        self.assertEqual(br.read_lines("技能.md", preserve_indent=True),
                         ["  编程：熟悉 Python", "  英语：CET-6"])

    # 测试17：隐藏经历内容隔离 —— 唯一测试文本完全不出现在生成结果中
    def test_17_hidden_content_isolated(self):
        marker = "UNIQUE_HIDDEN_MARKER_9f3a"
        hidden = (f"  @ 隐藏{marker} | 时间\n~ 辅助{marker}\n> 负责{marker}\n"
                  f"- 标签{marker}：内容{marker}\n\n")
        text = hidden + block("可见项目", "V")
        out = self.gen(text)
        self.assertNotIn(marker, out)
        self.assertIn(r"\jobhead{可见项目}", out)

    # 测试18：经历顺序 —— 筛选后保持原始 Markdown 中的相对顺序
    def test_18_order_preserved(self):
        text = (block("第一", "1") + block("隐藏第二", "2", indent=" ")
                + block("第三", "3") + block("隐藏第四", "4", indent="\t") + block("第五", "5"))
        out = self.gen(text)
        heads = []
        for line in out.splitlines():
            if line.startswith(r"\jobhead{"):
                heads.append(line[len(r"\jobhead{"):].split("}")[0])
        self.assertEqual(heads, ["第一", "第三", "第五"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
