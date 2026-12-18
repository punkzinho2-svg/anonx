# -*- coding: utf-8 -*-
"""Memória local de fatos, indexada por palavras-chave."""
import datetime
import json
import os
import re

STOPWORDS = {"a","o","as","os","de","da","do","das","dos","e","é","que","para","com","em","no","na","um","uma","por","seu","sua","meu","minha","mais","como","não","void"}


def tokens(texto):
    return [t for t in re.findall(r"\w+", texto.lower()) if len(t) > 2 and t not in STOPWORDS]


class Memory:
    def __init__(self, path):
        self.path = path
        self.data = {"facts": []}
        self._load()

    def _load(self):
        if os.path.exists(self.path):
            try:
                with open(self.path, encoding="utf-8") as f:
                    self.data = json.load(f)
            except (OSError, json.JSONDecodeError):
                self.data = {"facts": []}
        self.data.setdefault("facts", [])

    def save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def add(self, topic, text):
        fact_id = max((f["id"] for f in self.data["facts"]), default=0) + 1
        fact = {"id": fact_id, "topic": topic.strip() or "anotação",
                "text": text.strip(), "tokens": sorted(set(tokens(topic + " " + text))),
                "created": datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}
        self.data["facts"].append(fact)
        self.save()
        return fact

    def recall(self, query, k=5):
        q = set(tokens(query))
        scored = [(len(q.intersection(set(f.get("tokens", [])))), f) for f in self.data["facts"]]
        scored = [x for x in scored if x[0] > 0]
        scored.sort(key=lambda x: (-x[0], x[1]["id"]))
        return [f for _, f in scored[:k]]

    def list_all(self):
        return list(self.data["facts"])

    def forget(self, fact_id):
        old = len(self.data["facts"])
        self.data["facts"] = [f for f in self.data["facts"] if f["id"] != fact_id]
        self.save()
        return len(self.data["facts"]) < old

    def context_block(self, query, k=4):
        facts = self.recall(query, k)
        if not facts:
            return ""
        rows = [f"- [{f['id']}] {f['topic']}: {f['text']}" for f in facts]
        return "Fatos aprendidos anteriormente:\n" + "\n".join(rows)
