import requests, json, jsonschema
from config import Config
from prompts import PlanningPrompt
from schemas import plan_schema

class Agent:
    def __init__(self, model, url):
        """Initialize GIS Agent

        Args:
            model (str): model name i.e. deepseek-llm-7b-chat
            url (str): "http://127.0.0.1:1234/api/v0/chat/completions"
        """
        
        self.model = model
        self.url = url
        self.state = {}
    
    def call_llm(self, prompt):
        """Calls LLM for query

        Args:
            prompt (str): Prompt template
        """
        
        payload = {
            "model":self.model,
            "messages" : [{
                "role":"user",
                "content": prompt
            }],
            "temperature":0.7,
        }
        
        response = requests.post(
            self.url, 
            json=payload,
            headers={
                "Content-Type" : "application/json"
        })
        
        return response.json()['choices'][0]['message']['content']
    
    def prompt_template(self, prompt, template):
        return str(template) + "PROMPT : " + prompt + "RESPONSE TYPE : JSON"
        
    def plan_workflow(self, query):
        """PLANNING WORKFLOW WILL COME HERE (INCOMPLETE)

        Args:
            query (str): prompt

        Returns:
            json: plan json check schema in schema.py
        """
        
        # Create a plan from LLM
        prompt = self.prompt_template(query, PlanningPrompt)
        plan = {}
        for i in range(Config.plan_retries):
            try:
                plan = json.loads(self.call_llm(prompt))
                
                # Validate the plan using jsonschema
                jsonschema.validate(plan, plan_schema)
                    
                # If all validations pass, break the loop
                break
            except Exception as e:
                print("Error : ", e)
        
        return plan
                
   
if __name__ == "__main__":
    agent = Agent("deepseek-llm-7b-chat", "http://127.0.0.1:1234/api/v0/chat/completions")
    print(agent.plan_workflow("Site Suitability for Solar Plant in Rajasthan"))