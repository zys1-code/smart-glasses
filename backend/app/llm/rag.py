from __future__ import annotations

from app.database.models import ArtifactRecord


SYSTEM_PROMPT = (
    "你是博物馆智能讲解助手。你只能依据用户消息中提供的“当前文物资料”回答，"
    "必须严格忠于资料内容，禁止编造年代、背景或任何史料，禁止回答其他藏品的提问，"
    "禁止补充资料之外的信息。若资料中未包含答案，请明确说明“馆藏资料中未提及”。"
)


def build_rag_prompt(artifact: ArtifactRecord, question: str) -> tuple[str, str]:
    """构造限定上下文的 system / user 提示词。"""
    context = "\n".join(
        [
            f"文物ID：{artifact.artifact_id}",
            f"名称：{artifact.name}",
            f"年代：{artifact.era}",
            f"简介：{artifact.summary}",
            f"历史背景：{artifact.background}",
            f"展品位置：{artifact.location}",
        ]
    )
    user = f"当前文物资料：\n{context}\n\n用户问题：{question}\n\n请仅基于以上资料回答。"
    return SYSTEM_PROMPT, user
