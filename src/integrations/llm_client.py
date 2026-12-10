import os

from langchain_openrouter import ChatOpenRouter


def get_llm() -> ChatOpenRouter:
    return ChatOpenRouter(
        model=os.environ["OPENROUTER_MODEL"],
        temperature=0.2,
        reasoning={"effort": "low"},
    )


if __name__ == "__main__":
    llm = get_llm()

    response = llm.invoke("Write three acceptance criteria for a login page.")

    print(response.content)
