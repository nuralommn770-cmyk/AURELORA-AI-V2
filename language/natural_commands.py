"""Natural language (Bangla, English, Chinese) to command mapper for slash-free usage & voice."""

from __future__ import annotations

import re
from typing import Optional


class NaturalCommandParser:
    """Converts natural spoken or typed phrases (without '/') into internal AURELORA commands."""

    _NAME_PATTERNS = (
        re.compile(r"^(?:আমার\s+নাম|আমাকে)\s+(.+?)(?:\s+বলে\s+ডাকো|\s+ডাকবে)?$", re.IGNORECASE),
        re.compile(r"^(?:my\s+name\s+is|call\s+me|set\s+(?:my\s+)?name(?:\s+to)?)\s+(.+)$", re.IGNORECASE),
        re.compile(r"^(?:我叫|我的名字是)\s*(.+)$"),
    )

    _REMIND_ADD_PATTERNS = (
        re.compile(r"^(?:রিমাইন্ডার\s+(?:দাও|রাখো|সেভ\s+করো)|মনে\s+করিয়ে\s+দি(?:ও|য়ে\s+দিও))\s*:?\s*(.+)$", re.IGNORECASE),
        re.compile(r"^(?:remind\s+me(?:\s+to)?|add\s+reminder|set\s+(?:a\s+)?reminder(?:\s+for|\s+to)?)\s*:?\s*(.+)$", re.IGNORECASE),
        re.compile(r"^(?:提醒我)\s*(.+)$"),
    )

    _REMIND_DONE_PATTERNS = (
        re.compile(r"^(?:রিমাইন্ডার)\s+#?(\d+)\s+(?:শেষ|ডান|কমপ্লিট|হয়ে\s+গেছে)$", re.IGNORECASE),
        re.compile(r"^(?:mark\s+reminder|complete\s+reminder|finish\s+reminder|done\s+reminder)\s+#?(\d+)(?:\s+done)?$", re.IGNORECASE),
    )

    _CONTACT_ADD_PATTERNS = (
        re.compile(r"^(?:কন্টাক্ট\s+(?:সেভ|অ্যাড|যোগ)\s+করো|নম্বর\s+সেভ\s+করো|সেভ\s+কন্টাক্ট)\s+([^\s]+)\s+([\d+\-]{5,})$", re.IGNORECASE),
        re.compile(r"^(?:save\s+contact|add\s+contact)\s+([^\s]+)\s+([\d+\-]{5,})$", re.IGNORECASE),
    )

    _CONTACT_DEL_PATTERNS = (
        re.compile(r"^(?:কন্টাক্ট\s+(?:মুছো|ডিলিট\s+করো|বাদ\s+দাও))\s+([^\s]+)$", re.IGNORECASE),
        re.compile(r"^(?:delete\s+contact|remove\s+contact)\s+([^\s]+)$", re.IGNORECASE),
    )

    _TEACH_PATTERNS = (
        re.compile(r"^(?:শিখে\s+নাও|শেখাও|নতুন\s+তথ্য\s+শেখাও)\s*:?\s*(.+?=.+)$", re.IGNORECASE),
        re.compile(r"^(?:teach(?:\s+me)?|learn(?:\s+that)?)\s*:?\s*(.+?=.+)$", re.IGNORECASE),
    )

    _GENERATE_PATTERNS = (
        re.compile(r"^(?:জেনারেট\s+করো|লেখা\s+বানাও|বাক্য\s+বানাও|কিছু\s+লেখো)\s*:?\s*(.*)$", re.IGNORECASE),
        re.compile(r"^(?:generate(?:\s+text)?|write\s+something\s+about)\s*:?\s*(.*)$", re.IGNORECASE),
    )

    _RESTORE_PATTERNS = (
        re.compile(r"^(?:ব্যাকআপ\s+রিস্টোর\s+করো|রিস্টোর\s+করো|restore\s+(?:backup)?)\s+([^\s]+\.zip)$", re.IGNORECASE),
    )

    def parse(self, text: str) -> Optional[str]:
        cleaned = text.strip().rstrip(".!?।")
        if not cleaned or cleaned.startswith("/"):
            return None
        lower = cleaned.lower()

        # 1. Voice ON / OFF
        if re.search(r"^(?:ভয়েস\s+(?:অন|চালু)\s*(?:করো|করে\s+দাও)?|কথা\s+বলো|voice\s+on|turn\s+(?:on\s+)?voice(?:\s+on)?|enable\s+voice|开启语音)$", lower):
            return "/voice on"
        if re.search(r"^(?:ভয়েস\s+(?:অফ|বন্ধ)\s*(?:করো|করে\s+দাও)?|চুপ\s+করো|voice\s+off|turn\s+(?:off\s+)?voice(?:\s+off)?|disable\s+voice|mute|关闭语音)$", lower):
            return "/voice off"

        # 2. Backup / list backups / restore
        for pat in self._RESTORE_PATTERNS:
            m = pat.match(cleaned)
            if m:
                return f"/restore {m.group(1)}"
        if re.search(r"^(?:ব্যাকআপ\s+(?:তালিকা|দেখাও|কয়টা|কতগুলো)|show\s+backups|list\s+backups|my\s+backups|查看备份)$", lower):
            return "/backups"
        if re.search(r"^(?:ব্যাকআপ\s*(?:নাও|করো|তৈরি\s+করো|দাও)?|ডেটা\s+ব্যাকআপ\s+করো|backup(?:\s+now)?|create\s+(?:a\s+)?backup|take\s+(?:a\s+)?backup|make\s+(?:a\s+)?backup|备份)$", lower):
            return "/backup"

        # 3. Profile & Set name
        if re.search(r"^(?:প্রোফাইল\s*(?:দেখাও)?|আমার\s+প্রোফাইল\s*(?:দেখাও)?|show\s+(?:my\s+)?profile|my\s+profile|profile|查看资料)$", lower):
            return "/profile"
        for pat in self._NAME_PATTERNS:
            m = pat.match(cleaned)
            if m:
                name = m.group(1).strip(" \"'")
                if name and len(name) <= 40:
                    return f"/set-name {name}"

        # 4. Reminders (done / list / add)
        for pat in self._REMIND_DONE_PATTERNS:
            m = pat.match(cleaned)
            if m:
                return f"/done {m.group(1)}"
        if re.search(r"^(?:রিমাইন্ডার\s*(?:দেখাও|তালিকা|লিস্ট)|আমার\s+রিমাইন্ডার|show\s+reminders|list\s+reminders|my\s+reminders|查看提醒)$", lower):
            return "/reminders"
        for pat in self._REMIND_ADD_PATTERNS:
            m = pat.match(cleaned)
            if m:
                return f"/remind {m.group(1).strip()}"

        # 5. Contacts (list / add / delete)
        if re.search(r"^(?:কন্টাক্ট\s*(?:দেখাও|তালিকা|লিস্ট)|সেভ\s+করা\s+নম্বর\s*(?:দেখাও)?|show\s+contacts|list\s+contacts|my\s+contacts|查看联系人)$", lower):
            return "/contacts"
        for pat in self._CONTACT_ADD_PATTERNS:
            m = pat.match(cleaned)
            if m:
                return f"/contact-add {m.group(1)} {m.group(2)}"
        for pat in self._CONTACT_DEL_PATTERNS:
            m = pat.match(cleaned)
            if m:
                return f"/contact-del {m.group(1)}"

        # 6. Teach new fact
        for pat in self._TEACH_PATTERNS:
            m = pat.match(cleaned)
            if m:
                return f"/teach {m.group(1).strip()}"

        # 7. Offline Text Generation (N-gram LM)
        for pat in self._GENERATE_PATTERNS:
            m = pat.match(cleaned)
            if m:
                prompt = m.group(1).strip()
                return f"/generate {prompt}" if prompt else "/generate"

        # 8. System status, help, errors, export, actions, train
        if re.search(r"^(?:স্ট্যাটাস\s*(?:দেখাও|বলো)?|সিস্টেম\s+স্ট্যাটাস|অবস্থা\s+বলো|show\s+status|system\s+status|status|系统状态)$", lower):
            return "/status"
        if re.search(r"^(?:সাহায্য\s*(?:করো|চাই)?|হেল্প|কী\s+কী\s+করতে\s+পারো|তুমি\s+কী\s+কী\s+করতে\s+পারো|what\s+can\s+you\s+do|show\s+help|help|帮助)$", lower):
            return "/help"
        if re.search(r"^(?:এরর\s*(?:দেখাও)?|ভুলগুলো\s*(?:দেখাও)?|show\s+errors|recent\s+errors)$", lower):
            return "/errors"
        if re.search(r"^(?:চ্যাট\s+(?:এক্সপোর্ট|সেভ)\s+করো|সেশন\s+সেভ\s+করো|export\s+chat|export\s+session|save\s+session)$", lower):
            return "/export"
        if re.search(r"^(?:ফোন\s+কমান্ড\s*(?:দেখাও)?|কী\s+কী\s+কাজ\s+করতে\s+পারো|show\s+actions|list\s+actions)$", lower):
            return "/actions"
        if re.search(r"^(?:মডেল\s+ট্রেইন\s+করো|নিজেকে\s+ট্রেইন\s+করো|train\s+model|retrain\s+model)$", lower):
            return "/train"
        if re.search(r"^(?:টেক্সট\s+মডেল\s+ট্রেইন\s+করো|train\s+lm|retrain\s+lm)$", lower):
            return "/lm-train"

                # 9. Network mode (auto / online / offline / check)
        if re.search(r"^(?:নেট\s+(?:চেক\s+করো|আছে\s+কিনা|স্ট্যাটাস|অবস্থা)|নেটওয়ার্ক\s+স্ট্যাটাস|check\s+(?:internet|network|net)|network\s+status|online\s+status)$", lower):
            return "/net"
        if re.search(r"^(?:অফলাইন\s+মোড(?:\s+চালু\s+করো)?|offline\s+mode|go\s+offline)$", lower):
            return "/offline"
        if re.search(r"^(?:অনলাইন\s+মোড(?:\s+চালু\s+করো)?|online\s+mode|go\s+online)$", lower):
            return "/online"
        if re.search(r"^(?:অটো\s+মোড(?:\s+চালু\s+করো)?|auto\s+mode|hybrid\s+mode)$", lower):
            return "/auto"

        # 10. Offline visual generators (card / chart / pattern / banner)
        m_card = re.match(r"^(?:কার্ড\s+বানাও|পোস্টার\s+বানাও|create\s+card|make\s+card)\s*:?\s*(.+)$", cleaned, re.IGNORECASE)
        if m_card:
            return f"/card {m_card.group(1).strip()}"
        m_chart = re.match(r"^(?:চার্ট\s+বানাও|গ্রাফ\s+বানাও|create\s+chart|make\s+chart)\s*:?\s*(.+)$", cleaned, re.IGNORECASE)
        if m_chart:
            return f"/chart {m_chart.group(1).strip()}"
        m_pat = re.match(r"^(?:প্যাটার্ন\s+বানাও|ডিজাইন\s+বানাও|make\s+pattern|create\s+pattern)\s*:?\s*(.+)$", cleaned, re.IGNORECASE)
        if m_pat:
            return f"/pattern {m_pat.group(1).strip()}"
        m_ban = re.match(r"^(?:ব্যানার\s+বানাও|make\s+banner|create\s+banner)\s*:?\s*(.+)$", cleaned, re.IGNORECASE)
        if m_ban:
            return f"/banner {m_ban.group(1).strip()}"

        # 11. Assistant Connect Mode (one-toggle phone + voice integration)
        if re.search(r"^(?:অ্যাসিস্ট্যান্ট\s+মোড\s+(?:অন|চালু)\s*(?:করো)?|ফোন\s+কানেক্ট\s+করো|কানেক্ট\s+করো|assistant\s+(?:mode\s+)?on|connect\s+(?:to\s+)?phone|enable\s+assistant)$", lower):
            return "/assistant on"
        if re.search(r"^(?:অ্যাসিস্ট্যান্ট\s+মোড\s+(?:অফ|বন্ধ)\s*(?:করো)?|ডিসকানেক্ট\s+করো|assistant\s+(?:mode\s+)?off|disconnect\s+(?:from\s+)?phone|disable\s+assistant)$", lower):
            return "/assistant off"
        if re.search(r"^(?:অ্যাসিস্ট্যান্ট\s+স্ট্যাটাস|কানেকশন\s+স্ট্যাটাস|assistant\s+status|connection\s+status)$", lower):
            return "/assistant status"

        # 12. Time, Date, Timer, Weather, Doc Reader, Voice Profile, Optional Cloud LLM
        if re.search(r"^(?:সময়\s*কত|এখন\s+কয়টা\s+বাজে|what\s+time(?:\s+is\s+it)?|current\s+time|time\s+now|现在几点)$", lower):
            return "/time"
        if re.search(r"^(?:আজকের\s+তারিখ(?:\s+কত)?|তারিখ\s+কত|আজকে\s+কী\s+বার|what(?:'s|\s+is)\s+(?:the\s+)?date|today(?:'s)?\s+date|date\s+today|今天几号)$", lower):
            return "/date"
        m_tmr = re.match(r"^(?:টাইমার|timer)\s+(\d+)\s*(s|sec|second|seconds|m|min|minute|minutes|সেকেন্ড|মিনিট)?$", lower)
        if m_tmr:
            u = m_tmr.group(2) or "s"
            unit = "m" if u in ("m", "min", "minute", "minutes", "মিনিট") else "s"
            return f"/timer {m_tmr.group(1)}{unit}"
        if re.search(r"^(?:আবহাওয়া\s*(?:কেমন)?|আজকের\s+আবহাওয়া|weather(?:\s+today|\s+now)?)$", lower):
            return "/weather Khulna"
        m_w = re.match(r"^(?:weather\s+(?:in|at)\s+(.+)|(.+?)এর\s+আবহাওয়া(?:\s+কেমন)?)$", cleaned, re.IGNORECASE)
        if m_w:
            city = (m_w.group(1) or m_w.group(2) or "Khulna").strip()
            return f"/weather {city}"
        m_read = re.match(r"^(?:ফাইল\s+পড়ো|read\s+file)\s+(.+)$", cleaned, re.IGNORECASE)
        if m_read:
            return f"/read {m_read.group(1).strip()}"
        m_sum = re.match(r"^(?:সারাংশ\s+দাও|summarize\s+file|summarize)\s+(.+)$", cleaned, re.IGNORECASE)
        if m_sum:
            return f"/summarize {m_sum.group(1).strip()}"
        m_vp = re.match(r"^(?:ভয়েস\s+প্রোফাইল|voice\s+profile)\s+([a-zA-Z]+)$", cleaned, re.IGNORECASE)
        if m_vp:
            return f"/voice-profile {m_vp.group(1).strip().lower()}"

        # 13. Smart schedules & log cleanup
        if re.search(r"^(?:শিডিউল\s*(?:দেখাও|তালিকা)|show\s+schedules|list\s+schedules|scheduled\s+reminders)$", lower):
            return "/schedules"
        if re.search(r"^(?:পুরোনো\s+চ্যাট\s+মুছো|লগ\s+ক্লিন\s+করো|clean\s+logs|cleanup\s+logs)$", lower):
            return "/cleanup-logs"

        # 14. Self-test & wake-word listener
        if re.search(r"^(?:সেলফ\s*টেস্ট(?:\s+করো)?|ডায়াগনস্টিক(?:স)?|self[\s-]*test|run\s+diagnostics|check\s+system)$", lower):
            return "/self-test"
        if re.search(r"^(?:ওয়েক\s+মোড|ওয়েক\s+লিসেনার|wake\s+mode|wake\s+listen|start\s+wake\s+word)$", lower):
            return "/wake-listen"

        # 15. Inform (complete command reference)
        m_inf = re.match(r"^(?:ইনফর্ম|inform|সব\s+কমান্ড\s*(?:দেখাও)?|কমান্ড\s+গাইড|command\s+guide|all\s+commands)(?:\s+(.+))?$", cleaned, re.IGNORECASE)
        if m_inf:
            q = (m_inf.group(1) or "").strip()
            return f"/inform {q}" if q else "/inform"

        return None
