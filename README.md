# Viral Short: make viral animated Shorts with one prompt

A free skill for **Google Antigravity** (and Claude Code) that makes a one-minute animated YouTube Short in the style of any viral Shorts channel, with your own story.

You type one line, like `Make a short video like @capybluh`, and the skill:

1. **Studies the channel:** picks its recent hits and measures the look, pacing, captions and sound.
2. **Finds a story:** pitches true stories in the channel's style and lets you pick.
3. **Animates it in code** on your own computer (HyperFrames + HTML5 Canvas), with free Google Flow pictures (Nano Banana).
4. **Checks its own work** against the real channel: motion, still frames, saturation, brightness and loudness, side by side.
5. **Writes Honest Notes:** where its video is still behind the real channel, and the lessons it saved for next time.

**Zero video credits.** Flow pictures are free, and all the animation is done in code.

## Install in Google Antigravity (Windows or Mac)

1. Open Antigravity and start a **New Conversation**.
2. Attach `viral-short.zip` in the chat and type:

   ```text
   Install this skill.
   ```

3. When it asks how to proceed, choose the recommended option: **Install it as an Antigravity skill (and adapt for Windows/Antigravity if needed)**.
4. Antigravity unpacks the skill, fixes what it needs for your system and checks which tools you already have. If something is missing, it tells you what to install.

## Make a short

Start a **New Conversation** and type:

```text
Make a short video like @channelhandle
```

- Antigravity asks for permission to run tools (choose **Yes, and always allow**).
- Then it asks four questions: length, how to pick the story, caption style, and anything that must or must not appear.
- It makes a short preview first, checks it against the real channel, and renders the full Short once you approve.

**Tip:** you can run two videos at the same time in two conversations.

Each film gets its own folder in `~/viral-shorts`. To use another folder, say so before you start.

## What you need

- **Google Antigravity** (made with the Gemini Neon High model), or **Claude Code** (paid Claude plan)
- **A Google account** for Google Flow (free pictures). You sign in yourself in the Chrome window it opens.
- Everything else (ffmpeg, yt-dlp, the speech tools, HyperFrames, Flow MCP) is installed for you or listed by the skill.

## Install in Claude Code (optional)

Paste this into Claude Code with the zip's real location:

```text
Install the viral-short skill for Claude Code from the zip I downloaded: [PATH TO viral-short.zip]. Unzip it so the folder ends up at ~/.claude/skills/viral-short, then tell me to restart Claude Code.
```

Then type `/viral-short @channelhandle`.

## Use it the right way

- Copy **how** a channel tells stories, not **their** stories. The skill always writes its own story and checks facts.
- Pick one channel style and post 2 or 3 Shorts a week for a month.
- Watch retention in YouTube Studio. If people swipe away early, fix your first second, and give that data back to the skill.

## Credits

- Flow MCP (pictures, voice and captions): https://github.com/GTAI-1/flow-mcp
- Made by **Ai Crusaders** on YouTube.
