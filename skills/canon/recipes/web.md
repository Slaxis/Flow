# Recipe: a web app

**It fits** when somebody opens it in a browser (or an app calls it) and a server answers: pages, an API, a panel, a site that
keeps things. **It does not fit** a site with no server, a command line, a game, a pipeline of data or a library: they have
no recipe yet, so say it and go on with the principles of the tree alone (contract, section 6).

What it buys: the rules are tested without the web or the disk, no import goes against the order, and who opens the folder sees the parts.
**What it costs, measured** once at the size **app** (T107): six small apps from one wish, three with this recipe and three with the principles of the
tree alone. The recipe took some 50% more energy in the first feature and 36% more in the second, which crossed the layers and touched
21 to 27 files instead of 7 to 11; all six did what was asked. Whether it pays later, in a large app or after many changes, was not measured, and neither
were the sizes page and system. The layers and the sizes below are ours [P], from web apps that were born in few files and had to be split.

## 1. The size, read in two times

**The size expected at the end chooses the folders, at the start.** It comes from the wish, never from a question more:

| Size | The wish says | Born with |
|---|---|---|
| **page** | one screen, one person or a few, one kind of thing, nothing outside | `main`, `api`, `domain`, and `storage` when something is kept |
| **app** | several screens, things kept from one day to the next, a rule or two of its own, one service outside | the same, `storage`, one folder for the work and `settings`; `container` with the second door |
| **system** | several kinds of user, money, several services outside, years of use | the folders of the app inside each subject: `lending/{api,domain,storage}`, `billing/{...}`; `main` and `container` stay on top |

In doubt between two, take the smaller: a folder is cheap to add and dear to take out. The size goes in `flow.md`.

**What is already built says when an inner layer enters.** None of these is born empty, for a day that may not come:

| It enters | When | Before that |
|---|---|---|
| the folder of the work (`lending/`), in a page | a route starts to decide something, or two routes repeat the same steps | the route calls `domain` and the door |
| `api/pages/` | the server draws the page (a template, HTML written by code), from the first one | a file in `web/`, with nothing to draw |
| `api/schemas/` | a route takes or returns a shape that is not the one of the domain | the route returns the thing itself |
| an interface for a door (`storage/loan_store.py` over `storage/sqlite_loan_store.py`) | there is a second one, or the tests need one that runs without the disk or the network | the only class, with its own name |
| `container` | the second concrete piece somebody has to choose (a store, a sender, a model) | `main` makes the one there is and hands it to `api` |
| a folder for another job (`reminders/`) | it has a second file, or a door of its own | one file in the folder of the work |
| a folder inside a folder | the names in it start to repeat a prefix, or it passes some ten files | the files side by side |
| the split by subject (from app to system) | two subjects change apart in most features, each with its own routes, rules and data | one set of layers |

## 2. The folders, by an example

An invented app, of size **app**: neighbours lend tools to each other. The names of the inner folders are **the words of the
project**: `lending` is what this one does; in another it is `orders`, `grading`, `visits`. Never `services`,
`utils`, `helpers`, `common` or `managers`: they name no subject.

```tree
toolshed/__init__.py
toolshed/main.py
toolshed/container/__init__.py
toolshed/container/container.py
toolshed/api/__init__.py
toolshed/api/dependencies.py
toolshed/api/pages/__init__.py
toolshed/api/pages/shelf_page.py
toolshed/api/routes/__init__.py
toolshed/api/routes/loans.py
toolshed/api/routes/tools.py
toolshed/api/schemas/__init__.py
toolshed/api/schemas/loan_request.py
toolshed/api/schemas/loan_summary.py
toolshed/lending/__init__.py
toolshed/lending/lender.py
toolshed/lending/late_fee.py
toolshed/storage/__init__.py
toolshed/storage/loan_store.py
toolshed/storage/sqlite_loan_store.py
toolshed/reminders/__init__.py
toolshed/reminders/mail_sender.py
toolshed/settings/__init__.py
toolshed/settings/settings.py
toolshed/settings/settings_loader.py
toolshed/domain/__init__.py
toolshed/domain/loan.py
toolshed/domain/neighbour.py
toolshed/domain/tool.py
toolshed/domain/errors.py
toolshed/web/index.html
tests/conftest.py
tests/test_layers.py
tests/domain/test_loan.py
tests/lending/test_lender.py
tests/storage/test_sqlite_loan_store.py
tests/api/test_loans.py
```

| Folder | Holds | May import |
|---|---|---|
| `domain` | what the things are and the rules that need nothing else: no web, no disk, no network, no clock read inside | nothing of the app |
| `settings` | what changes between machines, read once at the start; a wrong value is refused by its name | `domain` |
| `storage` | the door to what is kept, one class for each kind of thing | `domain` |
| `reminders`, and each door to a service outside | the only place that knows the library of that service | `domain` |
| `lending`, the work | what the app does, one class for each thing it does; it gets the doors ready made | `domain`, the doors by their interface |
| `container` | the only place that picks the concrete pieces and puts them together | all of the above |
| `api` | the web: one file of routes for each resource, one class for each shape that comes in or goes out. A route reads the request, calls the work and answers: a rule in it is out of place. What draws a page is in `api/pages`, which imports `domain` and never a route | `container`, `lending`, `domain` |
| `main` | makes the app and adds the routes | `api`, `container` |

The framework of the web appears only in `api` and `main`; the library of the database, only in `storage`. That is what lets
the rules be tested without either.

## 3. The direction, in `.flow/layers.toml`

From the bottom up: a layer imports the ones before it, never one after. Copy it with the names of the project; one line for each
folder that exists, and one more when a folder enters.

```toml
order = ["domain", "settings", "storage", "reminders", "lending", "container", "api", "main"]

[layers]
domain = ["toolshed/domain/**"]
settings = ["toolshed/settings/**"]
storage = ["toolshed/storage/**"]
reminders = ["toolshed/reminders/**"]
lending = ["toolshed/lending/**"]
container = ["toolshed/container/**"]
api = ["toolshed/api/**"]
main = ["toolshed/main.py"]
```

Only `main` stays at the root of the app: a second file there, imported by the
folders, closes a cycle between them and the root. The same happens inside a layer, where the order says nothing:
with a file loose in `api/` that the routes import (what draws a page) and another that imports the routes (who adds them), `api` and
`api/routes` close a cycle; so what draws a page has its folder. `/canon` counts each import against the order
(`layer_violations`), and the count is 0 from the first piece. The order is a line, and the
table above is stricter: two doors (`storage`, `reminders`) do not import each other.

## 4. The rule of the files

The principles of the tree (contract, section 6), and how the language keeps them:

- **Python:** one public class in each file, `loan_store.py` for `LoanStore`. A file of routes and a rule that is one calculation
  (`late_fee.py`) are functions of one subject. `__init__.py` says what the folder is in one line, and imports nothing. Every folder has one.
- **JavaScript and TypeScript:** the same, `loan-store.ts` or `LoanStore.ts` as the framework writes it; a component is one file, and its
  parts used nowhere else stay in it. No `index.ts` that exports the folder again: it closes cycles. A framework that decides
  the place of the routes (a folder `app/` or `pages/`) keeps it: that folder is `api`, and the rest is as above.
- **The errors of the domain** may share `domain/errors.py`.
- Texts, limits and prices are data, in files of their own, never in the middle of the code.

## 5. Where the tests enter

With the first piece, in `tests/`, which repeats the folders of the app:

- `domain` and the work are tested with nothing around: no server, no disk; the doors are made by hand in the test.
- A door is tested against the real thing in a temporary folder; the network is never called.
- A route is tested by the client of the framework, with a `container` of the test: that it asks, answers and refuses right.
- `test_layers.py` holds the direction: it reads the imports of each file and fails on one that goes up, and on two folders that reach each
  other, each folder by its whole path (`api` and `api/routes` are two): the order alone does not see those. A few lines, in the suite
  from the first day, so an import out of place is red before it is a habit.

## 6. The first piece

One path from the screen to what is kept, through every folder the size asks for, with one real rule in `domain`. Not every
route, nor every table: the smallest thing the person can use. Then measure: `layer_violations` is 0, no cycle, and
`objects` names nothing, with `graph.internal_edges` above 0: with no import read, the zeros say nothing.
