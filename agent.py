"""LangChain and Ollama connection for the email assistant."""

from email_tools import AgentResult, parse_json_response, validate_result
from prompts import SYSTEM_PROMPT, USER_PROMPT


def _build_chain(model_name: str):
    """Create a LangChain prompt-to-model chain that uses local Ollama."""

    try:
        from langchain_core.prompts import ChatPromptTemplate
        from langchain_ollama import ChatOllama
    except ImportError as exc:
        raise RuntimeError(
            "Project packages are missing. Activate the project environment and run "
            "pip install -r requirements.txt."
        ) from exc

    prompt = ChatPromptTemplate.from_messages(
        [("system", SYSTEM_PROMPT), ("human", USER_PROMPT)]
    )
    model = ChatOllama(model=model_name, temperature=0.2, format="json")
    return prompt | model


def process_request(
    instruction: str,
    requested_action: str = "auto",
    model_name: str = "llama3.2:3b",
    runnable=None,
) -> AgentResult:
    """Route a request and return a validated draft or category result.

    ``runnable`` is an optional LangChain-compatible object with an ``invoke``
    method. Supplying one makes the function easy to test without Ollama.
    """

    if not isinstance(instruction, str) or not instruction.strip():
        raise ValueError("Enter an instruction or paste an email first.")
    if requested_action not in {"auto", "new_email", "reply", "categorize"}:
        raise ValueError("Choose auto, new_email, reply, or categorize.")
    if not model_name.strip():
        raise ValueError("Enter an Ollama model name in the sidebar.")

    chain = runnable if runnable is not None else _build_chain(model_name)
    response = chain.invoke(
        {"instruction": instruction.strip(), "requested_action": requested_action}
    )
    content = getattr(response, "content", response)

    # A chat model normally returns text. Join text blocks if a model returns
    # a list of content parts instead.
    if isinstance(content, list):
        content = "\n".join(
            part.get("text", "") if isinstance(part, dict) else str(part)
            for part in content
        )

    data = parse_json_response(content)
    return validate_result(data, requested_action=requested_action)
