from google import genai
from google.genai import types
import os
import json
import jsonfinder
from constants import *
from database.operations import get_all_links, write_into_topic


os.environ["API_KEY"] = GEMINI_API_KEY
client = genai.Client(api_key=os.environ["API_KEY"])



def jsonarray_to_list(value):

    output = []
    records = value["result"]
    for record in records:
        
        record_as_list = [record["title"], record["difficulty"], record["link"] ]
        output.append(tuple(record_as_list))
    
    return output
        
def findJson(string_val):

    result_json = None

    for _, _, obj in jsonfinder.jsonfinder(string_val):

        if(obj != None and type(obj)==dict and "result" in obj.keys()):

            result_json = obj
            break
    return result_json
def get_prompt(topic) :
  
  string_json_format = json.dumps(JSON_FORMAT)

  beforetopic_query = "Give me a set of youtube or pdf links in the given json format for the topic : "
  aftertopic_query = " ,JSON_FORMAT = "
  note = "note,The dificluty can be eiter 'easy' or 'medium' or 'hard and I already have these links and new links must have unique content compaterd to links I have give I dont want them to be present  " + str( get_all_links(topic))

  prompt = beforetopic_query + topic + aftertopic_query + "\n " + string_json_format + "\n " + note 
  print("New Content genai propt for topic : \n",prompt)

  print("Prompt length : " , len(prompt))

  return prompt



def get_new_content(topic):
    prompt = get_prompt(topic)
    try_count = 1
    response_text = None
    print("🔍 Trying to get new content for topic:", topic)

    while try_count <= 10:   # max 10 tries
        print(f"➡️ Attempt #{try_count}")

        try:
            response = client.models.generate_content(
                model='gemini-2.5-pro',
                contents=prompt
            )

            # Some SDKs return response.candidates[0].content.text instead of response.text
            response_text = getattr(response, "text", None)

            if response_text:
                print("✅ Response received")
                return response_text

        except Exception as e:
            print(f"⚠️ Error on attempt {try_count}: {e}")

        try_count += 1

    print("❌ Limit exceeded. No valid response received.")
    return None



def add_new_content(topic):

    print("Trying to add new content into the topic : " + topic)
    content_string = get_new_content(topic)

    if(content_string is None):
        print("New content adding aborted due to insufficient content")
        return False
    
    json_obj = findJson(content_string)

    print("Got the json object : " + str(json_obj))

    input_list = jsonarray_to_list(json_obj)

    print("Writing into the topic : " + topic)

    write_result = write_into_topic(topic,input_list)

    if(write_result == False):
        print("Error while writing")
        return False

    print("New content successfully added")
    return True

