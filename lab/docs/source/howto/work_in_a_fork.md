# Work in a fork

A *fork* is a copy of this repository on GitHub that belongs to you or to your group. You can push
to it without asking anybody. GitHub remembers where it came from, so a change can come back as a
*pull request*: the proposal to take the commits of one branch into the main repository.

This page is for a group that runs its own changes before they are in the main repository. For one
small change you only need sections 1 and 2.

A fork of a public repository is public: everybody can read every branch that you push. The last
section says what to do with private work.

## Three kinds of branches

| Branch | What it is | Who commits to it |
|---|---|---|
| `dev` | a mirror of `dev` in the main repository | nobody |
| `my-change` | one change. It starts from `dev` and becomes one pull request | you |
| `group` | what you run: `dev`, plus your changes that are not in the main repository yet | nobody directly, it only takes merges |

A pull request never starts from `group`: it would contain everybody's changes at once.

`my-change` and `group` are examples. Choose your own names.

## 1. Make the fork

Once for the whole group:

1. Press **Fork** on the page of the
   [main repository](https://github.com/lisa-analysis-tools/lisa-analysis-tools) and choose the
   owner. **Remove the tick at "Copy the `main` branch only"**: the work happens on `dev`.
2. In the fork, open Settings, General, and make `dev` the default branch. A new clone then starts
   there, and the weekly report (section 4) needs it.

Then everybody makes a clone. Put the owner of the fork in the first line:

```sh
OWNER=my-group

git clone "https://github.com/$OWNER/lisa-analysis-tools.git" LISAanalysistools
cd LISAanalysistools
git remote add upstream https://github.com/lisa-analysis-tools/lisa-analysis-tools.git
git remote set-url --push upstream no-push     # so that nobody pushes there by mistake
git fetch upstream --tags
```

`origin` is now the fork, and `upstream` is the main repository. The tags are needed because the
version number of the package comes from them.

One person makes the branch that you run:

```sh
git switch --no-track -c group upstream/dev
git push -u origin group
```

## 2. A change, from start to pull request

**Start** from the newest `dev` of the main repository, with a new branch for each change:

```sh
git fetch upstream
git switch --no-track -c my-change upstream/dev
```

**Commit and push** as usual:

```sh
git add src/lisatools/detector.py tests/test_detector.py
git commit -m "Orbits: say here what changes"
git push -u origin my-change
```

**Use it at once**, without waiting for the main repository:

```sh
git switch group
git pull --ff-only
git merge --no-ff my-change
git push
```

**Open the pull request** early, while the change is small. On the page of your branch press
**Contribute**, **Open pull request**. Set the base to `dev`, because GitHub proposes `main`. Or use
GitHub's command line tool:

```sh
gh pr create --repo lisa-analysis-tools/lisa-analysis-tools --base dev --head "$OWNER:my-change"
```

**While it is open**, every push to `my-change` appears in the pull request. If it conflicts with
`dev`, solve that on your branch, and merge the branch into `group` again:

```sh
git switch my-change
git fetch upstream
git merge upstream/dev
git push
```

Do not use `git rebase` on a branch that is in `group` already: `group` would get every commit twice.

If the fork belongs to an organisation, GitHub does not let the maintainers of the main repository
push to your branch. You make the corrections from a review yourself.

**When it is merged**, delete the branch. The change reaches `group` with the next update of `dev`:

```sh
git push origin --delete my-change
git branch -D my-change
```

## 3. Bring `dev` up to date

The weekly report does the first step for you. By hand:

```sh
git fetch upstream --tags
git push origin upstream/dev:dev
```

Git refuses the push if `dev` of the fork has commits of its own. The button **Sync fork** on GitHub
does the same, but does not copy tags.

Then bring the new `dev` into the branch that you run. Do it often, because small conflicts are easy:

```sh
git switch group
git pull --ff-only
git merge upstream/dev
git push
```

If one of your open changes causes the conflict, solve it on the branch of that change, as in
section 2. The pull request needs the same solution.

### Somebody has committed to `dev`

Move the commits to a branch of their own, and make `dev` a mirror again:

```sh
git fetch origin
git fetch upstream
git push origin origin/dev:refs/heads/from-dev
git push --force-with-lease origin upstream/dev:dev
```

Everybody who has the old `dev` then runs `git fetch origin` and `git switch -C dev origin/dev`.
The second command throws away what is on the local `dev`.

## 4. The weekly report

The workflow "Fork report" runs every Monday, only in forks. It

- brings `dev` of the fork up to date, unless somebody has committed to it;
- tries to merge `dev` into the branch that you run, and lists the files in conflict. It does not
  push the result;
- lists branches that are not in `dev` and have had no commit for 30 days.

**Switch it on.** GitHub disables scheduled workflows in a new fork:

1. Open the tab **Actions** of the fork and allow workflows.
2. Choose **Fork report** on the left and press **Enable workflow**.
3. In Settings, Secrets and variables, Actions, Variables, make the variable
   `FORK_INTEGRATION_BRANCH` with the name of the branch that you run, here `group`.

The report is in the summary of each run. A run is red if somebody has to do something: `dev` could
not be brought up to date, or there are conflicts. GitHub then writes to the person who enabled the
workflow. It disables the workflow again after 60 days without activity in the fork.

To keep the report in an issue as well, make the variable `FORK_REPORT_ISSUE` with the value `true`,
and switch on issues in Settings, General: a new fork has none.

GitHub does not let a workflow push changes of files in `.github/workflows`. If the new commits
contain some, the report says so. Then bring `dev` up to date by hand, as in section 3.

The same report on your computer, where it changes nothing (git 2.38 or newer):

```sh
python tools/fork_report.py --integration group
```

## 5. What you run

**Install** the branch that you run, not `dev`:

```sh
FORK_ORG="$OWNER" FORK_BRANCH=group FORKED="lisa-analysis-tools" bash install.sh
```

Without these settings, `install.sh` switches your clone to `dev`. The other packages come from the
main organisation. If you have forked one of them too, name it, and give its fork a branch `group`:

```sh
FORK_ORG="$OWNER" FORK_BRANCH=group FORKED="lisa-analysis-tools GBGPU" bash install.sh
```

Fork only the packages that you change.

**Test** a branch on GitHub before you run it:

```sh
gh workflow run tests-dev.yml --repo "$OWNER/lisa-analysis-tools" --ref group
```

**Tag** what a result was made with. Take the version of the main repository that you started from,
then `+`, the name of your group and a number:

```sh
git switch group
git tag -a 2.0.0b1+group.1 -m "The run of March"
git push origin 2.0.0b1+group.1
```

`lisatools.__version__` shows this name after the next installation.

- No tag of yours starts with `v`. Those are the releases of the main repository, and they start the
  workflows that build one.
- Push one tag by its name. `git push --tags` pushes all that you have.

## What a fork cannot do

- **Publish.** The packages on PyPI and the documentation site come from the main repository only.
- **Use its secrets.** Passwords and keys of the main repository are not copied.
- **Merge into the main repository.** A maintainer there does it.

## Private work

Do not make a private copy of lisatools. It cannot send pull requests, and it drifts away.

Put private work into a package of its own that *uses* lisatools. New sources, samplers and settings
plug in without a change to the library: see [Add a source](add_a_source.md) and
[Three ways in](three_ways_in.md). If something cannot be done from outside, the missing hook is a
good first pull request.
