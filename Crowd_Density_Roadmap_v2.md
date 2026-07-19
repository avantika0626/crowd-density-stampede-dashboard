 # Crowd Density & Stampede Prevention Dashboard — Updated Roadmap v2
### Now including: Predictive Trend, Redirect Suggestion, Capacity Calculator, Full Dashboard

---

## What Changed
Your project has evolved from **"detect crowd density"** into **"a decision-support dashboard that predicts, warns, and recommends action to prevent stampedes."** This is a much stronger pitch. Here's the full concept breakdown + build order.

---

## PART 1: The 4 New Concepts (ELI10)

### 1. Predictive Trend (is it getting WORSE, not just "is it bad right now")
Imagine checking your phone's battery percentage just once — you'd only know "it's at 40% right now." But if you check it twice, 10 minutes apart, and see it dropped from 50% to 40%, NOW you know the *rate* — and can predict when it'll hit 0%.

Same idea here: instead of analyzing just ONE photo, you'll analyze **two or more photos of the same place, taken at different times**, and compare the zone density numbers between them. If a zone's density jumped from 20 to 45 in five minutes, that's a much scarier signal than either number alone — it tells you danger is *building*, not just present.

**How you'll actually build this (simulated, since you don't have a live camera feed):** use 2-3 different photos of crowds that represent "before" and "after" moments (you can even take the same photo and slightly increase/simulate values for testing), run each through your model, and subtract the zone numbers to calculate change.

### 2. Redirect Suggestion (turning a number into an instruction)
You already have 9 zones (from your 3×3 grid), each with its own density number. This idea is simple: **find the zone with the HIGHEST number, and the zone with the LOWEST number**, and tell the user: "Zone 3 is dangerously packed, Zone 7 is nearly empty — redirect people toward Zone 7."

This is just comparing numbers you already have (finding max and min in a list — pure DSA, nothing new).

### 3. Safe Capacity Calculator (turning your count into a % status)
This is simple math: the event organizer tells your app "this venue is only safe for 400 people." Your model already gives you an estimated count (534, from your test!). You just do:
```
percentage_full = (estimated_count / safe_limit) * 100
```
Then if-else logic decides the message: under 80% = "Safe," 80-100% = "Near Capacity," over 100% = "OVER CAPACITY — restrict entry now."

### 4. The Dashboard (tying it all together visually)
This isn't a new concept — it's just **arranging everything you've built so far onto one clean screen**: the photo with heatmap overlay, the count, the capacity status, the trend arrow (rising/falling), and the redirect suggestion, all visible at once. Like a car dashboard showing speed, fuel, and warning lights together, instead of four separate screens.

---

## PART 2: Build Order (Most Foundational → Most Complex)

Build in THIS order — each piece is independent and testable on its own before combining them, so you always have something working.

### 🥇 Build First: Capacity Calculator
**Why first:** simplest possible logic, pure math, zero dependencies on anything else. Quick win to build momentum.
- Input: your existing `count` variable + a `safe_limit` number you set
- Output: percentage + status message (Safe / Near Capacity / Over Capacity)

### 🥈 Build Second: Redirect Suggestion
**Why second:** you already have all 9 zone density numbers from your existing loop — this just adds finding the max and min among numbers you already calculated.
- Loop through your zone results, track the highest and lowest density zone
- Output: a sentence recommending redirect direction

### 🥉 Build Third: Predictive Trend
**Why third:** needs a second test photo, so it's slightly more setup, but the actual math (subtracting two sets of numbers) is simple once zones 1 & 2 are working.
- Run your model on 2 different photos (label them "before" and "after")
- Subtract corresponding zone numbers to get "change" per zone
- Output: which zones are trending up fastest, with a warning if the rate is high

### 🏆 Build Last: The Dashboard (Streamlit)
**Why last:** this is just the visual home for everything above — build it once your 3 logic pieces are tested and working correctly on their own. Trying to build UI and logic at the same time makes debugging much harder; keep them separate until each piece works.

---

## PART 3: Updated Day-by-Day Plan

### 📅 Today (16th) — Finish Core Logic + Build the 3 New Logic Pieces
- [ ] Finish your zone risk-tier logic (from earlier conversation) if not already done
- [ ] Add Capacity Calculator logic — test it with your existing count (534)
- [ ] Add Redirect Suggestion logic — test it on your existing zone results
- [ ] Get a second test photo, run it through your model, add Trend logic comparing the two
- [ ] Keep testing all of this inside `test.py` — don't touch Streamlit yet

### 📅 Tomorrow (17th) — Build the Streamlit Dashboard
- [ ] Create `app.py`
- [ ] File upload → run model → show original photo
- [ ] Display: count, capacity status, redirect suggestion, trend info — as clear labeled sections
- [ ] Add the heatmap overlay (density map colored on top of the actual photo using OpenCV)
- [ ] Basic layout polish — this is your main working day, budget the most time here

### 📅 Day After (18th) — Test, Fix, Document
- [ ] Test with several different photo combinations (sparse, dense, edge cases)
- [ ] Fix bugs
- [ ] Write your README — make sure to clearly explain the 4-part story: Detect → Predict → Recommend → Prevent
- [ ] Prepare your pitch talking points

### 📅 Final Day (19th) — Deploy + Submit
- [ ] Deploy to Hugging Face Spaces
- [ ] Test the live deployed link yourself
- [ ] Record a backup demo video
- [ ] Submit early

---

## PART 4: Your Updated Pitch (for judges)
*"Most crowd-monitoring tools just tell you 'it's crowded right now.' Ours predicts danger before it peaks, tells you exactly where to redirect people, and tells organizers the moment they've exceeded safe capacity — turning a passive camera into an active stampede-prevention decision system."*

This is a much stronger story than "AI counts people in a photo" — you're now solving the actual problem (prevention), not just detection.
