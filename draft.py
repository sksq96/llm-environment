from dotenv import load_dotenv
load_dotenv()

import os

# requires: `chromadb`
import chromadb  # type: ignore
from chromadb.utils import embedding_functions  # type: ignore
from datasets import load_dataset
from openai import OpenAI
from agents import Agent, ModelSettings, function_tool, Runner
import asyncio

WIKI_DIR = "notebooks/data/wiki"
CHROMA_DB_DIR = "notebooks/.chroma_db"

# Define the missing variables with reasonable defaults
embed_api_key_var = "OPENAI_API_KEY"
embed_model = "text-embedding-3-small"
embed_base_url = None
chroma_db_dir = CHROMA_DB_DIR
wiki_dir = WIKI_DIR

openai_ef = embedding_functions.OpenAIEmbeddingFunction(
    api_key=os.getenv(embed_api_key_var, "EMPTY"),
    model_name=embed_model,
)
db_client = chromadb.PersistentClient(path=chroma_db_dir)
dataset = load_dataset("willcb/wiki-trivia-questions", split="train")
collection = db_client.get_or_create_collection("wiki_titles", embedding_function=openai_ef)
titles = [f"page_{i}" for i in range(min(100, len(dataset)))]
contents = [f"# {dataset[i]['question']}\n{dataset[i]['answer']}" for i in range(min(100, len(dataset)))]
metadatas = [{"title": f"Question_{i}"} for i in range(min(100, len(dataset)))]
collection.add(ids=titles, documents=contents, metadatas=metadatas)


@function_tool
def search_pages(query: str) -> list[dict]:
    """Search for top 10 relevant articles using title embedding similarity."""
    results = collection.query(query_texts=[query], n_results=10)
    return [{"page_id": results["ids"][0][i], "title": results["metadatas"][0][i]["title"]} for i in range(len(results["ids"][0]))]

@function_tool
def view_sections(page_id: str) -> list[dict]:
    """View the sections of a page."""
    results = collection.get(ids=[page_id])
    if not results["ids"]: raise ValueError(f"Page not found: {page_id}")
    content = results["documents"][0]
    sections = []
    for i, line in enumerate(content.split("\n")):
        if line.startswith("#"):
            section_name = line.lstrip("#").strip()
            sections.append({"section_id": f"{page_id}:{section_name.lower().replace(' ', '_')}", "section_name": section_name})
    return sections if sections else [{"section_id": f"{page_id}:full", "section_name": "Full Page"}]

@function_tool
def read_section(section_id: str) -> str:
    """Read a section of a page."""
    if ":" not in section_id: raise ValueError("Invalid section_id format. Expected: page_id:section_name")
    page_id, section_name_id = section_id.split(":", 1)
    results = collection.get(ids=[page_id])
    if not results["ids"]: raise ValueError(f"Page not found: {page_id}")
    content = results["documents"][0]
    if section_name_id == "full": return content
    lines = content.split("\n")
    section_start = section_end = None
    for i, line in enumerate(lines):
        if line.startswith("#"):
            current_section = line.lstrip("#").strip().lower().replace(" ", "_")
            if current_section == section_name_id and section_start is None: section_start = i
            elif section_start is not None and section_end is None: section_end = i; break
    if section_start is not None:
        return "\n".join(lines[section_start:section_end or len(lines)])
    else:
        raise ValueError(f"Section not found: {section_id}")

agent = Agent(name="Wikipedia Search Agent", instructions="You are a search agent who has access to Wikipedia articles. Use the available tools to: 1. search_pages: Find relevant Wikipedia pages for a query 2. view_sections: Get the section structure of a specific page 3. read_section: Read the content of a specific section When answering questions, use these tools systematically to find accurate information from Wikipedia.", model="o3", tools=[search_pages, view_sections, read_section])


async def main():



    question = "What are the basic rules of basketball?"
    print(f"🤖 Question: {question}")
    try:
        result = await Runner.run(agent, question)
        print(f"Response: {result.final_output}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
