from llm_sdk.Small_LLM_Model import Small_LLM_Model
import json
from ModelConstainer import ModelConstainer

model = Small_LLM_Model()

with open('data/input/functions_definition.json') as f:
    cont = ModelConstainer(model, json.load(f))


with open('data/input/function_calling_tests.json') as f:
    tests = json.load(f)


for t in tests:
    try:
        print("Combumbolating", '"'+t['prompt']+'"')
        if 'done' not in t.keys() or not t['done']:
            print(cont.evaluatePrompt(t['prompt'], silent=True))
    except Exception as e:
        print(type(e), 'while combombulating', t['prompt'])
