# import json
# import os
# import requests

# TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
# TELEGRAM_CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
# STATE_FILE = "seen_jobs.json"
# HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; PersonalJobMonitor/1.0)"}

# # --- FILTERS (case-insensitive substrings) ---
# ROLE_KEYWORDS = [
#     "software engineer", "backend", "python", "django",
#     "ai engineer", "llm", "rag", "data analyst", "data engineer", "databricks",
# ]
# LOCATION_KEYWORDS = ["bengaluru", "bangalore", "india", "hyderabad", "pune", "remote"]

# # --- VERIFIED COMPANY CONFIGS ---
# GREENHOUSE = [
#     "stripe",
#     "anthropic",
#     "databricks",
#     "mongodb",
#     "twilio",
#     "razorpaysoftwareprivatelimited",  # Razorpay
# ]

# LEVER = [
#     "cred",
#     "meesho",
# ]

# ASHBY = [
#     "openai",
# ]

# SMARTRECRUITERS = [
#     "SWIGGY",
#     "Freshworks",
# ]

# # Workday format: (Display Name, host, tenant, site_name)
# WORKDAY = [
#     ("NVIDIA", "nvidia.wd5.myworkdayjobs.com", "nvidia", "NVIDIAExternalCareerSite"),
#     ("Salesforce", "salesforce.wd12.myworkdayjobs.com", "salesforce", "External_Career_Site"),
#     ("Mastercard", "mastercard.wd1.myworkdayjobs.com", "mastercard", "CorporateCareers"),
#     ("Workday", "workday.wd5.myworkdayjobs.com", "workday", "Workday"),
#     ("Walmart", "walmart.wd504.myworkdayjobs.com", "walmart", "WalmartExternal"),
#     ("Intel", "intel.wd1.myworkdayjobs.com", "intel", "External"),
# ]


# def matches_filters(title: str, location: str) -> bool:
#     t, loc = title.lower(), location.lower()
#     role_ok = not ROLE_KEYWORDS or any(k in t for k in ROLE_KEYWORDS)
#     loc_ok = not LOCATION_KEYWORDS or any(k in loc for k in LOCATION_KEYWORDS)
#     return role_ok and loc_ok


# def fetch_greenhouse(slug: str) -> list[dict]:
#     r = requests.get(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs", headers=HEADERS, timeout=15)
#     r.raise_for_status()
#     return [{
#         "id": f"gh:{slug}:{j['id']}",
#         "company": "Razorpay" if "razorpay" in slug else slug.capitalize(),
#         "title": j.get("title", ""),
#         "location": (j.get("location") or {}).get("name", "Unknown"),
#         "url": j.get("absolute_url", ""),
#     } for j in r.json().get("jobs", [])]


# def fetch_lever(slug: str) -> list[dict]:
#     r = requests.get(f"https://api.lever.co/v0/postings/{slug}?mode=json", headers=HEADERS, timeout=15)
#     r.raise_for_status()
#     return [{
#         "id": f"lv:{slug}:{j['id']}",
#         "company": slug.upper() if slug == "cred" else slug.capitalize(),
#         "title": j.get("text", ""),
#         "location": (j.get("categories") or {}).get("location", "Unknown"),
#         "url": j.get("hostedUrl", ""),
#     } for j in r.json()]


# def fetch_ashby(slug: str) -> list[dict]:
#     r = requests.get(f"https://api.ashbyhq.com/posting-api/job-board/{slug}", headers=HEADERS, timeout=15)
#     r.raise_for_status()
#     return [{
#         "id": f"as:{slug}:{j['id']}",
#         "company": slug.capitalize(),
#         "title": j.get("title", ""),
#         "location": j.get("location", "Unknown"),
#         "url": j.get("jobUrl", ""),
#     } for j in r.json().get("jobs", []) if j.get("isListed") is not False]


# def fetch_smartrecruiters(slug: str) -> list[dict]:
#     r = requests.get(f"https://api.smartrecruiters.com/v1/companies/{slug}/postings?limit=50", headers=HEADERS, timeout=15)
#     r.raise_for_status()
#     jobs = []
#     for j in r.json().get("content", []):
#         loc = j.get("location") or {}
#         loc_str = ", ".join(p for p in [loc.get("city"), loc.get("country")] if p) or "Unknown"
#         jobs.append({
#             "id": f"sr:{slug}:{j['id']}",
#             "company": slug.capitalize(),
#             "title": j.get("name", ""),
#             "location": loc_str,
#             "url": f"https://jobs.smartrecruiters.com/{slug}/{j['id']}",
#         })
#     return jobs


# def fetch_workday(name: str, host: str, tenant: str, site: str) -> list[dict]:
#     url = f"https://{host}/wday/cxs/{tenant}/{site}/jobs"
#     payload = {"appliedFacets": {}, "limit": 20, "offset": 0, "searchText": ""}
#     r = requests.post(url, json=payload, headers={**HEADERS, "Content-Type": "application/json"}, timeout=20)
#     r.raise_for_status()
#     jobs = []
#     for j in r.json().get("jobPostings", []):
#         path = j.get("externalPath", "")
#         jobs.append({
#             "id": f"wd:{tenant}:{path}",
#             "company": name,
#             "title": j.get("title", ""),
#             "location": j.get("locationsText", "Unknown"),
#             "url": f"https://{host}/{site}{path}",
#         })
#     return jobs


# def send_telegram(text: str) -> None:
#     url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
#     requests.post(url, json={
#         "chat_id": TELEGRAM_CHAT_ID,
#         "text": text,
#         "parse_mode": "HTML",
#         "disable_web_page_preview": True,
#     }, timeout=15).raise_for_status()


# def main():
#     first_run = not os.path.exists(STATE_FILE)
#     seen = set() if first_run else set(json.load(open(STATE_FILE, encoding="utf-8")))

#     sources = (
#         [(fetch_greenhouse, (s,), f"gh/{s}") for s in GREENHOUSE]
#         + [(fetch_lever, (s,), f"lv/{s}") for s in LEVER]
#         + [(fetch_ashby, (s,), f"as/{s}") for s in ASHBY]
#         + [(fetch_smartrecruiters, (s,), f"sr/{s}") for s in SMARTRECRUITERS]
#         + [(fetch_workday, cfg, f"wd/{cfg[0]}") for cfg in WORKDAY]
#     )

#     new_matches = []
#     for fn, args, label in sources:
#         try:
#             for job in fn(*args):
#                 if job["id"] in seen:
#                     continue
#                 seen.add(job["id"])
#                 if matches_filters(job["title"], job["location"]):
#                     new_matches.append(job)
#         except Exception as e:
#             print(f"Error fetching {label}: {e}")

#     with open(STATE_FILE, "w", encoding="utf-8") as f:
#         json.dump(sorted(seen), f, indent=2)

#     if first_run:
#         send_telegram(f"Job monitor initialized. Tracking {len(seen)} existing roles across {len(sources)} companies.")
#         return

#     for job in new_matches:
#         send_telegram(
#             f"<b>{job['company']}</b>\n"
#             f"{job['title']}\n"
#             f"Location: {job['location']}\n"
#             f"<a href=\"{job['url']}\">Apply here</a>"
#         )
#     print(f"Done. Sent {len(new_matches)} new alerts.")


# if __name__ == "__main__":
#     main()

import html
import json
import os
import re
import time

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
STATE_FILE = "seen_jobs.json"
MAX_ALERTS_PER_RUN = 25  # leftovers are sent on the next run (avoids Telegram rate limits)

# ---------- HTTP session with retries ----------
session = requests.Session()
session.headers.update({"User-Agent": "Mozilla/5.0 (compatible; PersonalJobMonitor/1.0)"})
_retry = Retry(total=3, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504],
               allowed_methods=frozenset(["GET", "POST"]))
session.mount("https://", HTTPAdapter(max_retries=_retry))

# ---------- FILTERS (regex, word-boundary aware) ----------
ROLE_REGEX = re.compile(
    r"software\s+(engineer|developer|development\s+engineer)|\bsde\b|\bswe\b|"
    r"back-?end|\bpython\b|\bdjango\b|"
    r"\b(ai|ml|genai|llm)\b|machine\s+learning|generative\s+ai|agentic|\brag\b|"
    r"data\s+(analyst|engineer|scientist)|\bdatabricks\b|member\s+of\s+technical\s+staff",
    re.I,
)
EXCLUDE_REGEX = re.compile(
    r"\b(sales|account\s+executive|marketing|recruit\w*|counsel|legal|payroll|"
    r"customer\s+success|solutions?\s+(architect|consultant))\b",
    re.I,
)
# NOTE: "remote" is intentionally NOT here: it matches "Remote - US", "Remote - Germany", etc.
# Roles like "Remote - India" are still caught by "india".
LOCATION_REGEX = re.compile(
    r"\b(india|bengaluru|bangalore|hyderabad|pune|gurugram|gurgaon|chennai|noida|mumbai|delhi)\b",
    re.I,
)
MULTI_LOCATION = re.compile(r"^\d+\s+locations?$", re.I)  # Workday shows "3 Locations"

# ---------- COMPANY CONFIGS (slug -> display name) ----------
GREENHOUSE = {
    "stripe": "Stripe",
    "anthropic": "Anthropic",
    "databricks": "Databricks",
    "mongodb": "MongoDB",
    "twilio": "Twilio",
    "razorpaysoftwareprivatelimited": "Razorpay",
}
LEVER = {"cred": "CRED", "meesho": "Meesho"}
ASHBY = {"openai": "OpenAI"}
SMARTRECRUITERS = {"SWIGGY": "Swiggy", "Freshworks": "Freshworks"}
# (Display Name, host, tenant, site_name)
WORKDAY = [
    ("NVIDIA", "nvidia.wd5.myworkdayjobs.com", "nvidia", "NVIDIAExternalCareerSite"),
    ("Salesforce", "salesforce.wd12.myworkdayjobs.com", "salesforce", "External_Career_Site"),
    ("Mastercard", "mastercard.wd1.myworkdayjobs.com", "mastercard", "CorporateCareers"),
    ("Workday", "workday.wd5.myworkdayjobs.com", "workday", "Workday"),
    # ("Walmart", "walmart.wd5.myworkdayjobs.com", "walmart", "WalmartExternal"),  # verify host
    ("Walmart", "walmart.wd504.myworkdayjobs.com", "walmart", "WalmartExternal"),
    ("Intel", "intel.wd1.myworkdayjobs.com", "intel", "External"),
]


def matches_filters(job: dict) -> bool:
    title, loc = job["title"], job["location"]
    if EXCLUDE_REGEX.search(title) or not ROLE_REGEX.search(title):
        return False
    if LOCATION_REGEX.search(loc):
        return True
    # Workday hides the real locations behind "N Locations"; searchText=India already narrowed it
    return job["id"].startswith("wd:") and bool(MULTI_LOCATION.match(loc.strip()))


# ---------- FETCHERS ----------
def fetch_greenhouse(slug, name):
    r = session.get(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs", timeout=20)
    r.raise_for_status()
    return [{
        "id": f"gh:{slug}:{j['id']}",
        "company": name,
        "title": j.get("title") or "",
        "location": (j.get("location") or {}).get("name") or "Unknown",
        "url": j.get("absolute_url") or "",
    } for j in r.json().get("jobs", [])]


def fetch_lever(slug, name):
    r = session.get(f"https://api.lever.co/v0/postings/{slug}?mode=json", timeout=20)
    r.raise_for_status()
    out = []
    for j in r.json():
        cats = j.get("categories") or {}
        locs = cats.get("allLocations") or [cats.get("location")]
        out.append({
            "id": f"lv:{slug}:{j['id']}",
            "company": name,
            "title": j.get("text") or "",
            "location": ", ".join(l for l in locs if l) or "Unknown",
            "url": j.get("hostedUrl") or "",
        })
    return out


def fetch_ashby(slug, name):
    r = session.get(f"https://api.ashbyhq.com/posting-api/job-board/{slug}", timeout=20)
    r.raise_for_status()
    out = []
    for j in r.json().get("jobs", []):
        if j.get("isListed") is False:
            continue
        locs = [j.get("location")] + [s.get("location") for s in (j.get("secondaryLocations") or [])]
        out.append({
            "id": f"as:{slug}:{j['id']}",
            "company": name,
            "title": j.get("title") or "",
            "location": ", ".join(l for l in locs if l) or "Unknown",
            "url": j.get("jobUrl") or "",
        })
    return out


def fetch_smartrecruiters(slug, name):
    out, offset = [], 0
    while offset < 500:
        r = session.get(
            f"https://api.smartrecruiters.com/v1/companies/{slug}/postings",
            params={"limit": 100, "offset": offset, "country": "in"}, timeout=20)
        r.raise_for_status()
        data = r.json()
        content = data.get("content", [])
        for j in content:
            loc = j.get("location") or {}
            loc_str = ", ".join(p for p in [loc.get("city"), loc.get("country")] if p) or "Unknown"
            out.append({
                "id": f"sr:{slug}:{j['id']}",
                "company": name,
                "title": j.get("name") or "",
                "location": loc_str,
                "url": f"https://jobs.smartrecruiters.com/{slug}/{j['id']}",
            })
        offset += 100
        if not content or offset >= data.get("totalFound", 0):
            break
    return out


def fetch_workday(name, host, tenant, site):
    url = f"https://{host}/wday/cxs/{tenant}/{site}/jobs"
    out = []
    for offset in (0, 20, 40):  # Workday caps page size at 20
        r = session.post(url, json={"appliedFacets": {}, "limit": 20, "offset": offset,
                                    "searchText": "India"}, timeout=25)
        r.raise_for_status()
        postings = r.json().get("jobPostings", [])
        if not postings:
            break
        for j in postings:
            path = j.get("externalPath") or ""
            out.append({
                "id": f"wd:{tenant}:{path}",
                "company": name,
                "title": j.get("title") or "",
                "location": j.get("locationsText") or "Unknown",
                "url": f"https://{host}/{site}{path}",
            })
    return out


# ---------- TELEGRAM ----------
def send_telegram(text: str) -> None:
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {"chat_id": TELEGRAM_CHAT_ID, "text": text, "parse_mode": "HTML",
               "disable_web_page_preview": True}
    for _ in range(2):
        r = requests.post(url, json=payload, timeout=15)
        if r.status_code == 429:
            time.sleep(r.json().get("parameters", {}).get("retry_after", 5) + 1)
            continue
        r.raise_for_status()
        return
    raise RuntimeError("Telegram rate-limited")


def format_job(job: dict) -> str:
    e = html.escape
    return (f"<b>{e(job['company'])}</b>\n{e(job['title'])}\n"
            f"Location: {e(job['location'])}\n"
            f"<a href=\"{html.escape(job['url'], quote=True)}\">Apply here</a>")


# ---------- STATE ----------
def load_state() -> dict:
    if not os.path.exists(STATE_FILE):
        return {"seen": [], "baselined": [], "initialized": False}
    with open(STATE_FILE, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):  # old format
        return {"seen": data, "baselined": [], "initialized": True}
    data.setdefault("initialized", True)
    return data


def save_state(seen: set, baselined: set) -> None:
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump({"seen": sorted(seen), "baselined": sorted(baselined), "initialized": True},
                  f, indent=1)


def main():
    state = load_state()
    first_run = not state["initialized"]
    seen, baselined = set(state["seen"]), set(state["baselined"])

    sources = (
        [(fetch_greenhouse, (s, n), f"gh/{s}") for s, n in GREENHOUSE.items()]
        + [(fetch_lever, (s, n), f"lv/{s}") for s, n in LEVER.items()]
        + [(fetch_ashby, (s, n), f"as/{s}") for s, n in ASHBY.items()]
        + [(fetch_smartrecruiters, (s, n), f"sr/{s}") for s, n in SMARTRECRUITERS.items()]
        + [(fetch_workday, cfg, f"wd/{cfg[0]}") for cfg in WORKDAY]
    )

    pending, failures = [], []
    for fn, args, label in sources:
        try:
            jobs = fn(*args)
        except Exception as e:
            failures.append(label)
            print(f"::warning::{label} failed: {e}")
            continue
        new = [j for j in jobs if j["id"] not in seen]
        if label in baselined:
            for j in new:
                if matches_filters(j):
                    pending.append(j)  # marked seen only after the alert is sent
                else:
                    seen.add(j["id"])
        else:
            # first time we see this source: silently baseline it (no alert flood)
            seen.update(j["id"] for j in new)
            baselined.add(label)

    if first_run:
        save_state(seen, baselined)
        send_telegram(f"Job monitor initialized. Tracking {len(seen)} existing roles "
                      f"across {len(sources) - len(failures)} companies.")
        return

    sent = 0
    for job in pending[:MAX_ALERTS_PER_RUN]:
        try:
            send_telegram(format_job(job))
        except Exception as e:
            print(f"::warning::Telegram send failed: {e}")
            break
        seen.add(job["id"])
        sent += 1
        time.sleep(1.1)

    save_state(seen, baselined)
    print(f"Done. Sent {sent} alerts, {len(pending) - sent} queued, {len(failures)} sources failed.")
    if failures and len(failures) == len(sources):
        raise SystemExit("All sources failed")


if __name__ == "__main__":
    main()
