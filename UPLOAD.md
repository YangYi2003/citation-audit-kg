# Uploading this to GitHub

The assignment requires a **public** repository, and every task goes into it. The
deadline for Task 1 was 1 December; a late stage is scored at half, so push
before the date even if a section is still marked open.

The folder is ready: 70 files, about 1.1 MB. Two routes below. Pick one.

## What must not go up

`task1/pylibs/` (3.3 MB of vendored `rdflib`) and `__pycache__/`. Both are in
`.gitignore`, so the web route will not pick them up either as long as you drag
the folder and let the ignore rules apply — the web route ignores nothing, so
**delete `task1/pylibs` from the copy you upload**, or use the command line
route.

Nothing here is a secret: no API key, no token, no personal identifier. The only
contact detail is a placeholder address in `task1/build/01_fetch.py`.

## Route A — browser, no installation

1. Go to <https://github.com/new>.
2. Repository name: `citation-audit-kg`. Description:
   `Citation audit knowledge graph — Task 1 build and check, Task 2 typing and measurement`.
3. Choose **Public**, tick `Add a README` **off** (this folder already has one),
   then **Create repository**.
4. On the empty repository page click **uploading an existing file**.
5. Open `<the project folder>`, select the
   five folders (`build`, `core`, `papers`, `task1`, `task2`) plus the loose files
   (`README.md`, `INTERFACE.md`, `run_all.py`, `requirements.txt`, `.gitignore`,
   `.gitattributes`) and drag them into the page. Browsers upload folders with
   their contents.
6. Before committing, delete `task1/pylibs` from the file list if it appeared.
7. Commit message: `Task 1 and Task 2: graph, checks, queries, typing, measurement`.
8. **Commit changes**.

Check afterwards: the repository page should show `README.md` rendered, and the
file count should be 66–68. If a folder is missing, upload it again on its own.

## Route B — command line

Git is not installed on this machine. Install it first:

```powershell
winget install --id Git.Git -e --source winget
```

Then close and reopen the terminal, and from the project folder:

```powershell
cd <the project folder>
git init
git config user.name  "Yang Yi"
git config user.email "your@email"
git add .
git status                 # confirm no pylibs, no __pycache__
git commit -m "Task 1 and Task 2: graph, checks, queries, typing, measurement"
git branch -M main
git remote add origin https://github.com/<your-username>/citation-audit-kg.git
git push -u origin main
```

`git status` is the step worth reading. It should list about 70 files and nothing
from `pylibs`.

If the push asks for a password, GitHub wants a token instead: **Settings →
Developer settings → Personal access tokens → Tokens (classic) → Generate new
token**, scope `repo`, then paste the token as the password. The token is shown
once.

## If the upload kept the outer folder

Dragging the whole `kg` folder puts everything one level down: the repository
root contains `kg/`, and the README does not render on the landing page. Two ways
out.

**Preferred — push the local commit, which already has the right layout.** The
git repository here was initialised inside `kg`, so its root is the file set a
grader should see. Overwriting the remote fixes the nesting in one command:

```powershell
cd <the project folder>
git push -u origin main --force
```

**Or keep the nesting** and accept that the landing page shows a folder. Then
create `README.md` at the repository root through the web editor, with two lines
pointing into `kg/README.md`, and adjust every command below by one `cd kg`.

## After the upload

Open the repository in a private window (so you are logged out) and check three
things: it is readable by strangers, `README.md` renders with its tables, and
`task1/graph/graph.ttl` opens as plain text. Then run the clone test once, which
is what a grader will do. Add `cd kg` after the clone if the repository kept the
outer folder:

```powershell
git clone https://github.com/<your-username>/citation-audit-kg.git test-clone
cd test-clone
cd kg            # only if the repository has the extra level
pip install -r requirements.txt
python run_all.py
```

It should end with `READY` and `QUALITY  what the checks can and cannot certify`,
and `task1/checks/report.md` should show C1–C7 passing. If it stops early, the
message names the file that is missing.

## Adding later work

Task 2's remaining items are the abstract comparison (A4) and the hand-made
reading order (A5). Both are new files plus a row in `QUALITY.md`; the pipeline
regenerates that table on every run, so a commit after the work updates the
claim index automatically. Commit each finished piece on its own with a message
that says what changed, rather than one large commit at the end — the task sheet
asks for the graph to be kept so Task 2 can be compared against it, and a commit
history is the cleanest way to show that.
