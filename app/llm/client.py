import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()




def get_llm():
    return init_chat_model(os.environ["MODEL_NAME"], temperature=0,model_provider="google_genai")



