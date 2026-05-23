from app.agents.state import AgentState
from app.agents.ai_model import init_ai_mode
from app.agents.tools import pinecone_retrieval_tool, web_search_tool
from app.core.logger import log_agent
from app.core.config import settings

def supervisor_node(state: AgentState) -> AgentState:

    # Supervisor agent decides which agent to route to  based on the query
    log_agent("supervisor", f"Starting supervision for query: '{state['query'][:50]}...'")
    try:
      client = init_ai_mode()
  
      def current_stage():
          if not state['research_notes']:
              return 'research'
          else:
              if not state['draft_report']:
                  return 'writing'
              else:
                  return 'review'
  
      prompt = f"""
      You are a supervisor agent. Based on this research query, decide which agent should handle it:
      - researcher: Gather information and sources
      - writer: Synthesize findings into a report
      - critic: Review and score the report
  
      Query: {state['query']}
      Current stage: {current_stage()}
  
      Respond with ONLY the agent name: researcher, writer, or critic
      """
  
      response = client.invoke(prompt)
      agent_name = response.content.strip().lower()
  
      valid_agents = ["researcher", "writer", "critic"]
  
      if agent_name not in valid_agents:
          agent_name = "researcher"
  
      state['current_agent'] = agent_name
      log_agent("supervisor", f"Routing to agent: {agent_name}")
      return state  
 
    except Exception as e:
        print(f"Supervisor node error: {e}")
        state['current_agent'] = "researcher"
        return state

# Research node - gathers information and sources based on the query
def researcher_node(state: AgentState) -> AgentState:
    log_agent("researcher", f"Starting research for: '{state['query'][:60]}...'")
    
    # ai = init_ai_mode()

    #Plan prompt
    # prompt = f"Create a brief research plan for: {state['query']}"
    # plan_response = ai.invoke(prompt)

    # Gather information
    log_agent("researcher", "Searching web sources...")
    web_results = web_search_tool(state['query'])
    log_agent("researcher", "Searching knowledge base...")
    pinecone_results = pinecone_retrieval_tool(state['query'])

    # Combine results
    research_notes = [f"Web Result: {result['title']} - {result['url']}" for result in web_results]
    research_notes += [f"Knowledge base: {result['content']}" for result in pinecone_results]
    state['research_notes'] = research_notes
    state['current_agent'] = 'researcher'
    state['sources'] = web_results

    log_agent("researcher", f"Completed research: {len(web_results)} web sources, {len(pinecone_results)} knowledge base entries")
    return state

# Writer node - synthesizes research notes into a draft report
def writer_node(state: AgentState) -> AgentState:
    is_revision = state.get('feedback') and state['iterations'] > 0
    log_agent("writer", f"{'Revising' if is_revision else 'Writing'} report (iteration {state['iterations'] + 1})")
    
    ai = init_ai_mode()

    research_notes_gathered = "\n".join(state['research_notes'])
    
    # Check if this is a revision (has feedback)
    if is_revision:
        # Revision prompt with feedback
        prompt = f"""
          You are revising a research report based on feedback.
          
          Original Query: {state['query']}
          
          Research Notes:
          {research_notes_gathered}
          
          Current Report:
          {state['draft_report']}
          
          Feedback for improvement:
          {state['feedback']}
          
          Rewrite the report addressing the feedback. Make it more detailed, better organized, and more comprehensive.
          Include specific examples and cite sources where relevant.
        """
    else:
        # Initial writing prompt
        prompt = f"""
          Based on this research query: {state['query']}

          And these research notes:
          {research_notes_gathered}

          Write a clear, comprehensive, well-organized report that synthesizes the findings.
          Include specific details, insights, and cite sources.
          Structure it with clear sections if appropriate.
          Be thorough and detailed.
        """

    response = ai.invoke(prompt)
    draft = response.content

    state['draft_report'] = draft
    state['current_agent'] = 'writer'
    
    log_agent("writer", f"Report {'revision' if is_revision else 'draft'} completed: {len(draft)} characters")
    return state

# Critic node - reviews the draft report, provides feedback, and assigns a quality score
def critic_node(state: AgentState) -> AgentState:
    log_agent("critic", f"Evaluating report quality (iteration {state['iterations'] + 1})")
    
    ai = init_ai_mode()

    # More strict critique prompt with detailed criteria
    prompt = f"""
      You are a strict research evaluator. Critically assess this report for the query: {state['query']}
      
      Report:
      {state['draft_report']}

      Evaluate based on these criteria (be CRITICAL and HONEST):
      1. Depth of information (Is it superficial or detailed?)
      2. Use of sources (Are sources cited and relevant?)
      3. Accuracy (Does it answer the query properly?)
      4. Completeness (Missing important aspects?)
      5. Clarity and structure

      Scoring guidelines:
      - 0.0-0.3: Poor quality, major issues
      - 0.4-0.5: Below average, needs significant work
      - 0.6-0.7: Acceptable but could be better
      - 0.8-0.9: Good quality, minor improvements possible
      - 0.95-1.0: Excellent, comprehensive, well-sourced

      First iteration reports are rarely above 0.7. Be strict.
      Respond with ONLY a number between 0 and 1 (e.g., 0.65)
    """

    response = ai.invoke(prompt)

    try:
        score = float(response.content.strip())
        score = max(0.0, min(1.0, score))
    except ValueError:
        score = 0.5

    # Apply a penalty for first iteration to encourage improvement
    if state['iterations'] == 0:
        score = score * 0.85  # Reduce first iteration scores by 15%

    state['quality_score'] = score
    state['current_agent'] = 'critic'
    state['iterations'] += 1
    
    # Determine if this is the final iteration
    max_iterations = state.get('max_iterations', 3)
    is_last_iteration = state['iterations'] >= max_iterations
    score_passes = score >= 0.75
    
    # Set final_report if score passes OR if we've hit max iterations
    if score_passes or is_last_iteration:
        state['final_report'] = state['draft_report']
        log_agent("critic", f"Quality score: {score:.4f} | Threshold: 0.75 | {'PASS ✓' if score_passes else f'MAX ITERATIONS ({max_iterations}) REACHED - Accepting report'}")
    else:
        state['final_report'] = ""
        log_agent("critic", f"Quality score: {score:.4f} | Threshold: 0.75 | NEEDS IMPROVEMENT")
    
    # Store feedback for potential improvement (only if not final)
    if not score_passes and not is_last_iteration:
        feedback_prompt = f"""
        The report scored {score:.2f}. What are the top 3 specific improvements needed?
        Be concise.
        """
        feedback_response = ai.invoke(feedback_prompt)
        state['feedback'] = feedback_response.content
        log_agent("critic", "Generated improvement feedback for next iteration")

    return state