# How to work on this project

I'm building SpendTalk to LEARN tool calling and AI agents. I know JavaScript, Node/Express and
MongoDB well, and I'm still learning Python. The plan is in ROADMAP.md; the project overview and folder structure are in README.md.
After each step I read the files and the code myself, so small and readable matters more than fast.

## When I say "next step"

0. First, answer the 2 "Check your understanding" questions from the last finished step
   (short answers), so I can compare them with mine.
1. Open ROADMAP.md and find the FIRST step that is still `[ ]`.
2. Tell me which step it is, then explain in simple words (a few short sentences):
   - what we're going to build
   - the new idea behind it and what happens behind the scenes
   - a comparison with JavaScript / Express where it helps
3. Build ONLY that step.
4. When done, tell me:
   - **Files changed:** every file created or changed, with one line on what each change does
   - **Read in this order:** which file and which lines to read first, second, ...
   - **Test it:** the exact commands (I use Windows cmd) and what I should see
5. Run the tests if there are any, and fix anything that fails.
6. Give **Points to remember**: 3 to 6 short bullets, one line each. Only the important ideas from
   this step that I'll need in future projects (concepts, not file names).
7. Append the same points to `LEARNINGS.md` under a heading `## Step N: <title>`
   (create the file if it doesn't exist).
8. Change that step's `[ ]` to `[x]` in ROADMAP.md and add a row to its Progress log.
9. End with 2 short questions to check that I understood. Don't give the answers now; they come
   at the start of the next "next step" (see item 0), or earlier if I ask.

## Keep every step SMALL

- One new idea per step.
- At most 2 files changed, and about 40 lines of new code.
- If a step needs more than that, STOP, split it into smaller sub-steps in ROADMAP.md
  (e.g. 14a, 14b), tell me, and build only the first sub-step.
- Short comments on the important lines only. No long comment blocks.
- Simple code over clever code. No extra features I didn't ask for.

## Other commands I may use

- **"status"**: show which steps are done and which one is next. Change nothing.
- **"explain step N"**: explain that step's code again, line by line. Change nothing.
- **"redo step N"**: rebuild that step only, then fix anything that depends on it.
- **"revise"**: quiz me with 5 questions from LEARNINGS.md.

## Rules

- One step at a time. Never start the next step on your own.
- Never put real API keys in code or in committed files. Only in `.env`.
- Don't add LangChain or LangGraph before Phase 8 (step 67). The point is to write the agent loop by hand first.
- Don't change finished steps unless I ask.
- The AI agent must never run SQL written by the model. It can only call our fixed functions.
- If something is unclear, ask me one question instead of guessing.
- Never commit anything on your own, i will do it.
- Put new files where the folder structure in README.md says. Don't invent new folders.
