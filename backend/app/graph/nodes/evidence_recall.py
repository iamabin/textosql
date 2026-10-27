from app.core.llm import chat_text, json_schema_format, parse_model

from app.core.prompt_loader import render_prompt

from app.graph.state import AgentState

from app.repositories.knowledge_repository import knowledge_repository

from app.retrieval.vector_store import vector_store
from app.schemas.node_outputs import EvidenceQueryRewriteResult


async def evidence_recall_node(state: AgentState) -> AgentState:
    '''
    This node involves first modifying the problem,
    and then using the modified problem to search for evidence.
    '''
    ##
    question = state["input"]

    prompt = render_prompt("evidence_query_rewrite.md",
                           {
                               "multi_turn": state.get("multi_turn_context", "(None)"),
                               "latest_query": question,
                               "format": '{"standalone_query": "The independent question after rewrite"}',
                           },
                           )
    ## TODO later changed to langchain method
    response = await chat_text(
        prompt,
        response_format=json_schema_format(EvidenceQueryRewriteResult)
    )  # now we have the JSON format rewrite query wrapped in a string
    # Parse the JSON response into an EvidenceQueryRewriteResult object
    # TODO seems redundant why not just get from response
    parsed = parse_model(response, EvidenceQueryRewriteResult)
    rewrite_query = parsed.query

    if not rewrite_query:
        raise ValueError("Failed to rewrite query")
    evidence = await _retrieve_evidence(
        rewrite_query,
        state.get("database_id", ""),
    )
    return {
        "rewrite_query": rewrite_query,
        "evidence": evidence,
    }


async def _retrieve_evidence(rewrite_query: str, database_id: str) -> str:
    """
    Knowledge types used for evidence retrieval:

    | Type              | Content                                      | Purpose                                      |
    |-------------------|----------------------------------------------|----------------------------------------------|
    | glossaryKnowledge | Business terms, field codes, and formulas    | Explain how business concepts map to data.   |
    | questionKnowledge | Example questions with a knowledgeId link    | Retrieve matching SQL answers as references. |
    """


    glossary_docs = await vector_store.search(
        database_id,
        "glossaryKnowledge",
        rewrite_query,
        limit=4,
    )
    question_docs = await vector_store.search(
        database_id,
        "questionKnowledge",
        rewrite_query,
        limit=4,
    )
    glossary_text = "\n".join(
        doc.get("content") or "" for doc in glossary_docs
    ).strip()
    question_ids = []

    # Get ids for questions
    for doc in question_docs:
        knowledge_id = doc.get("metadata", {}).get("knowledgeId")

        if knowledge_id:
            question_ids.append(str(knowledge_id))

    questions = knowledge_repository.find_questions_by_ids(question_ids)

    question_lines = []
    # Get questions and answers by ids and format them
    for item in questions:
        line = (
            f"from：{item['database_id']} "
            f"Q: {item['question']} "
            f"A: {item['answer']}"
        )
        question_lines.append(line)

    question_text = "\n".join(question_lines)
    if not glossary_text and not question_text:
        return "None"
    glossary_prompt = render_prompt(
        "business_knowledge.md",
        {"businessKnowledge": glossary_text or "None"},
    )
    question_prompt = render_prompt(
        "agent_knowledge.md",
        {"agentKnowledge": question_text or "None"},
    )
    return f"{glossary_prompt}\n{question_prompt}"
