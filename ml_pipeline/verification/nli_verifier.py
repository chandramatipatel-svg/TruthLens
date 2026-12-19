import re
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification


class NLIVerifier:
    def __init__(self, model_name="cross-encoder/nli-deberta-v3-small"):
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSequenceClassification.from_pretrained(model_name)
        self.model.eval()
        self.id2label = self.model.config.id2label

    def normalize(self, text):
        return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()

    def verify(self, claim: str, evidence: str) -> dict:
        if not claim.strip() or not evidence.strip():
            raise ValueError("Claim and evidence cannot be empty.")

        sentences = re.split(r"(?<=[.!?])\s+", evidence.strip())
        sentences = [s.strip() for s in sentences if s.strip()]

        normalized_claim = self.normalize(claim)

        # Exact sentence match is direct textual evidence.
        for sentence in sentences:
            if self.normalize(sentence) == normalized_claim:
                return {
                    "verdict": "Supported",
                    "confidence": 1.0,
                    "nli_label": "entailment",
                    "scores": {"entailment": 1.0, "contradiction": 0.0, "neutral": 0.0},
                    "exact_match": True
                }

        results = []

        for sentence in sentences:
            inputs = self.tokenizer(
                sentence,
                claim,
                return_tensors="pt",
                truncation=True,
                max_length=512
            )

            with torch.inference_mode():
                outputs = self.model(**inputs)
                probabilities = torch.softmax(outputs.logits, dim=-1)[0]

            scores = {
                self.id2label[i].lower(): float(probabilities[i])
                for i in range(len(probabilities))
            }

            results.append(scores)

        if not results:
            return {
                "verdict": "Unsupported",
                "confidence": 0.0,
                "nli_label": "neutral",
                "scores": {},
                "exact_match": False
            }

        best = max(results, key=lambda item: item.get("entailment", 0.0))
        predicted_label = max(best, key=best.get)

        verdict_map = {
            "entailment": "Supported",
            "contradiction": "Contradicted",
            "neutral": "Unsupported"
        }

        return {
            "verdict": verdict_map.get(predicted_label, "Unsupported"),
            "confidence": best[predicted_label],
            "nli_label": predicted_label,
            "scores": best,
            "exact_match": False
        }


if __name__ == "__main__":
    verifier = NLIVerifier()

    claim = "Machine Learning is a subset of Artificial Intelligence."
    evidence = (
        "Artificial Intelligence (AI) is a branch of computer science. "
        "Machine Learning is a subset of Artificial Intelligence. "
        "Deep Learning is a subset of Machine Learning."
    )

    print(verifier.verify(claim, evidence))
