from datetime import datetime
from pathlib import Path
import hashlib
import html
import json
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]

# Remove the previous structure; git history and .tmp/site-v1-backup keep the old version.
for name in ["index.html", "about", "writing", "contact", "projects", "languages", "zh"]:
    path = ROOT / name
    if path.is_dir():
        shutil.rmtree(path)
    elif path.exists():
        path.unlink()

for directory in ["about", "writing", "projects", "zh"]:
    (ROOT / directory).mkdir(parents=True, exist_ok=True)
(ROOT / "writing" / "technical").mkdir(parents=True, exist_ok=True)
(ROOT / "writing" / "series").mkdir(parents=True, exist_ok=True)
(ROOT / "zh" / "about").mkdir(parents=True, exist_ok=True)
(ROOT / "zh" / "writing" / "technical").mkdir(parents=True, exist_ok=True)
(ROOT / "zh" / "writing" / "series").mkdir(parents=True, exist_ok=True)
(ROOT / "zh" / "projects").mkdir(parents=True, exist_ok=True)


def page_url(rel, lang):
    prefix = "/zh/" if lang == "zh" else "/"
    return prefix + rel


def other_lang_url(rel, lang):
    if lang == "zh":
        return "/" + rel
    return "/zh/" + rel


def sidebar(lang, active, rel):
    prefix = "/zh/" if lang == "zh" else "/"
    labels = {
        "en": {
            "role": "Computer Science & Statistics · UBC",
            "about": "About me",
            "contact": "Contact me",
            "writing": "Writing",
            "projects": "Projects",
            "switch": "中文",
            "email": "Email",
        },
        "zh": {
            "role": "计算机科学与统计 · UBC",
            "about": "关于我",
            "contact": "联系我",
            "writing": "写作",
            "projects": "项目",
            "switch": "English",
            "email": "邮箱",
        },
    }[lang]

    def item(key, href, text):
        current = ' aria-current="page"' if key == active else ""
        return f'<a href="{href}"{current}>{text}</a>'

    subnav = ""
    if active == "writing":
        cats = categories[lang]
        subnav = '<div class="side-subnav" aria-label="Writing categories">'
        for cid, label, title, desc in cats:
            subnav += f'<a href="{prefix}writing/#{cid}" data-category-link="{cid}" data-category-title="{title}" data-category-eyebrow="{label}" data-category-overview="{desc}">{label}</a>'
        subnav += "</div>"

    contact_sub = f'<div class="side-subnav" aria-label="Contact"><a href="{prefix}about/#contact">{labels["contact"]}</a></div>'

    current_lang = "EN" if lang == "en" else "中文"
    other_lang = "中文" if lang == "en" else "EN"
    return f"""
    <aside class="site-sidebar">
        <div class="sidebar-top">
            <a class="sidebar-home" href="{prefix}">
                <img class="avatar" src="/assets/avatar.png" alt="Lilien Bu avatar">
                <span class="sidebar-name">Lilien Bu</span>
            </a>
            <p class="sidebar-role">{labels['role']}</p>
        </div>

        <nav class="side-nav" aria-label="Primary navigation">
            {item('about', prefix + 'about/', labels['about'])}
            {contact_sub}
            {item('projects', prefix + 'projects/', labels['projects'])}
            {item('writing', prefix + 'writing/', labels['writing'])}
            {subnav}
        </nav>

        <div class="side-bottom">
            <div class="lang-switch">
                <a href="{page_url(rel, lang)}" aria-current="true">{current_lang}</a>
                <span>/</span>
                <a href="{other_lang_url(rel, lang)}">{other_lang}</a>
            </div>
        </div>
    </aside>"""


def head(lang, title, description):
    html_lang = "zh-CN" if lang == "zh" else "en"
    return f"""<!DOCTYPE html>
<html lang="{html_lang}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="{description}">
    <title>{title}</title>
    <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Noto+Sans+SC:wght@400;500;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/assets/styles.css">
    <script src="/assets/site.js" defer></script>
</head>"""


def close_page(lang):
    if lang == "zh":
        return """
    <footer class="main-footer">
        <div class="wrap">
            <span>© 2026 Lilien Bu</span>
            <span>用文字和代码记录正在发生的事。</span>
        </div>
    </footer>
</body>
</html>"""
    return """
    <footer class="main-footer">
        <div class="wrap">
            <span>© 2026 Lilien Bu</span>
            <span>Notes on systems, data, and the things in between.</span>
        </div>
    </footer>
</body>
</html>"""


def timeline(lang):
    prefix = "/zh/" if lang == "zh" else "/"
    items = []
    for project in PROJECTS[lang]:
        if not project.get("visible", True):
            continue
        items.append(f"""
            <article class="timeline-item">
                <div class="timeline-date">
                    <span class="timeline-type">{project['type']}</span>
                    <span>{project['duration']}</span>
                </div>
                <span class="timeline-dot" aria-hidden="true"></span>
                <div class="timeline-body">
                    <h2><a href="{prefix}projects/{project['slug']}.html">{project['title']}</a></h2>
                    <p>{project['summary']}</p>
                </div>
            </article>""")
    return '<div class="timeline">' + "".join(items) + "</div>"


# Posts shown on home and in the technical writing category.
articles = {
    "en": [
        {
            "slug": "layering-a-computer-use-agent",
            "title": "Layering a computer-use agent",
            "date": "2026.11",
            "tag": "Systems",
            "excerpt": "One model should not own every action. A supervisor, domain agents, capability agents, and a broker make the system easier to test and change.",
            "body": """
            <p>A computer-use agent looks simple from the outside: give a model a task, let it choose an action, observe the result, repeat. The trouble starts when “action” can mean running a shell command, clicking a browser button, or reading a desktop window. Those are different tools with different failure modes, and one prompt that tries to own all of them becomes hard to test and harder to change.</p>
            <p>My current design splits the system into four layers. The point is not abstraction for its own sake; it is to make each layer answer a smaller question.</p>
            <h2>Four layers, four questions</h2>
            <p>At the top, a <strong>supervisor</strong> reads the task, decides what kind of work comes next, and delegates. It does not click and it does not write a Playwright script. Its job is planning and composition.</p>
            <p>Below that, <strong>domain agents</strong> understand a kind of task. A report agent knows how to gather and structure information; an application agent knows the shape of a form-filling workflow. They still do not touch the operating system directly.</p>
            <p>The actual actions live in <strong>capability agents</strong>: terminal, browser, desktop, and visual. Each wraps a narrow surface and returns an observation in a predictable shape. A failed command and a failed click should not look the same to the layer above.</p>
            <p>Between the agents and the tools sits a <strong>broker</strong>. It exposes stable operations such as <code>terminal</code>, <code>browser</code>, <code>desktop_app</code>, and <code>screen</code>. The agents call the broker; the broker decides which MCP server or local adapter handles the request.</p>
            <h2>What the broker buys</h2>
            <p>A broker is a seam. It means the supervisor can be tested with a scripted model and a mock broker before any real browser is launched. It means a capability can be replaced without rewriting the planning prompt. It also gives the system one place to enforce confirmation rules for risky actions.</p>
            <p>The cost is real: more moving parts, more messages, and more latency. A single agent with a terminal tool is easier to demo. The layered version is easier to debug when the demo stops working, which is the trade I care about.</p>
            <blockquote>The useful question is not “how smart is the agent?” It is “when it fails, can I tell which layer failed?”</blockquote>
            <h2>What I would change next</h2>
            <p>The next version needs a stronger evaluation ledger: every task, step, observation, and outcome recorded in one place. The architecture is clear enough to extend, but the evidence is still mostly manual.</p>
            <p>The other change is narrower permissions. A desktop agent should not inherit the terminal’s ability to run arbitrary commands. The broker is the right place to draw that boundary, but the boundary has to be explicit in policy, not implied by which tool the model happens to choose.</p>
            """,
        },
        {
            "slug": "a-database-for-prompt-evaluation",
            "title": "A database for prompt evaluation",
            "date": "2026.11",
            "tag": "Databases",
            "excerpt": "What PromptXBench had to model so that two prompt versions could be compared without losing the test case, the criterion, or the score.",
            "body": """
            <p>PromptXBench started with a simple comparison problem. A team has two versions of a prompt, several models, and a pile of test cases. Did the new version improve? The answer depends on which test case, which criterion, and which model you are looking at. A spreadsheet loses that context quickly.</p>
            <p>I worked on the test-case and evaluation side of the project: the part that records what was tested, how it was judged, and what score a result received. The design had to keep three things separate.</p>
            <h2>Three separations that mattered</h2>
            <p>First, a <strong>test case</strong> is not a <strong>test result</strong>. The case is reusable: the same input and expected behaviour can be used against many prompt versions and models. The result belongs to one session, one model, and one prompt version. Mixing them would duplicate the test definition on every run.</p>
            <p>Second, a <strong>criterion</strong> is not a score. A criterion defines how to judge a result — a binary pass condition or a numeric range with a guide. The score is an evaluation record attached to one result and one criterion. That separation lets the same result be judged on correctness and tone without changing the result.</p>
            <p>Third, assigning criteria to test cases and assigning test cases to prompt versions are both many-to-many relationships. They need their own tables. A test case can have several criteria; a criterion can apply to several cases. A prompt version can be tested on many cases; a case can be used by many versions.</p>
            <h2>The criterion subtype problem</h2>
            <p>Binary and scored criteria share an identity and a name, but they do not share the same attributes. A binary criterion has a pass condition. A scored criterion has a minimum, a maximum, and a scoring guide. I modelled that as an ISA: one base table for the shared fields and one subtype table for each kind.</p>
            <p>The database can enforce that a subtype row points at a real criterion, but it cannot easily enforce “exactly one subtype” for every base row. That rule lives in the application. The same is true for a binary score: the database can check that a score is non-negative, but the application has to reject anything other than 0 or 1.</p>
            <h2>What the UI has to remember</h2>
            <p>A form that only validates on the client is not enough. The evaluation form has to check that the result exists, that the criterion exists, and that the score fits the criterion’s type and range. It also has to handle the duplicate case: one result should not receive two scores for the same criterion.</p>
            <p>I added a boundary suite around those rules: empty and null scores, binary values below 0 and above 1, scored values just outside the range, missing foreign keys, duplicate assignments, and deleting rows that are still referenced. The useful part was not the number of checks; it was finding the places where the application and the database disagreed about what “valid” meant.</p>
            <h2>The queries I owned</h2>
            <p>The evaluation side also gave me three report queries. One finds the best average score per category and criterion, using a grouped average and a ranking window. One finds test cases with no criteria, using <code>NOT EXISTS</code>. The division query asks which models have a result for every test case in a category — a double <code>NOT EXISTS</code> that reads more clearly than it sounds.</p>
            <p>The lesson I keep coming back to is that the schema is not just storage. It decides which questions are easy to ask. Keeping the test definition, the run, the result, and the judgement separate is what makes a comparison query possible at all.</p>
            """,
        },
        {
            "slug": "what-belongs-in-an-options-dataset",
            "title": "What belongs in an options dataset",
            "date": "2026.11",
            "tag": "Data",
            "excerpt": "An audit of variable choices, and why an identifier from one dataset does not make every variable from that dataset reusable.",
            "body": """
            <p>A variable can be useful in one dataset and misleading in another. The trap is assuming that because two tables share an identifier — a stock code, a date, a ticker — every column from the first table belongs in the second.</p>
            <p>I ran into this while auditing an options research codebase. The code had a rich set of fields: strike, maturity, implied volatility, delta, knockout barriers, coupons. It also had a wind code identifying the underlying. It was tempting to carry the whole row into a stock-level dataset because the identifier matched. That would have been a modelling mistake.</p>
            <h2>An identifier is not a model</h2>
            <p>A wind code tells you which instrument you are looking at. It does not tell you that an option’s hedge ratio is a property of a stock transaction. Delta describes how an option price changes when the underlying moves; it is not a field you attach to a buy or sell order for the stock itself. The same is true for strike, knockout barriers, and coupon schedules.</p>
            <p>The shared identifier is a join key, not a licence to reuse semantics. Once that distinction is clear, the design gets simpler: the stock dataset keeps price, quantity, side, fees, and realized P&amp;L; the option dataset keeps the contract terms and Greeks. They can be linked for analysis without pretending they are the same object.</p>
            <h2>What I would keep</h2>
            <p>The useful transferable ideas were not columns. They were habits:</p>
            <ul>
                <li>Write down what each variable means before it enters a model.</li>
                <li>Separate market data, predictions, and realized outcomes into different tables.</li>
                <li>Record the model run that produced a prediction, not just the prediction.</li>
                <li>Evaluate against outcomes after the fact, not against the same data used to fit.</li>
            </ul>
            <p>Those habits apply to any prediction ledger. The option-specific fields do not.</p>
            <h2>The audit question</h2>
            <p>The question I now ask before adding a column is: “If this variable disappeared, would the decision still mean the same thing?” If the answer is no, the variable is probably part of the decision, not just context. If the answer is yes, it may still be useful — but it should be labelled as context, not treated as a feature by default.</p>
            <p>That is a slower way to build a dataset. It is also the difference between a model that can be explained and a table that merely has a lot of columns.</p>
            """,
        },
    ],
    "zh": [
        {
            "slug": "layering-a-computer-use-agent",
            "title": "给 computer-use agent 分层",
            "date": "2026.11",
            "tag": "系统",
            "excerpt": "不应该让一个模型拥有所有动作。supervisor、领域 agent、能力 agent 和 broker 让系统更容易测试，也更容易修改。",
            "body": """
            <p>从外面看，computer-use agent 很简单：给模型一个任务，让它选择动作，观察结果，重复。麻烦从“动作”这个词开始：它可以是运行一条 shell 命令、点击浏览器按钮，或者读取桌面窗口。它们有不同的失败方式；一个试图包揽全部的 prompt，会变得很难测试，也很难修改。</p>
            <p>我现在的设计把系统分成四层。分层不是为了让架构看起来复杂，而是让每一层回答一个更小的问题。</p>
            <h2>四层，四个问题</h2>
            <p>最上面是 <strong>supervisor</strong>：读任务，决定下一步是什么类型的 work，然后交给下面。它不点击，也不写 Playwright 脚本。它负责规划和组合。</p>
            <p>下面是 <strong>领域 agent</strong>：理解一类任务。report agent 知道如何收集和组织信息；apply agent 知道填表流程长什么样。它们仍然不直接碰操作系统。</p>
            <p>真正的动作在 <strong>能力 agent</strong> 里：terminal、browser、desktop、visual。每个只包住一个窄接口，返回结构可预测的 observation。命令失败和点击失败，不应该在上层看起来一样。</p>
            <p>在 agent 和工具之间是 <strong>broker</strong>。它暴露 <code>terminal</code>、<code>browser</code>、<code>desktop_app</code>、<code>screen</code> 这样的稳定操作。agent 调用 broker；broker 决定由哪个 MCP server 或本地 adapter 处理。</p>
            <h2>broker 带来了什么</h2>
            <p>broker 是一个接缝。supervisor 可以用 scripted model 和 mock broker 测试，不需要先启动真实浏览器。某个能力可以替换，而不用重写规划 prompt。它还提供了一个统一的地方，为危险动作加确认规则。</p>
            <p>代价也是真的：更多移动部件、更多消息、更高延迟。一个带 terminal 工具的 agent 更容易演示；分层版本在演示坏掉时更容易 debug。后者是我更在意的取舍。</p>
            <blockquote>有用的问题不是“这个 agent 有多聪明”，而是“它失败时，我能不能判断是哪一层失败了？”</blockquote>
            <h2>下一步</h2>
            <p>下一版需要更强的 evaluation ledger：每个任务、每一步、每次观察和结果，都记录在同一个地方。现在的架构已经足够清楚，可以继续扩展，但证据大多还是手工的。</p>
            <p>另一个改动是更窄的权限。desktop agent 不应该继承 terminal 执行任意命令的能力。broker 是画这条边界的地方，但边界必须写进 policy，而不是依赖模型碰巧选择了哪个工具。</p>
            """,
        },
        {
            "slug": "a-database-for-prompt-evaluation",
            "title": "为 prompt 评估设计一个数据库",
            "date": "2026.11",
            "tag": "数据库",
            "excerpt": "PromptXBench 如何在不丢失 test case、criterion 和 score 的前提下，比较两个 prompt 版本。",
            "body": """
            <p>PromptXBench 从一个简单的比较问题开始：团队有两个 prompt 版本、几个模型和一堆测试用例。新版本到底有没有变好？答案取决于你看的是哪个测试用例、哪个评价标准、哪个模型。Spreadsheet 很快会丢失这些上下文。</p>
            <p>我负责的是 test case 和 evaluation 部分：记录测了什么、怎么判断、结果得了多少分。设计时必须把三件事分开。</p>
            <h2>三个重要的分离</h2>
            <p>第一，<strong>test case</strong> 不是 <strong>test result</strong>。case 是可复用的：同一个输入和预期行为，可以用在很多 prompt 版本和模型上。result 属于某一次 session、某一个模型、某一个 prompt 版本。混在一起，每次运行都要重复定义测试。</p>
            <p>第二，<strong>criterion</strong> 不是 score。criterion 定义怎么判断：二元的 pass condition，或者带 guide 的数值范围。score 是挂在某个 result 和某个 criterion 上的 evaluation record。这样同一个 result 可以分别被 correctness 和 tone 评价，而不用改 result 本身。</p>
            <p>第三，把 criteria 分配给 test cases、把 test cases 分配给 prompt versions，都是多对多关系。它们需要自己的表：一个 test case 可以有多个 criteria，一个 criterion 可以用于多个 cases；一个 prompt version 可以测多个 cases，一个 case 也可以被多个 versions 使用。</p>
            <h2>criterion 的子类型</h2>
            <p>binary 和 scored criterion 共享 ID 和名字，但属性不同。binary 有 pass condition；scored 有 min、max 和 scoring guide。我用 ISA 建模：一张 base table 放共享字段，每种类型一张 subtype table。</p>
            <p>数据库可以保证 subtype row 指向真实 criterion，但很难保证每个 base row 恰好有一个 subtype。这个规则放在应用层。binary score 也一样：数据库可以检查分数非负，但应用层必须拒绝 0/1 之外的值。</p>
            <h2>UI 需要记住什么</h2>
            <p>只在客户端校验是不够的。evaluation form 要检查 result 存在、criterion 存在，并且 score 符合 criterion 的类型和范围。还要处理重复：同一个 result 不应该在同一个 criterion 上得到两个分数。</p>
            <p>我为这些规则加了一组边界测试：空值和 null score、binary 小于 0 和大于 1、scored 刚好越界、外键不存在、重复 assignment，以及删除仍被引用的行。真正有用的不是测试数量，而是发现应用层和数据库对“valid”的理解哪里不一致。</p>
            <h2>我负责的查询</h2>
            <p>evaluation 这部分还给了我三个报表查询。一个找每个 category 和 criterion 的最佳平均分，用 grouped average 和 ranking window；一个找没有 criteria 的 test cases，用 <code>NOT EXISTS</code>；division 查询问哪些模型拥有某个 category 里每个 test case 的 result——一个听起来复杂、读起来其实清楚的 double <code>NOT EXISTS</code>。</p>
            <p>我反复想到的一点是：schema 不只是存储。它决定了哪些问题容易问。把测试定义、运行、结果和判断分开，才让比较查询成为可能。</p>
            """,
        },
        {
            "slug": "what-belongs-in-an-options-dataset",
            "title": "期权数据里该放什么",
            "date": "2026.11",
            "tag": "数据",
            "excerpt": "一次变量选择审计：为什么一个 dataset 里的 identifier，不代表那个 dataset 里的每个变量都可以复用。",
            "body": """
            <p>一个变量在一个 dataset 里有意义，换到另一个 dataset 里可能产生误导。陷阱在于：两张表共享一个 identifier——股票代码、日期、ticker——就以为第一张表的每一列都该进入第二张表。</p>
            <p>我在审计一个期权研究代码库时遇到这个问题。代码里有很多字段：strike、maturity、implied volatility、delta、knockout barriers、coupons，还有一个标识 underlying 的 wind code。因为 identifier 对得上，把整行带进股票级 dataset 看起来很诱人。但那是建模错误。</p>
            <h2>identifier 不是 model</h2>
            <p>wind code 告诉你正在看哪个标的，但它不说明 option 的 hedge ratio 是股票交易的属性。delta 描述的是 underlying 变动时期权价格如何变化；它不是附加在股票买卖订单上的字段。strike、knockout barriers、coupon schedules 也一样。</p>
            <p>共享 identifier 只是 join key，不是复用语义的许可证。想清楚这一点，设计反而简单：股票 dataset 保留 price、quantity、side、fees 和 realized P&amp;L；期权 dataset 保留合约条款和 Greeks。它们可以为了分析而连接，但不需要假装是同一个对象。</p>
            <h2>我会保留什么</h2>
            <p>真正可迁移的不是列，而是习惯：</p>
            <ul>
                <li>变量进入模型之前，先写清楚它是什么意思。</li>
                <li>把 market data、predictions 和 realized outcomes 放在不同的表里。</li>
                <li>记录产生预测的 model run，而不只是预测本身。</li>
                <li>用事后结果评估，而不是用拟合时的同一批数据。</li>
            </ul>
            <p>这些习惯适用于任何 prediction ledger；期权特有的字段不适用。</p>
            <h2>审计问题</h2>
            <p>现在添加一列之前，我会问：“如果这个变量消失了，这个决策还是同一个意思吗？”如果答案是否定的，它可能是决策的一部分，而不只是上下文。如果答案是肯定的，它仍然可能有用——但应该被标记为上下文，而不是默认当作 feature。</p>
            <p>这样建 dataset 会慢一些。但这也是一张能解释的模型和一张只是列很多的表之间的区别。</p>
            """,
        },
    ],
}

def summary_from_body(body):
    paragraphs = re.findall(r"<p>.*?</p>", body, flags=re.S)
    return "".join(paragraphs[:2])


DEFAULT_CATEGORIES = {
    "en": [
        ("logs", "Logs", "Logs", "Project logs, working notes, and decisions made along the way."),
        ("essays", "Articles", "Articles", "Reading notes, film notes, and small observations from ordinary days."),
        ("fiction", "Fiction", "Original fiction", "Short stories and fragments, still being collected."),
        ("trpg", "TRPG", "Tabletop", "Call of Cthulhu investigator; former Keeper. Campaign, character, and scenario notes."),
    ],
    "zh": [
        ("logs", "日志", "日志", "项目日志、工作笔记，以及过程中做出的决定。"),
        ("essays", "随笔", "随笔", "收录了迄今为止的阅读、观影笔记，和生活感悟。"),
        ("fiction", "原创故事", "原创故事", "原创短篇与片段，暂时还在整理。"),
        ("trpg", "TRPG", "跑团", "COC 调查员，曾担任守秘人（KP）。记录跑团、角色与模组笔记。"),
    ],
}

CATEGORIES_FILE = ROOT / "content" / "categories.json"


def load_categories():
    try:
        data = json.loads(CATEGORIES_FILE.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return DEFAULT_CATEGORIES
    if not isinstance(data, dict):
        return DEFAULT_CATEGORIES
    loaded = {}
    for lang in ("en", "zh"):
        rows = []
        for item in data.get(lang, []):
            if isinstance(item, dict) and item.get("id"):
                rows.append((
                    item["id"],
                    item.get("label", item["id"]),
                    item.get("title", item.get("label", item["id"])),
                    item.get("overview", ""),
                ))
        loaded[lang] = rows or DEFAULT_CATEGORIES[lang]
    return loaded


categories = load_categories()

ARTICLES_FILE = ROOT / "content" / "articles.json"


def load_articles():
    try:
        data = json.loads(ARTICLES_FILE.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return []
    return [item for item in data if isinstance(item, dict) and item.get("slug")]


ARTICLES = load_articles()


def pair_text(value):
    if isinstance(value, dict):
        return {
            "en": str(value.get("en", "") or ""),
            "zh": str(value.get("zh", "") or ""),
        }
    text = str(value or "")
    return {"en": text, "zh": text}


def localized(value, lang):
    pair = pair_text(value)
    return pair.get(lang) or pair.get("zh" if lang == "en" else "en")


def date_key(value):
    match = re.search(r"(\d{4})[.\-/](\d{1,2})", str(value or ""))
    if not match:
        return 0
    return int(match.group(1)) * 100 + int(match.group(2))


def chinese_number(value):
    digits = "零一二三四五六七八九"
    try:
        number = int(value)
    except (TypeError, ValueError):
        return str(value)
    if number < 10:
        return digits[number]
    if number < 20:
        return "十" + (digits[number % 10] if number % 10 else "")
    if number < 100:
        return digits[number // 10] + "十" + (digits[number % 10] if number % 10 else "")
    return str(number)


def category_label(lang, category_id):
    for item_id, label, _title, _overview in categories[lang]:
        if item_id == category_id:
            return label
    return category_id


def row_tag(lang, category_id):
    if category_id == "logs":
        return "Log" if lang == "en" else "日志"
    if category_id == "fiction":
        return "Fiction" if lang == "en" else "小说"
    return category_label(lang, category_id)


def article_excerpt(lang, article):
    summary = localized(article.get("summary"), lang)
    if summary:
        return summary
    raw = localized(article.get("body"), lang)
    plain = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    return " ".join(plain.split())[:180]


def project_by_slug(lang, slug):
    return next((item for item in PROJECTS[lang] if item["slug"] == slug), None)


def writing_posts(lang):
    posts = []
    for article in ARTICLES:
        if article.get("hidden"):
            continue
        category = str(article.get("category", "fiction"))
        project = project_by_slug(lang, article.get("series", ""))
        posts.append({
            "title": localized(article.get("title"), lang) or article["slug"],
            "date": str(article.get("date", "")),
            "tag": row_tag(lang, category),
            "excerpt": article_excerpt(lang, article),
            "category": category,
            "slug": article["slug"],
            "href": f"writing/{article['slug']}.html",
            "series_slug": project["slug"] if project else "",
            "series": project["title"] if project else "",
            "chapter": int(article.get("chapter", 1) or 1),
        })
    return sorted(posts, key=lambda post: (date_key(post["date"]), post["slug"]), reverse=True)


def project_chapters(lang, project):
    chapters = []
    for article in ARTICLES:
        if article.get("hidden") or article.get("series") != project["slug"]:
            continue
        chapters.append({
            "title": localized(article.get("title"), lang) or article["slug"],
            "date": str(article.get("date", "")),
            "excerpt": article_excerpt(lang, article),
            "chapter": int(article.get("chapter", 1) or 1),
            "href": f"writing/{article['slug']}.html",
        })
    chapters = sorted(chapters, key=lambda item: (int(item["chapter"]), date_key(item["date"])))
    for index, chapter in enumerate(chapters, 1):
        chapter["display_chapter"] = index
    return chapters


def series_nav(lang, project, current_href):
    chapters = project_chapters(lang, project)
    index = next((i for i, item in enumerate(chapters) if item["href"] == current_href), None)
    if index is None:
        return ""
    prefix = "/zh/" if lang == "zh" else "/"
    labels = ("Previous chapter", "Next chapter") if lang == "en" else ("上一章", "下一章")
    nav_parts = []
    if index > 0:
        previous = chapters[index - 1]
        nav_parts.append(
            f'<a class="chapter-link prev" href="{prefix}{previous["href"]}">← {labels[0]} · {html.escape(previous["title"])}</a>'
        )
    if index + 1 < len(chapters):
        following = chapters[index + 1]
        nav_parts.append(
            f'<a class="chapter-link next" href="{prefix}{following["href"]}">{labels[1]} · {html.escape(following["title"])} →</a>'
        )
    if not nav_parts:
        return ""
    return '<nav class="chapter-nav">' + "".join(nav_parts) + "</nav>"


PROJECTS = {
    "en": [
        {
            "slug": "personal-site",
            "type": "Personal project",
            "duration": "2026.11 — 2026.12",
            "title": "Personal Portfolio Website",
            "summary": "A bilingual static portfolio with a black-and-white visual system, a writing archive, and a timeline-based project page.",
            "logs": [
                {
                    "slug": "writing-archive",
                    "date": "2026.11",
                    "title": "Designing the writing archive",
                    "excerpt": "Why the writing section became a chronological archive instead of a set of category landing pages.",
                    "body": "<p>The first version treated each writing category as its own landing page. It looked organized, but it hid the actual writing behind another layer of navigation. The archive should make the writing itself the first thing you see.</p><p>The current version keeps one chronological list and moves categories into the left menu and a small switcher. Category descriptions explain the section without becoming a second title.</p>",
                },
                {
                    "slug": "light-surface",
                    "date": "2026.12",
                    "title": "Moving the site to a light surface",
                    "excerpt": "A note on the switch from a dark interface to a white base with a line-art image and a noisy gradient.",
                    "body": "<p>The drawings are black line work on a transparent ground. A dark interface forced them to read as white lines, which changed the work. A white base lets the line work stay black and gives the page a cleaner starting point.</p><p>The gradient and noise are there to keep the surface from feeling flat, not to compete with the image. The result is quieter than the first dark version and closer to a printed page.</p>",
                },
            ],
        },
        {
            "slug": "promptxbench",
            "type": "Coursework",
            "duration": "2026.09 — 2026.11",
            "title": "PromptXBench: Prompt Evaluation Database",
            "summary": "A relational database and web app for tracking prompt versions, reusable test cases, evaluation criteria, and scores across models.",
            "logs": [
                {
                    "slug": "evaluation-schema",
                    "date": "2026.10",
                    "title": "Designing the evaluation schema",
                    "excerpt": "Separating a test case from its result, and a criterion from the score it produces.",
                    "body": "<p>A test case is reusable; a result belongs to one session, model, and prompt version. Combining them would duplicate the test definition on every run.</p><p>The same separation applies to criteria and scores. A criterion defines how to judge; an evaluation record stores one judgement on one result. That makes the schema longer, but it keeps the comparison query honest.</p>",
                },
                {
                    "slug": "boundary-tests",
                    "date": "2026.11",
                    "title": "Boundary tests for scores and keys",
                    "excerpt": "Testing the places where the application and the database disagree about what valid means.",
                    "body": "<p>The application had to reject empty scores, binary values outside 0 and 1, and scored values outside the criterion range. The database could enforce some of those rules, but not all of them.</p><p>The useful tests were the boring ones: nulls, missing foreign keys, duplicates, and deletes that should fail. They found the places where a clean-looking form was passing a value the database would never accept.</p>",
                },
            ],
        },
        {
            "slug": "computer-use-agent",
            "type": "Personal project",
            "duration": "2026.09 — 2026.11",
            "title": "Layered Computer-Use Agent",
            "summary": "A layered Python agent for terminal, browser, and desktop tasks, with capabilities separated behind a broker.",
            "logs": [
                {
                    "slug": "broker",
                    "date": "2026.10",
                    "title": "Why the agent has a broker",
                    "excerpt": "A stable operations surface between planning agents and the tools they use.",
                    "body": "<p>A single model with a terminal tool is easy to demo and hard to debug. The broker gives the system one place to decide which capability handles a request.</p><p>It also makes testing possible: the supervisor can run against a mock broker before a real browser is launched. The extra layer costs latency, but it makes failure easier to localize.</p>",
                },
                {
                    "slug": "mock-broker",
                    "date": "2026.11",
                    "title": "Testing capabilities with a mock broker",
                    "excerpt": "What a scripted model can prove before any desktop or browser is involved.",
                    "body": "<p>The mock broker returns deterministic observations and records every call. That is enough to test routing, retries, and the shape of a task without opening a browser.</p><p>The real environment still has the final vote. The mock tests shorten the loop between a change and a useful failure.</p>",
                },
            ],
        },
        {
            "slug": "options-analytics",
            "type": "Internship",
            "duration": "2026.05 — 2026.08",
            "title": "Options Analytics Research",
            "summary": "An options research codebase audit focused on variable meaning, data shape, and the boundary between contract data and stock transactions.",
            "logs": [
                {
                    "slug": "option-variables",
                    "date": "2026.07",
                    "title": "Auditing option variables",
                    "excerpt": "Why a shared identifier does not make every field from an options table reusable.",
                    "body": "<p>A wind code identifies the underlying; it does not make strike, delta, or knockout barriers properties of a stock transaction. The shared key is a join key, not a licence to reuse semantics.</p><p>The audit separated contract terms and Greeks from the stock-level fields. Once the boundary was explicit, the dataset became smaller and easier to explain.</p>",
                },
                {
                    "slug": "prediction-ledger",
                    "date": "2026.08",
                    "title": "Separating predictions from outcomes",
                    "excerpt": "A prediction ledger needs market data, model runs, predictions, and realized outcomes in different places.",
                    "body": "<p>A prediction is not an outcome. Keeping them in separate tables makes it possible to evaluate a model after the fact without editing the record that produced the prediction.</p><p>The same discipline applies beyond options: record what was known at decision time, then compare it with what happened.</p>",
                },
            ],
        },
    ],
    "zh": [
        {
            "slug": "personal-site",
            "type": "个人项目",
            "duration": "2026.11 — 2026.12",
            "title": "个人作品集网站",
            "summary": "一个双语静态作品集：黑白视觉系统、写作归档，以及时间线式的项目页面。",
            "logs": [
                {
                    "slug": "writing-archive",
                    "date": "2026.11",
                    "title": "设计写作归档",
                    "excerpt": "为什么写作区最终变成按时间排列的归档，而不是一组分类首页。",
                    "body": "<p>第一版把每个分类都做成了独立的首页。它看起来很整齐，却把真正的文字藏在了另一层导航后面。归档应该先让人看到文章本身。</p><p>现在只有一份按时间排列的列表，分类被移到左侧菜单和标题下方的小切换器。分类说明解释这个栏目，而不是变成第二个标题。</p>",
                },
                {
                    "slug": "light-surface",
                    "date": "2026.12",
                    "title": "把网站移到浅色表面",
                    "excerpt": "从深色界面切换到白色底、线稿图片和带噪点的渐变。",
                    "body": "<p>这些画是透明底上的黑色线稿。深色界面会把它们读成白线，改变作品本身。白色底让线稿保持黑色，也给页面一个更干净的起点。</p><p>渐变和噪点只是为了让表面不那么平，而不是和图片抢注意力。结果比第一版安静，也更接近一张印刷页。</p>",
                },
            ],
        },
        {
            "slug": "promptxbench",
            "type": "课程作业",
            "duration": "2026.09 — 2026.11",
            "title": "PromptXBench：Prompt 评估数据库",
            "summary": "一个关系型数据库与网页应用，用来追踪 prompt 版本、可复用测试用例、评价标准，以及不同模型的评分。",
            "logs": [
                {
                    "slug": "evaluation-schema",
                    "date": "2026.10",
                    "title": "设计评估 schema",
                    "excerpt": "把 test case 和它的 result 分开，把 criterion 和它产生的 score 分开。",
                    "body": "<p>test case 是可复用的；result 属于某一次 session、某一个模型和某一个 prompt 版本。把它们合在一起，每次运行都要重复定义测试。</p><p>criterion 和 score 也一样。criterion 定义怎么判断；evaluation record 记录某个 result 上的一次判断。schema 因此更长，但比较查询会更诚实。</p>",
                },
                {
                    "slug": "boundary-tests",
                    "date": "2026.11",
                    "title": "分数与键的边界测试",
                    "excerpt": "测试应用层和数据库对“有效”的理解不一致的地方。",
                    "body": "<p>应用层必须拒绝空分数、0/1 之外的 binary 分数，以及超出范围的 scored 分数。数据库能约束一部分，但不能约束全部。</p><p>最有用的测试都很无聊：null、缺失外键、重复键，以及本该失败的删除。它们找到了那些看起来通过了表单、数据库却不会接受的值。</p>",
                },
            ],
        },
        {
            "slug": "computer-use-agent",
            "type": "个人项目",
            "duration": "2026.09 — 2026.11",
            "title": "分层 Computer-Use Agent",
            "summary": "一个面向终端、浏览器和桌面任务的分层 Python agent，把能力拆到 broker 后面。",
            "logs": [
                {
                    "slug": "broker",
                    "date": "2026.10",
                    "title": "为什么 agent 需要 broker",
                    "excerpt": "在规划 agent 和工具之间放一个稳定的操作面。",
                    "body": "<p>一个带 terminal 工具的模型很容易演示，也很难 debug。broker 给系统一个统一的地方，决定由哪个能力处理请求。</p><p>它也让测试成为可能：supervisor 可以先跑在 mock broker 上，再启动真实浏览器。多一层会增加延迟，但失败更容易定位。</p>",
                },
                {
                    "slug": "mock-broker",
                    "date": "2026.11",
                    "title": "用 mock broker 测试能力",
                    "excerpt": "在打开桌面或浏览器之前，一个 scripted model 能证明什么。",
                    "body": "<p>mock broker 返回确定性的 observation，并记录每次调用。仅凭这一点，就能测试路由、重试和任务的结构，而不需要打开浏览器。</p><p>真实环境仍然有最后一票。mock 测试只是缩短了修改和有用失败之间的距离。</p>",
                },
            ],
        },
        {
            "slug": "options-analytics",
            "type": "实习",
            "duration": "2026.05 — 2026.08",
            "title": "期权分析研究",
            "summary": "一次期权研究代码库审计，关注变量含义、数据形状，以及合约数据与股票交易数据之间的边界。",
            "logs": [
                {
                    "slug": "option-variables",
                    "date": "2026.07",
                    "title": "审计期权变量",
                    "excerpt": "为什么共享 identifier 不代表期权表里的每个字段都可以复用。",
                    "body": "<p>wind code 标识 underlying，但不代表 strike、delta 或 knockout barriers 是股票交易的属性。共享键只是 join key，不是复用语义的许可证。</p><p>审计把合约条款和 Greeks 与股票级字段分开。边界明确之后，dataset 更小，也更容易解释。</p>",
                },
                {
                    "slug": "prediction-ledger",
                    "date": "2026.08",
                    "title": "把预测和结果分开",
                    "excerpt": "prediction ledger 需要把 market data、model runs、predictions 和 realized outcomes 放在不同位置。",
                    "body": "<p>prediction 不是 outcome。把它们放在不同的表里，才能在事后评估模型，而不修改产生预测的记录。</p><p>这个纪律不只适用于期权：记录决策时已知的东西，再和后来发生的事比较。</p>",
                },
            ],
        },
    ],
}


home_ui = {
    "en": {
        "eyebrow": "Computer Science & Statistics · UBC · Vancouver",
        "line": "Notes on systems, data, and the things in between.",
        "copy": "A small collection of writing, projects, and notes from a computer science and statistics student at UBC. Start with the work, or wander through the archive.",
        "read": "Read writing",
        "about": "About me",
        "latest": "Latest writing",
        "latest_note": "Notes from current projects, kept short and specific.",
        "projects": "Selected projects",
        "projects_note": "Systems, data, and interfaces I have been building.",
        "about_title": "A little context",
        "about_text": "I’m a computer science and statistics student at UBC. My work sits between data and interface: the schema underneath, the form on top, and the small decisions that determine whether the whole thing is trustworthy.",
        "more": "More about me",
    },
    "zh": {
        "eyebrow": "计算机科学与统计 · UBC · 温哥华",
        "line": "关于系统、数据，以及两者之间的东西。",
        "copy": "一个计算机科学与统计学生的写作、项目与笔记。可以从作品开始，也可以随便逛逛。",
        "read": "阅读文章",
        "about": "关于我",
        "latest": "最近写作",
        "latest_note": "来自当前项目的短笔记，尽量具体。",
        "projects": "项目",
        "projects_note": "我在做的系统、数据和界面。",
        "about_title": "一点背景",
        "about_text": "我是 UBC 的计算机科学与统计学生。我的工作通常在数据和界面之间：底下的 schema、上面的表单，以及决定整件事是否可信的那些小选择。",
        "more": "更多关于我",
    },
}


def post_rows(lang, posts):
    prefix = "/zh/" if lang == "zh" else "/"
    rows = []
    for post in posts:
        meta = f'<span class="post-date-line">{post["date"]} · {post["tag"]}</span>'
        if post.get("series"):
            meta += f'<span class="post-date-line">{html.escape(post["series"])}</span>'
        rows.append(f"""
            <a class="post-row" href="{prefix + post['href']}" data-post-category="{post['category']}" data-post-tag="{post['tag']}">
                <span class="post-date">{meta}</span>
                <div>
                    <h3>{post['title']}</h3>
                    <p>{post['excerpt']}</p>
                </div>
            </a>""")
    return "".join(rows)


def home(lang):
    rel = ""
    ui = home_ui[lang]
    posts = writing_posts(lang)[:3]
    prefix = "/zh/" if lang == "zh" else "/"
    current_lang = "EN" if lang == "en" else "中文"
    other_lang = "中文" if lang == "en" else "EN"
    title = "Lilien Bu — Computer Science & Statistics, UBC" if lang == "en" else "Lilien Bu — 计算机科学与统计 · UBC"
    desc = "Lilien Bu — computer science and statistics student at UBC, writing about systems, data, and interfaces." if lang == "en" else "Lilien Bu — UBC 计算机科学与统计学生，写作关于系统、数据与界面。"
    labels = {
        "en": {"about": "About me", "writing": "Writing", "projects": "Projects"},
        "zh": {"about": "关于我", "writing": "写作", "projects": "项目"},
    }[lang]
    html = head(lang, title, desc) + f"""
<body class="home-page">
    <a class="skip-link" href="#main">Skip to content</a>

    <main class="landing" id="main">
        <div class="landing-bg" data-rotating-bg data-bg="/assets/featured.png">
            <div class="hero-media"></div>
            <div class="hero-shade"></div>
        </div>

        <div class="landing-lang">
            <a href="{prefix}" aria-current="true">{current_lang}</a>
            <span>/</span>
            <a href="{other_lang_url(rel, lang)}">{other_lang}</a>
        </div>

        <div class="landing-inner">
            <img class="landing-avatar" src="/assets/avatar.png" alt="Lilien Bu avatar">
            <p class="landing-kicker">Lilien Bu · {ui['eyebrow']}</p>
            <h1>{ui['line']}</h1>
            <p class="landing-copy">{ui['copy']}</p>

            <nav class="landing-nav" aria-label="Primary navigation">
                <a href="{prefix}about/">{labels['about']}</a>
                <a href="{prefix}projects/">{labels['projects']}</a>
                <a href="{prefix}writing/">{labels['writing']}</a>
            </nav>

        </div>
    </main>

    <section class="home-writing">
        <div class="wrap">
            <div class="section-head">
                <h2>{ui['latest']}</h2>
                <p>{ui['latest_note']}</p>
            </div>
            <div class="post-list">
                {post_rows(lang, posts)}
            </div>
        </div>
    </section>
    {close_page(lang)}
"""
    return html


def about(lang):
    rel = "about/"
    prefix = "/zh/" if lang == "zh" else "/"
    data = {
        "en": {
            "title": "About — Lilien Bu",
            "desc": "About Lilien Bu, a computer science and statistics student at UBC interested in data systems, agent tooling, and clear interfaces.",
            "eyebrow": "About",
            "headline": "I like the part where the system becomes understandable.",
            "p1": "I’m a computer science and statistics student at the University of British Columbia. My work tends to sit between data and interface: the schema underneath, the form on top, and the small decisions that determine whether the whole thing is trustworthy.",
            "p2": "I’ve built a database-backed evaluation tool for comparing prompt versions, a layered agent for computer-use tasks, and research code for options analytics. The common thread is not a language or a framework. It is an interest in making a complicated process visible enough to inspect.",
            "p3": "I care about clean boundaries, honest error messages, and documentation that explains why a choice was made. I’m still early in my career, so I treat every project as a chance to learn a better way to ask the question.",
            "facts": [("Based", "Vancouver, British Columbia"), ("Studying", "Computer Science and Statistics, University of British Columbia"), ("Focus", "Data systems · agent tooling · interfaces"), ("Open to", "Internships and new-grad conversations")],
            "contact_title": "Contact",
            "contact_note": "The fastest way to reach me is email.",
        },
        "zh": {
            "title": "关于 — Lilien Bu",
            "desc": "关于 Lilien Bu：UBC 计算机科学与统计学生，关注数据系统、agent 工具与清晰的界面。",
            "eyebrow": "关于",
            "headline": "我喜欢系统变得可以被理解的那一刻。",
            "p1": "我是英属哥伦比亚大学（UBC）的计算机科学与统计学生。我的工作通常在数据和界面之间：底下的 schema、上面的表单，以及决定整件事是否可信的那些小选择。",
            "p2": "我做过一个数据库驱动的 prompt 版本评估工具、一个面向 computer-use 任务的分层 agent，也写过期权分析的研究代码。共同点不是语言或框架，而是想让一个复杂过程变得足够可见，可以被检查。",
            "p3": "我在意清晰的边界、诚实的错误信息，以及能解释“为什么这样选”的文档。我还在职业生涯的早期，所以把每个项目都当成一次练习：怎样把问题问得更好。",
            "facts": [("所在地", "温哥华，BC"), ("在读", "UBC 计算机科学与统计"), ("关注", "数据系统 · agent 工具 · 界面"), ("开放", "实习与 new-grad 交流")],
            "contact_title": "联系",
            "contact_note": "最快的方式是发邮件。",
        },
    }[lang]
    facts = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in data["facts"])
    return head(lang, data["title"], data["desc"]) + f"""
<body>
    <a class="skip-link" href="#main">Skip to content</a>
    {sidebar(lang, 'about', rel)}
    <main class="site-main" id="main">
        <header class="page-head">
            <div class="wrap">
                <p class="eyebrow">{data['eyebrow']}</p>
                <h1>{data['headline']}</h1>
            </div>
        </header>
        <section class="page-body">
            <div class="wrap about-layout">
                <img class="avatar" src="/assets/avatar.png" alt="Lilien Bu avatar">
                <div class="about-copy">
                    <p>{data['p1']}</p>
                    <p>{data['p2']}</p>
                    <p>{data['p3']}</p>
                    <dl class="facts">{facts}</dl>

                    <div class="about-contact" id="contact">
                        <p class="eyebrow">{data['contact_title']}</p>
                        <a class="about-email" href="mailto:liliumundpassiflora@outlook.com">liliumundpassiflora@outlook.com</a>
                        <p class="about-contact-note">{data['contact_note']}</p>
                        <div class="about-links">
                            <a href="https://github.com/LiliumundPassiflora">GitHub ↗</a>
                            <a href="https://www.linkedin.com/in/tianaibu/">LinkedIn ↗</a>
                        </div>
                    </div>
                </div>
            </div>
        </section>
    </main>
    {close_page(lang)}
"""
    return html


def writing(lang):
    rel = "writing/"
    prefix = "/zh/" if lang == "zh" else "/"
    posts = writing_posts(lang)
    default_title = "All Writings" if lang == "en" else "全部文章"
    eyebrow = "Writing" if lang == "en" else "写作"
    all_label = "All Writings" if lang == "en" else "全部文章"
    all_overview = (
        "A running archive of logs, articles, fiction, and tabletop notes."
        if lang == "en"
        else "持续更新的写作归档：日志、随笔、原创故事与跑团记录。"
    )

    menu = [f'<a href="#all" data-category-link="all" data-category-title="{default_title}" data-category-eyebrow="{eyebrow}" data-category-overview="{all_overview}" aria-current="page">{all_label}</a>']
    for cid, label, title, desc in categories[lang]:
        menu.append(f'<a href="#{cid}" data-category-link="{cid}" data-category-title="{title}" data-category-eyebrow="{label}" data-category-overview="{desc}">{label}</a>')

    hidden_projects = [project for project in PROJECTS[lang] if not project.get("visible", True)]
    series_items = []
    for project in hidden_projects:
        cats = sorted({
            str(article.get("category", ""))
            for article in ARTICLES
            if article.get("series") == project["slug"]
            and not article.get("hidden")
            and article.get("category")
        })
        if cats:
            series_items.append((project, cats))
    series_block = ""
    if series_items:
        links = "".join(
            f'<a class="writing-series-link" href="{prefix}writing/series/{project["slug"]}.html" '
            f'data-series-categories="{" ".join(cats)}">{html.escape(project["title"])}</a>'
            for project, cats in series_items
        )
        series_title = "Writing series" if lang == "en" else "写作系列"
        series_block = f"""
            <section class="writing-series-index" aria-label="{series_title}" hidden>
                <h2>{series_title}</h2>
                <div class="writing-series-links">{links}</div>
            </section>"""

    return head(lang, "All Writings — Lilien Bu", default_title) + f"""
<body>
    <a class="skip-link" href="#main">Skip to content</a>
    {sidebar(lang, 'writing', rel)}
    <main class="site-main" id="main">
        <div class="writing-sticky">
            <div class="wrap">
                <div class="writing-submenu" aria-label="Writing categories">
                    {''.join(menu)}
                </div>
                <h1 data-writing-title data-writing-default="{default_title}">{default_title}</h1>
                <p class="category-overview" data-writing-overview>{all_overview}</p>
            </div>
        </div>
        <section class="page-body">
            <div class="wrap">
                {series_block}
                <div class="post-list" data-writing-list>
                    {post_rows(lang, posts)}
                </div>
            </div>
        </section>
    </main>
    {close_page(lang)}
"""
    return html
def article_page(lang, post):
    prefix = "/zh/" if lang == "zh" else "/"
    rel = f"writing/technical/{post['slug']}.html"
    back = prefix + "writing/#technical"
    label = "Technical notes" if lang == "en" else "技术笔记"
    if lang == "en":
        original = f"/zh/writing/technical/{post['slug']}.html"
        article_body = f"""
                <div class="article-summary">
                    <p class="eyebrow">English summary</p>
                    {summary_from_body(post['body'])}
                    <p class="summary-note">This is an English summary. The full note is in Chinese.</p>
                    <p><a class="text-link" href="{original}">Read the Chinese original →</a></p>
                </div>"""
    else:
        article_body = f'<div class="article-body">{post["body"]}</div>'
    return head(lang, f"{post['title']} — Lilien Bu", post["excerpt"]) + f"""
<body>
    <a class="skip-link" href="#main">Skip to content</a>
    {sidebar(lang, 'writing', rel)}
    <main class="site-main" id="main">
        <article class="article">
            <header class="article-head">
                <p class="eyebrow">{label}</p>
                <h1>{post['title']}</h1>
                <div class="article-meta"><span>{post['date']}</span><span>·</span><span>{post['tag']}</span></div>
            </header>
            {article_body}
            <a class="back-link" href="{back}">← Back to writing</a>
        </article>
    </main>
    {close_page(lang)}
"""



def inline_md(text):
    text = html.escape(text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", text)
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', text)
    return text


def markdown_to_html(text):
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    blocks = []
    headings = []
    plain = []
    paragraph = []
    list_items = []
    quote_lines = []
    code_lines = []
    in_code = False
    heading_count = 0

    def flush_paragraph():
        if paragraph:
            joined = " ".join(part.strip() for part in paragraph).strip()
            if joined:
                blocks.append(f"<p>{inline_md(joined)}</p>")
                plain.append(joined)
            paragraph.clear()

    def flush_list():
        if list_items:
            items = "".join(f"<li>{inline_md(item)}</li>" for item in list_items)
            blocks.append(f"<ul>{items}</ul>")
            plain.extend(list_items)
            list_items.clear()

    def flush_quote():
        if quote_lines:
            joined = " ".join(part.strip() for part in quote_lines).strip()
            blocks.append(f"<blockquote><p>{inline_md(joined)}</p></blockquote>")
            plain.append(joined)
            quote_lines.clear()

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("```"):
            flush_paragraph(); flush_list(); flush_quote()
            if in_code:
                blocks.append("<pre><code>" + html.escape("\n".join(code_lines)) + "</code></pre>")
                plain.extend(code_lines)
                code_lines.clear()
                in_code = False
            else:
                in_code = True
            continue
        if in_code:
            code_lines.append(line)
            continue
        if not stripped:
            flush_paragraph(); flush_list(); flush_quote()
            continue
        image = re.match(r'^!\[([^\]]*)\]\(([^)\s]+)(?:\s+"([^"]*)")?\)\s*$', stripped)
        if image:
            flush_paragraph(); flush_list(); flush_quote()
            alt, src, caption = image.group(1), image.group(2), image.group(3)
            caption_html = f"<figcaption>{inline_md(caption)}</figcaption>" if caption else ""
            blocks.append(
                f'<figure><img src="{html.escape(src)}" alt="{html.escape(alt)}" loading="lazy">'
                f'{caption_html}</figure>'
            )
            continue
        heading = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if heading:
            flush_paragraph(); flush_list(); flush_quote()
            heading_count += 1
            title = heading.group(2).strip()
            level = 2 if len(heading.group(1)) <= 2 else 3
            anchor = f"section-{heading_count}"
            headings.append((anchor, title))
            blocks.append(f'<h{level} id="{anchor}">{inline_md(title)}</h{level}>')
            plain.append(title)
            continue
        if re.match(r"^([-*_])\1{2,}$", stripped):
            flush_paragraph(); flush_list(); flush_quote()
            blocks.append("<hr>")
            continue
        if stripped.startswith(">"):
            flush_paragraph(); flush_list()
            quote_lines.append(stripped[1:].lstrip())
            continue
        if re.match(r"^[-*]\s+", stripped):
            flush_paragraph(); flush_quote()
            list_items.append(re.sub(r"^[-*]\s+", "", stripped))
            continue
        if re.match(r"^\d+[.)]\s+", stripped):
            flush_paragraph(); flush_quote()
            list_items.append(re.sub(r"^\d+[.)]\s+", "", stripped))
            continue
        flush_list(); flush_quote()
        paragraph.append(stripped)

    flush_paragraph(); flush_list(); flush_quote()
    if in_code and code_lines:
        blocks.append("<pre><code>" + html.escape("\n".join(code_lines)) + "</code></pre>")
        plain.extend(code_lines)

    return "\n".join(blocks), headings, " ".join(plain)


def article_shell(lang, title, date, summary, body, headings, category, slug, back_href=None, back_label=None, series_html="", chapter_nav=""):
    prefix = "/zh/" if lang == "zh" else "/"
    rel = f"writing/{slug}.html"
    back = back_href or prefix + f"writing/#{category}"
    back_text = back_label or ("Back to writing" if lang == "en" else "返回写作")
    category_text = category_label(lang, category)
    reading_label = "min read" if lang == "en" else "分钟阅读"
    summary_label = "Summary" if lang == "en" else "摘要"
    body_label = "Body" if lang == "en" else "正文"
    contents_label = "Contents" if lang == "en" else "目录"

    toc = ""
    if len(headings) > 1:
        links = "".join(f'<li><a href="#{anchor}">{html.escape(text)}</a></li>' for anchor, text in headings)
        toc = f'<nav class="article-toc"><p class="eyebrow">{contents_label}</p><ol>{links}</ol></nav>'

    return head(lang, f"{title} — Lilien Bu", summary) + f"""
<body>
    <a class="skip-link" href="#main">Skip to content</a>
    {sidebar(lang, 'writing', rel)}
    <main class="site-main" id="main">
        <article class="article">
            <header class="article-head">
                <p class="eyebrow">{category_text}</p>
                <h1>{html.escape(title)}</h1>
                <div class="article-meta">
                    <time datetime="{date}">{date}</time>
                    <span>·</span>
                    <span>{reading_label}</span>
                </div>
                {series_html}
            </header>
            <section class="article-summary">
                <h2 class="article-section-title">{summary_label}</h2>
                <p class="article-summary-text">{summary}</p>
            </section>
            {toc}
            <h2 class="article-section-title body-heading">{body_label}</h2>
            <div class="article-body">{body}</div>
            {chapter_nav}
            <a class="back-link" href="{back}">← {back_text}</a>
        </article>
    </main>
    {close_page(lang)}
"""


def reading_minutes(text):
    count = len(re.sub(r"\s+", "", text))
    return max(1, round(count / 400))


def render_article(lang, article):
    slug = article["slug"]
    raw = localized(article.get("body"), lang)
    headings = []
    if not raw.strip():
        body = ""
        plain = ""
    elif not re.search(r"<(p|h[1-6]|figure)\b", raw, flags=re.I):
        body, headings, plain = markdown_to_html(raw)
    else:
        def add_heading(match):
            text = re.sub(r"<[^>]+>", "", match.group(2))
            anchor = f"section-{len(headings) + 1}"
            headings.append((anchor, text))
            return f'<h{match.group(1)} id="{anchor}">{match.group(2)}</h{match.group(1)}>'
        body = re.sub(r"<h([23])>(.*?)</h\1>", add_heading, raw)
        plain = html.unescape(re.sub(r"<[^>]+>", " ", body))
    minutes = reading_minutes(plain)
    summary_text = article_excerpt(lang, article)
    summary = html.escape(summary_text)
    title = localized(article.get("title"), lang) or slug
    category = str(article.get("category", "fiction"))
    project = project_by_slug(lang, article.get("series", ""))
    series_html = ""
    chapter_nav = ""
    back_href = None
    back_label = None
    if project:
        prefix = "/zh/" if lang == "zh" else "/"
        chapters = project_chapters(lang, project)
        position = next((index for index, item in enumerate(chapters) if item["href"] == f"writing/{slug}.html"), None)
        chapter_number = position + 1 if position is not None else article.get("chapter", 1)
        chapter_label = f"第{chinese_number(chapter_number)}章" if lang == "zh" else f"Chapter {chapter_number}"
        if project.get("visible", True):
            series_href = prefix + f"projects/{project['slug']}.html"
            back_label = "Back to project" if lang == "en" else "返回项目"
        else:
            series_href = prefix + f"writing/series/{project['slug']}.html"
            back_label = "Back to series" if lang == "en" else "返回系列"
        series_html = (
            f'<p class="article-series"><a href="{series_href}">'
            f'{html.escape(project["title"])}</a> · {chapter_label}</p>'
        )
        chapter_nav = series_nav(lang, project, f"writing/{slug}.html")
        back_href = series_href
    shell = article_shell(
        lang, title, str(article.get("date", "")), summary,
        body, headings, category, slug,
        back_href=back_href, back_label=back_label,
        series_html=series_html, chapter_nav=chapter_nav,
    )
    return shell.replace("min read", f"{minutes} min read").replace("分钟阅读", f"约 {minutes} 分钟阅读")


def chapter_rows_html(lang, project, prefix):
    chapter_word = "Ch." if lang == "en" else "章"
    rows = []
    for chapter in project_chapters(lang, project):
        rows.append(f"""
            <a class="project-log-row" href="{prefix + chapter['href']}">
                <span class="post-date">{chapter['date']} · {chapter_word} {chapter.get('display_chapter', chapter['chapter'])}</span>
                <div>
                    <h3>{chapter['title']}</h3>
                    <p>{chapter['excerpt']}</p>
                </div>
            </a>""")
    if not rows:
        empty = "No chapters yet." if lang == "en" else "暂无章节。"
        rows.append(f'<p class="post-empty">{empty}</p>')
    return "".join(rows)


def project_page(lang, project):
    prefix = "/zh/" if lang == "zh" else "/"
    rel = f"projects/{project['slug']}.html"
    related_label = "Series chapters" if lang == "en" else "系列章节"
    back = "Back to projects" if lang == "en" else "返回项目"
    related = chapter_rows_html(lang, project, prefix)
    return head(lang, f"{project['title']} — Lilien Bu", project["summary"]) + f"""
<body>
    <a class="skip-link" href="#main">Skip to content</a>
    {sidebar(lang, 'projects', rel)}
    <main class="site-main" id="main">
        <header class="page-head project-head">
            <div class="wrap">
                <p class="eyebrow">{project['type']} · {project['duration']}</p>
                <h1>{project['title']}</h1>
                <p class="page-intro">{project['summary']}</p>
            </div>
        </header>
        <section class="page-body">
            <div class="wrap">
                <h2 class="project-related-title">{related_label}</h2>
                <div class="post-list">{related}</div>
                <a class="back-link" href="{prefix}projects/">← {back}</a>
            </div>
        </section>
    </main>
    {close_page(lang)}
"""


def writing_series_page(lang, project):
    prefix = "/zh/" if lang == "zh" else "/"
    rel = f"writing/series/{project['slug']}.html"
    series_label = "Series" if lang == "en" else "系列"
    chapters_label = "Chapters" if lang == "en" else "章节"
    back = "Back to writing" if lang == "en" else "返回写作"
    eyebrow = " · ".join(
        part for part in (series_label, project.get("type", ""), project.get("duration", "")) if part
    )
    related = chapter_rows_html(lang, project, prefix)
    return head(lang, f"{project['title']} — Lilien Bu", project["summary"]) + f"""
<body>
    <a class="skip-link" href="#main">Skip to content</a>
    {sidebar(lang, 'writing', rel)}
    <main class="site-main" id="main">
        <header class="page-head">
            <div class="wrap">
                <p class="eyebrow">{eyebrow}</p>
                <h1>{project['title']}</h1>
                <p class="page-intro">{project['summary']}</p>
            </div>
        </header>
        <section class="page-body">
            <div class="wrap">
                <h2 class="project-related-title">{chapters_label}</h2>
                <div class="post-list">{related}</div>
                <a class="back-link" href="{prefix}writing/">← {back}</a>
            </div>
        </section>
    </main>
    {close_page(lang)}
"""


def projects(lang):
    rel = "projects/"
    heading = "Projects" if lang == "en" else "项目"
    intro = "Systems, data, and interfaces I have been building." if lang == "en" else "我在做的系统、数据和界面。"
    return head(lang, f"{heading} — Lilien Bu", intro) + f"""
<body>
    <a class="skip-link" href="#main">Skip to content</a>
    {sidebar(lang, 'projects', rel)}
    <main class="site-main" id="main">
        <header class="page-head">
            <div class="wrap">
                <p class="eyebrow">{'Selected work' if lang == 'en' else '部分作品'}</p>
                <h1>{heading}</h1>
                <p class="page-intro">{intro}</p>
            </div>
        </header>
        <section class="page-body">
            <div class="wrap">
                {timeline(lang)}
            </div>
        </section>
    </main>
    {close_page(lang)}
"""


def languages(lang):
    rel = "languages/"
    heading = "Languages" if lang == "en" else "语言"
    intro = "The languages I use, and the two versions of this site." if lang == "en" else "我使用的语言，以及这个网站的两个版本。"
    content = {
        "en": [
            ("中文", "Native", "My first language. Used for reading, writing, and most of the notes on this site."),
            ("English", "Professional", "The language I use for computer science and statistics coursework, technical writing, and this site."),
            ("日本語", "Learning", "Still learning. Mostly reading practice and notes from travel and everyday life."),
        ],
        "zh": [
            ("中文", "母语", "第一语言。阅读、写作，以及这个网站上的大部分笔记。"),
            ("English", "专业/学术", "计算机课程、技术写作，以及这个网站的英文版本。"),
            ("日本語", "学习中", "还在学习。主要是阅读练习，以及旅行和日常生活里的记录。"),
        ],
    }[lang]
    rows = "".join(f'<div class="language-row"><h2>{name}</h2><p>{desc}</p><span class="language-level">{level}</span></div>' for name, level, desc in content)
    return head(lang, f"{heading} — Lilien Bu", intro) + f"""
<body>
    <a class="skip-link" href="#main">Skip to content</a>
    {sidebar(lang, 'languages', rel)}
    <main class="site-main" id="main">
        <header class="page-head">
            <div class="wrap">
                <p class="eyebrow">{'语言 / Languages' if lang == 'zh' else 'Languages / 语言'}</p>
                <h1>{heading}</h1>
                <p class="page-intro">{intro}</p>
            </div>
        </header>
        <section class="page-body">
            <div class="wrap">
                <div class="language-list">{rows}</div>
            </div>
        </section>
    </main>
    {close_page(lang)}
"""


def load_editable_projects():
    project_file = ROOT / "content" / "projects.json"
    if not project_file.exists():
        return
    try:
        entries = json.loads(project_file.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return
    if not isinstance(entries, list):
        return
    for lang in ("en", "zh"):
        existing = {project["slug"]: project for project in PROJECTS[lang]}
        ordered = []
        seen = set()
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            slug = str(entry.get("slug", "")).strip()
            if not slug or slug in seen:
                continue
            seen.add(slug)
            project = existing.get(slug) or {
                "slug": slug, "type": "", "duration": "",
                "title": slug, "summary": "", "logs": [], "visible": True,
            }
            project.setdefault("visible", True)
            for key in ("title", "summary", "type", "duration"):
                if key not in entry:
                    continue
                value = entry[key]
                if isinstance(value, dict):
                    project[key] = value.get(lang) or value.get("en" if lang == "zh" else "zh") or ""
                else:
                    project[key] = str(value or "")
            if "visible" in entry:
                project["visible"] = bool(entry["visible"])
            ordered.append(project)
        for project in PROJECTS[lang]:
            if project["slug"] not in seen:
                ordered.append(project)
        PROJECTS[lang][:] = ordered


load_editable_projects()
for lang in ("en", "zh"):
    PROJECTS[lang].sort(key=lambda project: date_key(project.get("duration", "")), reverse=True)

# Write core pages
for lang in ("en", "zh"):
    base = ROOT / ("zh" if lang == "zh" else "")
    (base / "index.html").write_text(home(lang), encoding="utf-8")
    (base / "about" / "index.html").write_text(about(lang), encoding="utf-8")
    (base / "writing" / "index.html").write_text(writing(lang), encoding="utf-8")
    (base / "projects" / "index.html").write_text(projects(lang), encoding="utf-8")

    for article in ARTICLES:
        if article.get("hidden"):
            continue
        (base / "writing" / f"{article['slug']}.html").write_text(render_article(lang, article), encoding="utf-8")
    for project in PROJECTS[lang]:
        if project.get("visible", True):
            (base / "projects" / f"{project['slug']}.html").write_text(project_page(lang, project), encoding="utf-8")
        else:
            (base / "writing" / "series" / f"{project['slug']}.html").write_text(writing_series_page(lang, project), encoding="utf-8")

# Chinese pages use the Chinese name.
for path in (ROOT / "zh").rglob("*.html"):
    text = path.read_text(encoding="utf-8")
    path.write_text(text.replace("Lilien Bu", "卜天爱"), encoding="utf-8")

print("generated", len(list(ROOT.rglob("*.html"))), "html pages")
