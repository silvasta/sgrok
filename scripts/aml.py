from loguru import logger
from pathlib import Path
from sgrok.utils.log import setup_logging
from sgrok.core.model import Model
from sgrok.core.data import DataManager
from sgrok.core.executor import launch_models
from sgrok.core.grok import Grok
from sgrok.core.gemini import Gemini
from sgrok.core.models import Groks, Geminis
from sgrok.core.forest import File
from sgrok.utils.print import printer


topics: list[str] = [
    # "past-exams",
    # "week-1-introduction-and-administrative-information",
    "week-3-representations-rao-cramer-bound",
    "week-4-gaussian-processes-and-ensembles",
    "week-5-svms-and-ensembles",
    "week-6-neural-networks-attention-and-transformers",
    "week-7-computer-vision-slides",
    "week-8-graph-neural-networks-and-information-theory",
    "week-9-anomaly-detection",
    "week-10-rl-and-active-learning",
    "week-11-counterfactual-invariance-and-reproducing-kernel-hilbert-spaces",
    "week-12-variational-autoencoders-and-non-parametric-bayesian-methods",
    "weeks-13-and-14-pac-learning",
]


def thunder():
    # Log setup
    quiet = False
    log_level = "DEBUG"
    setup_logging(log_level_override=log_level, quiet=quiet)

    # Data setup
    data: DataManager = DataManager()
    data.load_forest()

    # Role
    role = """You are an expert in Machine Learning!
    You know the relevant topics for summaries and exams,
    and you have the ability to structure this knowledge in compact form"""
    data.system_role: str = role
    logger.info(f"{role=}")

    for topic in topics:
        # Prompt
        printer.title("Prompt", style="bold white on blue")
        if len(topics) == 1:
            data.load_prompt()
        else:
            data.load_prompt(prompt_text=create_prompt(topic))

        # printer.md(data.prompt)

        # Files
        printer.title("Files", style="bold white on blue")
        data.files: list[File] = [
            file for file in data.forest.files if file.topic in topic
        ]
        for file in data.files:
            printer.print(file.description)

        # Images
        printer.title("Images", style="bold white on blue")
        images: list[Path] = []
        data.prepare_images(images)

        # Models
        printer.title("Models", style="bold white on blue")
        models: list[Model] = [
            # Grok(data, Groks.G4FR),
            Grok(data, Groks.G4),
            # Gemini(data, Geminis.G3F),
        ]

        # Fire
        DRYRUN = True
        # DRYRUN = False
        printer.thunder(f"Launching {data.topic}")
        launch_models(data, models, DRYRUN)


def create_prompt(topic: str):
    head = f"""# Summary for Section {topic}\n"""
    return head + loop_prompt


loop_prompt = r"""
In the attached files you find the topic to cover in this step.

The idea is to analyze the lecture material, filter the information by relevance for the exam and extract useful hints, formulas and calculus receipts.

The **goal** is to create a section in latex format for the exam formula sheet (2 pages for all topics, 11pt, 3 or 4 columns depending on how it goes on) and a list with clear step-by-step instructions how to solve each type of problem.

## TASK

- Check the lecture material, especially look for exam relevant stuff
- Summarize all important formulas, tricks and other stuff, formatted in latex and ready to plug-in into the template (see below)
- Create a list with step-by-step instructions (something like a receipt) for tasks and exercises in this section, focus on exam relevant stuff and fundamentals for that, the format for this subtask can be markdown or latex

## Latex template

### main file

```tex
% Needed  for babelfont
%! TeX program = lualatex
%-----------------------------------------------------------------

%-----------------------------------------------------------------
% Document Type
%-----------------------------------------------------------------
% \documentclass[secnumdepth=2]{sst-custom}
% \documentclass[layout=preview,secnumdepth=3,tight]{sst-custom}
%-----------------------------------------------------------------
% Options for exam
\documentclass[layout=summary, columns=3,secnumdepth=2,tight]{sst-custom}
% \documentclass[layout=summary, columns=4,secnumdepth=2,tight]{sst-custom}
%-----------------------------------------------------------------

%--------------\--------------------------------------------------
\begin{document}

\iftoggle{do-multicol}{
\begin{multicols*}{\numcolumns}}{}
  %-----------------------------------------------------------------
  % %%% Debug
  % Column width is: \the\columnwidth\\
  % Preview width is: \the\previewwidth
  %-----------------------------------------------------------------
  \input{title/title-blue-grey.tex}
  Current font size: \csname f@size\endcsname pt % needs to be 11 for exam
  %-----------------------------------------------------------------
  % \iftoggle{use-small-font}{\footnotesize}{}
  %-----------------------------------------------------------------
  % \tableofcontents
  %-----------------------------------------------------------------
  \input{topics/representation.tex}
  \input{topics/regression.tex}
  \input{topics/gaussian-processes.tex}
  \input{topics/svm-ensemble.tex}
  \input{topics/neural-networks.tex}
  \input{topics/computer-vision.tex}
  \input{topics/diffusion.tex}
  \input{topics/gnn.tex}
  \input{topics/anomaly-detection.tex}
  \input{topics/rl.tex}
  \input{topics/counterfactual-invariance.tex}
  \input{topics/vae.tex}
  \input{topics/pac-learning.tex}
  %-----------------------------------------------------------------
  \iftoggle{do-multicol}{
\end{multicols*}}{}

\end{document}
```

### cls file

```tex
%-----------------------------------------------------------------
\ProvidesClass{sst-custom}
%-----------------------------------------------------------------
\LoadClass[11pt]{article}
%-----------------------------------------------------------------
% General packages
%-----------------------------------------------------------------
\RequirePackage[document]{ragged2e}
\RequirePackage[dvipsnames]{xcolor}
\RequirePackage[explicit]{titlesec}
\RequirePackage[hidelinks]{hyperref}
\RequirePackage[most]{tcolorbox}
\RequirePackage[shortlabels]{enumitem}
\RequirePackage{adjustbox}
\RequirePackage{amsmath}
\RequirePackage{amssymb}
\RequirePackage{atbegshi}
\RequirePackage{booktabs}
\RequirePackage{calc}
\RequirePackage{caption}
\RequirePackage{colortbl}
\RequirePackage{csquotes}
\RequirePackage{empheq}
\RequirePackage{float}
\RequirePackage{graphicx}
\RequirePackage{lipsum}
\RequirePackage{longtable}
\RequirePackage{mathtools}
\RequirePackage{multicol}
\RequirePackage{parskip}
\RequirePackage{pgffor}
\RequirePackage{siunitx}
\RequirePackage{subcaption}
\RequirePackage{svg}
%-----------------------------------------------------------------
\usetikzlibrary{ shapes.geometric, arrows, backgrounds, positioning, arrows.meta }
%-----------------------------------------------------------------
\RequirePackage{silence}
\WarningFilter{latex}{Command \underbar has changed}
\WarningFilter{latex}{Command \underline has changed}% OPTIONS
%-----------------------------------------------------------------
%-----------------------------------------------------------------
\DeclareOption{landscape}{\PassOptionsToClass{landscape}{article}}
%-----------------------------------------------------------------
\newtoggle{use-tight} % Define toggle for tight option
\togglefalse{use-tight} % Default to false
\DeclareOption{tight}{\toggletrue{use-tight}}
\ProcessOptions\relax
%-----------------------------------------------------------------
% KEY-VALUE OPTIONS
%-----------------------------------------------------------------
\RequirePackage{kvoptions}
\RequirePackage{etoolbox} % For conditional logic
\SetupKeyvalOptions{
  family=myclass,
  prefix=myclass@
}
\DeclareStringOption[regular]{layout} % Default: regular
\DeclareStringOption[1]{columns}      % Default: 1 column
\DeclareStringOption[2]{secnumdepth}
\ProcessKeyvalOptions*
%-----------------------------------------------------------------
% LAYOUTS
%-----------------------------------------------------------------
% Regular
%-----------------------------------------------------------------
\ifdefstring{\myclass@layout}{regular}{
  \RequirePackage[
    paperheight=297mm,
    paperwidth=210mm,
    top=18mm,
    bottom=18mm,
    footskip=10mm,
    inner=18mm,
    outer=18mm,
    centering
  ]{geometry}
  %-----------------------------------------------------------------
  \setlength{\columnsep}{11mm}
  %-----------------------------------------------------------------
}{}
%-----------------------------------------------------------------
% Summary
%-----------------------------------------------------------------
\ifdefstring{\myclass@layout}{summary}{
  %-----------------------------------------------------------------
  \RequirePackage[
    paperheight=210mm,
    paperwidth=297mm,
    top=1mm,
    bottom=1mm,
    inner=1mm,
    outer=1mm,
    centering
  ]{geometry}
}{}
%-----------------------------------------------------------------
% Preview
%-----------------------------------------------------------------
\newlength{\previewwidth}
\setlength\previewwidth{83.5mm}

\ifdefstring{\myclass@layout}{preview}{

  \iftoggle{use-tight}{\setlength\previewwidth{73.5mm}}{}
  % }{% else
  %   \setlength\previewwidth{83.5mm}}
  \RequirePackage[
    paperheight=210mm,
    paperwidth=\previewwidth,
    top=1mm,
    bottom=1mm,
    inner=1mm,
    outer=1mm,
    centering
  ]{geometry}
}{}
%-----------------------------------------------------------------
% Columns
%-----------------------------------------------------------------
\newtoggle{do-multicol}
\ifnum\myclass@columns=1
\togglefalse{do-multicol}
\else
\toggletrue{do-multicol}
\def\numcolumns{\myclass@columns}
\fi
%-----------------------------------------------------------------
% Section depth
%-----------------------------------------------------------------
\RequirePackage{sectsty}
\setcounter{secnumdepth}{\myclass@secnumdepth}
\setcounter{tocdepth}{\myclass@secnumdepth}
%-----------------------------------------------------------------
% TIGHT
%-----------------------------------------------------------------
\newtoggle{use-small-font}
\togglefalse{use-small-font}
%-----------------------------------------------------------------
\iftoggle{use-tight}{
  %-----------------------------------------------------------------
  \toggletrue{use-small-font}
  %-----------------------------------------------------------------
  \pagestyle{empty}
  %-----------------------------------------------------------------
  % \setlength{\headsep}{10mm}
  \setlength{\columnsep}{3mm}
  %-----------------------------------------------------------------
  \setlength{\intextsep}{0.2mm} % Space above/below in text
  \setlength{\textfloatsep}{0.2mm} % Space between floats
  \setlength{\floatsep}{0.2mm} % Space between floats
  %-----------------------------------------------------------------
  \setlength{\parindent}{1mm}
  \setlength{\parskip}{1mm}
  %-----------------------------------------------------------------
  \setlist{itemsep=0mm, topsep=0mm} % For all itemize/enumerate
  \setlist[itemize]{itemsep=0pt, leftmargin=3mm}
  \setlist[enumerate]{itemsep=0pt, leftmargin=4mm}
  %----------------------------------------------------------------
  \setlength{\jot}{.2mm}
  % -----------------------------------------------------------------
  % space around title and fontsize
  % -----------------------------------------------------------------
  \renewcommand{\section}{\@startsection{section}{1}{\z@}
    {.5mm}% Space before
    {.5mm}% Space after
  {\normalfont\normalsize\bfseries}}
  \renewcommand{\subsection}{\@startsection{subsection}{2}{\z@}%
    {.25mm}%
    {.25mm}%
  {\normalfont\small\bfseries}}
  \renewcommand{\subsubsection}{\@startsection{subsubsection}{3}{\z@}%
    {.15mm}%
    {.15mm}%
  {\normalfont\footnotesize\bfseries}}
}{}
%-----------------------------------------------------------------
% Chapter
%-----------------------------------------------------------------
% Add chapter functionality in article class
\newcounter{Chapcounter}
\newcommand\showmycounter{\addtocounter{Chapcounter}{1}\themycounter}
%%% style ideas
% \addtocounter{Chapcounter}{1}\Large{\textbf{\color{RoyalBlue}#1}}
% \addcontentsline{toc}{section}{ \color{blue} Chapter:~\theChapcounter~~ #1}
\iftoggle{use-tight}{
  \newcommand{\chapter}[1] {
    \addtocounter{Chapcounter}{1}{\large\textbf{~#1}}
    \addcontentsline{toc}{section}{#1}
}}{
  % for non-tight chaptes
  \newcommand{\chapter}[1] {
    \addtocounter{Chapcounter}{1}{\Large\textbf{~#1}}
    \addcontentsline{toc}{section}{#1}
}}
%-----------------------------------------------------------------
% LANGUAGE, FONT AND TIME
%-----------------------------------------------------------------
% \RequirePackage[ngerman]{babel}
\RequirePackage[english]{babel}
\babelfont{rm}{Roboto Condensed}
\babelprovide{ngerman}
%-----------------------------------------------------------------
\RequirePackage{roboto-mono}
%-----------------------------------------------------------------
% Date
\RequirePackage[ddmmyyyy]{datetime}
\renewcommand{\dateseparator}{.} % has to be after language
% --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- ---
% COLOR
% --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- ---
\RequirePackage{soul} % for highlighting
\sethlcolor{BrickRed}%!90}
% \sethlcolor{RoyalBlue}%!90}
\definecolor{hltext}{rgb}{256,256,256}
\newcommand{\ssthl}[1]{%
  \textbf{\textcolor{hltext}{\hl{#1}}}%
}
% --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- ---
% Color frames
% --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- ---
\colorlet{default-box-color}{RoyalBlue}

% box with title and coloured background
\newtcolorbox{sstTitleBox}[2][default-box-color]{
  colframe=#1,
  colback=#1!20,
  bottom=0pt,
  left=0pt,
  right=0pt,
  top=2pt,
  title=\center\textbf{\large #2},
  breakable
}
% for boxes with fail break...
\newtcolorbox{sstBreakBox}[2][default-box-color]{
  colframe=#1,
  colback=#1!20,
  bottom=0pt,
  left=0pt,
  right=0pt,
  top=2pt,
  title=\center\textbf{\large #2},
  % breakable
}
% only thin, empty frame with white background
\newtcolorbox{sstOnlyFrame}[1][default-box-color]{
  colframe=#1,
  colback=white,
  left=0pt,
  bottom=0pt,
  right=0pt,
  top=0pt,
  arc=0mm,
  boxrule=.25mm,
}
% one color box, full filled frame
\newtcolorbox{sstFullFrame}[1][default-box-color]{
  colframe=#1,
  colback=#1,
  left=0pt,
  bottom=0pt,
  right=0pt,
  top=0pt,
  arc=0mm,
  boxrule=.25mm,
}

% --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- ---
% Coding Boxes
% --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- ---
\RequirePackage{listings}
\definecolor{text}{HTML}{f2f4f8}
\definecolor{background}{HTML}{222222}
\definecolor{string}{HTML}{1fa25a}
\definecolor{comment}{HTML}{b6b8bb}
\definecolor{keyword}{HTML}{ca4780}
\definecolor{function}{HTML}{6690d9}
\definecolor{builtin}{HTML}{a27fd9}
\definecolor{instantiate}{HTML}{3ddbd9}

\lstdefinestyle{sst}
{
  language=Python,
  basicstyle=\robotomono\scriptsize\color{text},
  backgroundcolor=\color{background},
  stringstyle=\color{string},
  commentstyle=\color{comment},
  keywordstyle=\color{keyword},
  keywordstyle=[2]\color{builtin},
  deletekeywords={def},
  morekeywords=[2]{def},
  keywordstyle=[3]\color{function},
  morekeywords=[3]{hello_world,get_next_u, estimator,
  target_selector, mpc_regulator,},
  keywordstyle=[4]\color{instantiate},
  morekeywords=[4]{Measurement,Reference},
  showstringspaces=false,
  breakatwhitespace=true,
  frame=true,
  tabsize=4,
  xleftmargin=1mm,
  xrightmargin=1mm,
  frame=tlbr,
}
% ----------------------------------------------------------------
% CUSTOM COMMANDS
% -----------------------------------------------------------------
% Theorem styles
% -----------------------------------------------------------------
\RequirePackage{amsthm}
\theoremstyle{definition}
\newtheorem{definition}{Definition}
\newtheorem{theorem}{Theorem}
\newtheorem{proposition}{Proposition}
\newtheorem{corollary}{Corollary}
\newtheorem{remark}{Remark}
\newtheorem{lemma}{Lemma}
%-----------------------------------------------------------------
\newcommand{\T}{^\textnormal{\scriptsize T}}%TODO: replace with proper T
\DeclareMathOperator{\argmin}{argmin}
\DeclareMathOperator{\dom}{dom}
\DeclareMathOperator{\pre}{pre}
```
"""

if __name__ == "__main__":
    thunder()
    # printer.print(create_prompt("tesT"))
