"""Draws every card on the profile. Standard library only.

python scripts/build.py          redraw the fixed cards
python scripts/build.py live     fetch GitHub data and redraw the live cards
"""
import datetime, json, os, sys, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = json.load(open(os.path.join(ROOT, "scripts", "glyphs.json")))
USER = "hiba-vibe"

PANEL, INNER, LINE = "#0B1122", "#111A31", "#1C2744"
TEXT, SOFT, BLUE = "#EEF2FA", "#97A3BF", "#7DB0FF"
LEVELS = ["#151F39", "#27457F", "#3C6FCB", "#6BA4FF", "#C4DDFF"]

def width(s, size, f="r"):
    return sum(F[f]["g"][c][0] for c in s) * size / F[f]["upm"]

def text(x, y, s, size, f="r", fill=TEXT, anchor="start"):
    k = size / F[f]["upm"]
    x -= {"start": 0, "middle": .5, "end": 1}[anchor] * width(s, size, f)
    out, pen = [], 0
    for c in s:
        w, d = F[f]["g"][c]
        if d:
            out.append(f'<path transform="translate({pen})" d="{d}"/>')
        pen += w
    return f'<g fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({k:.5f} {-k:.5f})">{"".join(out)}</g>'

def lines(x, y, rows, size, lead, **kw):
    return "".join(text(x, y + i * lead, r, size, **kw) for i, r in enumerate(rows))

def inner(x, y, w, h):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{INNER}"/>'

def heading(s, sub):
    return f'<circle cx="35" cy="35" r="3" fill="{BLUE}"/>' + text(46, 42, s, 22, "d") + text(32, 64, sub, 14.5, fill=SOFT)

def arrow(x, y):
    return f'<path d="M{x:.1f} {y}h11m-4-4l4 4l-4 4" fill="none" stroke="{BLUE}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'

def save(name, w, h, title, body, css="", frame=True):
    """frame: True for a full panel, or the panel's outline path for one slice of it."""
    bg = (f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="8" fill="{PANEL}" stroke="{LINE}"/>' if frame is True
          else f'<path d="{frame[0]}" fill="{PANEL}"/><path d="{frame[1]}" fill="none" stroke="{LINE}"/>')
    css += "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"><title>{title}</title>'
           f'<style>{css}</style>{bg}{body}</svg>')
    open(os.path.join(ROOT, "assets", name), "w").write(svg)

def owl(awake):
    """A small snowy owl, perched, facing forward. About 36 x 50 around (0,0)."""
    s = '<linearGradient id="o" x2=".9" y2="1"><stop stop-color="#FFFFFF"/><stop offset=".55" stop-color="#E9EEF6"/><stop offset="1" stop-color="#A9B6CC"/></linearGradient>'
    s += '<path d="M-5 20L-3 28H3L5 20Z" fill="#8D9BB4"/>'
    s += '<path d="M0-25C8-25 13-20 13-13C13-10 14-7 15.5-2C18 8 12 20 0 22.5C-12 20-18 8-15.5-2C-14-7-13-10-13-13C-13-20-8-25 0-25Z" fill="url(#o)"/>'
    for m in (-1, 1):
        s += f'<g transform="scale({m} 1)"><path d="M14.6-5C19 5 15 17 6 22C9 13 10 4 14.6-5Z" fill="#C3CEDF"/><path d="M15.2 2L11.6 8M15 8L10.2 13.5M13 14L8.6 18.5" stroke="#7F8DA8" stroke-width=".9" stroke-linecap="round"/></g>'
        s += f'<ellipse cx="{m*5}" cy="-13" rx="5.6" ry="6.4" fill="#FFFFFF" stroke="#C6D0E0" stroke-width=".6"/>'
        s += (f'<circle cx="{m*4.8}" cy="-13.6" r="2.5" fill="#F2C75C"/><circle cx="{m*4.8}" cy="-13.6" r="1.5" fill="#0B1122"/>' if awake
              else f'<path d="M{m*4.8-2.4}-13.6q2.4 1.9 4.8 0" fill="none" stroke="#33405C" stroke-width="1.1" stroke-linecap="round"/>')
        s += f'<path d="M{m*3} 22v2.4M{m*5.4} 21.4v2.4" stroke="#5C6A86" stroke-width="1.4" stroke-linecap="round"/>'
    for x, y in ((-5, 0), (0, 1), (5, 0), (-3, 5), (3, 5), (-5.5, 9.5), (0, 10), (5.5, 9.5), (-2.8, 14.5), (2.8, 14.5), (-3, -21), (3, -21), (0, -22.5)):
        s += f'<path d="M{x-1.3} {y}q1.3 1 2.6 0" fill="none" stroke="#94A2BC" stroke-width=".9" stroke-linecap="round"/>'
    return s + '<path d="M-1.3-11.5H1.3L0-7.6Z" fill="#33405C"/>'

def dow(d):
    return (datetime.date.fromisoformat(d).weekday() + 1) % 7

# ---------- live cards ----------
def streaks(days):
    best = run = cur = 0
    for _, n in days:
        run = run + 1 if n else 0
        best = max(best, run)
    past = [n for _, n in days]
    if past and not past[-1]:
        past.pop()                      # today is not over yet
    for n in reversed(past):
        if not n: break
        cur += 1
    return cur, best

def hero(weeks):
    days = [d for w in weeks for d in w]
    awake = streaks(days)[0] > 0
    b = text(32, 44, "Hi, I'm Hiba Khan", 15.5, fill=SOFT)
    b += text(32, 78, "AI Web Developer | React & Node.js", 27, "d") + text(32, 110, "LLM Apps, Computer Vision & Real-time Web", 27, "d")
    b += text(32, 141, "B.Tech, BIT Mesra (Patna)", 23, "i", BLUE)
    b += text(32, 168, "Freelance full-stack developer for Intellium Infoserve. GSSoC 2026 contributor.", 15, fill=SOFT)
    top = sorted(n for _, n in days if n)
    cuts = [top[int(len(top) * q)] for q in (.25, .5, .75)] if top else [1, 2, 3]
    x0, y0, p = 32, 196, 14.66
    for i, w in enumerate(weeks[-53:]):
        for d, n in w:
            lv = 0 if not n else 1 + sum(n > c for c in cuts)
            b += f'<rect x="{x0+i*p:.1f}" y="{y0+dow(d)*p:.1f}" width="12.2" height="12.2" rx="1.6" fill="{LEVELS[lv]}"/>'
    b += f'<g class="go"><g class="step"><g transform="translate(52 246) scale(1.12)">{owl(awake)}</g></g></g>'
    css = ("@keyframes go{0%,100%{transform:translateX(0)}50%{transform:translateX(734px)}}.go{animation:go 44s linear infinite}"
           "@keyframes step{0%,100%{transform:translateY(0)}50%{transform:translateY(-2px)}}.step{animation:step 1.1s ease-in-out infinite}")
    save("hero.svg", 840, 322, "Hiba Khan, AI web developer, with her contribution graph", b, css)

def stats(weeks, repos):
    days = [d for w in weeks for d in w]
    cur, best = streaks(days)
    b = heading("On GitHub", "Public activity in the last 12 months")
    items = ((sum(n for _, n in days), "contributions"), (sum(1 for _, n in days if n), "active days"),
             (best, "best streak (days)"), (cur, "current streak (days)") if cur else (repos, "public repositories"))
    for i, (n, l) in enumerate(items):
        x = 32 + i * 197
        b += inner(x, 84, 185, 78) + text(x + 16, 119, f"{n:,}", 25, "b", BLUE) + text(x + 16, 144, l, 14.5)
    save("stats.svg", 840, 188, "GitHub activity", b)

def fetch():
    q = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}
      repositories(ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount}}}"""
    r = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q, "variables": {"u": USER}}).encode(),
                               {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "Content-Type": "application/json"})
    data = json.load(urllib.request.urlopen(r, timeout=30))
    if data.get("errors"): raise SystemExit(data["errors"])
    u = data["data"]["user"]
    w = u["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [[(d["date"], d["contributionCount"]) for d in x["contributionDays"]] for x in w], u["repositories"]["totalCount"]

def first_run():
    """Real public data read from github.com on 19 Dec 2026, used until the first live update."""
    got = {"01-22": 1, "01-23": 1, "01-24": 2, "01-27": 5, "01-28": 4, "03-20": 9, "04-07": 2, "04-08": 7,
           "08-12": 4, "08-14": 1, "08-15": 2, "08-16": 1, "09-29": 2, "09-30": 5}
    end = datetime.date(2026, 12, 19); start = end - datetime.timedelta(days=dow(str(end)) + 52 * 7)
    d = [str(start + datetime.timedelta(i)) for i in range((end - start).days + 1)]
    d = [(x, got.get(x[5:], 0) if x[:4] == "2026" else 0) for x in d]
    w = [d[i:i+7] for i in range(0, len(d), 7)]
    hero(w); stats(w, 12)

# ---------- fixed cards ----------
IMPACT = (("6", "CRM modules built", "Intellium Infoserve"), ("2", "work experiences", "Opvia, Intellium"),
          ("GSSoC", "open source contributor", "2026"), ("SIH", "first level qualified", "Smart India Hackathon"))

def impact():
    W, n, one = 214, len(IMPACT), ""
    for i, (big, l1, l2) in enumerate(IMPACT * 2):
        x = 32 + i * W
        one += inner(x, 84, W - 12, 96) + text(x + 16, 118, big, 25, "b", BLUE) + text(x + 16, 142, l1, 14.5) + text(x + 16, 163, l2, 14.5, fill=SOFT)
    b = heading("Impact", "From my work and open source")
    b += f'<clipPath id="k"><rect x="32" y="80" width="776" height="104"/></clipPath><g clip-path="url(#k)"><g class="run">{one}</g></g>'
    b += (f'<linearGradient id="g"><stop stop-color="{PANEL}"/><stop offset="1" stop-color="{PANEL}" stop-opacity="0"/></linearGradient>'
          f'<rect x="31" y="80" width="26" height="104" fill="url(#g)"/><rect x="31" y="80" width="26" height="104" fill="url(#g)" transform="rotate(180 420 132)"/>')
    save("impact.svg", 840, 206, "Impact: " + "; ".join(" ".join(i) for i in IMPACT), b, f"@keyframes run{{to{{transform:translateX(-{W*n}px)}}}}.run{{animation:run 30s linear infinite}}")

def journey():
    b = heading("Experience", "How I got here, and what comes next")
    b += inner(32, 84, 776, 92)
    c = "and I keep going until someone can "
    b += '<clipPath id="t1"><rect class="t1" x="40" y="88" width="700" height="40"/></clipPath><clipPath id="t2"><rect class="t2" x="40" y="128" width="700" height="40"/></clipPath>'
    b += f'<g clip-path="url(#t1)">{text(54, 122, "I learn a thing by building it,", 24, "i")}</g><g clip-path="url(#t2)">{text(54, 154, c, 24, "i")}{text(54+width(c, 24, "i"), 154, "use it.", 24, "i", BLUE)}</g>'
    stops = (("2023", "B.Tech begins", ["Electrical & Electronics", "at BIT Mesra, Patna"]), ("2025", "Opvia", ["Web dev intern. React,", "GSAP and WordPress"]),
             ("2026", "Intellium", ["Freelance. Built and", "deployed a full-stack CRM"]), ("2027", "Graduation", ["Looking for AI and", "frontend developer roles"]))
    for i, (yr, h, rows) in enumerate(stops):
        x = 32 + i * 197
        if i: b += f'<circle cx="{x-8.5}" cy="246" r="1.2" fill="{BLUE}"/><circle cx="{x-3.5}" cy="246" r="1.2" fill="{BLUE}"/>'
        b += inner(x, 190, 185, 112) + f'<rect class="on" style="animation-delay:{i*2.5}s" x="{x+.5}" y="190.5" width="184" height="111" rx="6" fill="none" stroke="{BLUE}" stroke-width="1.6"/>'
        b += text(x + 14, 216, yr, 14.5, "b", BLUE) + text(x + 14, 242, h, 19, "d") + lines(x + 14, 265, rows, 13.6, 19, fill=SOFT)
    css = ("@keyframes on{0%,23%{opacity:1}26%,97%{opacity:0}100%{opacity:1}}.on{opacity:0;animation:on 10s infinite}"
           "@keyframes ty{0%{transform:scaleX(0)}100%{transform:scaleX(1)}}.t1,.t2{transform-box:fill-box;transform-origin:left}.t1{animation:ty 2.4s linear both}.t2{animation:ty 2.8s linear 1.4s both}")
    save("experience.svg", 840, 328, "2023 B.Tech at BIT Mesra, 2025 Opvia, 2026 Intellium, 2027 graduation", b, css)

def work():
    # One panel cut into slices, so each project can have its own link.
    save("work-top.svg", 840, 78, "Selected work", heading("Selected work", "Cards with an arrow open the project"),
         frame=("M.5 78V8.5a8 8 0 0 1 8-8H831.5a8 8 0 0 1 8 8V78Z", "M.5 78V8.5a8 8 0 0 1 8-8H831.5a8 8 0 0 1 8 8V78"))
    items = (("crm", "Intellium CRM", "Client work", ["Leads, quotations, AMC and service tickets", "for a working IT business. Code is private."], "React, Supabase, PostgreSQL", None),
             ("chatbot", "AI Chatbot", "LLM app", ["Real-time chat over WebSockets that keeps", "the context of the conversation."], "Node.js, WebSockets, AI API", "Code"),
             ("soundgo", "Soundgo", "Computer vision", ["Play chords with hand gestures. The webcam", "tracks your hands, the browser makes sound."], "MediaPipe, Tone.js, Canvas 2D", "Live demo"),
             ("skillpath", "SkillPath", "LLM app", ["Type a learning goal and Gemini turns it", "into a step-by-step roadmap."], "React, Gemini API", "Code"))
    for i, (name, title, tag, rows, tech, cta) in enumerate(items):
        left, last = i % 2 == 0, i > 1
        h, x = 168 if last else 156, 32 if left else 6
        b = inner(x, 6, 382, 140) + text(x + 18, 38, title, 19.5, "d")
        tw = width(tag, 12.5, "b") + 14
        b += f'<rect x="{x+18}" y="49" width="{tw:.0f}" height="19" rx="4" fill="#1A2B52"/>' + text(x + 25, 63, tag, 12.5, "b", BLUE)
        b += lines(x + 18, 90, rows, 14.5, 19.5, fill=SOFT) + text(x + 18, 133, tech, 13.6, "b")
        if cta:
            b += text(x + 345, 37, cta, 13.6, "b", BLUE, "end") + arrow(x + 352, 32.5)
        fill = f"M{.5 if left else 0} 0H{420 if left else 419.5}V{h}H{.5 if left else 0}Z"
        if not last: f = (fill, "M.5 0V156" if left else "M419.5 0V156")
        elif left: f = ("M.5 0V159.5a8 8 0 0 0 8 8H420V0Z", "M.5 0V159.5a8 8 0 0 0 8 8H420")
        else: f = ("M419.5 0V159.5a8 8 0 0 1-8 8H0V0Z", "M419.5 0V159.5a8 8 0 0 1-8 8H0")
        save(f"work-{name}.svg", 420, h, title, b, frame=f)

def stack():
    b = heading("Tech stack", "What I use most")
    rows = (("Frontend", "JavaScript, React, HTML5, CSS3, GSAP, Canvas 2D"), ("Backend", "Node.js, REST APIs, WebSockets, PostgreSQL, Supabase"),
            ("AI", "OpenAI API, LLM integration, MediaPipe, Tone.js"), ("Tools", "Git, GitHub, VS Code, Vercel, WordPress, Java, SQL"))
    for j, (n, v) in enumerate(rows):
        y = 104 + j * 32
        if j: b += f'<path d="M32 {y-21}H808" stroke="{LINE}"/>'
        b += text(32, y, n, 15, "b", BLUE) + text(150, y, v, 15.5)
    save("stack.svg", 840, 224, "Tech stack: " + "; ".join(v for _, v in rows), b)

def connect():
    b = text(32, 43, "Open to AI and frontend roles", 20, "d") + text(784, 42, "Message me on LinkedIn", 15, "b", BLUE, "end") + arrow(793, 37)
    save("connect.svg", 840, 68, "Message me on LinkedIn", b)

if __name__ == "__main__":
    if sys.argv[1:] == ["live"]:
        w, n = fetch(); hero(w); stats(w, n)
    else:
        impact(); journey(); work(); stack(); connect(); first_run()
