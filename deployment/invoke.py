import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from Bedel_agent.Bedel import bedel_agent
from bedrock_agentcore.runtime import BedrockAgentCoreApp

app = BedrockAgentCoreApp()

@app.entrypoint
def invoke(payload):
    user_input = payload.get("prompt")
    agent = bedel_agent()

    # Batch
    return agent.run(user_input)


if __name__ == "__main__":
    app.run()
