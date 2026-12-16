## Designing effective subagents:
   Beyond deciding when to launch a subagent, what else does the main agent use the description field for? 

   The "Description" Field allows agents to: 

## Exercise design: 
   Fixing a weak subagent config: 


   A teammade left a code-reviewer subagent at .claude/agents/code-reviewer.md that has 2 problems: 


## Exercise Design and how to prompt Claude for workshops.
   Subagents and design well -> 


## Introduction to Subagents:
   Subagents are simply CLAUDE-INDEPENTENT agents that can be invoked from within another agent.

   2 Keypoints or Takeawayss here: when each step depends on what the previous step discovered, well information gets lost in the handoff process.

   * Keypoint 1: 
   Subagents excel -> At research tasks where you just need an answer, not the journey.

   
   * Keypoint 2: 
     The same code that was running in the main agent should not be the one checking the code. You apply gitdiff.

     Reviewer agent seess the changes in a separate context. 

     It reads the gitdiff files and and applies (defined specialized review criteria withut the history of how the code was written).
     
   * Keypoint 3: 
     Adding Tone audience and style: 
     example prompt: 


     ```
     agents:
     Create new agent: 
     Describe what this agent should do and when it should be used (be comperehensive for best results)
   
     Help me better networking text for the frontend and landing pages of my application. Use an upbeat and confitent <tone>. make everything simple to understand but don't pretend the user isn't aware of what the items are.
     ```
   
     A copywriting subagent can have completely different instructions about voice and structure. 

     A styling subagent that @ mentions your design pattern files will apply consistent CSS patterns


     * Keypoint 4: 
       When subagents stuggle: Multi-step pipeline apply. Sequential subagent pipelines create problems.

       3 Subagents: One to Reproduce Bug -> One to Debug, One to Fix.

       When Test Fail -> you want the full output to diagnose issues.

      '''
      Can you use the @agent-endpoint-test-runner to test and using the .venv in the root directory? 

      It will run the tests and show which tests passed and which one failed
      '''

      Then we have a metric on how many tests we expected to fail vs how many actually failed.


### Exercise Question: 
   Using subagents effectively: 
   Why will a reviewer subagent likely produce sharper feedback than asking you main thread to review the same code ?

   Option A: The reviewer subagent is powered by a more capable model with stronger analytical skill.

   Option B: The reviewer subagent runs git diff to find changes, which the main thread cannot do.
   
   
   Option C: A reviewer subagent sees only the finished diff, no authoring history, so it evaluates the code without the bias of having helped write it.

   Option D:  
   The main thread's context window fills up during long coding sessiosn and can no longer analyze new code accurately.

   The correct option is Option C. 

### When subagents shine: 
    Subagents work best when the exploration is separate from the execution. If each step in a task depends on what the previous step discovered, you want that work in your main thread. But if you just need an answer and don't care about the journey, delegate it.

    Subagents excel at tasks where:

    * You need a result, not a play-by-play of how it was found. The exploratory work would clutter your main thread's context

    * The task benefits from a fresh perspective or a custom system prompt.

### Research Tasks:
    Research is the classic subagent use case. Consider investigating how authentication works in an unfamiliar codebase. Your main thread needs to know where the JWT 


### The Decision Rule: 
    When you're deciding whether to use a subagent, ask yoursefl one question: does the intermediate work matter ? 

    If the answer is no -- you just need the final result -- you just need the final result -- delegate it to a subagent. If the answer is yes -- you need to see and react to what's happening along the way -- keep it in your main thread.


    Use subagents for: 

    * Research and exploration
    * Code reviews 
    * Tasks that need a custom system prompt

    
    Avoid subaents for: 

    * "Expert" personas that don't add real capability

    * Multi-step pipelines where each step depends on the last

    * Running tests where you need full output for debugging.


### Exercise: 

    Main Rule: Nice Triage. The rule of thumb is to delegate when the intermediate work doen't matter. 

    Does the intermediate work matter? When you only need the answer -> delegate -> when you need explanation or reasoning skills when you need to see every step on the way then its failing test, output, the debug trace, the bug-fix(reasoning), stay on the main thread.







    


## Where do subagents struggle: 
   Expert claims: 
