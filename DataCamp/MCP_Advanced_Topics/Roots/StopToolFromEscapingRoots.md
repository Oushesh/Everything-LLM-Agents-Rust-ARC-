## Stop tool from escaping its roots

## Touch script.py 

## Adding the Function of path validation in local_root()

  ```
  TODO: IMplement this function list_root
  async def is_path_allowed(requested_path, ctx):
    # Get the client's allowed roots
    roots_result = await ctx.session.list_roots()

    for root in roots_result.roots:
        root_path = root_to_path(root)
        try:
            requested_path.relative_to(root_path)
            # Allow paths inside a root
            return True
        except ValueError:
            continue

    return False


    # Check a file inside the allowed root, and one outside it
    allowed = check_access("/tmp/mcp_allowed_root/video.mp4")
    denied = check_access("/tmp/mcp_outside.mp4")
    print(allowed, denied)
  ```

## The second code is to improve the complexity of this code: 

   ```

   ```
   script.py -> @mcp.tool()

   Read a file only if its inside the roots: 
   Whats needed here: a proper blast radius definition to properly impleemnt this technology.
   - 

   PRD: A product requirements -> 
   1. Desrcription: You built is_path_allowed() in the last exercise now put it work. A read_file tool should never hand back a file the user didn't grant access to, so it has to check thep path against the client's roots before reading anything.

   Here we could implement cedar policy check.

   Policy check -> Is this the policy check i wanna have? 
   