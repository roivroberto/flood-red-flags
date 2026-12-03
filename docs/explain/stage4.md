# Stage 4: network features

## What this stage does

It builds a graph from all 248,220 DPWH projects. Offices and contractors are the nodes. It then asks whether a contractor's place in that graph helps find the named projects.

## How the graph works

- A contractor links to every office it has worked for. Joint venture strings link each member to the project.
- Each project gets six features. They cover the contractor's earlier project count and number of offices. They also cover how concentrated its work is and its k-core number. The last two are the office's dependence on it and its joint venture partners.
- A k-core number says how deeply a contractor sits in a tightly connected part of the graph.

## The leakage rule

A project's features use only projects that started before its start month. Labels never enter a feature. A test builds a small graph and checks that a later project does not see itself or same-month projects.

## What happened

- Adding network features made the fitted models worse. The bootstrap interval for the gap to budget sort lies below zero.
- No network score alone beat budget sort at the top 50.
- In matched controls, one feature separated named projects from look-alikes: the office's dependence on the contractor (p = 0.008). With six features tested, the adjusted p is about 0.05, so treat it as a lead.

## How to defend it

The graph and the leakage rule are simple to state. The family split is the only one reported, because these features can memorize which contractor a project belongs to under a random split.

## How it could be wrong

- The Mexico study reported that network features helped. This repo finds no such gain for one office with 42 groups. It does not show the idea fails elsewhere.
- Joint venture parsing relies on the numeric ID at the end of each name, which can miss odd strings.
- The features were chosen knowing that labels sit with a few dominant contractors.
- Several features cover dozens of offices, but the pool covers only one.
