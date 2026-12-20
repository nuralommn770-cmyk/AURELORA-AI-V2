"""Main controller orchestrating all AURELORA AI modules (v1.8 Banglish, Clock/Timer, Weather, DocReader, Voice Profiles, Optional Cloud)."""

from __future__ import annotations

import os
import re
import time
from typing import Any, Dict

from coding.python_helper import PythonHelper
from conversation.chat import ChatEngine
from core.backup import BackupManager
from core.error_handler import ErrorHandler
from core.event_handler import EventHandler
from core.module_manager import ModuleManager
from core.cloud_connector import OptionalCloudImage, OptionalCloudLLM
from core.command_guide import format_command_guide
from core.diagnostics import format_diagnostics, run_diagnostics
from voice.wake_listener import run_wake_listener
from core.network import NetworkManager
from knowledge.doc_reader import LocalDocumentReader
from language.banglish import BanglishNormalizer
from productivity.clock_tools import ClockTools
from productivity.smart_scheduler import SmartScheduler
from creative.visual_generator import OfflineVisualGenerator
from core.task_manager import TaskManager
from device_actions.contacts import ContactResolver
from device_actions.parser import DeviceActionParser
from device_actions.permissions import ActionPermissionGate
from device_actions.termux_actions import TermuxDeviceActions
from interface.settings import Settings
from knowledge.classifier import TopicClassifier
from knowledge.database import KnowledgeDatabase
from knowledge.retrieval import KnowledgeRetriever
from language.detector import LanguageDetector
from language.fuzzy import FuzzyMatcher
from language.grammar import GrammarAnalyzer
from language.intent import IntentDetector
from language.natural_commands import NaturalCommandParser
from language.normalizer import TextNormalizer
from language.tokenizer import Tokenizer
from language.vocabulary import VocabularyManager
from learning.char_lm import run_char_lm_demo
from learning.dataset import DatasetManager
from learning.evaluator import ModelEvaluator
from learning.neural_net import run_xor_experiment
from learning.ngram_lm import NgramLanguageModel
from learning.trainer import IntentTrainer
from learning.validator import DatasetValidator
from memory.manager import MemoryManager
from productivity.reminders import ReminderManager
from reasoning.problem_solver import ProblemSolver
from translation.translator import Translator
from voice.android_bridge import AndroidNativeBridge
from voice.assistant_loop import run_voice_loop
from voice.speech_input import SpeechInput
from voice.speech_output import SpeechOutput


class AureloraController:
    """Routes user input through the modular pipeline with backup, profile, quadratic math & follow-ups."""

    def __init__(self, base_dir: str = ".") -> None:
        self.base_dir = base_dir
        self.settings = Settings(os.path.join(base_dir, "config.json"))
        self.backup = BackupManager(base_dir=self.base_dir)
        self.network = NetworkManager(
            mode=str(self.settings.get("network.mode", "auto")),
            timeout=float(self.settings.get("network.timeout_seconds", 2.0)),
            allow_online_lookup=bool(self.settings.get("network.allow_online_lookup", True)),
        )
        self.visuals = OfflineVisualGenerator(
            output_dir=os.path.join(base_dir, self.settings.get("paths.generated_dir", "storage/generated"))
        )
        self.errors = ErrorHandler(
            log_file=os.path.join(base_dir, self.settings.get("paths.log_file", "logs/aurelora.log")),
            max_bytes=int(self.settings.get("runtime.max_log_bytes", 2_097_152)),
        )
        self.events = EventHandler()
        self.tasks = TaskManager()
        self.modules = ModuleManager()

        # Language engine
        self.normalizer = TextNormalizer()
        self.tokenizer = Tokenizer()
        self.detector = LanguageDetector()
        self.grammar = GrammarAnalyzer()
        self.fuzzy = FuzzyMatcher()
        self.vocabulary = VocabularyManager(
            filepath=os.path.join(base_dir, self.settings.get("paths.vocabulary_file", "models/vocabulary/vocabulary.json"))
        )

        # Learning engine
        self.datasets = DatasetManager(
            datasets_dir=os.path.join(base_dir, self.settings.get("paths.datasets", "datasets"))
        )
        self.validator = DatasetValidator()
        self.trainer = IntentTrainer(
            model_path=os.path.join(base_dir, self.settings.get("paths.intent_model", "models/intent/intent_model_v1.json"))
        )
        self.evaluator = ModelEvaluator()
        if not self.trainer.load():
            self.train_intent_model(save=False)

        self.intent_detector = IntentDetector(ml_classifier=self.trainer.predict)
        self.natural_commands = NaturalCommandParser()
        self.banglish = BanglishNormalizer()

        # Knowledge engine
        self.knowledge_db = KnowledgeDatabase(
            db_path=os.path.join(base_dir, self.settings.get("paths.knowledge_db", "storage/knowledge/aurelora_knowledge.db"))
        )
        self.topic_classifier = TopicClassifier()
        self.retriever = KnowledgeRetriever(self.knowledge_db)
        self._seed_knowledge_if_empty()

        # Offline Text Generation LM (v1.3)
        self.ngram_lm = NgramLanguageModel(
            model_path=os.path.join(base_dir, self.settings.get("paths.ngram_model", "models/experimental/ngram_lm_v1.json"))
        )
        if not self.ngram_lm.load():
            self.train_ngram_lm(save=False)

        # Memory & Reminders
        self.memory = MemoryManager(
            memory_file=os.path.join(base_dir, self.settings.get("paths.memory_file", "storage/memory/long_term_memory.json")),
            conversation_dir=os.path.join(base_dir, self.settings.get("paths.conversation_dir", "storage/conversations")),
            max_short_turns=int(self.settings.get("runtime.max_short_term_turns", 20)),
        )
        self.scheduler = SmartScheduler(
            filepath=os.path.join(base_dir, self.settings.get("paths.scheduled_file", "storage/memory/scheduled_reminders.json"))
        )
        self.clock = ClockTools(dry_run=bool(self.settings.get("device_actions.dry_run", False)))
        self.doc_reader = LocalDocumentReader()
        self.cloud_llm = OptionalCloudLLM()
        self.cloud_image = OptionalCloudImage(output_dir=os.path.join(base_dir, 'storage/generated'))
        self.reminders = ReminderManager(
            filepath=os.path.join(base_dir, self.settings.get("paths.reminders_file", "storage/memory/reminders.json"))
        )

        # Persistent contacts, device actions & confirmation gate
        self.contacts = ContactResolver(
            contacts_file=os.path.join(base_dir, self.settings.get("paths.contacts_file", "storage/memory/contacts.json"))
        )
        self.action_parser = DeviceActionParser()
        self.permission_gate = ActionPermissionGate()
        self.device_actions = TermuxDeviceActions(
            contacts=self.contacts,
            dry_run=bool(self.settings.get("device_actions.dry_run", False)),
        )
        self.android_bridge = AndroidNativeBridge()
        self.assistant_mode = False

        # Specialized intelligence engines
        self.solver = ProblemSolver()
        self.translator = Translator()
        self.coding = PythonHelper()
        self.chat = ChatEngine(self.settings.get("identity", {}))
        self.voice_in = SpeechInput()
        self.voice_out = SpeechOutput(
            pitch=float(self.settings.get("voice.pitch", 1.1)),
            rate=float(self.settings.get("voice.rate", 0.95)),
            enabled=bool(self.settings.get("voice.enabled", False)),
        )

        for name, obj in (
            ("backup", self.backup),
            ("network", self.network),
            ("visuals", self.visuals),
            ("language", self.intent_detector),
            ("knowledge", self.retriever),
            ("memory", self.memory),
            ("reminders", self.reminders),
            ("reasoning", self.solver),
            ("learning", self.trainer),
            ("text_gen_lm", self.ngram_lm),
            ("translation", self.translator),
            ("coding", self.coding),
            ("conversation", self.chat),
            ("device_actions", self.device_actions),
            ("voice", self.voice_out),
            ("android_bridge", self.android_bridge),
        ):
            self.modules.register(name, obj, "ready")

        self.errors.log_info("AURELORA AI controller v2.1 initialized.")
        self.events.emit("system_started", {"version": self.settings.get("version")})

    def _seed_knowledge_if_empty(self) -> None:
        if self.knowledge_db.count_facts() > 0:
            return
        seed_records = self.datasets.load_json("knowledge/seed_facts.json")
        if seed_records:
            self.knowledge_db.seed_from_list(seed_records)

    def train_intent_model(self, save: bool = True) -> Dict[str, Any]:
        raw = self.datasets.load_json("conversations/intent_examples.json")
        valid, rejected = self.validator.filter_valid(raw)
        if not valid:
            return {"ok": False, "error": "No valid training records found."}
        train_stats = self.trainer.train(valid)
        eval_stats = self.evaluator.evaluate(valid, self.trainer.predict)
        if save:
            self.trainer.save()
        return {
            "ok": True,
            "train": train_stats,
            "rejected_count": len(rejected),
            "in_sample_accuracy": eval_stats["accuracy"],
        }

    def train_ngram_lm(self, save: bool = True) -> Dict[str, Any]:
        corpus_lines: list[str] = []
        corpus_path = os.path.join(self.base_dir, "datasets", "conversations", "dialogue_corpus.txt")
        if os.path.exists(corpus_path):
            with open(corpus_path, "r", encoding="utf-8") as fh:
                corpus_lines.extend(line.strip() for line in fh if line.strip())
        for fact in self.knowledge_db.all_facts():
            corpus_lines.append(str(fact.get("answer", "")))
        for ex in self.datasets.load_json("conversations/intent_examples.json"):
            if ex.get("expected_response"):
                corpus_lines.append(str(ex["expected_response"]))
        stats = self.ngram_lm.train(corpus_lines)
        if save:
            self.ngram_lm.save()
        return {"ok": True, **stats}

    def _handle_device_action(self, parsed: Dict[str, Any], lang: str) -> tuple[str, str, bool]:
        kind = parsed["action"]

        if kind in ("call", "sms"):
            target_query = parsed["target_query"]
            matches = self.contacts.find(target_query)
            if not matches:
                msg = (
                    f"'{target_query}' নামে কোনো নম্বর খুঁজে পাইনি। "
                    f"সরাসরি নম্বর দাও অথবা /contact-add {target_query} <নম্বর> দিয়ে সেভ করো।"
                    if lang == "bn"
                    else f"Could not find a contact for '{target_query}'. Use a phone number or /contact-add {target_query} <number>."
                )
                return msg, "unknown", False

            contact = matches[0]
            action_payload = dict(parsed)
            action_payload["target"] = contact["number"]
            action_payload["target_name"] = contact["name"]

            if kind == "call":
                prompt = (
                    f"আমি কি {contact['name']} ({contact['number']})-কে কল দেব? (হ্যাঁ / না)"
                    if lang == "bn"
                    else f"Do you want me to call {contact['name']} ({contact['number']})? (yes / no)"
                )
            else:
                prompt = (
                    f"আমি কি {contact['name']} ({contact['number']})-কে এই মেসেজ পাঠাব: \"{parsed['message']}\"? (হ্যাঁ / না)"
                    if lang == "bn"
                    else f"Send SMS to {contact['name']} ({contact['number']}): \"{parsed['message']}\"? (yes / no)"
                )
            return self.permission_gate.request_confirmation(action_payload, prompt), "known", True

        res = self.device_actions.execute(parsed)
        if not res["ok"]:
            return res.get("error", "Action failed."), "unknown", False
        if res.get("dry_run"):
            return f"[Dry-run OK] Would execute: {' '.join(res['command'])}", "known", False
        if kind == "torch":
            return ("টর্চ চালু করেছি।" if parsed["on"] else "টর্চ বন্ধ করেছি।") if lang == "bn" else f"Flashlight {'ON' if parsed['on'] else 'OFF'}.", "known", False
        if kind == "volume":
            return f"ভলিউম {parsed['level']}% করা হয়েছে।" if lang == "bn" else f"Volume set to {parsed['level']}%.", "known", False
        if kind == "open_app":
            return f"{parsed['app']} খুলেছি।" if lang == "bn" else f"Opened {parsed['app']}.", "known", False
        if kind == "open_settings":
            return f"{parsed['setting']} সেটিংস খুলেছি।" if lang == "bn" else f"Opened {parsed['setting']} settings.", "known", False
        if kind == "read_sms":
            msgs = res.get("messages", [])
            if not msgs:
                return "কোনো সাম্প্রতিক মেসেজ পাওয়া যায়নি।" if lang == "bn" else "No recent SMS messages found.", "known", False
            lines = [f"- {m.get('number', 'Unknown')}: {m.get('body', '')}" for m in msgs[:3]]
            return "\n".join(lines), "known", False
        if kind == "battery":
            b = res.get("battery", {})
            pct = b.get("percentage", "?")
            st = b.get("status", "unknown")
            return (f"ব্যাটারি: {pct}% ({st})" if lang == "bn" else f"Battery: {pct}% ({st})"), "known", False
        if kind == "vibrate":
            return ("ফোন ভাইব্রেট করেছি।" if lang == "bn" else "Phone vibrated."), "known", False
        if kind == "brightness":
            return (f"ব্রাইটনেস {parsed['level']}% করা হয়েছে।" if lang == "bn" else f"Brightness set to {parsed['level']}%."), "known", False
        if kind == "clipboard_get":
            txt = res.get("text", "")
            if not txt:
                return ("ক্লিপবোর্ড খালি।" if lang == "bn" else "Clipboard is empty."), "known", False
            return (f"ক্লিপবোর্ড: {txt}" if lang == "bn" else f"Clipboard: {txt}"), "known", False
        if kind == "clipboard_set":
            return (f"ক্লিপবোর্ডে কপি করেছি: {parsed['text']}" if lang == "bn" else f"Copied to clipboard: {parsed['text']}"), "known", False
        return "Done.", "known", False

    def _personalized_greeting(self, lang: str) -> str:
        base = self.chat.greeting(lang)
        user_name = self.memory.long_memory.get_preference("user_name")
        if not user_name:
            return base
        if lang == "bn":
            return f"হ্যালো {user_name}! {base}"
        if lang == "zh":
            return f"你好 {user_name}！{base}"
        return f"Hello {user_name}! {base}"

    def process_input(self, raw_text: str) -> Dict[str, Any]:
        start = time.perf_counter()
        text = self.normalizer.normalize(raw_text, lowercase_latin=False)
        woke, stripped_text = self.voice_out.strip_wake_word(text)
        if woke and stripped_text:
            text = stripped_text
        elif woke and not stripped_text:
            text = "hello"
        banglish_mapped = self.banglish.normalize(text)
        if banglish_mapped is not None:
            text = banglish_mapped
        lang = self.detector.detect(text)
        tokens = self.tokenizer.word_tokens(text)
        self.vocabulary.add_tokens(tokens, language=lang)
        grammar_info = self.grammar.analyze(text, lang, tokens)
        intent_info = self.intent_detector.detect(self.normalizer.normalize_digits(text), language=lang)
        intent = intent_info["intent"]
        topic = self.topic_classifier.classify(text)

        self.memory.record_turn("user", text, language=lang, intent=intent)

        should_exit = False
        needs_confirmation = False
        epistemic_status = "known"
        response = ""
        is_followup = False

        try:
            if self.permission_gate.has_pending() and not text.startswith("/"):
                reply = self.permission_gate.classify_reply(text)
                if reply is True:
                    action = self.permission_gate.consume()
                    exec_res = self.device_actions.execute(action or {})
                    if exec_res.get("ok"):
                        if exec_res.get("dry_run"):
                            response = f"[Dry-run OK] Executed {action['action']} to {action.get('target')}"
                        else:
                            response = (
                                f"সম্পন্ন হয়েছে: {action['action']} -> {action.get('target_name', action.get('target'))}"
                                if lang == "bn"
                                else f"Done: {action['action']} -> {action.get('target_name', action.get('target'))}"
                            )
                    else:
                        epistemic_status = "unknown"
                        response = exec_res.get("error", "Action failed.")
                    intent = "device_action_confirmed"
                elif reply is False:
                    self.permission_gate.clear()
                    response = "ঠিক আছে, কাজটি বাতিল করেছি।" if lang == "bn" else "Okay, action cancelled."
                    intent = "device_action_cancelled"
                else:
                    needs_confirmation = True
                    response = "অনুগ্রহ করে শুধু 'হ্যাঁ' (yes) অথবা 'না' (no) বলো।" if lang == "bn" else "Please reply 'yes' or 'no' to confirm or cancel the pending action."
                duration_ms = (time.perf_counter() - start) * 1000.0
                self.tasks.record_task(intent, duration_ms)
                self.memory.record_turn("assistant", response, language=lang, intent=intent)
                return {
                    "response": response,
                    "language": lang,
                    "intent": intent,
                    "topic": "device_actions",
                    "epistemic_status": epistemic_status,
                    "confidence": 1.0,
                    "latency_ms": round(duration_ms, 3),
                    "should_exit": False,
                    "needs_confirmation": needs_confirmation,
                }

            if intent == "command":
                response, should_exit = self._handle_command(text, lang)
            else:
                norm_digits = self.normalizer.normalize_digits(text)
                parsed_action = self.action_parser.parse(norm_digits)
                natural_cmd = self.natural_commands.parse(norm_digits)
                followup = self.chat.context_handler.handle_followup(text, self.memory)
                if parsed_action is not None:
                    intent = "device_action"
                    response, epistemic_status, needs_confirmation = self._handle_device_action(parsed_action, lang)
                elif natural_cmd is not None:
                    intent = "command"
                    response, should_exit = self._handle_command(natural_cmd, lang)
                elif followup is not None:
                    intent = "followup"
                    is_followup = True
                    response = followup
                elif intent == "greeting":
                    response = self._personalized_greeting(lang)
                elif intent == "farewell":
                    response = self.chat.farewell(lang)
                    should_exit = True
                elif intent == "identity":
                    response = self.chat.identity(lang)
                elif intent == "memory_save":
                    payload = re.sub(
                        r"^(remember that|remember my|save memory|মনে রাখো|মনে রেখ|স্মৃতিতে রাখো|记住)\s*:?\s*",
                        "",
                        text,
                        flags=re.IGNORECASE,
                    ).strip()
                    res = self.memory.remember(payload)
                    if res["saved"]:
                        response = f"Saved to long-term memory (ID #{res['item']['id']}): {res['item']['content']}"
                    elif res["reason"] == "blocked_sensitive_credential":
                        response = "Security rule: I do not store passwords, PINs, OTPs, or secret keys in memory."
                    else:
                        response = "Please provide something specific to remember."
                elif intent == "memory_recall":
                    items = self.memory.recall("")
                    if not items:
                        response = "My long-term memory is currently empty."
                    else:
                        lines = [f"- #{it['id']}: {it['content']}" for it in items[-10:]]
                        response = "Stored long-term memory:\n" + "\n".join(lines)
                elif intent == "memory_delete":
                    m = re.search(r"#?(\d+)", text)
                    if m and self.memory.forget(int(m.group(1))):
                        response = f"Deleted memory item #{m.group(1)}."
                    else:
                        response = "To delete a memory item, use: /forget <id> (check IDs with /memory)."
                elif intent in ("math", "reasoning"):
                    normalized_digits = self.normalizer.normalize_digits(text)
                    solved = self.solver.solve(normalized_digits)
                    if solved["ok"]:
                        steps_text = " | ".join(solved["steps"])
                        response = f"Answer: {solved['result']}\nSteps: {steps_text}"
                        epistemic_status = str(solved["confidence"]["status"])
                    else:
                        epistemic_status = "unknown"
                        response = self.chat.unknown_response(lang)
                elif intent == "translation":
                    response, epistemic_status = self._handle_translation_request(text, lang)
                elif intent == "coding":
                    response = self.coding.assist(text)
                elif intent == "learning_status":
                    report = self.train_intent_model(save=True)
                    response = f"Intent model report: {report}"
                else:
                    hits = self.retriever.search(text, language=lang, limit=1)
                    if hits and hits[0]["epistemic_label"] in ("known", "uncertain"):
                        top = hits[0]
                        epistemic_status = top["epistemic_label"]
                        prefix = "" if epistemic_status == "known" else "[Uncertain match] "
                        response = f"{prefix}{top['answer']}\n(Source: {top['source']} | Confidence: {top['final_confidence']})"
                    else:
                        f_hit = self.fuzzy.best_match(text, self.knowledge_db.all_facts(), threshold=0.64)
                        if f_hit:
                            epistemic_status = str(f_hit["epistemic_label"])
                            response = f"[Fuzzy match] {f_hit['answer']}\n(Source: {f_hit['source']} | Confidence: {f_hit['final_confidence']})"
                        else:
                            if self.network.should_use_online():
                                used_online = False
                                if self.cloud_llm.is_configured():
                                    llm_res = self.cloud_llm.chat(text)
                                    if llm_res.get("ok"):
                                        epistemic_status = "known"
                                        response = f"[Cloud AI: {llm_res['model']}] {llm_res['response']}"
                                        used_online = True
                                if not used_online:
                                    wiki = self.network.fetch_wikipedia_summary(text, language=lang)
                                    if wiki.get("ok"):
                                        epistemic_status = "known"
                                        response = (
                                            f"[Online: {wiki['source']}] {wiki['summary']}"
                                            + (f"\n(Link: {wiki['url']})" if wiki.get("url") else "")
                                        )
                                    else:
                                        epistemic_status = "unknown"
                                        response = self.chat.unknown_response(lang)
                            else:
                                epistemic_status = "unknown"
                                response = self.chat.unknown_response(lang)
        except Exception as exc:  # noqa: BLE001
            self.errors.record_error("controller", exc, context=text)
            epistemic_status = "unknown"
            response = "An internal error occurred while processing that request. It has been logged."

        duration_ms = (time.perf_counter() - start) * 1000.0
        self.tasks.record_task(intent, duration_ms)
        if not is_followup:
            self.memory.context.update(language=lang, intent=intent, topic=topic, variables=grammar_info["entities"]["assignments"])
        self.memory.record_turn("assistant", response, language=lang, intent=intent)
        self.events.emit("turn_completed", {"intent": intent, "language": lang, "latency_ms": round(duration_ms, 2)})

        if self.voice_out.enabled and not should_exit and intent != "command":
            self.voice_out.speak(response, language=lang)

        due_alerts = self.scheduler.pop_due()
        if due_alerts:
            alert_lines = [f"[Reminder Due] {it['task']}" for it in due_alerts]
            for it in due_alerts:
                self.clock.notify("AURELORA AI Reminder", str(it["task"]))
            response = "\n".join(alert_lines) + "\n\n" + response

        return {
            "response": response,
            "language": lang,
            "intent": intent,
            "topic": self.memory.context.get("last_topic") if is_followup else topic,
            "epistemic_status": epistemic_status,
            "confidence": intent_info["confidence"],
            "latency_ms": round(duration_ms, 3),
            "should_exit": should_exit,
            "needs_confirmation": needs_confirmation,
        }

    def _handle_translation_request(self, text: str, src_lang: str) -> tuple[str, str]:
        lowered = text.lower()
        target = "bn"
        if "english" in lowered or "ইংরেজি" in lowered:
            target = "en"
        elif "chinese" in lowered or "চীনা" in lowered or "中文" in lowered:
            target = "zh"
        elif "bangla" in lowered or "bengali" in lowered or "বাংলা" in lowered:
            target = "bn"

        phrase = re.sub(
            r"(translate|to bangla|to english|to chinese|in bangla|in english|in chinese|অনুবাদ করো|অনুবাদ|বাংলায়|ইংরেজিতে|চীনা ভাষায়|翻译)",
            "",
            text,
            flags=re.IGNORECASE,
        ).strip(" :\"'")
        if not phrase:
            return "Usage: /translate <en|bn|zh> <text>  (e.g., /translate bn thank you)", "uncertain"
        res = self.translator.translate(phrase, target_lang=target)
        if not res["ok"]:
            return res["error"], "unknown"
        status = "known" if res["coverage"] >= 0.8 else "uncertain"
        return (
            f"Translation ({res['source_lang']} → {res['target_lang']}): {res['translation']} "
            f"[coverage: {int(res['coverage'] * 100)}%]",
            status,
        )

    def _handle_command(self, text: str, lang: str) -> tuple[str, bool]:
        parts = text.strip().split(maxsplit=2)
        cmd = parts[0].lower()

        if cmd in ("/exit", "/quit"):
            self.vocabulary.save()
            return self.chat.farewell(lang), True

        if cmd == "/help":
            return (
                "Available commands:\n"
                "  /help                       Show this help menu\n"
                "  /status                     System RAM, uptime, DB, LM & module status\n"
                "  /set-name <name>            Save your name for personalized greetings\n"
                "  /profile                    Show your saved profile and data counts\n"
                "  /backup                     Create an offline zip backup of all AI data\n"
                "  /backups                    List available offline backups\n"
                "  /restore <filename>         Restore data from an offline backup zip\n"
                "  /net | /online | /offline | /auto  Check or switch hybrid network mode\n"
                "  /assistant on|off|status    One-toggle phone + voice Assistant Connect Mode\n"
                "  /time | /date | /timer <Ns|Nm>  Clock, date & countdown timer\n"
                "  /weather [city]             Live weather via Open-Meteo (when online)\n"
                "  /read | /summarize <path>   Read or summarize local .txt/.md/.csv file\n"
                "  /voice-profile <name>       Switch voice profile (normal|calm|fast|clear)\n"
                "  /inform [keyword]           Show full bilingual command guide (Inform tab)\n"
                "  /self-test                  Run full offline + Termux:API diagnostics report\n"
                "  /wake-listen                Start optional Termux:API wake-word polling loop\n"
                "  /cloud <prompt>             Optional cloud LLM (needs AURELORA_LLM_API_KEY)\n"
                "  /cloud-image <prompt>       Optional cloud image API (needs AURELORA_IMAGE_API_KEY)\n"
                "  /schedule <time + task>     Smart scheduled reminder (e.g., কাল সকাল 8 টায় ওষুধ)\n"
                "  /schedules                  List pending scheduled reminders\n"
                "  /backup-lock <passphrase>   Create password-locked encrypted backup (.abak)\n"
                "  /restore-lock <file> <pass> Restore password-locked backup (.abak)\n"
                "  /cleanup-logs               Remove old exported chat logs (keep latest 10)\n"
                "  /card <title> | <subtitle>  Generate offline SVG poster/card\n"
                "  /chart <A:10, B:25>         Generate offline SVG bar chart\n"
                "  /pattern <spiral|mandala|grid>  Generate offline SVG geometric art\n"
                "  /banner <text>              Print terminal ASCII banner\n"
                "  /teach <question> = <ans>   Teach a new Q&A fact saved offline to SQLite\n"
                "  /generate <prompt>          Generate text with offline N-gram LM\n"
                "  /lm-train                   Retrain & save N-gram text generation LM\n"
                "  /char-lm-demo               Run experimental pure-Python neural char LM demo\n"
                "  /voice on|off               Toggle Termux:API voice output (TTS)\n"
                "  /listen                     Capture one voice command via mic\n"
                "  /voice-chat                 Start hands-free voice loop (Termux:API)\n"
                "  /actions                    List supported phone commands (Bangla/English)\n"
                "  /contact-add <name> <num>   Save a persistent offline contact\n"
                "  /contacts                   List saved offline contacts\n"
                "  /contact-del <name>         Delete a saved offline contact\n"
                "  /remind <text>              Save an offline reminder\n"
                "  /reminders                  List active reminders\n"
                "  /done <id>                  Mark a reminder as completed\n"
                "  /memory                     Inspect saved long-term memory\n"
                "  /remember <text>            Save an approved note to long-term memory\n"
                "  /forget <id>                Delete a memory entry by ID\n"
                "  /translate <bn|en|zh> <msg> Offline dictionary translation\n"
                "  /train                      Validate datasets and retrain intent model\n"
                "  /nn-demo                    Run Phase 10 tiny neural-network XOR experiment\n"
                "  /errors                     Show recent logged errors\n"
                "  /export                     Save current session transcript to storage/\n"
                "  /exit                       Save vocabulary and exit",
                False,
            )

        if cmd == "/set-name":
            name = text[len("/set-name"):].strip()
            if not name:
                return "Usage: /set-name <your name>", False
            if self.memory.long_memory.contains_secret(name):
                return "Security rule: Please provide a normal name, not a secret or password.", False
            self.memory.long_memory.set_preference("user_name", name)
            self.memory.long_memory.set_preference("preferred_lang", lang)
            msg = f"তোমার নাম '{name}' হিসেবে সেভ করেছি।" if lang == "bn" else f"Saved your name as '{name}'."
            return msg, False

        if cmd == "/profile":
            user_name = self.memory.long_memory.get_preference("user_name") or "(not set — use /set-name <name>)"
            pref_lang = self.memory.long_memory.get_preference("preferred_lang") or lang
            mem = self.memory.stats()
            return (
                f"User Profile:\n"
                f"  Name: {user_name}\n"
                f"  Preferred language: {pref_lang}\n"
                f"  Knowledge facts: {self.knowledge_db.count_facts()}\n"
                f"  Long-term memory items: {mem['long_term_items']}\n"
                f"  Saved contacts: {len(self.contacts.list_aliases())}\n"
                f"  Active reminders: {len(self.reminders.list_items())}\n"
                f"  Available backups: {len(self.backup.list_backups())}",
                False,
            )

        if cmd == "/backup":
            res = self.backup.create_backup()
            return (
                f"Offline backup created: {res['filename']}\n"
                f"  Files backed up: {res['files_backed_up']} | Size: {res['size_bytes']} bytes\n"
                f"  Location: {res['path']}",
                False,
            )

        if cmd == "/backups":
            files = self.backup.list_backups()
            if not files:
                return "No offline backups found yet. Use /backup to create one.", False
            return "Available backups:\n" + "\n".join(f"- {f}" for f in files), False

        if cmd == "/restore":
            filename = text[len("/restore"):].strip()
            if not filename:
                return "Usage: /restore <backup_filename.zip>  (list with /backups)", False
            res = self.backup.restore_backup(filename)
            if not res.get("ok"):
                return str(res.get("error", "Restore failed.")), False
            # Reload in-memory state after restoring files from disk
            self.memory.long_memory.load()
            self.contacts.load()
            self.reminders.load()
            return f"Restored {res['files_restored']} files from '{res['filename']}'.", False

        if cmd == "/assistant":
            sub = parts[1].lower() if len(parts) >= 2 else "status"
            caps = self.device_actions.capability_report()
            ready_list = [k for k, v in caps.items() if v]
            missing_list = [k for k, v in caps.items() if not v]
            if sub == "on":
                self.assistant_mode = True
                self.voice_out.set_enabled(True)
                msg = (
                    f"অ্যাসিস্ট্যান্ট মোড চালু হয়েছে (ভয়েস + ফোন কন্ট্রোল)।\n"
                    f"  প্রস্তুত ফিচার ({len(ready_list)}): {', '.join(ready_list) or 'dry-run/none'}\n"
                    f"  ইনস্টল লাগবে ({len(missing_list)}): {', '.join(missing_list) or 'none'}"
                    if lang == "bn"
                    else f"Assistant Connect Mode ON (voice + phone controls).\n"
                    f"  Ready ({len(ready_list)}): {', '.join(ready_list) or 'none'}\n"
                    f"  Needs Termux:API ({len(missing_list)}): {', '.join(missing_list) or 'none'}"
                )
                return msg, False
            if sub == "off":
                self.assistant_mode = False
                self.voice_out.set_enabled(False)
                return ("অ্যাসিস্ট্যান্ট মোড বন্ধ করা হয়েছে।" if lang == "bn" else "Assistant Connect Mode OFF."), False
            return (
                f"Assistant Connect Mode: {'ON' if self.assistant_mode else 'OFF'} | Voice: {'ON' if self.voice_out.enabled else 'OFF'}\n"
                f"  Ready tools ({len(ready_list)}): {', '.join(ready_list) or 'none'}\n"
                f"  Missing tools ({len(missing_list)}): {', '.join(missing_list) or 'none'}",
                False,
            )

        if cmd == "/net":
            ns = self.network.status_summary()
            apis = ns["optional_apis"]
            return (
                f"Network Mode: {ns['configured_mode']} | Active: {ns['active_state']}\n"
                f"  Auto Wikipedia fallback: {'ON' if ns['online_lookup_enabled'] else 'OFF'}\n"
                f"  Optional Cloud LLM key set: {apis['llm_api_key_set']} | Image key set: {apis['image_api_key_set']}",
                False,
            )

        if cmd == "/online":
            self.network.set_mode("online")
            return f"Network mode set to ONLINE (active: {self.network.active_state()}).", False

        if cmd == "/offline":
            self.network.set_mode("offline")
            return "Network mode set to OFFLINE (local knowledge & models only).", False

        if cmd == "/auto":
            self.network.set_mode("auto")
            return f"Network mode set to AUTO hybrid (active: {self.network.active_state()}).", False

        if cmd == "/card":
            raw = text[len("/card"):].strip()
            if not raw:
                return "Usage: /card <title> | <subtitle>  (e.g., /card Hello World | AURELORA AI)", False
            if "|" in raw:
                t_part, s_part = raw.split("|", 1)
            else:
                t_part, s_part = raw, "Generated offline by AURELORA AI"
            res = self.visuals.generate_svg_card(t_part.strip(), s_part.strip())
            return f"Offline SVG card saved: {res['path']}", False

        if cmd == "/chart":
            raw = text[len("/chart"):].strip()
            title, items = self.visuals.parse_chart_spec(raw)
            res = self.visuals.generate_svg_bar_chart(title, items)
            if not res.get("ok"):
                return str(res.get("error")), False
            return f"Offline SVG bar chart saved ({res['bars']} bars): {res['path']}", False

        if cmd == "/pattern":
            style = text[len("/pattern"):].strip() or "spiral"
            res = self.visuals.generate_svg_pattern(style=style)
            return f"Offline SVG pattern ({res['style']}) saved: {res['path']}", False

        if cmd == "/time":
            return self.clock.current_time_str(lang), False

        if cmd == "/date":
            return self.clock.current_date_str(lang), False

        if cmd == "/timer":
            raw_t = text[len("/timer"):].strip().lower()
            m = re.match(r"^(\d+(?:\.\d+)?)\s*([sm]?)$", raw_t)
            if not m:
                return "Usage: /timer <seconds>s or <minutes>m  (e.g., /timer 10s, /timer 2m)", False
            val = float(m.group(1))
            secs = val * 60.0 if m.group(2) == "m" else val
            res = self.clock.start_timer(secs, label=raw_t)
            return f"Timer started for {res['seconds']:g} seconds.", False

        if cmd == "/weather":
            city = text[len("/weather"):].strip() or "Khulna"
            if not self.network.should_use_online():
                return "Weather needs internet connectivity (currently offline).", False
            w = self.network.fetch_weather(city)
            if not w.get("ok"):
                return str(w.get("error", "Weather unavailable.")), False
            return (
                f"[Online: {w['source']}] {w['city']}: {w['temperature_c']}°C, "
                f"Humidity: {w['humidity_pct']}%, Wind: {w['wind_kmh']} km/h",
                False,
            )

        if cmd == "/read":
            path = text[len("/read"):].strip()
            if not path:
                return "Usage: /read <file_path>", False
            res = self.doc_reader.read_file(path)
            if not res.get("ok"):
                return str(res.get("error")), False
            preview = str(res["content"])[:600]
            return f"File: {res['path']} ({res['lines']} lines, {res['words']} words)\n{preview}", False

        if cmd == "/summarize":
            path = text[len("/summarize"):].strip()
            if not path:
                return "Usage: /summarize <file_path>", False
            res = self.doc_reader.summarize(path)
            if not res.get("ok"):
                return str(res.get("error")), False
            return f"Summary ({res['lines']} lines, {res['words']} words):\n{res['summary']}", False

        if cmd == "/voice-profile":
            pname = text[len("/voice-profile"):].strip().lower()
            if not pname:
                return f"Current voice profile: {self.voice_out.profile_name} | Available: {', '.join(self.voice_out.list_profiles())}", False
            if self.voice_out.set_profile(pname):
                return f"Voice profile set to '{pname}' (pitch={self.voice_out.pitch}, rate={self.voice_out.rate}).", False
            return f"Unknown profile '{pname}'. Available: {', '.join(self.voice_out.list_profiles())}", False

        if cmd == "/schedule":
            payload = text[len("/schedule"):].strip()
            if not payload:
                return "Usage: /schedule <time + task>  (e.g., /schedule in 15 minutes drink water)", False
            res = self.scheduler.schedule(payload)
            if not res.get("ok"):
                return str(res.get("error")), False
            it = res["item"]
            return f"Scheduled #{it['id']}: {it['task']} @ {it['due_at']}", False

        if cmd == "/schedules":
            pending = self.scheduler.list_pending()
            if not pending:
                return "No pending scheduled reminders.", False
            return "\n".join(f"#{it['id']} [{it['due_at']}]: {it['task']}" for it in pending), False

        if cmd == "/backup-lock":
            pw = text[len("/backup-lock"):].strip()
            if not pw:
                return "Usage: /backup-lock <passphrase>", False
            res = self.backup.create_encrypted_backup(pw)
            if not res.get("ok"):
                return str(res.get("error")), False
            return f"Encrypted backup created: {res['filename']} ({res['files_backed_up']} files, {res['size_bytes']} bytes)", False

        if cmd == "/restore-lock":
            segs = text[len("/restore-lock"):].strip().split(maxsplit=1)
            if len(segs) < 2:
                return "Usage: /restore-lock <filename.abak> <passphrase>", False
            res = self.backup.restore_encrypted_backup(segs[0], segs[1])
            if not res.get("ok"):
                return str(res.get("error")), False
            self.memory.long_memory.load()
            self.contacts.load()
            self.reminders.load()
            return f"Restored {res['files_restored']} files from encrypted backup '{res['filename']}'.", False

        if cmd == "/cleanup-logs":
            removed = self.backup.cleanup_old_sessions(keep_last=10)
            return f"Cleaned up {removed} old exported chat session log(s).", False

        if cmd == "/inform":
            query = text[len("/inform"):].strip()
            return format_command_guide(query), False

        if cmd == "/self-test":
            return format_diagnostics(run_diagnostics(self)), False

        if cmd == "/wake-listen":
            return run_wake_listener(self), False

        if cmd == "/cloud-image":
            prompt = text[len("/cloud-image"):].strip()
            if not prompt:
                return f"Cloud Image API configured: {self.cloud_image.is_configured()}", False
            res = self.cloud_image.generate(prompt)
            if not res.get("ok"):
                return str(res.get("error")), False
            return f"[Cloud Image: {res['model']}] {res.get('url', 'done')}", False

        if cmd == "/cloud":
            prompt = text[len("/cloud"):].strip()
            if not prompt:
                return f"Cloud LLM status: {self.cloud_llm.status()}", False
            res = self.cloud_llm.chat(prompt)
            if not res.get("ok"):
                return str(res.get("error")), False
            return f"[Cloud LLM: {res['model']}] {res['response']}", False

        if cmd == "/banner":
            txt = text[len("/banner"):].strip() or "AURELORA AI"
            return self.visuals.generate_ascii_banner(txt), False

        if cmd == "/teach":
            body = text[len("/teach"):].strip()
            if "=" not in body:
                return "Usage: /teach <question> = <answer>", False
            q_part, a_part = body.split("=", 1)
            q_clean, a_clean = q_part.strip(), a_part.strip()
            if not q_clean or not a_clean:
                return "Usage: /teach <question> = <answer>", False
            q_lang = self.detector.detect(q_clean)
            topic = self.topic_classifier.classify(q_clean + " " + a_clean)
            fact_id = self.knowledge_db.add_fact(
                topic=topic,
                question=q_clean,
                answer=a_clean,
                source="user_taught",
                language=q_lang,
                keywords=q_clean,
                verification_status="user_supplied",
                confidence=0.80,
            )
            return f"Learned new fact #{fact_id} [{topic} | {q_lang}]. Run /lm-train anytime to include it in text generation.", False

        if cmd == "/generate":
            prompt = text[len("/generate"):].strip()
            if self.ngram_lm.total_tokens == 0:
                self.train_ngram_lm(save=False)
            out = self.ngram_lm.generate(prompt=prompt, max_new_tokens=18, temperature=0.7)
            return f"[Offline N-gram LM] {out}", False

        if cmd == "/lm-train":
            report = self.train_ngram_lm(save=True)
            return f"N-gram LM trained & saved: {report}", False

        if cmd == "/char-lm-demo":
            demo = run_char_lm_demo()
            return (
                f"{demo['note']}\n"
                f"Stats: {demo['stats']}\n"
                f"Sample output: {demo['sample']}",
                False,
            )

        if cmd == "/voice":
            if len(parts) >= 2 and parts[1].lower() in ("on", "off"):
                state = parts[1].lower() == "on"
                self.voice_out.set_enabled(state)
                avail = "ready" if self.voice_out.is_available() else "Termux:API not detected"
                return f"Voice output turned {'ON' if state else 'OFF'} ({avail}).", False
            return "Usage: /voice on|off", False

        if cmd == "/listen":
            if not self.voice_in.is_available():
                return "Mic input requires Termux:API (pkg install termux-api).", False
            heard = self.voice_in.listen()
            if heard.get("ok"):
                res = self.process_input(str(heard["text"]))
                return f"Heard: {heard['text']}\nReply: {res['response']}", False
            return f"Could not hear speech: {heard.get('error', 'unknown')}", False

        if cmd == "/voice-chat":
            return run_voice_loop(self), False

        if cmd == "/actions":
            return (
                "Supported phone commands (calls & SMS ALWAYS ask confirmation first):\n"
                "  - কল: 'রহিমকে কল দাও' / 'Call 01712345678'\n"
                "  - মেসেজ: 'রহিমকে মেসেজ পাঠাও আমি আসছি' / 'Send SMS to 01712345678 saying Hi'\n"
                "  - মেসেজ পড়া: 'মেসেজ পড়ো' / 'Read messages'\n"
                "  - টর্চ: 'টর্চ অন করো' / 'টর্চ বন্ধ করো' / 'Flashlight on'\n"
                "  - ভলিউম: 'ভলিউম 50 করো' / 'Set volume to 50'\n"
                "  - অ্যাপ/সেটিংস: 'Open YouTube' / 'ইউটিউব খোলো' / 'Open WiFi settings'",
                False,
            )

        if cmd == "/contact-add":
            if len(parts) < 3:
                return "Usage: /contact-add <name> <phone_number>", False
            self.contacts.add_alias(parts[1], parts[2])
            return f"Saved persistent contact: {parts[1]} -> {parts[2]}", False

        if cmd == "/contacts":
            saved = self.contacts.list_aliases()
            if not saved:
                return "No saved offline contacts yet. Use /contact-add <name> <number>.", False
            return "\n".join(f"- {k}: {v}" for k, v in saved.items()), False

        if cmd == "/contact-del":
            if len(parts) < 2:
                return "Usage: /contact-del <name>", False
            ok = self.contacts.delete_alias(parts[1])
            return (f"Deleted contact '{parts[1]}'." if ok else f"Contact '{parts[1]}' not found."), False

        if cmd == "/remind":
            payload = text[len("/remind"):].strip()
            res = self.reminders.add(payload)
            if res["ok"]:
                return f"Reminder #{res['item']['id']} saved: {res['item']['text']}", False
            return "Usage: /remind <reminder text>", False

        if cmd == "/reminders":
            items = self.reminders.list_items()
            if not items:
                return "No active reminders.", False
            return "\n".join(f"#{it['id']}: {it['text']}" for it in items), False

        if cmd == "/done":
            if len(parts) >= 2 and parts[1].isdigit() and self.reminders.mark_done(int(parts[1])):
                return f"Marked reminder #{parts[1]} as done.", False
            return "Usage: /done <id>", False

        if cmd == "/status":
            snap = self.tasks.system_snapshot()
            mem = self.memory.stats()
            return (
                f"AURELORA AI v{self.settings.get('version')} — OFFLINE\n"
                f"  Uptime: {snap['uptime_seconds']}s | Peak RAM: {snap['peak_ram_mb']} MB\n"
                f"  Tasks: {snap['tasks_executed']} | Avg latency: {snap['avg_latency_ms']} ms\n"
                f"  Knowledge facts: {self.knowledge_db.count_facts()} | Vocab size: {self.vocabulary.size()}\n"
                f"  N-gram LM tokens: {self.ngram_lm.total_tokens} | Sentences: {self.ngram_lm.trained_sentences}\n"
                f"  Short-term turns: {mem['short_term_turns']} | Long-term items: {mem['long_term_items']}\n"
                f"  Saved contacts: {len(self.contacts.list_aliases())} | Active reminders: {len(self.reminders.list_items())}\n"
                f"  Assistant Mode: {'ON' if self.assistant_mode else 'OFF'} | Network: {self.network.active_state()} ({self.network.mode}) | Backups: {len(self.backup.list_backups())}\n"
                f"  Modules ready: {self.modules.summary()}",
                False,
            )

        if cmd == "/memory":
            items = self.memory.recall("")
            if not items:
                return "Long-term memory is empty.", False
            return "\n".join(f"#{it['id']} [{it['key']}]: {it['content']}" for it in items), False

        if cmd == "/remember":
            payload = text[len("/remember"):].strip()
            res = self.memory.remember(payload)
            if res["saved"]:
                return f"Saved memory #{res['item']['id']}: {res['item']['content']}", False
            return f"Not saved ({res['reason']}). Sensitive credentials are blocked.", False

        if cmd == "/forget":
            if len(parts) >= 2 and parts[1].isdigit():
                ok = self.memory.forget(int(parts[1]))
                return (f"Deleted memory #{parts[1]}." if ok else f"Memory #{parts[1]} not found."), False
            return "Usage: /forget <id>", False

        if cmd == "/translate":
            if len(parts) < 3 or parts[1].lower() not in ("bn", "en", "zh"):
                return "Usage: /translate <bn|en|zh> <text>", False
            res = self.translator.translate(parts[2], target_lang=parts[1].lower())
            if res["ok"]:
                return f"{res['translation']} (coverage: {int(res['coverage'] * 100)}%)", False
            return res["error"], False

        if cmd == "/train":
            report = self.train_intent_model(save=True)
            return f"Training complete: {report}", False

        if cmd == "/nn-demo":
            result = run_xor_experiment()
            return (
                f"{result['note']}\n"
                f"Metrics: {result['metrics']}\n"
                f"XOR Predictions: {result['predictions']}",
                False,
            )

        if cmd == "/errors":
            recent = self.errors.get_recent_errors(5)
            if not recent:
                return "No errors logged in this session.", False
            return "\n".join(f"- [{e['module']}] {e['error_type']}: {e['message']}" for e in recent), False

        if cmd == "/export":
            path = self.memory.export_session()
            return f"Session exported to: {path}", False

        return f"Unknown command '{cmd}'. Type /help for available commands.", False
