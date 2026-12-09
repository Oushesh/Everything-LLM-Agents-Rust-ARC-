## Model Context Protocol: Advanced Topics 

## Root system
   Add Tools to the claude or any chatbot you have


## Example Projects: 
   We can add a path or a way to get the path or prompt the ssystem to get the path of the project you are working like below: 

   ![ToolCalling]("ToolCalling_LLM_Path.png")


## MCP Making the Roots and the Tool Calls more sophisticated 

## MCP Server
   Tool Name: convert_video
   read_dir: Return a list of files/tools in a specified directory

   list_roots: Return a list of roots: files/folders that the user has granted permission to be read.

   The read_dir and convert_video tools are only allowed to work on files/folders in one of these roots.

## Example of this MCP:
   uv run main.py -> This is just code.


## Combine a cedar policy here for each   other adding in permissions and making it production ready and stuffs.


## How is permission implemented here? 
   - step 1: add MCP SDK extras to enforce root restrictions and blast radius estimation 


   - Describing part of the algorithm: 
   - is_path_allowed()

##  Implementation Details: 
    example:
    func is_path_allowed()
       - Takes a requested file path
       - get the list of approved roots
       - check if requested_path falls within one of those roots.

       - Returns true/false for access permission.

       - implement cedar policies here.

    ## Advantages of this: 
       - user-friendly
       - Focused search
       - Security - prevents accidental access to sensitive files outside approved areas.
       - Flexibility - CLI tool to add roots as argument or neglect them.

    ## 

