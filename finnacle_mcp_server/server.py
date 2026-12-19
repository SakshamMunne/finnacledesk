"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. No fields: the model cannot name an employee."""
    pass


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Returns the expense claims of the employee who is asking.

    Input: none. The tool identifies the asker from the system.
    Returns: a JSON list of expense claims, ordered newest first by submission date. Each claim contains:
    - claim_id: the claim identifier (string, e.g., "EXP-0033")
    - employee_id: the employee who submitted the claim (string, e.g., "E017")
    - expense_date: when the expense occurred (string in YYYY-MM-DD format, e.g., "2026-12-07")
    - vendor: the merchant or service provider (string)
    - category: expense type (string, e.g., "meal", "local_conveyance", "client_entertainment")
    - amount: expense amount in rupees (integer)
    - status: approval status (string, e.g., "pending", "approved")
    - decided_by: who approved or rejected the claim (string, may be empty for pending claims)
    - submitted_on: when the claim was submitted (string in YYYY-MM-DD format)
    """
    # Get asker_id from request meta
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    if not asker_id:
        raise ValueError("No asker identified in request")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Read the CSV file
    csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        all_claims = list(reader)
    
    # Filter claims by asker_id
    my_claims = [c for c in all_claims if c["employee_id"] == asker_id]
    
    # Sort by submitted_on descending (newest first)
    my_claims.sort(key=lambda c: c["submitted_on"], reverse=True)
    
    # Return as JSON
    return json.dumps(my_claims, ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.
