# Git & GitHub: An Intermediate Guide for Software Engineers

Welcome to the **Git & GitHub Intermediate Guide**. This document is designed to take your understanding of Git from a basic "save-and-upload" tool to an architectural and command-line asset. You will learn not just what commands to type, but how Git manages data under the hood, how to recover from mistakes, and how to collaborate effectively in team environments.

---

## 1. Introduction: The Version Control Problem

In software development, multiple engineers modify the same codebase concurrently. Without a Version Control System (VCS), teams encounter severe problems:
*   **Overwrite Conflicts**: Engineer A overwrites changes made by Engineer B.
*   **Loss of History**: No way to track when a bug was introduced, who wrote a line of code, or why a decision was made.
*   **Inability to Roll Back**: If a release fails in production, reverting to the last stable state manually is error-prone and slow.

### Centralized vs. Distributed VCS
*   **Centralized VCS (e.g., SVN)**: A single central server contains all versioned files. Clients checkout files from this single place. If the server goes down, no one can collaborate or save history.
*   **Distributed VCS (e.g., Git)**: Every developer's machine contains a **full clone** of the repository, including its entire historical database. If the server dies, any client repository can be used to restore it. 

### Git vs. GitHub
*   **Git**: The local command-line tool that tracks history, manages branches, and calculates file diffs.
*   **GitHub**: A cloud-hosted platform that hosts Git repositories, providing collaboration features like Pull Requests, Issue Tracking, and CI/CD pipelines.

---

## 2. Git's Core Architecture: The Three Areas

To work effectively with Git, you must understand its three local zones. Files transition between these areas as you write and record code:

1.  **Working Directory (Workspace)**: The actual files on your computer's filesystem that you edit with your IDE.
2.  **Staging Area (Index)**: A prep zone. It acts as a draft snapshot of what changes will go into your next commit.
3.  **Local Repository (.git)**: The database where Git permanently stores your project history as compressed commit objects.

```mermaid
graph LR
    Working["Working Directory <br>(Local Files)"]
    Staging["Staging Area <br>(The Index)"]
    Repo["Local Repository <br>(Commit History)"]

    Working -->|git add| Staging
    Staging -->|git commit| Repo
    Repo -->|git checkout / git restore| Working
```

---

## 3. Git Under the Hood: How It Works Internally

Many developers view Git as a system that tracks "file differences." **This is incorrect.** Git actually stores data as **snapshots** of your entire directory structure over time.

### 3.1. Content-Addressable Storage & SHA-1
Every file and folder in Git is compressed and identified by a unique **40-character hexadecimal string** (a SHA-1 hash).
*   The hash is generated from the file's contents.
*   If a single character in a file changes, its hash changes completely.
*   If two files have identical contents (even in different folders), Git stores only **one** copy in its database and references it twice, saving disk space.

### 3.2. The Four Git Objects
Inside the database (`.git/objects/`), Git stores all history using four object types:

1.  **Blob (Binary Large Object)**: Stores raw file contents (code, text, images). It does *not* store the file's name, path, or permissions—just the data.
2.  **Tree**: Represents a directory. A Tree object maps filenames and permissions to their corresponding Blob hashes or other sub-Tree hashes.
3.  **Commit**: A snapshot pointing to a top-level Tree object. It contains metadata: author, committer, date, message, and a list of parent commit hashes (which forms the history chain).
4.  **Annotated Tag**: A permanent pointer to a specific commit, containing a message and author.

```mermaid
graph TD
    Commit["Commit Object <br> (Author, Message, Parent)"]
    TreeRoot["Root Tree <br> (Project Root Folder)"]
    SubTree["Sub-Tree <br> (src/ folder)"]
    Blob1["Blob <br> (README.md content)"]
    Blob2["Blob <br> (app.py content)"]
    Blob3["Blob <br> (utils.py content)"]

    Commit -->|points to| TreeRoot
    TreeRoot -->|links file README.md| Blob1
    TreeRoot -->|links folder src/| SubTree
    SubTree -->|links file app.py| Blob2
    SubTree -->|links file utils.py| Blob3
```

### 3.3. Branches, Refs, and HEAD
*   **What is a Branch?**: A branch in Git is not a copy of your files. It is simply a **lightweight, mutable pointer** to a specific commit. When you commit on a branch, the pointer moves forward automatically to the new commit.
*   **What is HEAD?**: A reference indicating where you currently are. In most cases, `HEAD` points to a branch pointer (e.g., `HEAD -> main -> Commit A`).
*   **Detached HEAD**: If you checkout a specific commit directly (e.g., `git checkout A`) instead of a branch, `HEAD` points directly to the commit. Any commits made here will not belong to any branch and will be lost (garbage collected) if you switch away.

```mermaid
graph LR
    C1["Commit 1 (Root)"]
    C2["Commit 2"]
    C3["Commit 3 (Latest)"]
    main["branch: main"]
    HEAD["HEAD"]

    C3 --> C2
    C2 --> C1
    main --> C3
    HEAD --> main
```

### 3.4. Inside the `.git/` Directory
If you look inside the hidden `.git/` folder in your project, you will find:
*   `HEAD`: A file containing the path to your current branch reference (e.g., `ref: refs/heads/main`).
*   `index`: The binary file containing the staging area layout.
*   `objects/`: The database containing all compressed Blobs, Trees, and Commits.
*   `refs/`: Pointers to commits (branches in `refs/heads/`, tags in `refs/tags/`).
*   `config`: Repository-specific configuration settings.

---

## 4. Intermediate Command Reference

Here is the essential developer command toolset grouped by workflow.

### 4.1. Inspection & Auditing
*   **`git status`**: Shows which files are modified, untracked, or staged.
*   **`git diff`**: Shows changes made to files.
    *   `git diff`: Shows unstaged changes (Working Directory vs. Staging Area).
    *   `git diff --staged`: Shows staged changes (Staging Area vs. Repository).
*   **`git log`**: Displays commit history.
    *   `git log --oneline --graph --all`: Prints history in a compact, visual ASCII tree.
*   **`git show <commit>`**: Displays the metadata and file changes of a specific commit.

### 4.2. Branching & Merging
*   **`git branch <name>`**: Creates a new branch at your current commit.
*   **`git switch <branch>`** (or `git checkout`): Switches your working directory files to match the branch.
*   **`git switch -c <name>`**: Creates and switches to a new branch in one command.
*   **`git merge <branch>`**: Merges another branch's changes into your current active branch.
    *   *Fast-forward Merge*: If your current branch has no new commits since the branch split, Git simply moves the branch pointer forward.
    *   *Three-way Merge*: If both branches have diverged with new commits, Git creates a new "Merge Commit" to join the history.

### 4.3. Undoing & Modifying History
*   **`git commit --amend`**: Modifies the last commit. You can change the commit message or add forgotten files to the staging area before running it.
*   **`git restore <file>`**: Discards unstaged modifications in your working directory, restoring the file to its last committed state.
*   **`git reset`**: Moves the current branch pointer to an earlier commit.
    *   `git reset --soft <commit>`: Keeps your files intact; all changes between now and the target commit are put back into the Staging Area.
    *   `git reset --mixed <commit>` (default): Keeps your files intact; changes are put into the Working Directory (unstaged).
    *   `git reset --hard <commit>`: **Destructive.** Overwrites your Working Directory and Staging Area to match the target commit. Unsaved changes are lost permanently.
*   **`git revert <commit>`**: Creates a **new commit** that does the exact opposite of the target commit. This is the safest way to undo changes on public remote branches because it does not rewrite history.

### 4.4. Collaboration & Remotes
*   **`git remote -v`**: Lists configured remote server URLs (e.g., `origin` pointing to GitHub).
*   **`git fetch <remote>`**: Downloads all branches and commits from the remote repository, but does *not* merge them into your local files. Safe to run anytime.
*   **`git pull <remote> <branch>`**: Fetches changes and immediately attempts to merge them into your local branch. (Equivalent to `git fetch` followed by `git merge`).
*   **`git push <remote> <branch>`**: Uploads your local commits to the remote repository.

### 4.5. Stashing Work
*   **`git stash`**: Temporarily saves your modified files (both staged and unstaged) to a clean stack and resets your working directory. Useful when you need to switch branches quickly but aren't ready to commit.
*   **`git stash list`**: Lists all saved stashes.
*   **`git stash pop`**: Re-applies the latest stashed changes and deletes them from the stash stack.
*   **`git stash apply`**: Re-applies the latest stash but keeps it in the stack.

---

## 5. Real-World Developer Workflows

Here are common scenarios you will face when working in a team.

### Scenario A: Feature Branching and Merging
**Goal**: Create a branch, build a feature, commit, and merge it back to `main`.

```bash
# 1. Ensure you are on main and up to date
git switch main
git pull origin main

# 2. Create and switch to a feature branch
git switch -c feature/login-page

# 3. Write code, stage, and commit
touch login.html
git add login.html
git commit -m "feat: design initial login page layout"

# 4. Merge back to main
git switch main
git merge feature/login-page

# 5. Push changes to GitHub
git push origin main
```

---

### Scenario B: Resolving a Merge Conflict
**Goal**: Resolve conflicts when two branches modify the same line of a file.

1.  During a `git merge`, Git reports:
    ```
    CONFLICT (content): Merge conflict in index.html
    Automatic merge failed; fix conflicts and then commit the result.
    ```
2.  Open `index.html` in your editor. You will see Git's conflict markers:
    ```html
    <<<<<<< HEAD
    <h1>Welcome to our Premium Portal</h1>
    =======
    <h1>Welcome Interns!</h1>
    >>>>>>> feature/welcome-update
    ```
    *   `HEAD` (top) shows your current branch changes.
    *   `feature/welcome-update` (bottom) shows the branch you are merging in.
3.  **Resolve**: Delete the conflict markers (`<<<<<<<`, `=======`, `>>>>>>>`) and edit the file to the desired final state:
    ```html
    <h1>Welcome Interns to our Premium Portal!</h1>
    ```
4.  Stage and commit the resolution:
    ```bash
    git add index.html
    git commit -m "merge: resolve welcome heading conflict"
    ```

---

### Scenario C: Hotfixing Main Using Stash
**Goal**: You are in the middle of writing a feature on `feature/auth`. A bug is reported on `main` that needs an immediate fix. Your current work is half-baked and cannot be committed yet.

```bash
# 1. Stash your half-baked feature changes
git stash

# 2. Switch to main and pull latest changes
git switch main
git pull origin main

# 3. Create a hotfix branch and make the fix
git switch -c hotfix/api-url
nano config.js # [Fix the URL bug]
git add config.js
git commit -m "fix: correct api endpoint url"

# 4. Merge hotfix back into main
git switch main
git merge hotfix/api-url
git push origin main

# 5. Go back to your feature and restore your stashed work
git switch feature/auth
git stash pop
```

---

### Scenario D: Undoing a Local Mistake
**Goal**: You accidentally deleted/modified files locally, or made a commit you regret.

*   **Case 1: You modified a file but haven't staged (`git add`) it yet. You want to revert the file to the last commit:**
    ```bash
    git restore src/api.py
    ```
*   **Case 2: You staged a file (`git add`) but want to unstage it so it isn't committed:**
    ```bash
    git restore --staged src/api.py
    ```
*   **Case 3: You made a commit, but forgot to add a file. You want to add the file without creating a new "fixup" commit:**
    ```bash
    git add forgotten_file.py
    git commit --amend --no-edit
    ```
*   **Case 4: You made a commit that broke your local build, and you want to completely erase it, going back one commit:**
    ```bash
    # Reset local repository, index, and files back one commit
    git reset --hard HEAD~1
    ```
