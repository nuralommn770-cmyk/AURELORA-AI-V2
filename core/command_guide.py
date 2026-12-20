"""Complete categorized command reference for the AURELORA AI 'Inform' screen & CLI."""

from __future__ import annotations

from typing import Dict, List


COMMAND_GUIDE: List[Dict[str, object]] = [
    {
        "category": "Assistant, Voice & Wake Word",
        "bn_category": "অ্যাসিস্ট্যান্ট, ভয়েস ও ওয়েক ওয়ার্ড",
        "items": [
            {"cmd": "/assistant on", "natural": "অ্যাসিস্ট্যান্ট মোড চালু করো / assistant mode on", "desc": "ভয়েস আউটপুট ও ফোন কানেকশন স্ট্যাটাস একসাথে চালু করে।"},
            {"cmd": "/assistant off", "natural": "অ্যাসিস্ট্যান্ট মোড বন্ধ করো / assistant mode off", "desc": "অ্যাসিস্ট্যান্ট মোড ও ভয়েস বন্ধ করে।"},
            {"cmd": "/voice on|off", "natural": "ভয়েস অন করো / ভয়েস বন্ধ করো", "desc": "Termux:API দিয়ে কথা বলে উত্তর দেওয়া চালু/বন্ধ করে।"},
            {"cmd": "/voice-profile calm", "natural": "ভয়েস প্রোফাইল calm (normal|calm|fast|clear)", "desc": "ভয়েসের গতি ও টোন পরিবর্তন করে।"},
            {"cmd": "/listen", "natural": "Mic বাটন", "desc": "মাইক্রোফোন দিয়ে একবার কথা শুনে কাজ করে।"},
            {"cmd": "/wake-listen", "natural": "ওয়েক মোড / wake mode", "desc": "'হেই অরেলোরা' বা 'hey aurelora' শোনার পোলিং লুপ চালায়।"},
        ],
    },
    {
        "category": "Phone & Device Controls",
        "bn_category": "ফোন ও ডিভাইস কন্ট্রোল",
        "items": [
            {"cmd": "call <name/num>", "natural": "রহিমকে কল দাও / Call 017...", "desc": "অনুমতি (হ্যাঁ/না) নিয়ে কল করে।"},
            {"cmd": "sms", "natural": "রহিমকে মেসেজ পাঠাও হ্যালো", "desc": "অনুমতি (হ্যাঁ/না) নিয়ে SMS পাঠায়।"},
            {"cmd": "read sms", "natural": "মেসেজ পড়ো / Read messages", "desc": "সর্বশেষ ৩টি SMS পড়ে দেখায়।"},
            {"cmd": "torch", "natural": "টর্চ অন করো / টর্চ বন্ধ করো", "desc": "ফ্ল্যাশলাইট চালু বা বন্ধ করে।"},
            {"cmd": "volume", "natural": "ভলিউম 50 করো / Set volume to 50", "desc": "মিউজিক ভলিউম ০%–১০০% সেট করে।"},
            {"cmd": "brightness", "natural": "ব্রাইটনেস 80 করো / brightness 70", "desc": "স্ক্রিনের আলো ০%–১০০% সেট করে।"},
            {"cmd": "battery", "natural": "ব্যাটারি কত / battery koto", "desc": "ব্যাটারি পারসেন্ট ও চার্জিং স্ট্যাটাস দেখায়।"},
            {"cmd": "vibrate", "natural": "ভাইব্রেট করো / vibrate", "desc": "ফোনটি হালকা ভাইব্রেট করে।"},
            {"cmd": "clipboard", "natural": "ক্লিপবোর্ড পড়ো / কপি করো <text>", "desc": "ক্লিপবোর্ডে লেখা কপি করে বা পড়ে শোনায়।"},
            {"cmd": "open app", "natural": "ইউটিউব খোলো / Open WiFi settings", "desc": "নির্দিষ্ট অ্যাপ (১১টি) বা সেটিংস পেজ খোলে।"},
        ],
    },
    {
        "category": "Clock, Timers & Smart Reminders",
        "bn_category": "সময়, টাইমার ও স্মার্ট রিমাইন্ডার",
        "items": [
            {"cmd": "/time", "natural": "সময় কত / somoy koto", "desc": "বর্তমান স্থানীয় সময় দেখায়।"},
            {"cmd": "/date", "natural": "আজকের তারিখ কত / ajker tarikh", "desc": "আজকের তারিখ ও বার দেখায়।"},
            {"cmd": "/timer 10s", "natural": "টাইমার 10 সেকেন্ড / timer 2 min", "desc": "কাউন্টডাউন শেষে নোটিফিকেশন দেয়।"},
            {"cmd": "/remind <text>", "natural": "রিমাইন্ডার দাও <কাজ>", "desc": "সাধারণ অফলাইন রিমাইন্ডার সেভ করে।"},
            {"cmd": "/reminders", "natural": "রিমাইন্ডার দেখাও", "desc": "সব সক্রিয় রিমাইন্ডার দেখায়।"},
            {"cmd": "/done <id>", "natural": "রিমাইন্ডার 1 শেষ", "desc": "নির্দিষ্ট রিমাইন্ডার সম্পন্ন চিহ্নিত করে।"},
            {"cmd": "/schedule <time+task>", "natural": "/schedule কাল সকাল 8 টায় ওষুধ", "desc": "সময়সহ স্মার্ট রিমাইন্ডার শিডিউল করে।"},
            {"cmd": "/schedules", "natural": "শিডিউল দেখাও", "desc": "বাকি থাকা শিডিউলড রিমাইন্ডার দেখায়।"},
        ],
    },
    {
        "category": "Profile, Memory & Contacts",
        "bn_category": "প্রোফাইল, মেমোরি ও কন্টাক্ট",
        "items": [
            {"cmd": "/set-name <name>", "natural": "আমার নাম করিম / amar nam Rahim", "desc": "তোমার নাম সেভ করে এবং নাম ধরে ডাকে।"},
            {"cmd": "/profile", "natural": "প্রোফাইল দেখাও", "desc": "নাম, ভাষা ও ডেটা সংখ্যা দেখায়।"},
            {"cmd": "/remember <text>", "natural": "মনে রাখো <তথ্য>", "desc": "লং-টার্ম মেমোরিতে নিরাপদে সেভ করে (পাসওয়ার্ড ব্লক)।"},
            {"cmd": "/memory", "natural": "স্মৃতি দেখাও", "desc": "সংরক্ষিত মেমোরির তালিকা দেখায়।"},
            {"cmd": "/forget <id>", "natural": "/forget 1", "desc": "মেমোরি থেকে নির্দিষ্ট আইটেম মুছে ফেলে।"},
            {"cmd": "/contact-add <n> <num>", "natural": "কন্টাক্ট সেভ করো করিম 017...", "desc": "অফলাইন কন্টাক্ট নম্বর সেভ করে।"},
            {"cmd": "/contacts", "natural": "কন্টাক্ট দেখাও", "desc": "সংরক্ষিত সব কন্টাক্ট দেখায়।"},
        ],
    },
    {
        "category": "Knowledge, Learning & Text Gen",
        "bn_category": "নলেজ, শেখানো ও টেক্সট জেনারেশন",
        "items": [
            {"cmd": "/teach <q> = <a>", "natural": "শিখে নাও আমার শহর = খুলনা", "desc": "SQLite ডেটাবেসে নতুন তথ্য শেখায়।"},
            {"cmd": "/generate <prompt>", "natural": "জেনারেট করো AI / কিছু লেখো", "desc": "অফলাইন N-gram মডেল দিয়ে টেক্সট বানায়।"},
            {"cmd": "/lm-train", "natural": "টেক্সট মডেল ট্রেইন করো", "desc": "নতুন শেখানো তথ্যসহ N-gram LM আপডেট করে।"},
            {"cmd": "/train", "natural": "মডেল ট্রেইন করো", "desc": "ইনটেন্ট ক্লাসিফায়ার পুনরায় ট্রেইন করে।"},
            {"cmd": "/nn-demo", "natural": "/nn-demo", "desc": "ছোট নিউরাল নেটওয়ার্ক XOR পরীক্ষা চালায়।"},
            {"cmd": "/char-lm-demo", "natural": "/char-lm-demo", "desc": "ক্যারেক্টার-লেভেল LM ডেমো চালায়।"},
        ],
    },
    {
        "category": "Math, Translation & Files",
        "bn_category": "গণিত, অনুবাদ ও ফাইল রিডার",
        "items": [
            {"cmd": "solve <eq>", "natural": "solve x^2 - 5x + 6 = 0", "desc": "পাটিগণিত, রৈখিক ও দ্বিঘাত সমীকরণ সমাধান করে।"},
            {"cmd": "/translate <bn|en|zh> <txt>", "natural": "translate bn thank you", "desc": "১৫৪টি এন্ট্রির ত্রিভাষিক অফলাইন অনুবাদ।"},
            {"cmd": "/read <path>", "natural": "ফাইল পড়ো note.txt", "desc": ".txt/.md/.csv/.log ফাইল পড়ে দেখায়।"},
            {"cmd": "/summarize <path>", "natural": "সারাংশ দাও note.txt", "desc": "লোকাল ফাইলের মূল সারাংশ বের করে।"},
        ],
    },
    {
        "category": "Offline Visuals (SVG & Banner)",
        "bn_category": "অফলাইন ভিজ্যুয়াল ও ডিজাইন",
        "items": [
            {"cmd": "/card <t> | <s>", "natural": "কার্ড বানাও ঈদ মোবারক | খুলনা", "desc": "অফলাইন SVG পোস্টার/কার্ড তৈরি করে।"},
            {"cmd": "/chart <A:10, B:25>", "natural": "চার্ট বানাও Jan:10, Feb:25", "desc": "অফলাইন SVG বার চার্ট তৈরি করে।"},
            {"cmd": "/pattern <style>", "natural": "প্যাটার্ন বানাও mandala", "desc": "spiral, mandala বা grid SVG আর্ট বানায়।"},
            {"cmd": "/banner <text>", "natural": "ব্যানার বানাও AURELORA", "desc": "টার্মিনালে ASCII ব্যানার প্রিন্ট করে।"},
        ],
    },
    {
        "category": "Network, Cloud AI & Weather",
        "bn_category": "নেটওয়ার্ক, আবহাওয়া ও ক্লাউড AI",
        "items": [
            {"cmd": "/net", "natural": "নেট চেক করো", "desc": "অফলাইন/অনলাইন ও API কী স্ট্যাটাস দেখায়।"},
            {"cmd": "/auto | /offline | /online", "natural": "অটো মোড / অফলাইন মোড / অনলাইন মোড", "desc": "হাইব্রিড নেটওয়ার্ক মোড বদলায়।"},
            {"cmd": "/weather [city]", "natural": "আবহাওয়া কেমন / weather in Dhaka", "desc": "নেট থাকলে Open-Meteo থেকে লাইভ আবহাওয়া আনে।"},
            {"cmd": "/cloud <prompt>", "natural": "/cloud <প্রশ্ন>", "desc": "AURELORA_LLM_API_KEY সেট থাকলে Cloud LLM চালায়।"},
            {"cmd": "/cloud-image <prompt>", "natural": "/cloud-image <বিবরণ>", "desc": "AURELORA_IMAGE_API_KEY সেট থাকলে ছবি বানায়।"},
        ],
    },
    {
        "category": "Backup, Security & Diagnostics",
        "bn_category": "ব্যাকআপ, নিরাপত্তা ও সেলফ-টেস্ট",
        "items": [
            {"cmd": "/backup", "natural": "ব্যাকআপ নাও / ব্যাকআপ দেখাও", "desc": "সব ডেটার অফলাইন জিপ ব্যাকআপ নেয়।"},
            {"cmd": "/restore <file.zip>", "natural": "/restore <file.zip>", "desc": "ব্যাকআপ জিপ থেকে ডেটা পুনরুদ্ধার করে।"},
            {"cmd": "/backup-lock <pass>", "natural": "/backup-lock <পাসওয়ার্ড>", "desc": "পাসওয়ার্ড দিয়ে লক করা এনক্রিপ্টেড ব্যাকআপ (.abak)।"},
            {"cmd": "/restore-lock <f> <p>", "natural": "/restore-lock <file.abak> <pass>", "desc": "এনক্রিপ্টেড ব্যাকআপ পুনরুদ্ধার করে।"},
            {"cmd": "/cleanup-logs", "natural": "পুরোনো চ্যাট মুছো", "desc": "পুরোনো এক্সপোর্ট করা চ্যাট লগ পরিষ্কার করে।"},
            {"cmd": "/self-test", "natural": "সেলফ টেস্ট করো", "desc": "সব মডিউল ও ১২টি Termux:API টুল যাচাই করে।"},
            {"cmd": "/status", "natural": "স্ট্যাটাস দেখাও", "desc": "RAM, নলেজ, LM ও সিস্টেম তথ্য দেখায়।"},
            {"cmd": "/inform", "natural": "ইনফর্ম / inform / সব কমান্ড দেখাও", "desc": "সব কমান্ডের পূর্ণাঙ্গ তালিকা দেখায়।"},
        ],
    },
]


def search_commands(query: str = "") -> List[Dict[str, object]]:
    q = query.strip().lower()
    if not q:
        return COMMAND_GUIDE
    filtered: List[Dict[str, object]] = []
    for section in COMMAND_GUIDE:
        matched_items = [
            it
            for it in section["items"]  # type: ignore[index]
            if q in str(it["cmd"]).lower()
            or q in str(it["natural"]).lower()
            or q in str(it["desc"]).lower()
            or q in str(section["category"]).lower()
            or q in str(section["bn_category"]).lower()
        ]
        if matched_items:
            filtered.append(
                {
                    "category": section["category"],
                    "bn_category": section["bn_category"],
                    "items": matched_items,
                }
            )
    return filtered


def format_command_guide(query: str = "") -> str:
    sections = search_commands(query)
    if not sections:
        return f"'{query}' এর জন্য কোনো কমান্ড পাওয়া যায়নি।"
    lines = ["=== AURELORA AI — Inform (Command Guide) ==="]
    for sec in sections:
        lines.append(f"\n[{sec['bn_category']} | {sec['category']}]")
        for it in sec["items"]:  # type: ignore[index]
            lines.append(f"  • {it['cmd']}  ({it['natural']})\n    → {it['desc']}")
    return "\n".join(lines)


def count_commands() -> int:
    return sum(len(sec["items"]) for sec in COMMAND_GUIDE)  # type: ignore[arg-type]
