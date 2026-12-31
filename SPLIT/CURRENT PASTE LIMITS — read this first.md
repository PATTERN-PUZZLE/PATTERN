# CURRENT PASTE LIMITS — read this first

Updated 2026-12-30. Where older files in this project disagree, use this one.
Replace numbers here when they change. Do not add old ones underneath.

| App | Limit | Counts | Measured | Status |
|---|---|---|---|---|
| DeepSeek | about 32,768 (estimate) | tokens, NOT characters | 2026-12-30 | see the proof below; use f46 or newer, which sizes parts by content |
| Claude app | 4,095 | bytes | 2026-07-25 | not rechecked since; longer pastes become an attachment |
| Kimi mobile | 4,008 | characters | 2026-08-01 | one result; unit not tested |
| Grok | roughly 800 KB to 1 MB | file size | not measured | owner's rough figure from use; big enough that splitting is rarely needed |
| Perplexity (not in use) | 40,130 | characters | 2026-05-27 | kept for reference, see notes below |

## DeepSeek notes
- Over the limit it says "content is too long". It no longer says by how much.
- There is no single character number. It depends on what is in the text.
- Proof, all plain ASCII, same day:
  - numbered lines: 140,766 worked, 140,767 failed
  - ordinary words: 152,998 worked, 153,000 failed. 152,999 failed once and
    worked once: same size, reshuffled sentences.
  - this was predicted before testing (f45 estimate: about 151,500), so the
    estimate was about 1% low, on the careful side, for ordinary writing
  - ordinary words with about 2,100 lines: 150,000 worked
  - random jumble: 100,000 failed, about 210 lines. The 150,000 many-lines
    test worked after it, so the limit had not dropped.
  - so it is not characters, bytes, lines or words
  - emoji-heavy text (about 40% emoji): 60,544 worked, 60,545 failed (twice)
- One emoji costs about 2.4 tokens. Worked out from that emoji result, assuming
  the limit is 32,768.
- 32,768 is an estimate from a rough token count. DeepSeek has not published it.
- Rough guide per part on Low: ordinary writing 125,000; this project's notes
  with code and links about 85,000; emoji-heavy test text about 54,000.
- One early 135,880 paste failed, but a generated 135,880 test later worked.
  Likely cause: that text used more tokens.

## Perplexity notes (kept in case it is needed again)
- Paste limit 40,130 characters, measured 2026-05-27. Not rechecked since.
- It could not open links at all, so paste was the only way in.
- It dodged the first two limit tests. A fresh chat and a short, direct
  question worked.
- Taken out of the app's buttons in f46. To use it: Custom, 40130, Set.
  f45 and earlier still have the button.

## Still to test
1. A real file split by f46 on Low (part 1 of STANDARDS, fresh chat).
2. 140,766 numbered again on another day, to see if the limit moves.
   The "50% emoji" setting in f41 and earlier put in only about 2% emoji,
   so those results say little about emoji.

## If a limit changes again
1. Use the Test tab in f42CLAUDE.html or newer, Numbered text, fresh chat each time.
2. Try round numbers first (100,000, 120,000, 140,000), then halve the gap
   between the biggest that worked and the smallest that failed.
3. Stop when the gap is about 1,000. Then test a real file.

There is no line-count limit. Dropped in July 2026, and tested again 2026-12-30.








🟩🟩🟩🟩🟩🟩
# FRAGMENTOR HANDOFF: paste this into a new chat
Updated 2026-12-30

**What it is:** one HTML page that splits big text into parts that fit an AI chat's paste limit. Used on a phone. Current version: f48CLAUDE.html.

**How I use it:** pick the app, paste, part 1 copies itself, send it, come back, tap the big button for the next part. Then tap New for the next file.

## Limits
| App | Limit | Status |
|---|---|---|
| DeepSeek | about 32,768 TOKENS (estimate), not characters | tested 2026-12-30 |
| Claude | 4,095 bytes, then it becomes an attachment | July 2026, recheck |
| Kimi | 4,008 characters | one test, Aug 2026 |
| Grok | roughly 800 KB to 1 MB | my estimate from use |
| Perplexity | 40,130 characters | May 2026, not used now |

## DeepSeek: what we proved
Biggest that worked / smallest that failed, in characters:
- numbered lines: 140,766 / 140,767
- ordinary words: about 153,000
- emoji-heavy text: 60,544 / 60,545
- random jumble: 100,000 failed, while 150,000 of words worked

So it is not characters, bytes, lines or words. It fits tokens. DeepSeek publishes no number.
Real file: an 825,039-character file on Max made 6 parts. The two biggest, 140,766 each, were accepted.
Over the limit it says "content is too long".

## How the app sizes DeepSeek parts
Each part stops at the character cap or the token estimate, whichever comes first.
- Low: 125,100 characters, 90% of the token estimate. Safest.
- Max: 140,766 characters, 100% of it. Fewer parts.

## Rules for whoever helps next
1. Patch the newest version. Do not rebuild it.
2. Keep: the "no text lost" check, the red error bar, whole emoji, saved settings.
3. No animations. Few buttons. Fast on a phone.
4. No line-count limit. Tested twice, wrong twice.
5. Never ask an AI its own limit, and don't trust numbers online. Test it.
6. Say what should happen BEFORE a test, so it can prove you wrong.

## If a limit changes
Test tab, Numbered, fresh chat each time. Halve the gap between the biggest pass and smallest fail. Then try a real file.

## Still open
- Recheck Claude at 4,095 and 4,096.
- Does Kimi count bytes, characters or tokens?
- Older files in the project hold old numbers. claude/CURRENT-LIMITS.md wins.

**Yes, there are five things I'd keep:**

1. **Always check the end arrived.** In May, DeepSeek read only about 25% of STANDARDS from a link, stopped mid-word and said nothing. Your ♦️ codes came out of that. It's still the best habit you've got: ask for the last line.
2. **Label the parts.** Your notes say DeepSeek needs "part 2 of 6", but Claude doesn't. f49 sends parts with no label, so DeepSeek may start answering after part 1. For now, type this with the first one: *"Part 1 of 6. Just say OK until you have them all."*
3. **Break in sensible places.** Your very first plan was to split between ideas, not mid-sentence. f49 cuts wherever the limit lands. Stopping at the last heading or paragraph would make each part easier to follow, and usually costs only a little space.
4. **Links instead of pastes.** In May, DeepSeek read about 65,000 characters from a raw link and 75,000 from a GitHub #readme. Gists only work from `gist.githubusercontent.com`, because the `gist.github.com` raw link gives code instead of your text. Links can also serve an old copy. These numbers are seven months old, so retest before relying on them.
5. **The domino problem.** Changing part 1 shifts every part after it. You described it better than anyone, and it's still unsolved. It only matters if you still upload split files.

**One never tested:** how long a reply DeepSeek can write before it cuts off. That matters if you ask it to rewrite whole files.

**Leave these buried:** 12,825, 29,000, 163,840, the line-count theory, and "always halve the limit". Low already keeps about 10% spare, and halving would double your pastes.

**If I built one more version, it'd be 2 and 3:** a small **Label parts** switch, and breaks at paragraphs. Both help every time you send a big file, and neither adds clutter.

Want me to build those into f50, or leave it alone now it works?

😄🦦🧩4️⃣7️⃣2️⃣·✴️Claude

🟪🟪🟪🟪🟪🟪 MANUAL INFO:
# 🎳 FRAGMENTOR MANUAL

For version f49 · Written 2026-12-30

**What it does:** AI chats refuse long pastes, or turn them into attachments. Fragmentor cuts your text into parts that fit, checks nothing is lost, and copies them one at a time.

**What you need:** the f49CLAUDE.html file and a phone browser such as Chrome. There is nothing to install.

---

## 1. QUICK START

1. Open the page.
2. Tap your app: **DeepSeek**, **Claude**, **Kimi** or **Custom**.
3. Tap **📥 Paste**. It splits the text and copies part 1 for you.
4. Go to the chat, paste, send.
5. Come back and tap the big orange button. Part 2 is copied.
6. Repeat until it says **All copied**.
7. Tap **🔄 New** before the next file.

---

## 2. WHICH APP, WHICH SETTING

| Sending to | Do this | Why |
|---|---|---|
| **DeepSeek**, normal use | DeepSeek, 🟢 Low | Safest. Keeps about 10% spare |
| **DeepSeek**, to save a paste | DeepSeek, 🔥 Max | Bigger parts, no spare room |
| **Claude**, text in the message | Claude, 4,095 | The most that stays as text |
| **Claude**, big file | Attach the file | No need to split |
| **Kimi** | Kimi, 4,008 | From one old test |
| **Grok** | Paste it whole | Takes roughly 800 KB to 1 MB, by use |
| **Anything else** | ✎ Custom, type a size, Set | You choose |

**Low or Max?** Start with Low. Use Max if it saves you a part. If DeepSeek ever says "content is too long", go back to Low.

---

## 3. THE SCREEN

### Top row
- **🎳 Split:** the main page.
- **🧪 Test:** finds an app's limit.
- **🔬 Prove:** four tests that show what DeepSeek counts.
- **🔄 New:** wipes the text, the parts and the saved copy. It does not ask first. Your app and sizes stay.

### App row
Pink is the app you picked. Custom has its own colour.

### Size box
- **The number:** the most that goes in one part.
- **Small text:** what is being counted, and when it was tested.
- **Set:** saves the number you typed, for that app only. Allowed: 100 to 5,000,000.
- **↺:** back to the original number. It only shows if you changed it.
- **⚠️ above Max:** too big for most real files. Tap Low.

### Under the paste box
- **How many characters and parts**, and the biggest part.
- **sizes:** every part's size, if there are 12 or fewer.
- **✂️ Parts made smaller:** normal. Your text has symbols, emoji, numbers or code, which fill DeepSeek up faster.
- **✅ checked, no text lost:** the parts join back into your exact text.
- **❌ CHECK FAILED:** do not use these parts. Tap New and paste again.

### Part buttons
| Colour | Meaning |
|---|---|
| Orange | Next to copy |
| Pink ring | On your clipboard now |
| Green | Already copied |
| Plain | Not copied yet |

Tap any number to copy that part, in any order. About 30 fit on screen. If there are more, the list moves by itself.

---

## 4. SENDING A BIG FILE WELL

**Tell the AI there is more coming.** The parts have no labels, so it may answer after part 1. Type this with the first one:

> Part 1 of 6. Just say OK until you have them all.

Then "Part 2 of 6" and so on. With the last one:

> Part 6 of 6. That is everything. Now please...

**Check it really arrived.** After the last part, ask:

> What is the exact last line I sent you?

Compare it with the end of your file. AI chats can drop text without telling you.

**On Claude,** paste the part first and type your question after it. Claude seems to check the size only when you paste.

**Changing a file later:** if you add text near the start, every part after it shifts. Split the whole file again.

---

## 5. THE LIMITS

| App | Limit | What it counts | How sure |
|---|---|---|---|
| **DeepSeek** | about 32,768 | tokens | Tested 2026-12-30. The number is an estimate |
| **Claude** | 4,095 exactly | bytes, per paste | Proven 2026-12-30 |
| **Kimi** | 4,008 | not known | One test, August 2026 |
| **Grok** | roughly 800 KB to 1 MB | not known | From use, not tested |
| **Perplexity** | 40,130 | characters | May 2026. No button now, use Custom |

**Over the limit:** DeepSeek refuses with "content is too long". Claude turns the paste into an attachment, which it can still read.

### Characters, bytes and tokens
- **Character:** one letter, number or space.
- **Byte:** how computers store text. A plain letter is 1 byte. A long dash is 3. Most emoji are 4.
- **Token:** the pieces an AI reads in. A common word is about 1. An emoji is about 2.4 on DeepSeek, by our estimate.

That is why one fixed number never worked for every file.

### Biggest that worked on DeepSeek
| Text | Characters |
|---|---|
| Ordinary words | about 153,000 |
| Numbered lines | 140,766 |
| Emoji-heavy | 60,544 |
| Random letters and numbers | under 100,000 |

**You do not have to work this out.** The DeepSeek button does it for you. **Custom does not.** It only counts characters.

---

## 6. PROBLEMS AND FIXES

| Problem | Fix |
|---|---|
| "Content is too long" on DeepSeek | Tap 🟢 Low. Still too long? Set 100,000 |
| "Limit reached" or "server busy" | That is your daily quota or a busy server, not the size. Wait |
| Claude made an attachment | Check you are on **Claude**, not Custom. Or set 4,000 there |
| Paste button does nothing | Long-press the box and choose Paste |
| "Copy was blocked" | Tap again. If it keeps happening, open the page in Chrome |
| Big button ignores a tap | It waits about half a second so a double tap cannot skip a part |
| Old text is there when I open it | It saved your last file in case the page reloaded. Tap New |
| New text joined onto the old text | Tap New first, or use the 📥 Paste button, which replaces it |
| "This browser won't remember settings" | It still works, but forgets when closed. Try Chrome |
| Red bar at the top | Something broke. Copy the message and send it to a helper |
| I lost my place | Look for the pink ring: that is the last part you copied |

---

## 7. WHEN A LIMIT CHANGES

You will know because parts that used to work get refused.

1. Open **🧪 Test**, pick the app, choose **🔢 Numbered**.
2. Type a size and tap **Make test & copy**.
3. Paste it into a **fresh** chat.
4. Tap **✅ It worked** or **❌ Too big**.
5. Try the size it suggests, or halve the gap yourself.
6. Stop when the gap is about 1,000 on DeepSeek. On Claude you can find the exact byte.
7. Tap **Use** to make it your new number.
8. **Test a real file last.** Test text is not the same as your files.

**What counts as a pass?**
- **DeepSeek:** it accepts the paste. To check it read everything, paste its reply into the reply box. The test hides 8 codes from start to end and looks for them.
- **Claude:** it stays as text. No need to send it.

**The three kinds of text:**
- **🔢 Numbered:** start here. One character is one byte.
- **📖 Words:** shows how much normal writing fits. Do not use this number as your setting.
- **🎳 Emoji:** shows what happens with heavy emoji.

**Good habits**
- Say what you expect before each test. Then it can prove you wrong.
- Write down passes and fails.
- If a result looks odd, run it twice.
- Never ask an AI what its limit is. They guess.
- Do not trust numbers online. We found 5,000, 20,000 and 40,000, and none were measured to the edge.

---

## 8. GOOD TO KNOW

- **Private:** the page has no server and does not upload your text. It only goes where you paste it.
- **Saved on your phone:** your settings and your last file stay in the browser. **New** wipes the file, not the settings.
- **Very big files:** past about 2.5 million characters it still splits, but may not bring the file back after a reload.
- **Works offline** if you keep the file on your phone.
- **Emoji are never cut in half.** Words and sentences can be, because it fills each part right up.

---

## 9. FOR WHOEVER HELPS NEXT

Give them **HANDOFF.md**. The short version:

1. Patch the newest version. Do not rebuild it.
2. All limits are in the CONFIG block at the top of the script.
3. Keep the "no text lost" check, the red error bar, whole emoji and saved settings.
4. No animations. Few buttons. Fast on a phone.
5. There is no line-count limit. That idea was wrong twice.
6. If files disagree, **CURRENT-LIMITS.md** wins.

**Ideas not built yet:** part labels with a switch, breaks at paragraphs, and a way to update a file without shifting every part.

---

## 10. ONE-LINE VERSION

**Pick the app, paste, tap orange until it's all green, then New.**