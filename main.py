import os
import argparse
import sys
import time
from dotenv import load_dotenv       
from google import genai
from google.genai import types
import prompts
from call_function import available_functions, call_function

def main():
    print("Hello from llm-agent!")
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")

    if api_key is None:
        raise RuntimeError("No API Key found")
    client = genai.Client(api_key=api_key)

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output") 
    args = parser.parse_args()

    messages: list[types.Content] = [
        types.Content(role="user", parts=[types.Part(text=args.user_prompt)])
    ]

    for _ in range(5):
        time.sleep(1)   
        response = client.models.generate_content(
        model='gemini-2.5-flash', contents=messages, config=types.GenerateContentConfig(tools=[available_functions], system_instruction=prompts.system_prompt))
        if response.usage_metadata is None:
            raise RuntimeError("No response from model, Failed API Request")
        if args.verbose == True:
            print("User prompt:", args.user_prompt)
            print("Prompt tokens:",  response.usage_metadata.prompt_token_count)
            print("Response tokens:",  response.usage_metadata.candidates_token_count)

        time.sleep(1) 
        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)

        if not response.function_calls:
            print(response.text)
            return
        time.sleep(1) 
        function_responses = []
        for function_call in response.function_calls:
            function_call_result = call_function(function_call, verbose=args.verbose)

            if not function_call_result.parts:
                raise Exception("No parts in function call result")

            if function_call_result.parts[0].function_response is None:
                raise Exception("No function response in result")

            if function_call_result.parts[0].function_response.response is None:
                raise Exception("No response in function response")
            
            function_responses.append(function_call_result.parts[0])

            if args.verbose == True:
                print(f"-> {function_call_result.parts[0].function_response.response}")
        time.sleep(1) 
        if function_responses:
            messages.append(types.Content(role="user", parts=function_responses))

        
    print("No final response after 20 iterations")
    sys.exit(1)
   
    
if __name__ == "__main__":
    main()
