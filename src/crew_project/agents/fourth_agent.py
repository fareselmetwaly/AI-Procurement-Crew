import yaml
from crewai import Agent, Task

from crew_project.core.configurations import groq_llm
from crew_project.core.paths import CONFIG_DIR, REPORT_PATH

with open(CONFIG_DIR / "agents.yaml", "r", encoding="utf-8") as f:
    agents_config = yaml.safe_load(f)

with open(CONFIG_DIR / "tasks.yaml", "r", encoding="utf-8") as f:
    tasks_config = yaml.safe_load(f)

procurement_report_author_agent = Agent(
    **agents_config["procurement_report_author_agent"],
    llm=groq_llm,
    verbose=True,
)

procurement_report_author_task = Task(
    **tasks_config["procurement_report_author_task"],
    output_file=str(REPORT_PATH),
    agent=procurement_report_author_agent,
)


def build_procurement_report_author_agent(llm=None):
    """Build a fresh report-author agent for a selected runtime LLM."""
    return Agent(
        **agents_config["procurement_report_author_agent"],
        llm=llm or groq_llm,
        verbose=True,
    )


def build_procurement_report_author_task(agent, output_file=None):
    """Build a fresh report-author task bound to the supplied agent."""
    return Task(
        **tasks_config["procurement_report_author_task"],
        output_file=output_file or str(REPORT_PATH),
        agent=agent,
    )
