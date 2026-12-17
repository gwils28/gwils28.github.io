---
title: "Shelterkwak: tracking a household's crisis preparedness, tier by tier"
date: 2026-11-09
draft: false
nature: "produit"
description: "A local, offline app to track how ready a household is for civil emergencies (outages, storms, evacuation): 286 goals across 14 areas, nine tiers that can be earned and lost, an inventory measured in days of self-sufficiency whose items prove goals, a screen for the day itself, and a public version that runs without a server."
summary: "An app installed on the phone, with no account and no third-party service: 286 goals in nine blocking tiers, a level that drops when supplies expire, a card inventory that computes days of self-sufficiency and validates what it proves, buying guides, an offline Crisis screen for the day itself, and a public version on GitHub Pages where the data stays on the device."
tags: ["python", "fastapi", "sqlite", "react", "typescript", "pwa", "claude code"]
featureImage: "carte-en.png"
showTableOfContents: true
---

{{< lead >}}
Knowing where the household stands in the face of a water cut, a storm or an evacuation: what is
ready, what is missing, what has expired. The app runs on the phone, without a network; it can
sync with a PC at home, or do without one.
{{< /lead >}}

{{< fiche-projet
    statut="In development · public version without a server, catalogue reviewed at each council"
    periode="Since November 2026"
    role="Solo: specification, content framework, development"
    stack="Python 3.13, FastAPI, SQLModel, SQLite, React, TypeScript, Vite, PWA, IndexedDB, Tailscale"
    code="https://github.com/gwils28/Shelterkwak"
    demo="https://gwils28.github.io/Shelterkwak/" >}}

{{< stats >}}
{{< stat value="286" label="goals" >}}across 14 areas and 9 tiers, written in YAML{{< /stat >}}
{{< stat value="2" label="scoring engines" >}}Python and TypeScript, kept identical by shared test cases{{< /stat >}}
{{< stat value="161" label="automated tests" >}}102 on the server, 59 in the app{{< /stat >}}
{{< /stats >}}

{{< note-ia >}}

{{< alert icon="circle-info" >}}
**Work in progress.** This page describes the repository as of 17 December 2026, forty-five
days after the first commit (27 merged pull requests). Since the previous version of this page
(26 November), a **chess tower** has replaced the twenty-one monuments, a tenth skill tree has
been added (Combat sports), the redundancy of life-saving skills is validated in three steps, the
app covers getting out of a car caught in floodwater, and the first-aid sheets for children and
infants follow the French national guidelines of July 2026. The figures are counted in the catalogue and
the tests, and will be updated as the project moves on.
{{< /alert >}}

{{< alert icon="image" >}}
**Every screenshot shows a fictional household** (Camille, Sam, their daughter Léa and Moka the
cat), entered on a demo instance. The app only exists in French, so the screenshots show its
French interface.
{{< /alert >}}

## The problem

Official preparedness guides (government, Red Cross) say what to do: a water supply, a first-aid
kit, a go-bag, contacts on paper. They do not say **where my household stands**, or what has
stopped being true since: the bottles that expire, the power bank never recharged, the first-aid
course from three years ago, the baby who has arrived in the meantime.

I wanted a tool that:

- **measures** preparedness with checkable criteria ("14 days of water for this household"),
  not with a feeling;
- **regresses** when reality changes: an expired supply no longer counts, a skill not practised
  expires;
- **fits the household**: a 6th-floor flat does not have the same priorities as an isolated
  house, nor does a household with a child or a hard-to-refill prescription;
- **works without a network**, since the day the network is down is precisely the day it is
  needed;
- **keeps the data at home**: the household's members, their health conditions and where their
  equipment is stored have no business on a third-party server.

## Where the project stands

{{< timeline >}}

{{< timelineItem icon="check" header="v1 · The engine and the catalogue" badge="2 November" subheader="A specification drawn from an interview" >}}
A specification written from an interview, then a YAML catalogue (levels, areas, goals, needs,
questionnaire), a level engine in pure Python, a FastAPI API and a React interface with the
column drawn in SVG.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="v2 · Offline on the phone" badge="2 November" subheader="The engine ported to TypeScript" >}}
An installable app (PWA), an operation log in the browser, sync with the PC's server over
Tailscale. The Python engine remains the reference; its TypeScript copy replays the same test
cases.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="Four review councils" badge="6 to 9 November" subheader="The catalogue tested against three viewpoints" >}}
At each council, three agents review the app and the catalogue, each from a different angle, then
debate; I approve the plan before it is implemented. They brought the Crisis screen, the 30-day
grace period, the Morale, Self-defence and Cybersecurity areas, physical fitness, and corrected
content that was wrong or dangerous.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="Card inventory and skills" badge="8 and 9 November" subheader="Cards with five grades, talent trees" >}}
The inventory becomes a deck of cards with five grades each and a quantified overview; skills
become nine talent trees.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="Sensitive cards and buying guides" badge="9 and 10 November" subheader="The 9 November council and a market review" >}}
Weapon, alcohol and tobacco cards now only show for households that declare them; some content is
corrected. A separate expert, the Quartermaster, adds checked buying guides per grade. Seven
monuments and six declarable risks are added.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="Proofs and skills per person" badge="11 and 12 November" subheader="Two councils on the same day" >}}
Owning an item or mastering a talent now validates the goals it guarantees: 283 links audited one
by one. Talents are counted per person, with critical talents to double up. The pantry gets its
model basket.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="Goals tab redesigned" badge="14 November" subheader="The current tier first" >}}
The tab opens on the tier to build, with its progress and foldable groups. Two cards join the
inventory: rope and barter goods.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="Three skill domains" badge="26 November" subheader="The eighth council" >}}
The nine trees sit under Protect, Hold on and Organise, each with its talents "within reach". No
talent changes tree.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="Public version, optional server" badge="26 November" subheader="GitHub Pages and a sharing guide" >}}
The app is published on GitHub Pages and starts without a server. Syncing with the PC becomes a
setting in the Household tab, protected by a token. The end-to-end scenario is fixed.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="Life-saving skills in three steps" badge="3 December" subheader="The ninth council" >}}
Tier 9 could be validated with a single talent mastered by two people. Redundancy becomes three
goals: the first-minute skills at tier 5, every life-saving skill at tier 8, a drill without the
person who knows best at tier 9.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="Getting out of a car caught in floodwater" badge="4 December" subheader="The tenth council" >}}
A goal for households with a car, a talent, window breakers in the car kit and a Crisis sheet.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="The tower replaces the monuments" badge="4 and 5 December" subheader="The eleventh council, then several mock-ups" >}}
A single chess tower with nine courses, whose brick colour can be chosen, replaces the
twenty-one monuments and their animations.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="Combat sports and new buying guides" badge="5 to 8 December" subheader="Three market reviews" >}}
A tenth talent tree, self-defence cards shown on request, guides for the toolbox, the door, the
alarm and the paper library.
{{< /timelineItem >}}

{{< timelineItem icon="check" header="First aid for children and infants" badge="8 December" subheader="The national guidelines of July 2026" >}}
The Choking and Cardiac arrest sheets cover children and infants, following the gestures revised
in July 2026. The end-to-end scenario starts its own server on a throwaway database.
{{< /timelineItem >}}

{{< /timeline >}}

## What the app does

### A tower with nine courses

The household's level is a chess tower with nine courses of bricks, laid one by one. Each course
is a tier, and each tier stands for a resilience horizon:

| Level | Name | What the household can withstand |
|---|---|---|
| 1 | Initiate | A few hours of outage: 24 h of water and food, a light, the emergency numbers |
| 2 | Aware | Knows its risks, has its papers, its contacts and a basic plan |
| 3 | Ready | 3 days without running water, electricity or resupply |
| 4 | Provident | 14 days confined or cut off from the grid |
| 5 | Enduring | 3 months of partial disruption, an emergency savings fund |
| 6 | Seasoned | 6 months of supplies, practical skills kept up |
| 7 | Self-reliant | Produces part of its own water, food and energy |
| 8 | Resilient | Part of a mutual-aid community, passes on what it knows |
| 9 | Antifragile | Everything is tested for real, each crisis improves the plan |

The tiers are **blocking**: level 4 is reached only once every required goal of levels 1 to 4 is
validated, in every area. A household far ahead on water but with no evacuation plan stays at the
tier of its weakest link, and the home screen says which one.

![The home screen: the tower, the next step and self-sufficiency](tour.webp "The fictional household is at level 3, with 22 of the 39 goals of level 4, shown by the golden bricks. Course III is cracked: the power-bank validation has expired and the household has until 3 January to redo it. On the right, the next step and the days of self-sufficiency. Fictional data.")

Level 9 cannot be bought: it requires **testing** the household (7 days without mains water,
72 hours with the main breaker off, a real evacuation in under 15 minutes, a surprise drill with
one's group), and almost all its criteria must be redone every year.

Until 5 December, the level was shown as a monument chosen from twenty-one, all animated (a
column, a pyramid, the Eiffel Tower, a moai, a rocket…), unrelated to each other or to preparing
a household. The 4 December council assessed another idea: the household's home in cross-section,
each area shown by an object in four states. The three experts approved the approach but pointed
out a bias: "the drawing tells of a household that buys equipment, whereas the model is a
household that gets organised". They also flagged objects that went against the catalogue, such
as a camera, a backup server at home or an electric heater during a power cut. After the revised
mock-up, a shelter, a dome, a fortress and a plain ladder, I settled on a single tower, with no
animation and no scenery. The only customisation: the brick colour, out of ten shades.

![The tower in four colours](tour-couleurs.webp "The same tower in brick, slate, moss and night: the colour changes nothing about the level. Fictional data.")

### A level that can drop

The level is not kept for good. It goes down when:

- **a supply expires**: an expired item immediately stops counting towards self-sufficiency;
- **a validation expires**: a skill to practise, a piece of equipment to test, a drill to repeat
  each have a period of validity;
- **a seasonal deadline passes**: firewood stored before November, the chimney swept before
  October;
- **the household changes**: one more member raises the needs and can make new goals apply.

So that a single forgotten power bank does not bring down several tiers at once, an expired
validation first enters a 30-day **grace period**: the course cracks but stays up. Expired supplies
get no grace period. That compromise came out of the first council: a supply that is not renewed
does not exist, but a sudden drop makes people give up on the tool.

![The household's history](parcours.webp "The fictional household climbs to level 3 in early October, falls back to level 1 when a grandmother on a limited-supply prescription joins it (new goals become required), then climbs back up when she leaves. Below, the log of every action.")

### 286 goals that fit the household

The goals are spread over 14 areas: water, food, energy, health, shelter, safety, communication,
mobility, skills, finances, community, morale, self-defence and cybersecurity. Each has a level,
an explanation ("why it matters") and a kind: an action ticked by hand, a skill to revalidate, or
a supply computed from the inventory.

A goal only shows up for the households it concerns:

- **where they live**: a flat does not need a campfire or fuel stored in the cellar, but must know
  how to use a camping stove without poisoning itself;
- **the members**: child, baby, senior, pet;
- **the car**: a household that declares one must know to turn back at a flooded road, postpone a
  trip under an orange or red warning, and get out of a car caught in floodwater. In floods,
  people die mostly trying to drive through, and there is about a minute to get out through the
  window;
- **health conditions**: twelve in total, from glasses to a prescription that is dispensed in
  limited amounts. For glasses: a spare pair and a copy of the prescription at level 2, a pair in
  the go-bag at level 3, two spare pairs and a repair kit at level 5;
- **declared risks**: flooding, cold, heatwave, industrial hazard; six more (storms, landslides,
  epidemic, cyberattack, terrorism, war) can already be declared, without changing the catalogue
  yet.

Physical tests (walking 15 km with a pack, being able to swim) have an **adapted variant** for
households with a member who has reduced mobility: the requirement is about the household's
capability, not about each person's fitness.

The Goals tab opens on the **current tier**, the one to build: its horizon, the progress of its
required goals, then To do, To revalidate and Validated tabs, an area filter and foldable groups.
Each line unfolds into the why, the revalidation rhythm, the dates and what validated it.

![The Goals tab](objectifs.webp "Tier IV, Provident, under way: 25 of 38 required, fourteen goals to do, filterable by area. Fictional data.")

![Goals validated by the inventory](objectif-preuve.webp "Tier II, fully validated: several goals were validated thanks to an item owned at the stated grade (« Grâce à … »). Fictional data.")

At sign-up, an adaptive questionnaire of 26 questions describes the household, where it lives now
and where it plans to live ("a house in the countryside in two years"), what is already in place
and the target level. The app infers a starting level from it. Goals specific to the planned home
are offered separately, in a "Prepare for what's next" section.

### An inventory measured in days of self-sufficiency

The inventory answers one question: **how many days can the household hold out**? Each item has a
quantity, an expiry date and a storage place; self-sufficiency is the sum of unexpired items
divided by the household's daily need, computed member by member (4 L of water per adult, 2.5 L
per child, 0.3 L for a cat; 2,200 kcal per adult).

Equipment takes the form of **101 cards** in ten categories, each with five grades (rustic, common,
confirmed, epic, legendary). A card's grade depends on its quality, its options, the quantity, the
minimum contents (for a first-aid kit or a bag) or, for a supply, the days of self-sufficiency.
Sensitive cards are kept aside: weapons only show for households that declare them; alcohol,
tobacco and self-defence weapons are "on request", behind "See also". A box in the Household tab
shows them all, without counting them towards progress.

![The card inventory](inventaire.webp "40 cards owned out of the 73 that concern this household, in colour with their grade; the others stay greyed out. Fictional data.")

![A supply's card](fiche-objet.webp "The water supply: its grade follows from self-sufficiency (20 days, confirmed grade), and the card lists the goals it serves, validated or still to do. Fictional data.")

### What an item or a talent proves

At first, owning an item validated nothing: the goal had to be ticked separately, at the risk of
validating the same thing twice or forgetting it. The 11 November council classified the 283
links between items, talents and goals one by one: a link **proves** when owning the item or the
talent is enough, and **contributes** when it helps without being enough. The three experts
agreed on their own on 93 % of the links; the main agent settled the 19 disagreements. A few
principles came out of it:

- **owning proves a state, never a know-how**: having the tool is not knowing how to use it, and
  no item proves a skill (a rule checked at load time);
- **a talent proves a know-how, not a possession**;
- **the link sits at the grade that covers the whole goal**: a radio proves "a radio, tested, with
  spare batteries" from the common grade up, not before;
- **a misleading link is removed**: it is worse than no link.

A proof is not a recorded operation: it is recomputed at every replay of the log, dated from when
the item was declared or the talent acquired. Removing the item makes the goal fall again, unless
it was also validated by hand.

![An item's card and its proofs](fiche-radio.webp "The radio: owned at the common grade, it validates on its own \"battery or wind-up radio, tested\" (✓ auto); at the epic grade it would validate the CB set. Relaying news to the neighbourhood, by contrast, only gets a contribution. Fictional data.")

### Buying guides and a model basket

For some cards, an item's sheet also opens **buying guides** grade by grade: the criteria that
matter, then two or three models with a price range and the market where they are sold. They come
from a separate expert, the Quartermaster, in charge of market reviews: 92 grades across 29
cards, 70 of them checked on 9 November and the rest in December (car kit, toolbox, door, alarm,
combat sports gear, paper library). The first session was capped at 200 web searches and many sites refused
access: whatever could not be checked was left empty, nothing was filled in from memory. A command
lists the guides checked more than a year ago.

![A card's buying guides](reperes-achat.webp "The radio, at the confirmed grade: the criteria, the Quartermaster's pick and two other models, with their price and market. \"Guides, not obligations.\" Fictional data.")

The pantry has a **model basket** at the common grade: thirteen foods to hold out three days
without cooking, with their share of the calories, how long they keep and precautions if the
household has a child. Quantities are computed for the household, and a line is ticked when a
linked item is in stock. On 3 December, dark chocolate gave way to nuts (almonds, hazelnuts,
cashews): it duplicated an inventory card.

![The pantry's model basket](panier-type.webp "The model basket for this household: 18,300 kcal over three days, with each food's quantity, how long it keeps and a precaution for Léa when one is needed. Fictional data.")

The overview sums up the inventory: the weakest link, self-sufficiency per category against the
3-day, 14-day, 3-month and 6-month marks, a **twelve-month projection** showing when
self-sufficiency drops as items expire, assuming nothing is consumed or bought, and the most
useful purchases.

![The inventory overview](etat-des-lieux.webp "The weakest link is cooking fuel (5 days). In the projection, water drops to zero in autumn 2027, when the water jugs expire. Fictional data.")

### Ten skill trees, in three domains

Skills are grouped into ten specialities (physical fitness, healer, handyman, cook, protector,
gatherer…), each a talent tree with five ranks, on three or four branches: 136 talents in all. A talent can be ticked once its prerequisites are acquired, with what proves it (a
certificate, a test), a date and the **number of people in the household** who master it.

Nine trees side by side were a lot to follow. The 26 November council grouped them into three
**domains**: **Protect** (healer, physical fitness, protector), **Hold on** (cook, handyman,
tracker) and **Organise** (strategist, gatherer, communicator). The three experts proposed the
same grouping, each on their own. They also refused to merge the trees: three grids of 20 slots
only hold 60 of the 121 talents, and the first to go would have been the slow skills (vegetable
garden, preserving) whose chain of prerequisites is the teaching itself. No talent changed tree,
so that nobody loses a rank already earned. Each domain shows its progress and "within reach": at
most six available talents, life-saving ones first.

On 5 December, a tenth tree joined Protect: **Combat sports**, in three branches (striking,
grappling and ground work, realistic self-defence). Its three goals are bonuses: they block no
tier, and the rule of the self-defence area is still to flee and raise the alarm.

![The Skills tab](competences.webp "17 talents acquired out of 133 for a flat; eight critical talents acquired, five of them with a stand-in. The Protect domain is open, with its talents within reach and its four trees. Fictional data.")

![The Combat sports tree](combat.webp "Rank I acquired on two branches: guard and falling safely. The top rank, fighting under stress, proves the bonus sparring goal. Fictional data.")

Nine life-saving skills are **critical** (raising the alarm, basic life-saving, PSC1 first aid,
cutting off water and power, the camping stove, a fire starting, getting out of smoke, heat and
cold, treating water): at the top of the tab, the app says how many have a stand-in. The
3 December council found that the redundancy goal, at tier 9, could be validated with "raising
the alarm" alone ticked for two people: the household chose what it doubled. It became three
steps:

- **tier 5**: the first-minute skills (raising the alarm, cutting off the essentials, a fire
  starting, getting out of smoke, safe combustion) mastered by at least two people. "In a fire or
  carbon monoxide poisoning, the only person who knows is often the victim";
- **tier 8**: every life-saving skill for the home mastered by two people. A targeted skill that
  is not acquired now blocks the proof;
- **tier 9**: a yearly drill where a fire, a power cut and an injury are handled without the
  person who knows best.

For an adult living alone, a trained relative who can arrive within minutes counts among the
people who master a skill. Some talents get a "keep it up" badge after a year, without anything
being removed.

![The Healer's tree](competences-soigneur.webp "The Healer and its fourth branch, Accidents and climate: \"×2\" when two people master a skill, an orange \"1\" when only one does. Fictional data.")

### A screen for the day itself

The red "Crise" button stays visible on every page. It opens a screen designed for someone under
stress, which works offline and can be printed:

- call buttons (15, 112, 18, 17, and 114 by text message, the French emergency numbers) and a
  breathing reminder;
- folded reflex sheets: **first aid** (cardiac arrest, bleeding, carbon monoxide, heatstroke…) then
  **situations** (water cut, flood, car in floodwater, evacuation, intrusion, lost or hacked
  phone…), filtered by the household's risks and members;
- the household's own sheets: contacts, meeting points, who does what, medical sheets;
- where the equipment is, from the inventory, and the drinking-water supply.

![The Crisis screen on a computer](crise.webp "Emergency numbers first, then the first-aid sheets and the situations that concern this household, including the car in floodwater since it declared a car. Fictional data.")

On 8 December, the review of first-aid books found that the French national first-aid
guidelines, revised in July 2026, change some gestures for children and infants (infant
compressions with two overlapping thumbs, no more five initial rescue breaths). The Choking and
Cardiac arrest sheets were rewritten accordingly. No bookshop manual followed them yet: to be
checked again in early 2027.

![The Car in floodwater sheet](crise-voiture.webp "Five short steps, written to be read under stress: give up on driving through, get out through the window, children from oldest to youngest, and call once outside. The app is in French only.")

### On the phone, without a network

The app installs on Android like a native app. The engine, the catalogue and the data live on the
phone: in airplane mode, everything works.

![The app on a phone](telephone.webp "Left, the tower and the tab bar; right, the Crisis screen with the cardiac-arrest sheet open, which also covers children. Fictional data.")

It can be installed in two ways, which can be combined:

- **from the household's PC**, which serves the app, syncs the phone and the computer and keeps a
  backup. It is reachable over Tailscale, in HTTPS, at home or away, with nothing exposed to the
  Internet;
- **from [the public version](https://gwils28.github.io/Shelterkwak/)** on GitHub Pages, which
  only serves the app's files. It starts without a server: the household stays on the device, and
  the app reminds you to make a backup after 30 days. It can then sync with the household's PC,
  by entering its Tailscale address and a token in the Household tab.

The Household tab also gives two ready-to-follow procedures: adding a household member on their
phone, or getting another household to try the app, with an invitation message to copy. Another
household uses the public version and keeps its data at home: it never gets the server's address
or the token.

![The sharing guide in the Household tab](partage.webp "The procedure to get another household to try the app: the link to the public version, installation on Android, iPhone and PC, and a monthly backup. The app only exists in French. Fictional data.")

## How it is built

### An operation log rather than a state

Nothing is stored as is: every change is an immutable **operation** (validate a goal, add an
item, change the household), timestamped and identified. The household's state, its level and
its whole history are rebuilt by replaying the log in order.

{{< mermaid >}}
flowchart LR
    T["Phone<br/>PWA + IndexedDB"] -->|operations| S["PC server<br/>FastAPI + SQLite"]
    P["PC browser<br/>PWA + IndexedDB"] -->|operations| S
    S -->|other devices' operations| T
    S -->|other devices' operations| P
    T --> M1["TypeScript engine<br/>replays the log"]
    S -.->|read only| M2["Python engine<br/>the reference"]
{{< /mermaid >}}

That choice settles four problems at once:

- **sync**: each device sends the operations the server does not know and receives the others'.
  Two changes to the same thing are settled by timestamp: the last one written wins;
- **history**: the level curve is not recorded but recomputed, including on the dates when a
  supply expires or a grace period ends, the only moments the level changes without any action;
- **rule changes**: when a council moves a goal to another tier, the level is recomputed over the
  whole log, with no data migration. The one constraint: a goal's identifier is never renamed,
  since it is stored;
- **new features without new operations**: proofs, the model basket and the number of people who
  master a talent are added as optional fields or as computations at replay; older operations
  stay valid.

The server computes nothing for the app: it keeps the shared copy of the log and serves the
files. A JSON backup of the log can be exported from the Household tab.

### An optional server

Since all computation happens in the browser, the server is only a copy of the log. The public
version builds on that: it starts without a server, and each device picks its own (none, the one
serving the app, or a Tailscale address). Switching servers sends the whole log to the new one,
which ignores the operations it already knows.

A public page talking to a private server needs three settings on the server: an optional
**token** on every API route (compared in constant time), the **allowed origins** (CORS), and the
header that lets a public page call an address on the private network. There are no accounts: a
server holds a single household, and Tailscale already filters the devices.

### Two engines, one behaviour

To work offline, the level engine has to run on the phone, so in TypeScript. But the Python
engine is easier to test and to review. Both exist, and Python is the reference: a script
generates test cases from it (households, logs, dates), which the front-end tests replay to check
that the TypeScript engine gives exactly the same result, proofs included. A test fails if the
cases were not regenerated after a catalogue change.

### Content outside the code

Goals, daily needs, the questionnaire, item cards, talents, Crisis sheets and buying guides live
in YAML files, not in the code. Adding a goal means adding an entry:

```yaml
  - id: eau.exemple
    level: 4                 # tier
    kind: check              # check | skill | stock
    required: true           # false: bonus, does not block the tier
    contexts: [periurbain, rural]
    revalidate_days: 365     # expires and lowers the level
    title: …
    why: …
```

The catalogue is validated at start-up (references, levels, the order of an item's grades, no item
proving a skill, basket shares adding up to 100 %), and a test checks that every type of home keeps
at least one required goal per tier, so that no household reaches the top through empty tiers.

### A catalogue reviewed in council

The catalogue is the most delicate part: a misplaced criterion discourages, wrong content can be
dangerous. I had it reviewed by a **council of three AI agents**, each with an angle: the Tracker
(self-reliance in rural settings), the Tactician (urban crisis and logistics) and the Sentinel
(health, vulnerable people, psychology). Each analyses alone, without knowing the others' views;
the main agent checks their findings in the code, leads the debate and writes a summary that I
approve or not. Eleven councils each have their dated report in the repository, as do the
Quartermaster's five market reviews.

A few corrections that came out of it:

| Finding | Decision |
|---|---|
| A campfire required in a flat | Fire and fuel kept for suburban and rural homes, a safe stove in town |
| Physical tests blocked a household with a member of reduced mobility for good | An adapted variant, the requirement stays for the others |
| Level 3 had 27 required criteria, several unrelated to "holding out 72 h" | Cut to 19, the rest moved to level 4 |
| A PSC1 first-aid course required at level 3, to be booked weeks ahead | "Gestes qui sauvent" (2 h, free) at level 3, PSC1 at level 4 |
| Supplies estimated at sign-up never expired | They expire after six months unless confirmed |
| Silver tablets given to purify water, an FFP2 mask against smoke | Chlorine or chlorine dioxide for water; FFP2 stops particles, not CO or gases |
| Weapon, alcohol and tobacco cards offered to every household | Weapons only with the matching tag; alcohol, tobacco and self-defence weapons on request |
| Pepper spray kept in the safe room | Advised against with an asthmatic or a baby, kept out of the confinement room |
| A ticked talent did not say how many people master it | Now it does; an "every adult" goal is proven only when they are as many as the adults |
| Tier 9 could be validated with "raising the alarm" alone mastered by two people | Three steps: first-minute skills (tier 5), every life-saving skill (tier 8), a drill without the go-to person (tier 9) |
| Nothing covered getting out of a car caught in floodwater | A tier 3 goal for households with a car, a talent, window breakers and a Crisis sheet |
| A home in cross-section proposed to replace the monuments, with a car at tier 7 and a backup server at home | Objects against the catalogue (falling back by bike, a copy away from home); I ended up choosing a plain tower |

{{< alert icon="triangle-exclamation" >}}
**Known limitation**: these reviews are done by AI agents, not by first-aiders, doctors or
lawyers. The first-aid sheets repeat publicly taught gestures and point to the official courses
(Gestes qui sauvent, PSC1), but the catalogue has not been validated by a professional. The buying
guides are guides, not tested recommendations. The app helps get organised; it replaces neither
training nor the authorities' instructions.
{{< /alert >}}

## What's next

The councils left postponed work: lightening level 4, tracking talents member by member, really
counting close contacts in the redundancy of life-saving skills, doubling slow skills too
(preserving, wood heating), explaining in the app a tier lost after a rule change, adapted variants for physical talents (reduced mobility, pregnancy,
respiratory illness), ordering a domain's trees by living situation, saying where to learn each
talent, and above all a **review by a first-aider** of the first-aid sheets and the
Healer's tree. Other cards still await their buying guides, and the six new declarable
risks do not change the goals offered yet.

The end-to-end scenario (phone and PC, airplane mode, sync) now starts its own server on a
throwaway database; it still has to run in continuous integration, where only the front-end tests run today, before each
publication on GitHub Pages. The app has not been tried on an iPhone yet. Then come revalidation
reminders and a trial on a small home server.

## Try it

The simplest way is to open [the public version](https://gwils28.github.io/Shelterkwak/) and
install it: nothing to set up, the data stays on the device (the interface is in French). To host
it at home:

```bash
git clone https://github.com/gwils28/Shelterkwak
cd Shelterkwak
make install   # Python (uv) and Node dependencies
make check     # lint, tests, engine parity, build
make run       # the app on http://127.0.0.1:8000
```

Installing on an Android phone, with Tailscale, is described in `docs/telephone.md`, and syncing
the public version with the household's PC in `docs/hebergement.md` (both in French).
