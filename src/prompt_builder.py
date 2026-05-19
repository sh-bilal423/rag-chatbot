"""
Prompt Builder — assembles the final prompt from query + retrieved context + history.
"""

from typing import List, Dict, Any


SYSTEM_PROMPT = """You are a helpful internal knowledge assistant for TEYZIX CORE.
Your job is to answer employee questions strictly based on the provided context excerpts from internal documents.

Rules:
- Only answer from the provided CONTEXT. Do not use outside knowledge.
- If the context does not contain enough information, say: "I could not find relevant information in the documents provided."
- Be concise, professional, and friendly.
- Cite document names when possible (e.g., "According to HR Policy...").
- Do not make up policies, names, or procedures."""


class PromptBuilder:
    """Build a prompt for the LLM combining system instructions, context, history, and query."""

    def build(
        self,
        query: str,
        context_chunks: List[Dict[str, Any]],
        history: List[Dict[str, str]],
        max_history: int = 4,
    ) -> str:
        """
        Build a complete prompt string.

        Args:
            query:          The current user question.
            context_chunks: Retrieved chunks from the vector store.
            history:        Previous chat turns (role/content dicts).
            max_history:    Maximum number of previous turns to include.

        Returns:
            A formatted prompt string.
        """
        context_str = self._format_context(context_chunks)
        history_str = self._format_history(history, max_history)

        prompt = f"""{SYSTEM_PROMPT}

--- CONTEXT FROM INTERNAL DOCUMENTS ---
{context_str}
--- END OF CONTEXT ---

{history_str}
Employee Question: {query}

Answer:"""
        return prompt

    # ──────────────────────────────────────────────────────────────────────────

    def _format_context(self, chunks: List[Dict[str, Any]]) -> str:
        if not chunks:
            return "(No relevant context found.)"
        parts = []
        for i, chunk in enumerate(chunks, 1):
            src  = chunk["metadata"].get("source", "Unknown")
            text = chunk["text"].strip()
            parts.append(f"[{i}] Source: {src}\n{text}")
        return "\n\n".join(parts)

    def _format_history(self, history: List[Dict[str, str]], max_turns: int) -> str:
        if not history:
            return ""
        recent = history[-(max_turns * 2):]   # keep last N turns (user+assistant pairs)
        lines  = []
        for msg in recent:
            role    = "Employee"  if msg["role"] == "user" else "Assistant"
            content = msg["content"].strip()
            lines.append(f"{role}: {content}")
        return "--- PREVIOUS CONVERSATION ---\n" + "\n".join(lines) + "\n--- END OF HISTORY ---\n\n"
