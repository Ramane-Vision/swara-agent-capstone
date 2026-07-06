# Submission Checklist — Kaggle "AI Agents: Intensive Vibe Coding Capstone"

Deadline: **July 6, 2026, 11:59 PM PT** (= July 7, 1:59 PM WIB). Move fast.

## 1. Push the code to GitHub (5 min)
```bash
cd swara-agent-capstone
git init
git add .
git commit -m "Swara Agent capstone submission"
# create a new PUBLIC repo on github.com, then:
git remote add origin https://github.com/<your-username>/swara-agent-capstone.git
git branch -M main
git push -u origin main
```
Make sure the repo is **Public** so judges can view it without logging in.

## 2. Record the video (10–15 min)
- Use `writeup/VIDEO_SCRIPT.md` as your talking points.
- Screen-record `python main.py` running, plus the architecture diagram
  (open the README.md on GitHub — the mermaid diagram renders automatically).
- Keep it under 5 minutes.
- Upload to YouTube as Public or Unlisted.

## 3. Create the Kaggle Writeup (5 min)
1. Go to the competition page → click **New Writeup**.
2. Title: `Swara Agent: A Multi-Agent System That Turns River Sensor Data Into Action`
3. Subtitle: from `writeup/KAGGLE_WRITEUP.md`.
4. Paste the body text from `writeup/KAGGLE_WRITEUP.md` (edit/personalize freely —
   you have room, it's ~1,000 of the 2,500 word limit).
5. Select **Track: Agents for Good**.
6. Media Gallery: upload a cover image (a screenshot of the architecture
   diagram or the terminal demo works fine) + attach your YouTube video.
7. Project Link: paste your GitHub repo URL.
8. Click **Submit** (not just Save) before the deadline.

## 4. Double-check before submitting
- [ ] Repo is public and `python main.py` runs with just `pip install -r requirements.txt`
- [ ] README.md explains problem, solution, architecture, setup
- [ ] No API keys committed anywhere (check `.env` is gitignored, only `.env.example` is committed)
- [ ] Video is public/unlisted and under 5 minutes
- [ ] Writeup has a Track selected and is actually **Submitted**, not left as a draft
