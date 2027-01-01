---
title: "Kwak Finance: a household's budget and net worth, self-hosted"
date: 2026-10-08
draft: false
nature: "produit"
description: "A self-hosted web app to track a household's budget, net worth and financial goals, without the data ever leaving home. Every planned phase has shipped: budget, net worth, goals, projection, retirement, cash-flow forecast and audit document."
summary: "Self-hosted web app for household budgeting and net worth. Keyboard entry, fixed expenses, budget targets, reports that explain what changed, a monthly net-worth matrix, financial goals in a pyramid, a Monte Carlo net-worth projection, retirement, a cash-flow forecast chosen by back-testing, and an audit document for a banker, an advisor or a notary."
tags: ["python", "fastapi", "postgresql", "react", "typescript", "docker", "time series", "forecasting", "monte carlo", "LightGBM", "claude code"]
featureImage: "carte-en.png"
showTableOfContents: true
---

{{< lead >}}
Know where the household's money goes, month after month, what its assets are worth, when its
plans will be funded and what it will live on once retired, without handing its accounts to an
online service. Everything runs on a machine at home.
{{< /lead >}}

{{< fiche-projet
    statut="In development · phases 0 to 6 shipped, now on to real use"
    periode="Since October 2026"
    role="Solo: specifications, architecture, development, operations"
    stack="Python 3.13, FastAPI, SQLAlchemy 2, PostgreSQL 17, NumPy, statsforecast, mlforecast, LightGBM, React 19, TypeScript, Tailwind, Recharts, Docker Compose, Caddy, GitHub Actions"
    code="https://github.com/gwils28/kwak-finance" >}}

{{< stats >}}
{{< stat value="223" label="merged pull requests" >}}each one blocked until CI is green{{< /stat >}}
{{< stat value="1,325" label="automated tests" >}}including 79 property tests on financial invariants{{< /stat >}}
{{< stat value="8" label="architecture decisions" >}}written down, with the rejected alternatives{{< /stat >}}
{{< /stats >}}

{{< note-ia >}}

{{< alert icon="circle-info" >}}
**Work in progress.** This page describes the repository as of 22 December 2026. The figures above
are counted in the code. Since the previous version of this page (25 November), 11 pull requests
have refined the Spending space: reports rebuilt as a dashboard that explains what changed and why,
income targets and a yearly average in the budget, a month's rest carried to the next, and an
emergency fund sized on essential spending.
{{< /alert >}}

{{< alert icon="image" >}}
**Every screenshot shows fictional data.** They come from the demo household built into the app,
"the Martins": Camille, Alex and their daughter Léa, three years of invented history. I added two
professional goals, which the demo does not include. Only the activity log screenshot comes from
another demo instance. No amount, label or balance comes from real accounts.
{{< /alert >}}

## The problem

Consumer budgeting apps almost all ask for the same thing: access to your bank accounts, and
hosting your financial history on their servers. Spreadsheets ask for nothing, but get abandoned
after three months: entry is slow, and the totals break at the first copy and paste.

I wanted a tool in between:

- **private by design**: the data stays on a household machine, with no telemetry and no
  third-party service;
- **quick to keep up**: one entry session a week, at the keyboard, with nothing to sort afterwards;
- **exact to the cent**: every total must be recomputable from the lines entered;
- **looking ahead**: tell whether the household's plans will be funded on time, where its net
  worth could go, and what the coming year looks like;
- **honest about uncertainty**: every estimate gives its range and its limits, never a lone figure
  presented as a certainty.

## Where the project stands

{{< timeline >}}

{{< timelineItem icon="check" header="Phase 0 · Foundations" badge="Shipped" subheader="Technical groundwork" >}}
Specifications, architecture and decisions written before the first line of code. Repository,
tooling, continuous integration, Docker Compose stack, Claude Code configuration and a design
system taken from this blog.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="Phases 1 and 2 · Budget" badge="Shipped, then redone" subheader="The core of the product" >}}
Two-factor authentication, household and invitations, accounts, bank import and reconciliation,
categorisation rules, transfers, budget plans by period with their review, recurring items,
reports and activity log. The whole accounts and import side was later replaced by the v1.0
redesign.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="Phase 3 · Net worth" badge="Shipped" subheader="Assets and liabilities, month by month" >}}
A monthly net-worth matrix: categories and lines entered by hand, debts, net worth, and charts
(history, allocation, contributions to the change).
{{< /timelineItem >}}

{{< timelineItem icon="check" header="Phase 4 · Financial goals" badge="Shipped" subheader="An amount to gather by a date" >}}
Goals arranged in a pyramid (the emergency fund as the foundation, then long, medium and short
term, under a golden capstone for treats), funded by envelopes taken from net-worth lines, with
their monthly tracking and an effort plan for the month. Since then: several emergency funds per
household, and professional goals.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="v1.0 redesign · Simpler spending" badge="Shipped" subheader="What I actually do, not what I had imagined" >}}
No more accounts, import or transfers: each expense is a line entered by hand, in a grid designed
for the keyboard. One level of categories, fixed expenses to confirm, monthly targets with their
matrix and a year view. Spending data starts again from zero.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="Phase 5 · Analytics and data science" badge="Shipped" subheader="Where my trade comes in" >}}
The goals analysis (six views, the chance of reaching each goal, and points to look at computed by
rules), the Monte Carlo net-worth projection, retirement on the same engine, and the cash-flow
forecast for the next twelve months, chosen by back-testing among statistical models, LightGBM
and, optionally, two foundation models. A demo household lets you try it all before having any
history.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="Phase 6 · Audit document" badge="Shipped" subheader="The household's finances, summed up for one reader" >}}
A document built on demand for a banker, a wealth advisor, an accountant or notary, or an AI chat,
printed to PDF or copied as Markdown. It replaces the natural-language assistant planned at first.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="Usability pass" badge="Shipped" subheader="Reading the app again as a new user would" >}}
An interface audit opened 24 issues, 22 of them handled in 16 pull requests: navigation, phones,
empty pages, loading, labels and wording. Two remain open, including a lighter overview.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="Budget and reports refined" badge="Shipped" subheader="December 2026: understanding a change, not just seeing it" >}}
Reports as a dashboard (what changed and why, the pace of the month, the room to choose, unusual
purchases), income targets, budget colours more tolerant of small amounts, carrying the rest over,
and essential spending as the basis of the emergency fund.
{{< /timelineItem >}}

{{< /timeline >}}

## What works today

### One household, three points of view

The owner creates the household and invites the other members with a single-use link; there is no
public sign-up. Sign-in with a password (argon2id) and a mandatory TOTP code.

Spending belongs to the household: every member sees and edits every line. Net worth and goals,
on the other hand, have a visibility, line by line:

- **private**: only its owner sees it;
- **shared**: the whole household sees it, but it stays its owner's;
- **joint**: the household's property, which belongs to no one.

Net worth and goals are then read at the scale of **my lines** (the default), the **joint** part or
the **household**. The app is organised in three spaces, **Spending** (lines, budget, reports, forecast),
**Net worth** (monthly tracking, analysis, projection, retirement, audit) and **Goals** (pyramid,
analysis); each space has its own tab bar, and the overview, on top, sums up all three. Every page
title carries a "?" that opens the built-in guide at the right section, and a page that is still
empty says what will appear there and how to start.

On a phone, a bar at the bottom of the screen leads to the three spaces, and each spending line
becomes a card that is edited in place, as on a computer.

![The November overview](vue-ensemble-en.webp "November for the whole household: net worth and its change, each tier of the pyramid's progress, then the month's figures, including the share of income not spent. Fictional data.")

### A demo household

A forecasting tool shows nothing until it has a history. The account menu therefore opens a **demo
household**: a couple and their child, three years of invented spending, net worth, goals and
retirement, plausible for a French household, generated deterministically (the same seed and day
give the same demo). It is shared by the household's members and resets in one click. A tested
invariant guarantees that the demo and the real household never meet: no answer given in the demo
reads or writes a row of the real household.

![The demo banner](demo-banniere-en.webp "The three spaces at the top; in the demo, a banner says so on every page, with a way back to your own household or a fresh start. On a phone, it folds into one line. Fictional data.")

### Quick entry, at the keyboard

The main spending page is a **grid**: one month, its lines, every cell editable in place. An empty
line always waits at the bottom; Tab moves to the next cell, Enter saves and opens a new line on
the same date. Everything works without the mouse.

Above it, a **quick line** accepts an expense typed in any order: `bakery 12.50 yesterday`,
`45 train 13/10` or `groceries 87.40 #home`.

- the date is recognised ("yesterday", a weekday, `dd/mm`);
- the amount is the last number, the others stay in the label;
- `#word` forces the category starting with that word;
- the rest is the label, and its category comes from **label memory**: picking a label already
  used takes the category of its last line.

Under the quick line, a preview says what was understood before it is saved. A line added is
announced with an *Undo* button; amounts read as money, income in green with a "+".

![The spending grid and the quick line](grille-en.webp "\"cinema 24.50 friday #leisure\", understood as 20 November, cinema, €24.50, Leisure, before it is even saved; below, the internet box to confirm, the property tax skipped this month, then the month's lines. Fictional data.")

A header recalls the last line entered and when, and a dot marks it in the grid, to pick up where
you left off.

![The end of the grid](derniere-saisie-en.webp "The green dot marks the last line entered; the empty line waits for the next one, on the same date. Fictional data.")

A line can also be **split** across several categories: the last part takes the remainder, so the
sum always comes out right.

![A split line](ventilation-en.webp "A supermarket run: €78.01 of groceries, the rest (€20) for the home. Fictional data.")

### Categories of three kinds

One level of categories, each of one kind:

- **expense**: housing, groceries, leisure;
- **savings**: money set aside, never an expense but reducing the month's rest;
- **income**: salaries, benefits, refunds.

A month's income is the sum of its income lines, and the rest is income minus spending minus
savings. Categories **paid once a month** (housing, subscriptions) are never judged on the
month's pace.

An expense category can also be **essential**: what the household could not cut if its income
stopped, such as housing, groceries, transport, children or health. This box feeds the emergency
fund's proposal and the reports' room to choose.

![The expense categories](categories-essentielles-en.webp "The default categories: five are essential; housing and subscriptions are paid once a month. Fictional data.")

### Carrying the rest over

A month's rest can be **carried to the next month**, in one click and reversibly. Only the choice is
stored: the amount is computed every time, so it follows lines entered later, chains from month to
month and passes on a deficit too. A carried rest is not income: it inflates neither the savings rate
nor the goals' capacity.

![October's rest carried to November](reste-reporte-en.webp "€952.82 carried from October adds to November's rest, €2,765.28, without counting as income. Fictional data.")

### Fixed expenses

Mortgage, childminder, subscriptions, insurance: a **fixed expense** describes a line that comes
back every month, quarter or year. Each occurrence due appears greyed out at the top of the
month's grid. Enter confirms it and creates the line, editable first; it can also be skipped for
the month. Nothing is ever created on its own.

Each one is **mandatory** or not. It follows its category by default, and its form can say otherwise:
a streaming subscription filed in an essential category is hardly mandatory.

![The list of fixed expenses](depenses-fixes-en.webp "Each fixed expense with its category, amount, frequency and state: Spotify Family stopped in April, the childminder in June 2025, replaced by the school canteen; both are marked ended. The tag shows the mandatory ones. Fictional data.")

The overview lists what is still to confirm, and its *Rest* tile gives the **projected rest**, once
those expenses are paid.

![Fixed expenses still to confirm](a-confirmer-en.webp "November's internet box is still to confirm; the projected rest, €1,772, already deducts it. Fictional data.")

### Monthly targets

Each expense category can get a **monthly target**, set from a month on and kept until it is
changed; past months keep theirs. A savings or income category gets a minimum to reach.

- **the month so far**, on the overview: only the categories at risk are shown, and *See all*
  unfolds them all, sorted by share used, with a mark for the share of the month gone, so an
  expense ahead of the calendar shows before it overruns;
- **the matrix**: one row per category, one column per month, each cell coloured by its gap to
  the target: grey on target, green on the right side, burnt orange on the wrong one, terracotta
  when the gap exceeds half the target, deep green for the opposite. The thresholds add a few euros
  to the percentage (5 % plus €5 to stay on target), so that one coffee too many does not colour a
  small target. Next to the target, a column gives the **year's monthly average**, over its
  completed months;
- **the year**: targets cumulated to date and over the whole year, the gap, and how many months
  were above, within or below target.

![The month so far](mois-en-cours-en.webp "On 25 November, all unfolded: the home category has gone over its target; the vertical mark shows the share of the month gone, and housing, paid once a month, is not judged on pace. Fictional data.")

![The budget matrix](budget-matrice-en.webp "Six months of budget: income and each category against their targets, the year's average, savings, then each month's balance. In July, the holiday month, leisure turns terracotta and the rest is negative. Fictional data.")

![The year view](budget-annee-en.webp "2026 to date: cumulated target, spent, gap, and how many months above, within and below target. Leisure is 64 % over, and income now has its target. Fictional data.")

### Reports over any period

A month, a quarter, a year or any period up to ten years, compared with the **previous one of the
same length**. A period in progress stops at the current month: "this year" is compared with the
same months last year, not with a whole year.

The page is a **dashboard** that goes from the facts to their explanation. It opens on the key figures
(the period's own result, carries left out, what was spent, put aside, and the share not spent), then
on each month against its income.

![A report's key figures and months](rapport-en.webp "January to November 2026: a result of €10,683, €39,616 spent. One bar per month, the four largest categories in colour; only July, the holiday month, goes over income. Fictional data.")

**Where the money goes** ranks the categories, with the previous period marked by a line. Choosing one
focuses the whole page on it.

![Where the money goes](rapport-categories-en.webp "Four categories make 81 % of spending; children cost €3,278 less than over the same months of 2025. Fictional data.")

**What changed, and why** splits each change in euros: purchases more or less often, dearer or cheaper,
and fixed expenses. The page also says when a change may be mere chance (see
[below](#explaining-a-change-without-over-reading-it)). Next to it, **the pace of the month** compares
variable spending, added up day by day, with the median month of the past year.

![What changed and the pace of the month](rapport-changements-en.webp "The drop for children comes from fixed expenses, the childminder having stopped in June 2025; the one for transport may be chance. On the right, €1,002 on 24 November, €200 less than the median month at that point. Fictional data.")

**The room to choose** separates what is mandatory or essential from what is chosen, the part to act on
first.

![The room to choose](rapport-marge-en.webp "Of €61,299 available, €9,586 (16 %) went to optional spending, fixed or variable. Fictional data.")

**Purchases that stand out** show each variable purchase against its category's median. Unusual does not
mean wrong: it is a line to look at, not a reproach.

![Purchases that stand out](rapport-achats-en.webp "One dot per purchase, on a logarithmic scale: the holiday rental, €1,500, is 38.6 times the leisure median. Fictional data.")

Last come the **money flows**: income and the carried rest on the left; spending, savings and
unallocated rest on the right, both sides always adding up to the same total.

![A month's money flows](rapport-flux-en.webp "November, once October's rest is carried over: €5,550 of salaries and €953 carried, that is €6,503 available, €2,765 of it unallocated. Fictional data.")

Folded at the bottom: what makes the months swing, all the figures by category, and the method, with two
worked examples.

### Net worth, month by month

Net worth is tracked as in a spreadsheet: one line per holding, filed in a category, one column per
month, and a value entered by hand once a month.

![The net-worth matrix](patrimoine-matrice-en.webp "Monthly tracking, opened on the current month: the lines by category, with what each one sets aside for goals, then gross assets, debts, net worth and its change. Values in italics are carried forward. Fictional data.")

- a month with no entry takes the previous value, shown as carried forward;
- "Update this month" lists every line with its last value, marks those already updated, and saves
  only the ones you touch;
- each line has an owner and a visibility;
- a regulated savings account (livret A, LDDS, LEP, PEL, livret jeune) knows its ceiling, and an
  asset line can carry its tax wrapper (PEA, life insurance…).

![This month's update](patrimoine-maj-en.webp "Five lines out of thirteen already updated in November, on a tinted background; the others wait, with their last value. Fictional data.")

An *Analysis* page gives three charts, each category in its colour. Since ten hues cannot all stay
distinct for every kind of colour blindness, each chart also keeps its labels and its data table.
Checkboxes leave a category out of the analysis: without the home and the car, you finally see how
the savings are spread.

![Net worth over time](patrimoine-temps-en.webp "Net worth month by month, on an axis fitted to it that does not start at zero: from €187,387 in December 2025 to €214,664 in November 2026. A checkbox shows it without real estate. Fictional data.")

![Allocation as a sunburst](patrimoine-repartition-en.webp "The allocation with real estate and equipment unticked: categories in the centre, their lines around; savings accounts make up 54 % of what remains, bonds 33 %. The mosaic, which repeated the rings, was removed. Fictional data.")

![What moved net worth](patrimoine-variation-en.webp "From December 2025 to November 2026, each category's contribution to net worth; repaid loans push it up the most. Fictional data.")

### Goals, in a pyramid

A **goal** is an amount to gather by a date: an emergency fund, a trip, a home deposit. They are
arranged in a pyramid, drawn in stone:

- as the **foundation**, a Roman column: the emergency fund. A household can have several (one
  per member, a joint one, a cash kitty), each to fill first or not. The app suggests its amount,
  six months of essential spending by default;
- three **tiers**, given by the deadline and never chosen: long term (beyond five years) at the
  base, medium term in the middle, short term (twelve months at most) at the top. A goal climbs a
  tier on its own as its deadline approaches;
- a golden **capstone** for treats (boxing gloves, a turntable, a fine bottle of rum), with no
  deadline, **locked** until the essentials are in order: the emergency fund full and at least
  three quarters of the goals ahead.

![The goals pyramid and the effort plan](pyramide-en.webp "The household's pyramid: each tier with its progress written large, the professional part hatched, and the capstone locked; on the right, this month's effort plan. Fictional data.")

A goal needs no extra entry: it is funded by **envelopes**, the part of a net-worth line set aside
for it. When the line rises, each goal gets its share of the rise; when it falls, the fall comes
first out of the free part, and goals only lose once the line drops below what they hold, treats
first and the emergency fund last.

The emergency fund's proposal counts what the household would still have to pay each month if its
income stopped: mandatory fixed expenses, plus the twelve-month average of day-to-day spending in
essential categories. It used to add up every fixed expense and nothing else: a streaming
subscription was in, groceries were out.

![The emergency fund's proposal](precaution-proposition-en.webp "€1,843 of mandatory fixed expenses and €907 of essential day-to-day spending a month: six months make €16,500, with the details of the calculation. Fictional data.")

{{< mermaid >}}
flowchart LR
    L["Net-worth line<br/>Livret A"] -->|60 % of rises| A["Envelope<br/>Emergency fund"]
    L -->|20 % of rises| B["Envelope<br/>Laptop"]
    L -->|20 % of rises| C["Envelope<br/>Spa weekend"]
    L -.->|falls first| F["Free part"]
{{< /mermaid >}}

Each goal has its status (reached, ahead, on track, behind), compared with a straight path from
the start to the target, and its estimates: the monthly effort required, the actual effort over
the last six months, the estimated date at that pace. The month's **effort plan** shares out the
household's saving capacity: the emergency fund first, within an adjustable share, then the other
goals according to their required effort, then unlocked treats. It is a recommendation: nothing is
moved.

![The short-term tier's cards](objectifs-cartes-en.webp "The short term: a trip ahead of schedule, and a work laptop behind, to be renewed every four years. Fictional data.")

A **professional goal** serves one's work: equipment, training, setting up a business, a career
change, a move. It stays in its tier, hatched, with its type. The form asks for its cost and what
others pay (the personal training account CPF, the employer, France Travail, an honour loan), and
the target is what the household still has to gather. Equipment can be renewed every N years: once
the purchase is made, the next cycle starts on its own.

The new-goal form starts with a single choice, its type: emergency fund, project, treat or
professional. A project can be *permanent*, kept in view once reached.

![The medium-term tier's cards](objectifs-moyen-en.webp "The medium term: a €2,400 certification, €1,500 of it covered by the CPF, asks only €900 of the household; it and the motorbike are falling behind. Fictional data.")

![The capstone and its treats](coiffe-en.webp "The capstone, locked: two goals out of four are ahead, three are needed. Alex's guitar and the spa weekend wait until the essentials are in order. Fictional data.")

Each goal also has its own page: its estimates, its trajectory, its envelopes line by line and its
monthly tracking.

![A goal's page](objectif-page-en.webp "Holidays in Portugal: ahead, reached one month before its deadline at this pace; the trajectory shows the values, the expected line and the projection at the current pace. Fictional data.")

![A goal's envelopes and monthly tracking](objectif-enveloppes-en.webp "Its envelope on the joint savings account (€1,200 at the start, 80 % of rises), then each month: reached, gained, expected and gap. Fictional data.")

### The goals analysis

An *Analysis* tab looks at the goals **together**, at a reference month: the last month in which
every line funding them has a value entered, so that a month not yet entered never passes for a
month without gain.

- **required effort against capacity** over the next two years, over-committed months greyed out;
- **a timeline**: each goal from its start to its deadline, with its estimated date at the actual
  pace and at the plan's pace;
- **horizon and risk**: each goal placed by the months left and the volatility of its envelopes,
  with zones to watch (short and volatile, long and eaten by inflation);
- **the chance of reaching each goal** on time, simulated by the projection engine on its own
  lines, at the plan's effort and at the required effort;
- **where the money sits**: a flow diagram from categories to lines, then to envelopes and the
  free part;
- **status month by month** for each goal.

![Required effort against capacity](analyse-effort-en.webp "Required efforts stacked by goal, hatched for professional goals, against capacity: every month fits. Fictional data.")

![The goals timeline](analyse-frise-en.webp "Each goal from its start to its deadline: the estimated date at the actual pace (●) and at the plan's pace (◇). At its current pace, the motorbike arrives only after its deadline. Fictional data.")

![Horizon and risk](analyse-risque-en.webp "Every near goal sits on savings accounts with no volatility; Léa's studies, twelve years away, fall in the zone where inflation eats the target. Fictional data.")

![The chance of reaching each goal](analyse-chances-en.webp "For each goal, the chance of reaching its target before its deadline, at the plan's effort and at the required effort. Fictional data.")

![Where the goals' money sits](analyse-flux-en.webp "From categories to lines, then to the goals' envelopes and each line's free part. Fictional data.")

![The goals' status month by month](analyse-statut-en.webp "Each goal's status, month after month: the motorbike has been behind for months. Fictional data.")

On top, **points to look at**, computed by some fifteen fixed rules: a goal behind for three
months, an emergency fund too thin or held on volatile lines, a savings account near its ceiling,
money sleeping in a current account, goals asking for more than the capacity (with the deadline
postponement that would be enough), a debt costing more than the investments earn, loan payments
above 35 % of income. Each point gives the facts, the figures, why it matters and options; never a
buy or sell instruction, nor a named product. Three at most are shown, and each member can snooze
or dismiss one. A goal behind for three months is always a warning, whatever its deadline.

![Points to look at](analyse-points-en.webp "Three points to look at: the laptop and the motorbike behind for three months, each with three ways to catch up, and an emergency fund covering 4.4 months of essential spending. Fictional data.")

### The net-worth projection

The *Projection* tab answers one question: where could net worth be in 1 to 40 years? It is a
**simulator**: you adjust on the left, the answer is recomputed on the right as you type.

- **monthly savings**, the household's choice: *declared* (contributions by category, which can
  follow inflation) or *measured* (the actual saving capacity of recent months); the history is
  used only if chosen, so that one exceptional month does not skew everything;
- **the answer**: the median net worth at the horizon, the range where eight outcomes in ten fall,
  and the monthly income the liquid holdings could pay at a given withdrawal rate;
- **where the money comes from**: today's net worth, contributions, loan capital repaid and gains,
  which add up exactly to the median;
- **reaching an amount**: the chance of having at least so much by a given date, and when half
  then nine tenths of the outcomes get there;
- **what if…**: two variants (savings, return, volatility, inflation), for the length of the visit.

![The projection simulator](projection-simulateur-en.webp "With measured savings (€1,776 a month), a median net worth of €930,600 in 20 years, in today's euros, broken down into what it is today, contributions, repaid loans and gains. Fictional data.")

![The range of outcomes](projection-fourchette-en.webp "The same projection as a fan: the median, half of the outcomes in the dark band, eight in ten in the light one. Fictional data.")

![Reaching an amount and comparing variants](projection-montant-en.webp "€430,000 in November 2046: reached in more than 99 % of outcomes, by half of them as early as September 2032, by nine in ten in January 2035. On the right, two variants to compare. Fictional data.")

Each page states its limits plainly: an estimate from assumptions, neither a forecast nor advice; a
10–90 % band leaves one outcome in five outside, and the real spread is wider than the model's.

### Retirement

The *Retirement* tab, in the Net worth space, runs on the same engine: what standard of living could the household keep
once retired? Each member enters their birth month, when they stop working, the earnings that stop
then, and the pension estimated on info-retraite.fr; the app computes no pension rights. The
household sets its retirement spending (80 % of today's spending excluding loans, by default),
pension indexation and the horizon.

The page gives the answer first: pensions plus the **sustainable withdrawal**, the largest monthly
amount the liquid wealth can pay up to the horizon without running out in nine outcomes in ten,
against spending; then the chance that the wealth lasts, and the age at which it would otherwise
run out.

![The retirement summary](retraite-resume-en.webp "From May 2052, €3,400 of pensions and a €5,300 sustainable withdrawal cover €2,000 of spending; the timeline shows who works, who draws a pension, and how far the plan is tested. A horizon at 75 triggers a warning. Fictional data.")

![Income and net worth once retired](retraite-graphiques-en.webp "On the left, pensions and the sustainable withdrawal against spending; on the right, the fan of net worth up to the horizon and its liquid part. Fictional data.")

### The cash-flow forecast

The *Forecast* tab, in the Spending space, shows the next twelve months: income, spending, savings
and rest, by category, with a range, against the budget targets. Upcoming fixed expenses are known;
the rest is forecast from the household's history, by the method that erred least on the months
already entered (see [below](#a-forecast-chosen-by-back-testing)). The computation takes a few
seconds: the page says so, and keeps the last forecast on screen while it is recomputed.

![The forecast summary](prevision-resume-en.webp "From November 2026 to October 2027, an expected rest of €13,466, between €5,979 and €18,224 about eight times in ten; three targets out of ten at risk this month, and the twelve months' income, spending and savings. Fictional data.")

![Past and coming months](prevision-mois-en.webp "Twelve months entered, then twelve forecast, dashed with their bands; below, each month's rest. The July peak, the holidays, comes back the following summer. Fictional data.")

![The forecast against this month's targets](prevision-objectifs-en.webp "November: each category as a percentage of its target, the forecast as a dot, the range as a bar. The home category will likely go over. Fictional data.")

![The forecast against the year's targets](prevision-annee-en.webp "2026: spending to the end of October, plus the forecast to December, against the annual target. Leisure will end around 160 %. Fictional data.")

Folded at the bottom, **how reliable it is**: for each category, the method kept and what it gains
over the six-month average, its bias, then the back-test of the totals.

![How reliable the forecast is](prevision-fiabilite-en.webp "For each category, the error saved against the six-month average and the bias; on the right, the totals forecast one month ahead against what was entered, with MASE, WAPE and RMSSE. Fictional data.")

### The audit document

The last net-worth tab, *Audit*, builds a document that sums up the household's finances for **one
reader**: a banker (a mortgage application), a wealth advisor, an accountant or a notary, or an AI
chat asked for an audit. A form sets the reader, the scope, the period, the language and the
privacy (members by name or as *Member A*, lines by name or by category, amounts exact or rounded);
the document is rebuilt below at every change, as it will be printed.

![The audit document form](audit-formulaire-en.webp "For a banker: the scope, the period in complete months, the language, the privacy, the income counted in the debt ratio, an optional withholding rate and a property project to simulate. Fictional data.")

Each reader has their own sections:

- **the banker**: income month by month, to show its regularity, fixed expenses, running loans,
  the debt ratio and remaining income, the saving capacity, the liquid wealth and, if needed, a
  simulated property project (payment, debt ratio against the 35 % ceiling, down payment);
- **the advisor**: net worth by category with its liquidity, regulated savings and their ceilings,
  the goals, retirement and the app's analyses, then everything the app does not know (risk
  profile, tax bracket, matrimonial regime…);
- **the accountant or notary**: an inventory by holder, as filed in the app, which says that this
  filing is not legal ownership;
- **the AI chat**: all of it as structured Markdown, anonymised by default, opened by a prompt that
  asks it first for what it lacks, then to separate what it observes from what it suggests,
  without naming any product.

![The start of the file for a banker](audit-document-en.webp "The file for a mortgage application: the period, the date, the scope and the privacy, the contents, then the household. Fictional data.")

![Loans and debt ratio](audit-endettement-en.webp "Two running loans, €1,351 of payments and insurance for €5,721 of counted income: 23.6 % after withholding, within the 35 % ceiling. Fictional data.")

Nothing is stored: the document is rebuilt from today's data. It prints to PDF or, for the AI chat,
is copied or downloaded as Markdown; each print or copy leaves an entry in the activity log, with no
figure. It always ends with definitions and the same sentence: figures entered by the household,
not certified, and not financial advice.

### Verified backups, logged actions

A full backup every night, checked before it is kept, with a rotation (7 days, 4 weeks, 12
months) and a written restore procedure.

An **activity log** keeps sensitive actions, written in the same transaction as the action itself:
sign-ins, invitations, deletions. The owner sees the whole household, a member their own entries.

![The activity log](journal-en.webp "Sign-ins (one with a wrong code), an invitation sent then revoked, settings, a line deleted. Fictional data.")

## How it is built

### A simple architecture, designed for what comes next

Everything starts from a single `docker compose up`: a Caddy proxy with TLS on the local network,
a FastAPI API, a PostgreSQL database and a backup service. The React interface is served from the
same origin as the API, which allows cookie sessions with no CORS configuration.

{{< mermaid >}}
flowchart LR
    N["Browser<br/>local network"] -->|HTTPS| C["Caddy<br/>TLS + React interface"]
    C -->|/api| A["FastAPI API<br/>kwak_api"]
    A --> K["kwak_core<br/>all business rules"]
    A --> M["kwak_analytics<br/>Monte Carlo, forecast"]
    M --> K
    A --> P[("PostgreSQL")]
    S["Nightly backup<br/>checked pg_dump"] --> P
{{< /mermaid >}}

On the Python side, the code is split into packages with a strict rule: `kwak_core` holds **all the
business rules** (amounts, quick line, splits, monthly targets, fixed expenses, reports, net
worth, envelopes and effort plan, the analysis rules, the forecast's series and model choice) and
depends on nothing. It is tested without a database. The API and the analytics layer
`kwak_analytics` (the simulations and the model fitting) depend on it, never the other way round:
a given figure has only one definition.

The contract between the API and the interface is the OpenAPI schema: the TypeScript client is
**generated** from it, never written by hand. CI fails if someone forgets to regenerate it.

The analysis pages were first written in Dash, served in a frame. They moved to React: each page
calls a read-only API endpoint that runs its engine and returns figures as JSON; the words, formats
and charts (Recharts) belong to the page, in both languages. Dash was removed.

### Money does not tolerate "roughly"

Amounts are exact decimals (`Decimal` in Python, `NUMERIC` in the database), never floats. And the
rules that must always hold are written in the specifications, 50 so far, then checked by
**property tests** (Hypothesis): instead of a few hand-picked examples, the test generates
hundreds of cases and looks for the one that breaks the rule.

| Invariant | What the test checks |
|---|---|
| Quick line | Every word typed ends up in exactly one field: date, amount, category or label |
| Splits | The parts of a split line add up exactly to its amount, each positive |
| Savings | Savings are never spending, and the month's rest, before any carry, is the sum of its lines |
| Carried rest | A carry moves the rest without making or losing any: each month receives exactly what the one before passed on |
| Monthly targets | One target in force per category and month, and the annual target is the sum of the months |
| Fixed expenses | A line fulfils at most one occurrence, and the projected rest deducts exactly those remaining |
| Consistency | A report, the matrix, the year and the month so far always give the same figures |
| Flows | Both sides of the flow diagram have the same total, carries included |
| Explained changes | A category's change between two periods is exactly the sum of its three effects, and swapping the periods reverses each of them |
| Essential spending | Ticking one more category or expense never lowers the base, and no line counts twice in it |
| Net worth | A month's net worth is its assets minus its debts, and the household is the exact sum of its scopes |
| Envelopes | A line's envelopes are never negative and never exceed its value, nor a goal its target |
| Effort plan | The plan never hands out more than the capacity, and the emergency fund is served first |
| Professional goals | A professional goal behaves exactly like the standard goal with the same target, and equipment to renew has exactly one next cycle |
| Projection | With no volatility, every path matches the exact calculation; money is conserved in every month of every path |
| Retirement | Until the first retirement, the simulation is exactly the projection; the sustainable withdrawal never falls when a pension rises |
| Forecast | No forecast reads a line after its origin; a model too optimistic in the back-test is never kept |
| Demo | No answer given in the demo reads or writes a row of the real household |
| Audit document | Never another member's private line; anonymised, no name or email appears, the prompt included |

API tests run against a **real PostgreSQL** started in a container, one per test process, never
against a mocked database.

### Explaining a change without over-reading it

The reports' statistics are pure computation in `kwak_core`, and each has a rule against concluding
too fast. The thresholds are conventions, shown in the page's *Method* section:

- **splitting**: a category's change is shared between the number of purchases, their average amount
  and fixed expenses, with a two-factor Shapley decomposition for the variable part; the three
  effects add up to the change, to the cent;
- **clear change or chance**: the variable change is compared with its standard error, in a compound
  Poisson model. It is called "clear" only from 2.5 times that error, with at least ten purchases on
  each side;
- **unusual purchases**: the logarithm of the amount, compared with its category's median and median
  absolute deviation, two measures that extreme purchases do not drag along;
- **like for like**: a month in progress is compared only up to the last day entered, on both sides.

Some indicators were left out on purpose, such as correlations between categories, misleading over a
few months, or the 50/30/20 rule, which measures income more than management.

### A Monte Carlo projection

The same engine serves the projection, the chance of reaching each goal and retirement. The
starting point is the current month of the matrix; each category has an expected return and a
volatility, both adjustable, and monthly savings are added every month, shared across the
categories.

- **5,000 paths**, month by month: each category grows by a lognormal return drawn from its own
  random stream, calibrated so that twelve months compound to exactly the chosen annual mean and
  volatility;
- **a fixed seed**: the same assumptions always give the same result, and two scenarios share the
  same draws, so their difference comes from the assumptions only;
- **debts** are repaid by their monthly payment and rate, and what they free joins the savings;
- **negative savings** draw on current accounts then savings accounts, never on the home or
  locked-in holdings; what is missing becomes a debt borrowed at 8 %.

For retirement, the **sustainable withdrawal** is searched path by path, by bisection, on the same
draws: the largest multiple of €100 that leaves at most one path in ten short of money before the
horizon; at €100 more, more than one path in ten would fail.

It is the one place where money goes through floating point, for speed: the inputs are `Decimal`,
and the results come back to it, to the cent.

### A forecast chosen by back-testing

The cash-flow forecast is treated as a time-series problem, with a protocol written in advance:

- **one series per category**, split into a known part (the fixed expenses' occurrences) and a
  variable part, the only one the models learn; a line is never counted twice;
- **candidates from the simplest to the richest**: the six-month average (the baseline), other
  averages, seasonal naive, exponential smoothing, ETS, Theta, ARIMA, ADIDA for intermittent
  series (`statsforecast`), a global LightGBM across all categories (`mlforecast`) and, optionally,
  two foundation models, Chronos-2 and TimesFM 2.5;
- **a back-test with no leakage from the future**: the history is cut at every month, each
  candidate learns only from the months before and forecasts the next twelve; error is measured
  with MASE, with WAPE and RMSSE alongside;
- **a model replaces the baseline only if it clearly does better**: at least 10 % lower MASE on the
  same cuts;
- **no optimism**: a candidate that under-forecasts spending or over-forecasts income by more than
  5 % in the back-test, and more than the baseline, is never kept;
- **conformal ranges**: the 80 % band comes from the back-test's own errors at the same number of
  months ahead, with no distribution assumed, and its measured coverage is shown.

Without twelve complete months of history there is no forecast. The foundation models are
optional: they add about 2.5 GB to the image, their weights are downloaded at build time at a
pinned revision and checked against checksums, then read offline. Nothing is downloaded or sent
when a forecast runs. The study behind these choices lives in a separate notebooks folder, on
synthetic households only: among other things, it showed that the two foundation models were the
most accurate on those households, and that the 10 % margin was guard enough.

### Decisions written down

Every structural choice gets a decision record (ADR), dated, with its rejected alternatives. A
decision that changes gets a new record; the old one is never rewritten.

| Decision | Rather than |
|---|---|
| Self-hosting with Docker Compose | Cloud hosting: needless cost and exposed financial data |
| FastAPI, SQLAlchemy 2, Alembic | Django: heavier, and the admin interface is of no use |
| PostgreSQL, then DuckDB for analytics | SQLite alone: concurrent writes, no vector extension |
| Euro only | Full multi-currency accounting, too costly for a single real need |
| Server sessions and mandatory TOTP | JWT tokens, hard to revoke |
| Local language model (Ollama) | A cloud API: the data must never leave the machine |

Deviations from the original plan are logged too, to the day. Some have made a decision moot:
DuckDB has not been needed yet, a household's series fitting in a few thousand numbers, and the
local assistant has given way to the audit document.

## What's next

The planned roadmap has shipped, and the app now evolves in small steps, as it did in December with
the budget and the reports. The forecast
will apply to my own data only once twelve complete months have been entered since v1.0, that is
in autumn 2027. This page will be updated with each step shipped.

## Try it

```bash
git clone https://github.com/gwils28/kwak-finance
cd kwak-finance
make setup        # dependencies and Git hooks
make check        # everything CI runs
make up           # the full stack on https://localhost:8443
```

The steps to create the owner account and the encryption key are in the `README`, and the app
itself offers, at the bottom of every page, a guide to start, stop and update it. Once signed in,
the account menu opens the demo household.
