import os
import warnings
import pandas as pd
from operator import itemgetter
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.utilities.sql_database import SQLDatabase
from langchain_community.tools import QuerySQLDatabaseTool
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate
from langchain_core.runnables import RunnablePassthrough


warnings.filterwarnings("ignore", message="Core Pydantic V1 functionality")


os.environ["GOOGLE_API_KEY"] = "Your_API_KEY"


db_user = "Your_User"
db_password = "Your_Password" 
db_host = "localhost"
db_name = "classicmodels"

db = SQLDatabase.from_uri(f"mysql+pymysql://{db_user}:{db_password}@{db_host}/{db_name}")


llm = ChatGoogleGenerativeAI(model="gemini-3-flash-preview", temperature=0)


def get_table_details():
    df = pd.read_csv("database_table_descriptions.csv")
    return "\n".join([f"Table: {row['Table']}\nDescription: {row['Description']}" for _, row in df.iterrows()])

table_info = get_table_details()


sql_prompt = ChatPromptTemplate.from_messages([
    ("system", f"You are a MySQL expert. Use these tables:\n\n{table_info}\n\nOnly return the SQL query."),
    ("human", "{input}"),
])

generate_query = sql_prompt | llm | StrOutputParser()

execute_query = QuerySQLDatabaseTool(db=db)

rephrase_answer = PromptTemplate.from_template(
    "Question: {question}\nSQL Result: {result}\nAnswer: "
) | llm | StrOutputParser()

full_chain = (
    RunnablePassthrough.assign(query=generate_query).assign(
        result=lambda x: (print(f"\n[DEBUG] Generated SQL: {x['query']}"), execute_query.invoke(x['query']))[1]
    ) | rephrase_answer
)


if __name__ == "__main__":
    print("\n" + "="*50)
    print("SQL-AI INTERFACE ACTIVE")
    print("Type your question below or type 'exit' to quit.")
    print("="*50)

    while True:
        
        user_question = input("\nYour Question: ")
        
        
        if user_question.lower() in ['exit', 'quit', 'q']:
            print("Closing connection... Goodbye!")
            break
            
        if not user_question.strip():
            continue

        try:
            
            response = full_chain.invoke({"input": user_question, "question": user_question})
            print(f"\nAI Response: {response}")
        except Exception as e:
            
            print(f"\nError processing request: {e}")