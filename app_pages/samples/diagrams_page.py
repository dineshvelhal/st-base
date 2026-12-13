"""Diagrams showcase: Mermaid diagrams via st.mermaid_chart, with explainers and source for each type."""
import logging

import streamlit as st

from lib import icons
from lib.demo_lib import demo, section_intro
from lib.st_lib import page_header

LOG = logging.getLogger("diagrams_page")

page_header("Diagrams", icons.DIAGRAM_ICON,
            "Diagrams written as text with **Mermaid** and drawn by `st.mermaid_chart`. Each card explains a "
            "diagram type, shows it live, and has a **Show code** section with the full source.")

with st.expander("How st.mermaid_chart works: read this first", icon=icons.DOCS_ICON):
    st.markdown("""
- **Diagrams as code.** You describe the diagram in [Mermaid](https://mermaid.js.org/) syntax, a plain-text
  language, and pass the string to `st.mermaid_chart`. Diagrams live in version control, are easy to review in diffs,
  and can be **generated from data** with ordinary Python string building (see the last tab).
- **The first line names the diagram type**: `flowchart`, `sequenceDiagram`, `erDiagram`, `gantt` and so on.
  Types ending in `-beta` are newer and their syntax may still change between Mermaid releases.
- **Prototype in the browser** with the [Mermaid Live Editor](https://mermaid.live), then paste the text here.
- **Accessibility**: pass `alt=` with a one-line description of what the diagram shows.
- `width=` accepts `"stretch"` (default), `"content"` or pixels.
- Use Mermaid for *structure* (flows, relationships, plans). For *quantitative* charts, prefer the
  **Charts** page (`st.echarts_chart`), which is interactive.
""")

flow_tab, design_tab, plan_tab, data_tab, gen_tab = st.tabs(
    ["Process & flow", "Software design", "Planning", "Data charts", "Generated from data"],
    key="diagrams_tab", bind="query-params")

# ======================================================================== process & flow
with flow_tab:
    section_intro("How things move: steps, decisions, messages and states.")

    def diagram_flowchart():
        st.mermaid_chart("""
flowchart LR
    A([User opens app]) --> B{Logged in?}
    B -- No --> C[Login page]
    C --> D[(Users file)]
    D --> B
    B -- Yes --> E[menu.py<br/>pages for role]
    E --> F[Home]
    E --> G[Samples]
    E -->|admin only| H[Settings]
    classDef accent fill:#2F6BFF,color:#fff,stroke:#2F6BFF
    class E accent
""", alt="Flow from opening the app through login to the role-based menu")

    demo("Flowchart", "Boxes and arrows for processes and decisions. `LR`/`TD` sets the direction. Shapes come from "
         "brackets: `[ ]` box, `{ }` decision, `([ ])` stadium, `[( )]` database. Label arrows with `-- text -->` "
         "or `-->|text|`, and style nodes with `classDef`.",
         diagram_flowchart, api=["flowchart"])

    def diagram_sequence():
        st.mermaid_chart("""
sequenceDiagram
    autonumber
    actor U as User
    participant B as Browser
    participant S as Streamlit server
    participant L as LLM API
    U->>B: Types a message
    B->>S: Widget change (websocket)
    activate S
    S->>L: Prompt
    L-->>S: Streamed tokens
    S-->>B: Rerun output
    deactivate S
    Note over B,S: Each interaction reruns the script
    B-->>U: Shows the reply
""", alt="Sequence of messages from user to browser, server and LLM API")

    demo("Sequence diagram", "Messages between participants over time, ideal for APIs and integrations. `->>` is a "
         "call, `-->>` a reply, `activate`/`deactivate` draw the lifeline, and `autonumber` numbers the steps.",
         diagram_sequence, api=["sequenceDiagram"])

    def diagram_state():
        st.mermaid_chart("""
stateDiagram-v2
    [*] --> Draft
    Draft --> InReview: submit
    InReview --> Draft: request changes
    InReview --> Approved: approve
    Approved --> Published: publish
    Published --> Archived: archive
    Archived --> [*]
    state InReview {
        [*] --> Legal
        Legal --> Finance
        Finance --> [*]
    }
""", alt="State machine for a document moving from draft to archived")

    demo("State diagram", "The states something can be in and the events that move it between them, such as order or "
         "ticket lifecycles. `[*]` marks start and end; states can nest.",
         diagram_state, api=["stateDiagram-v2"])

    def diagram_journey():
        st.mermaid_chart("""
journey
    title Onboarding a new team member
    section Day 1
      Receive laptop: 4: New hire, IT
      Set up accounts: 2: New hire, IT
    section Week 1
      Meet the team: 5: New hire, Manager
      First code review: 3: New hire, Mentor
    section Month 1
      Ship first feature: 5: New hire
""", alt="User journey for onboarding, with satisfaction scores per step")

    demo("User journey", "Steps of an experience with a satisfaction score (1–5) and the people involved. Useful in "
         "UX and process-improvement discussions.", diagram_journey, api=["journey"])

# ======================================================================== software design
with design_tab:
    section_intro("Structure of systems: classes, data models, architecture and branches.")

    def diagram_class():
        st.mermaid_chart("""
classDiagram
    class JsonStore {
        +Path path
        +all() list
        +get(id) dict
        +add(record) dict
        +update(id, changes)
        +delete(id)
    }
    class UserStore {
        +add_user(name, password, role)
        +remove_user(name)
        +authenticate_user(name, password) bool
    }
    class Page {
        <<Streamlit>>
        +title
        +icon
        +run()
    }
    Page ..> JsonStore : uses
    Page ..> UserStore : uses
""", alt="Class diagram of the app's storage helpers and pages")

    demo("Class diagram", "Classes with attributes and methods, and how they relate. `+` marks public members, "
         "`<<...>>` adds a stereotype, and arrow styles show the relationship: inheritance `<|--`, composition "
         "`*--`, dependency `..>`.", diagram_class, api=["classDiagram"])

    def diagram_er():
        st.mermaid_chart("""
erDiagram
    CUSTOMER ||--o{ ORDER : places
    ORDER ||--|{ ORDER_LINE : contains
    PRODUCT ||--o{ ORDER_LINE : "appears in"
    CUSTOMER {
        int id PK
        string name
        string email UK
    }
    ORDER {
        int id PK
        int customer_id FK
        date created_at
    }
    ORDER_LINE {
        int order_id FK
        int product_id FK
        int quantity
    }
    PRODUCT {
        int id PK
        string name
        decimal price
    }
""", alt="Entity relationship diagram for customers, orders and products")

    demo("Entity relationship (ER)", "Database tables, columns and how they relate. Cardinality markers: `||` exactly "
         "one, `o{` zero or more, `|{` one or more. Tag keys with `PK`, `FK` and `UK`.",
         diagram_er, api=["erDiagram"])

    def diagram_architecture():
        st.mermaid_chart("""
architecture-beta
    group cloud(cloud)[Cloud]
    service web(internet)[Browser]
    service app(server)[Streamlit app] in cloud
    service db(database)[Database] in cloud
    service files(disk)[File storage] in cloud
    web:R --> L:app
    app:R --> L:db
    app:B --> T:files
""", alt="Architecture: browser to Streamlit app, which uses a database and file storage")

    demo("Architecture (beta)", "Cloud and service architecture with icons. Declare `group`s and `service`s, then "
         "connect them, choosing which side (`L`, `R`, `T`, `B`) each edge attaches to.",
         diagram_architecture, api=["architecture-beta"])

    def diagram_block():
        st.mermaid_chart("""
block-beta
    columns 3
    ui["UI pages"]:3
    lib["lib/ helpers"] auth["user_lib"] store["json_store"]
    space:3
    files[("workspace/ files")]:3
    lib --> files
    store --> files
""", alt="Block diagram of the app's layers")

    demo("Block diagram (beta)", "Lays out components on a grid, with you controlling the positions. `columns` sets "
         "the grid width, `:3` makes a block span three columns, and `space` leaves a gap.",
         diagram_block, api=["block-beta"])

    def diagram_git():
        st.mermaid_chart("""
gitGraph
    commit id: "init"
    branch feature/charts
    checkout feature/charts
    commit id: "echarts page"
    commit id: "demos"
    checkout main
    commit id: "hotfix"
    merge feature/charts
    commit id: "release" tag: "v0.2.0"
""", alt="Git history with a feature branch merged into main")

    demo("Git graph", "Branches, commits and merges, handy for explaining a branching strategy or a release "
         "history.", diagram_git, api=["gitGraph"])

# ======================================================================== planning
with plan_tab:
    section_intro("Schedules, roadmaps, task boards and brainstorming.")

    def diagram_gantt():
        st.mermaid_chart("""
gantt
    title Project plan
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section Discovery
        Requirements      :done,    req, 2026-01-05, 7d
        Data audit        :done,    aud, after req, 5d
    section Build
        Data model        :active,  dm,  after aud, 8d
        UI pages          :         ui,  after dm, 10d
    section Launch
        UAT               :         uat, after ui, 5d
        Go-live           :milestone, after uat, 0d
""", alt="Gantt chart of a project from discovery to go-live")

    demo("Gantt chart", "Tasks on a timeline. Each task has an optional status (`done`, `active`, `crit`, "
         "`milestone`), an id, and a start date or `after <id>`, plus a duration.",
         diagram_gantt, api=["gantt"])

    def diagram_timeline():
        st.mermaid_chart("""
timeline
    title Product roadmap
    2026 Q1 : Baseline app : Login & roles
    2026 Q2 : Charts : Diagrams : Data pages
    2026 Q3 : LLM chat : Database storage
    2026 Q4 : SSO : Audit log
""", alt="Roadmap timeline by quarter")

    demo("Timeline", "Events grouped by period, lighter than a Gantt chart for roadmaps and histories. Separate "
         "several events in one period with `:`.", diagram_timeline, api=["timeline"])

    def diagram_kanban():
        st.mermaid_chart("""
kanban
    todo[To do]
        t1[Connect LLM to chat]
        t2[Database storage]
    doing[In progress]
        t3[Charts page]
    review[Review]
        t4[Theme refresh]
    done[Done]
        t5[Login & roles]
""", alt="Kanban board with tasks in four columns")

    demo("Kanban", "Columns of task cards, as on a board. Indentation puts a card under its column.",
         diagram_kanban, api=["kanban"])

    def diagram_mindmap():
        st.mermaid_chart("""
mindmap
  root((streamlit-base))
    Structure
      app.py
      menu.py
      lib/
    Samples
      Widgets
      Layout
      Charts
      Diagrams
      Data
    Theme
      Light & dark
      Google fonts
""", alt="Mind map of the baseline project's parts")

    demo("Mind map", "A hierarchy shown by indentation, for brainstorming and overviews. `(( ))` makes the root a "
         "circle.", diagram_mindmap, api=["mindmap"])

# ======================================================================== data charts
with data_tab:
    section_intro("Simple quantitative diagrams. They're static images, good for documents and explanations; use "
                  "the Charts page for interactive analysis.")

    def diagram_pie():
        st.mermaid_chart("""
pie showData
    title Time spent per activity
    "Coding" : 42
    "Reviews" : 18
    "Meetings" : 25
    "Docs" : 15
""", alt="Pie chart of time spent per activity")

    demo("Pie", "Labelled slices. `showData` prints the values in the legend.", diagram_pie, api=["pie"])

    def diagram_quadrant():
        st.mermaid_chart("""
quadrantChart
    title Feature prioritisation
    x-axis Low effort --> High effort
    y-axis Low impact --> High impact
    quadrant-1 Plan carefully
    quadrant-2 Quick wins
    quadrant-3 Fill-ins
    quadrant-4 Avoid
    Dark mode: [0.2, 0.7]
    SSO: [0.75, 0.85]
    CSV export: [0.15, 0.35]
    Rewrite engine: [0.9, 0.3]
""", alt="Quadrant chart of features by effort and impact")

    demo("Quadrant chart", "Places items on two axes split into four labelled quadrants, the classic "
         "effort-versus-impact matrix. Coordinates run from 0 to 1.", diagram_quadrant, api=["quadrantChart"])

    def diagram_xy():
        st.mermaid_chart("""
xychart-beta
    title "Monthly signups"
    x-axis [Jan, Feb, Mar, Apr, May, Jun]
    y-axis "Signups" 0 --> 1200
    bar [320, 450, 610, 700, 860, 1040]
    line [320, 450, 610, 700, 860, 1040]
""", alt="Bar and line chart of monthly signups")

    demo("XY chart (beta)", "Bar and line series on shared axes.", diagram_xy, api=["xychart-beta"])

    def diagram_sankey():
        st.mermaid_chart("""
sankey-beta
Budget,Engineering,520
Budget,Sales,300
Budget,Operations,180
Engineering,Salaries,420
Engineering,Cloud,100
Sales,Salaries,200
Sales,Events,100
""", alt="Sankey diagram of budget allocation")

    demo("Sankey (beta)", "Flows given as CSV lines: `source,target,value`.", diagram_sankey, api=["sankey-beta"])

    def diagram_radar():
        st.mermaid_chart("""
radar-beta
    title Team skills
    axis py["Python"], sql["SQL"], ui["UI"], ml["ML"], ops["Cloud"]
    curve a["Team A"]{5, 4, 2, 3, 4}
    curve b["Team B"]{3, 3, 5, 2, 3}
    max 5
    min 0
""", alt="Radar chart comparing two teams' skills")

    demo("Radar (beta)", "Compares items across several axes. Define `axis` ids and labels, then one `curve` per item "
         "with values in the same order.", diagram_radar, api=["radar-beta"])

# ======================================================================== generated
with gen_tab:
    section_intro("Because Mermaid is just text, you can build diagrams from your data with plain Python.")

    def diagram_generated_org():
        team = [("CEO", None), ("CTO", "CEO"), ("CFO", "CEO"), ("Eng Lead", "CTO"),
                ("Data Lead", "CTO"), ("Analyst", "Data Lead"), ("Accountant", "CFO")]
        direction = st.segmented_control("Direction", ["TD", "LR"], default="TD", required=True, key="d_dir")
        lines = [f"flowchart {direction}"]
        for i, (role, _) in enumerate(team):
            lines.append(f"    n{i}[\"{role}\"]")
        ids = {role: f"n{i}" for i, (role, _) in enumerate(team)}
        lines += [f"    {ids[boss]} --> {ids[role]}" for role, boss in team if boss]
        source = "\n".join(lines)
        st.mermaid_chart(source, alt="Organisation chart generated from a list of roles")
        with st.expander("Generated Mermaid text", type="compact"):
            st.code(source, language="text")

    demo("Org chart from a list", "Builds a flowchart from `(role, manager)` pairs. Use the same approach for "
         "pipelines, dependency graphs or approval chains stored in your app's data.",
         diagram_generated_org, api=["f-strings", "st.mermaid_chart"],
         tip="Quote labels (`[\"...\"]`) so names with spaces or punctuation don't break the syntax.")

    def diagram_generated_state():
        steps = st.multiselect("Pipeline steps", ["Extract", "Validate", "Transform", "Enrich", "Load", "Notify"],
                               default=["Extract", "Validate", "Transform", "Load"], key="d_steps")
        failed = st.selectbox("Failed step", ["(none)", *steps], key="d_failed")
        lines = ["flowchart LR"]
        for i, step in enumerate(steps):
            lines.append(f"    s{i}[\"{step}\"]")
            if i:
                lines.append(f"    s{i - 1} --> s{i}")
        lines.append("    classDef ok fill:#22C55E,color:#fff,stroke:#22C55E")
        lines.append("    classDef bad fill:#EF4444,color:#fff,stroke:#EF4444")
        for i, step in enumerate(steps):
            lines.append(f"    class s{i} {'bad' if step == failed else 'ok'}")
        st.mermaid_chart("\n".join(lines), alt="Pipeline status diagram generated from user selections")

    demo("Live status diagram", "Regenerates the diagram on every rerun from widget values, here colouring a failed "
         "pipeline step red. Feed it from real job statuses to get a live status view.",
         diagram_generated_state, api=["classDef"])
