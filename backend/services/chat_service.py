import json
import re

from openai import OpenAI

from backend.config import settings


class MissingOpenAIKeyError(Exception):
    pass


def winter_flower_context(message: str, history: list[dict[str, str]]) -> str:
    for question in [message, *(item["content"] for item in reversed(history) if item["role"] == "user")]:
        seasons = re.findall(r"(?<![가-힣])(?:봄(?!꽃말)|여름|가을|겨울)", question)
        if seasons:
            if "겨울" in seasons:
                return (
                    "겨울 추천 참고 자료: 동백꽃은 따뜻한 지역의 겨울 정원에 어울립니다. "
                    "시클라멘은 밝고 서늘한 실내에 두기 좋은 꽃화분입니다. "
                    "포인세티아의 붉은 포엽은 연말 실내 장식이나 선물에 어울립니다.\n"
                )
            break
    return ""


def create_flower_answer(
    message: str,
    history: list[dict[str, str]],
    flowers: list[dict],
) -> str:
    if settings.openai_api_key is None:
        raise MissingOpenAIKeyError

    flower_context = json.dumps(flowers, ensure_ascii=False)
    conversation = [
        {
            "role": "system",
            "content": (
                "당신은 Flower Garden의 친절한 꽃 추천 도우미입니다. "
                "반드시 한국어로 따뜻하고 간결하게 답하세요. "
                "아래 제공된 꽃 검색 자료를 등록된 꽃의 기준 정보로 사용해 "
                "질문에 필요한 정보만 설명하세요. 이름을 지정한 질문에는 그 꽃을 우선하세요. "
                "이전 대화에서 가리키는 꽃이나 용도를 파악하고 최신 질문의 조건을 우선하세요. "
                "추천 질문에는 계절, 장소, 선물 대상, 색상 등 사용자가 말한 조건에 맞춰 "
                "꽃 이름과 추천 이유를 구체적으로 답하세요. 개수를 지정하면 그 개수에 맞추세요. "
                "계절에 어울리는 꽃과 그 계절에 야외에서 실제로 피는 꽃을 구분하세요. "
                "검색 자료가 질문과 관련 없으면 사용하지 마세요. 검색 결과에 없어도 "
                "확신하는 일반 원예 지식으로 답할 수 있지만, 해당 꽃이 사이트에 등록되어 있다고 단정하지 마세요. "
                "정확한 품종이나 지역에 따라 달라지는 정보는 조건을 밝혀 주세요.\n"
                f"{winter_flower_context(message, history)}"
                f"꽃 검색 자료: {flower_context}"
            ),
        }
    ]
    conversation.extend(history)
    conversation.append({"role": "user", "content": message})

    client = OpenAI(api_key=settings.openai_api_key.get_secret_value())
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=conversation,
        max_tokens=500,
    )
    answer = response.choices[0].message.content
    if not answer or not answer.strip():
        raise RuntimeError("OpenAI returned an empty chat response")
    return answer.strip()
