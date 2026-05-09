import os
from dotenv import load_dotenv
from google import genai
import argparse
from google.genai import types
from prompts import system_prompt
from call_functions import available_functions
from call_functions import call_function

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)

parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()
# Now we can access `args.user_prompt`

messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

for _ in range(20):
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(tools=[available_functions],system_instruction=system_prompt),
    )
    if response.usage_metadata == None:
        raise RuntimeError("Failed to fetch API response")

    if args.verbose == True:
        print(f"User prompt: {args.user_prompt}")
        x = response.usage_metadata.prompt_token_count
        y = response.usage_metadata.candidates_token_count
        print(f"Prompt tokens: {x}")
        print(f"Response tokens: {y}")

    message_list = response.candidates
    
    for message in message_list:
        messages.append(message.content)
       

    if response.function_calls != None:
        function_results = []
        for call in response.function_calls:
            print(f"Calling function: {call.name}({call.args})")
            function_call_result = call_function(call, args.verbose)
            if not function_call_result.parts:
                raise RuntimeError(f"parts is empty")
            if function_call_result.parts[0].function_response is None:
                raise RuntimeError(f"response = None")
            if function_call_result.parts[0].function_response.response is None:
                raise RuntimeError(f"response = None")
            function_results.append(function_call_result.parts[0])
            if args.verbose:
                print(f"-> {function_call_result.parts[0].function_response.response}")
        messages.append(types.Content(role="user", parts=function_results))
    else:
        print(response.text)
        break
    
    
