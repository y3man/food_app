# Food agentic app

Basic app for managing shooping list and recipes.
Consists of a fastapi backend, AI agent, mcp server and a flet frontend.
Used for educational purposes.

## Example CLI usage

Entrypoint - `food_agent/src/food_agent/main.py`

```bash
pydantic-ai ➤                                                                                                                                 
rado@deskarch:~/Projects/food_app/food_agent$ uv run src/food_agent/main.py 
                 pydantic-ai v2.64.0 • Python 3.14.9
      / \
     /   \       model: ollama:qwen3.5 • capabilities: 0
   /___.___\
  /    |    \    observability: off — see every model and tool call live, with cost
/      |      \    set it up free with Pydantic Logfire: uvx logfire-cli wizard --task pydantic-ai
`---.._|_..---'    or use any OpenTelemetry backend: https://pydantic.dev/docs/ai/logfire/#otel

                 goes away once observability is on — or PYDANTIC_AI_NO_BANNER=1
pydantic-ai ➤ what goes into spaghetti carbonara?
Spaghetti carbonara is a classic Italian pasta dish that typically includes:                                                                  

Essential ingredients:                                                                                                                        

 • Spaghetti (or other long pasta)                                                                                                            
 • Eggs (usually just yolks, but whole eggs work too)                                                                                         
 • Pecorino Romano cheese (or Parmigiano-Reggiano)                                                                                            
 • Guanciale (cured pork cheek - traditional choice)                                                                                          
 • Black pepper (freshly cracked)                                                                                                             

Common substitutes:                                                                                                                           

 • Pancetta or bacon if you don't have guanciale                                                                                              
 • Mix of Pecorino and Parmesan cheese                                                                                                        

Note on authenticity: The original Roman carbonara recipe doesn't include cream. Some modern variations add milk or cream, but this makes it  
more of a variation than the traditional dish. Salt is used in the pasta water to season the dish.                                            

The secret to a creamy texture without cream comes from emulsifying the egg and cheese with the starchy pasta water and hot cooked pasta!     
pydantic-ai ➤ add those to my shopping list, for 2 portions, use metric units when applicable

▌ Calling tool add_shopping_item…                                                                                                           

▌ Calling tool add_shopping_item…                                                                                                           

▌ Calling tool add_shopping_item…                                                                                                           

▌ Called tool add_shopping_item.                                                                                                            

▌ Called tool add_shopping_item.                                                                                                            

▌ Called tool add_shopping_item.                                                                                                            

▌ Called tool add_shopping_item.                                                                                                            

▌ Called tool add_shopping_item.                                                                                                            

Perfect! I've added all the spaghetti carbonara ingredients to your shopping list for 2 portions:                                             

 1 Spaghetti - 500g                                                                                                                           
 2 Eggs - 4 whole eggs (or 8 yolks if you prefer)                                                                                             
 3 Pecorino Romano cheese - 200g                                                                                                              
 4 Guanciale (cured pork cheek) - 150g                                                                                                        
 5 Black pepper - Freshly cracked                                                                                                             

You can view your full shopping list anytime or let me know if you need anything else!                                                        

pydantic-ai ➤ what is currently in my shopping list?

▌ Calling tool get_current_shopping_list…                                                                                                   [1
▌ Called tool get_current_shopping_list.                                                                                                    

Here's what's currently on your shopping list:                                                                                                

Current Shopping List:                                                                                                                        

 • Onions (3)                                                                                                                                 
 • Pineapple juice (2 litres)                                                                                                                 
 • Spaghetti (500g)                                                                                                                           
 • Eggs (4 whole or 8 yolks)                                                                                                                  
 • Pecorino Romano cheese (200g)                                                                                                              
 • Guanciale (cured pork cheek) (150g)                                                                                                        
 • Black pepper (1 tsp freshly cracked)                                                                                                       

You have 7 items on your shopping list. Would you like to add more items, remove any, or view the full list again?                            
pydantic-ai ➤
```
