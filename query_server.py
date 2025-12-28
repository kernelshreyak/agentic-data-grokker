from agno.agent import Agent
from agno.db.sqlite import SqliteDb
from agno.models.openai import OpenAIChat
from agno.os import AgentOS
from agno.tools.sql import SQLTools
from fastapi.middleware.cors import CORSMiddleware

db_url = "postgresql+psycopg://datagrokker:datagrokker@localhost:5532/dvdrental"

# Create the Agent
agno_agent = Agent(
    name="Data Query Agent",
    model=OpenAIChat(id="gpt-5.1"),
    instructions="Your are an expert data analyst with access to a database. Answer user questions precisely and show data as markdown table when returning tabluar data and also provide textual summmary as per context of the question",
    # Add a database to the Agent
    db=SqliteDb(db_file="agno.db"),
    # tools=[MCPTools(transport="streamable-http", url="<MCP-server-url>")],
    tools=[SQLTools(db_url=db_url)],
    # Add the previous session history to the context
    add_history_to_context=True,
    markdown=True,
)


# Create the AgentOS
agent_os = AgentOS(agents=[agno_agent])

# Get the combined app with both AgentOS and your routes
app = agent_os.get_app()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://os.agno.com",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)
