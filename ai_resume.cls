% !TEX TS-program = xelatex
% ============================================================
%  ai_resume.cls —— AI 方向求职简历样式类（视觉精修版 2026-12-16）
%  目标风格：贴近 Word 参考模板（微软雅黑、黑体标题、模块横线、点状引导线）
%  引擎：XeLaTeX（fontspec + xeCJK）
%  原则：样式与内容分离；参数集中；组件宏可复用；页眉用流内布局不重叠
% ============================================================
\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{ai_resume}[2026/12/16 AI resume template]

\LoadClass[11pt]{article}

% ---------- 基础宏包 ----------
\RequirePackage{fontspec}
\RequirePackage{xeCJK}
\RequirePackage[a4paper]{geometry}
\RequirePackage{enumitem}
\RequirePackage{xcolor}
\RequirePackage{graphicx}
\RequirePackage{tabularx}
\RequirePackage{multirow}
\RequirePackage{ifthen}
\RequirePackage{calc}
\RequirePackage{needspace}   % 防止模块/项目标题与正文跨页分离

% ============================================================
% 一、参数集中区（改这里即可全局调整）
% ============================================================
% 页边距（mm）
\newlength{\arMarginL}\setlength{\arMarginL}{16mm}
\newlength{\arMarginR}\setlength{\arMarginR}{16mm}
\newlength{\arMarginT}\setlength{\arMarginT}{12mm}
\newlength{\arMarginB}\setlength{\arMarginB}{12mm}
\geometry{left=\arMarginL, right=\arMarginR, top=\arMarginT, bottom=\arMarginB, nohead, nofoot}
\pagestyle{empty}   % 删除页码：简历不需要页眉页脚编号

% ===== 一倍行距：全文所有文字基线距 = 字号 × \arLineFactor(=1.0) =====
% 行距随字号自然变化：字号大的模块行距大，字号小的行距小（这是允许的）
\newcommand{\arLineFactor}{1.1}
\newcommand{\arLinespread}{\arLineFactor}
\linespread{\arLinespread}

% 字号（pt）。基线距 = 字号 × 1.0
\newcommand{\arNameSize}{22}     \newcommand{\arNameLead}{22}    % 姓名（22×1.0）
\newcommand{\arSectionSize}{12}  \newcommand{\arSectionLead}{12} % 模块标题（12×1.0）
\newcommand{\arJobSize}{11}      \newcommand{\arJobLead}{11}     % 经历/项目名称（11×1.0）
\newcommand{\arBodySize}{10.5}   \newcommand{\arBodyLead}{10.5}  % 正文（10.5×1.0）
\newcommand{\arAuxSize}{9.5}     \newcommand{\arAuxLead}{9.5}    % 辅助信息（9.5×1.0）
% 间距（pt）
\newcommand{\arSecGap}{7}     % 模块之间的间距（6-8pt，略大于项目组间距）
\newcommand{\arRuleGap}{3}    % 模块横线到正文的呼吸空间（3-4pt）
\newcommand{\arExpGap}{6}     % 同一模块内不同经历(项目)之间的间距——组内紧凑、组间疏松
\newcommand{\arNameInfoGap}{0.35em}  % 姓名与个人信息之间的间距（消除无效留白）

% 照片尺寸（mm）
\newlength{\arPhotoW}\setlength{\arPhotoW}{22mm}
\newlength{\arPhotoH}\setlength{\arPhotoH}{27mm}
% 照片垂直微调（pt，正值上移）：让照片顶部对齐姓名行、底部对齐信息末行，
% 使其"嵌入"整个页眉高度，而非在信息下方额外占空间
\newcommand{\arPhotoRaise}{-33}

% 颜色规范（语义化集中定义，不各处硬编码）
\definecolor{ResumePrimary}{HTML}{000000}   % 姓名/模块标题/学校/项目名称/日期/技术贡献标签/重点荣誉
\definecolor{ResumeBody}{HTML}{111111}      % 普通正文/个人信息字段名与值/教育经历各列
\definecolor{ResumeSecondary}{HTML}{606060} % 辅助信息：技术栈/项目类型/科研单位/竞赛来源
\definecolor{ResumeLeader}{HTML}{777777}    % 点状引导线
% 兼容别名（沿用旧宏名，避免改动引用处）
\definecolor{arBlack}{HTML}{000000}
\definecolor{arBody}{HTML}{111111}
\definecolor{arAux}{HTML}{606060}
\definecolor{arDot}{HTML}{777777}

% 点状引导线样式：\arDotStep=点间距(em)，\arDotScale=圆点字号
\newcommand{\arDotStep}{0.35em}
\newcommand{\arDotScale}{\tiny}

% ============================================================
% 二、字体（微软雅黑 + 协调西文；均已确认有 Regular/Bold 字重）
% ============================================================
\IfFontExistsTF{Microsoft YaHei}{%
  \setCJKmainfont[BoldFont={Microsoft YaHei Bold}]{Microsoft YaHei}%
}{%
  \IfFontExistsTF{Noto Sans CJK SC}{%
    \setCJKmainfont[BoldFont={Noto Sans CJK SC Bold}]{Noto Sans CJK SC}%
  }{%
    \setCJKmainfont{FandolSong}%
  }%
}
\setmainfont{Times New Roman}% 西文/数字用 Times New Roman（新罗马）

% ============================================================
% 三、全局样式与列表
% ============================================================
\setlength{\parindent}{0pt}
\renewcommand{\arraystretch}{1.0}
\linespread{\arLinespread}\selectfont

% 列表：实心圆点 + 悬挂缩进（续行与首行正文对齐）+ 项间自然间距
% labelsep 明确、leftmargin 统一；圆点用 \small 稍加大、颜色黑色
\setlist{nosep, leftmargin=1.6em, labelsep=0.5em, itemsep=1pt,
  parsep=0pt, topsep=0pt, partopsep=0pt}
\setlist[itemize]{label={\small\bfseries\textbullet},
  before=\fontsize{\arBodySize pt}{\arBodyLead pt}\selectfont}

% 细密点状引导线：小圆点 + 紧密均匀间距 + 浅灰，自动伸缩、日期右对齐
\makeatletter
\newcommand{\ardotfill}{%
  \leavevmode\cleaders\hb@xt@\arDotStep{\hss{\color{arDot}\arDotScale .}\hss}\hfill\kern\z@}
\makeatother

% ============================================================
% 四、模块标题：左粗体 + 贯穿横线（横线紧贴标题，与正文留呼吸）
% ============================================================
\newcommand{\sectiontitle}[1]{%
  \par\vspace{\arSecGap pt}%
  \needspace{4\baselineskip}%
  {\fontsize{\arSectionSize pt}{\arSectionLead pt}\selectfont\bfseries #1}%
  \par\nointerlineskip\vspace{0.10em}%
  \noindent{\color{arBlack}\rule{\textwidth}{0.8pt}}%
  \par\vspace{\arRuleGap pt}%
}

% ============================================================
% 五、经历标题 / 副标题
% ============================================================
% #1=经历名称(粗体)  #2=时间(粗体右对齐)
\newcommand{\jobhead}[2]{%
  \par\vspace{\arExpGap pt}%
  \needspace{5\baselineskip}%
  {\fontsize{\arJobSize pt}{\arJobLead pt}\selectfont
   \bfseries #1\ \ardotfill\ \bfseries #2}%
  \par\vspace{0.06em}%
}
% 机构/角色/技术栈等辅助信息：中深灰 arAux，与正文形成层级
\newcommand{\jobsub}[1]{%
  {\fontsize{\arAuxSize pt}{\arAuxLead pt}\selectfont\color{arAux}#1}%
  \par\vspace{0.14em}%
}

% ============================================================
% 六、个人信息区（流内布局，照片占实际高度 → 不与教育背景重叠）
%   居中主标题 + 双列字段（姓名/意向/电话 | 学历/邮箱/城市）+ 右侧证件照
%   字段标签定宽，冒号与值逐列对齐；姓名与其余字段同一组织方式
% ============================================================
\newcommand{\arName}{}
\newcommand{\arIntent}{}
\newcommand{\arDegree}{}
\newcommand{\arPhone}{}
\newcommand{\arEmail}{}
\newcommand{\arCity}{}
\newcommand{\arPolitics}{}
\newcommand{\arPhotoPath}{}
\newcommand{\name}[1]{\renewcommand{\arName}{#1}}
\newcommand{\intent}[1]{\renewcommand{\arIntent}{#1}}
\newcommand{\degree}[1]{\renewcommand{\arDegree}{#1}}
\newcommand{\phone}[1]{\renewcommand{\arPhone}{#1}}
\newcommand{\email}[1]{\renewcommand{\arEmail}{#1}}
\newcommand{\city}[1]{\renewcommand{\arCity}{#1}}
\newcommand{\politics}[1]{\renewcommand{\arPolitics}{#1}}
\newcommand{\photo}[1]{\renewcommand{\arPhotoPath}{#1}}

% 字段标签列宽：容纳最长标签"求职意向"(4 字)并留余量，冒号因此对齐
\newcommand{\arLabelW}{4.8em}
% 信息行距：一倍行距，字号 9.5pt → 基线距 9.5pt
\newcommand{\arInfoLead}{9.5}
% 单字段：#1=标签 #2=值。标签定宽、冒号与值逐列对齐；字段名与值均为近黑(ResumeBody)
% 标签用 [s] 分散对齐铺满四字宽度：两字标签（电话/邮箱/学历）自动拉开为"电  话"，
% 使首字对齐四字标签首字、"话"对齐四字标签末字；四字标签保持原样。
% 在 minipage 段落模式下逐行渲染，行距由 \fontsize 第二参数精确控制
\newcommand{\arfield}[2]{%
  \fontsize{\arAuxSize pt}{\arInfoLead pt}\selectfont\color{ResumeBody}%
  \makebox[\arLabelW][s]{#1}：#2\par%
}

% 信息区宽度：由 makeheader 按有无照片设定
\newlength{\arInfoW}

% ============================================================
% 页眉：姓名居中一行 + 双列信息(minipage 段落模式) + 右侧证件照
%   - 姓名在正文区真正水平居中，独占一行
%   - 信息在 minipage 段落模式下渲染，行距由 \fontsize{9.5}{11.875} 精确控制
%     （不再用 tabularx cell——那里 xeCJK 会忽略基线距、把行撑大）
%   - 照片零高度放置，不撑开信息行；向下延伸部分由表后 \vspace 补偿给教育背景
% ============================================================
\newcommand{\makeheader}{%
  % 姓名：正文区水平居中
  {\centering{\fontsize{\arNameSize pt}{\arNameLead pt}\selectfont
    \bfseries\color{ResumePrimary}\arName}\par}%
  \vspace{\arNameInfoGap}%
  % 信息区宽度：有照片则扣除照片宽与间距
  \ifthenelse{\equal{\arPhotoPath}{}}{%
    \setlength{\arInfoW}{\textwidth}%
  }{%
    \setlength{\arInfoW}{\dimexpr\textwidth - \arPhotoW - 5mm\relax}%
  }%
  % 信息区：两个 minipage 并排（段落模式），各 0.48 宽，中间 \hfill 分开
  \noindent\begin{minipage}[t]{0.48\arInfoW}
      \ifthenelse{\equal{\arIntent}{}}{}{\arfield{求职意向}{\arIntent}}%
      \ifthenelse{\equal{\arPhone}{}}{}{\arfield{电话}{\arPhone}}%
      \ifthenelse{\equal{\arCity}{}}{}{\arfield{期望城市}{\arCity}}%
  \end{minipage}%
  \hfill
  \begin{minipage}[t]{0.48\arInfoW}
      \ifthenelse{\equal{\arDegree}{}}{}{\arfield{学历}{\arDegree}}%
      \ifthenelse{\equal{\arEmail}{}}{}{\arfield{邮箱}{\arEmail}}%
      \ifthenelse{\equal{\arPolitics}{}}{}{\arfield{政治面貌}{\arPolitics}}%
  \end{minipage}%
  % 照片：零高度放置（不撑行距），向上嵌入姓名行区域，
  % 使照片顶部≈姓名区、底部≈信息末行，恰好落在整个页眉高度内。
  % 只设 height、不设 width → 按图片原始宽高比自动缩放，比例不变形；
  % 外层 minipage 固定 \arPhotoW 宽占位，保证信息区排版不随图片宽度变化。
  \ifthenelse{\equal{\arPhotoPath}{}}{}{%
    \hfill\begin{minipage}[t]{\arPhotoW}
      \vspace{0pt}%
      \raisebox{\arPhotoRaise pt}[0pt][0pt]{%
        \includegraphics[height=\arPhotoH]{\arPhotoPath}}%
    \end{minipage}%
  }%
  % 页眉到教育背景：只用标准模块间距，与其他模块均等（不再为照片留大空白）
  \par\vspace{2mm}%
}

% ============================================================
% 七、模块开关
% ============================================================
\newboolean{arShowEducation}\setboolean{arShowEducation}{true}
\newboolean{arShowSkills}\setboolean{arShowSkills}{true}
\newboolean{arShowResearch}\setboolean{arShowResearch}{true}
\newboolean{arShowInternship}\setboolean{arShowInternship}{false}
\newboolean{arShowProjects}\setboolean{arShowProjects}{true}
\newboolean{arShowHonors}\setboolean{arShowHonors}{true}
\newboolean{arShowCampus}\setboolean{arShowCampus}{false}
\newcommand{\showedu}[1]{\setboolean{arShowEducation}{#1}}
\newcommand{\showskills}[1]{\setboolean{arShowSkills}{#1}}
\newcommand{\showresearch}[1]{\setboolean{arShowResearch}{#1}}
\newcommand{\showinternship}[1]{\setboolean{arShowInternship}{#1}}
\newcommand{\showprojects}[1]{\setboolean{arShowProjects}{#1}}
\newcommand{\showhonors}[1]{\setboolean{arShowHonors}{#1}}
\newcommand{\showcampus}[1]{\setboolean{arShowCampus}{#1}}

% ============================================================
% 八、教育背景：六列严格对齐（无边框，段前实心圆点）
%   列顺序：时间 | 学校(加粗) | 专业 | 学历 | 成绩/绩点 | 排名
%   列格式由 \eduColSpec 提供，build_resume.py 在 body 中直接输出
%   tabularx 环境（\begin/\end 必须字面同处 body 文件，故不在 cls 内包环境）
% ============================================================
\newcommand{\eduColSpec}{%
  @{}l@{\quad}>{\bfseries}X@{\quad}l@{\quad}l@{\quad}l@{\quad}l@{}}
% 兼容旧宏（当前生成流程不用，保留以防手写 tex 时仍可调用）
\newcommand{\education}[6]{\textbullet\ #1 & #2 & #3 & #4 & #5 & #6 \\}

% ============================================================
% 九、科研/实习/项目：负责部分 + 技术贡献
% ============================================================
\newcommand{\resp}[1]{%
  {\fontsize{\arBodySize pt}{\arBodyLead pt}\selectfont
   \textbf{负责部分：}#1}\par\vspace{0.14em}%
}
\newcommand{\contribution}[2]{%
  \begin{itemize}\item \textbf{#1：}#2\end{itemize}%
}

% 荣誉：每条独立成行，实心圆点 + 名称左对齐 + 时间右对齐；无点线，用纯留白
% 名称可传已加粗文本（重点奖项由 build_resume.py 自动识别并加粗）
\newcommand{\honor}[2]{%
  \par\noindent\makebox[\linewidth][s]{{\fontsize{\arBodySize pt}{\arBodyLead pt}\selectfont
   \small\bfseries\textbullet\normalfont\ \ #1\ifthenelse{\equal{#2}{}}{}{\hfill#2}}}%
}

\endinput
