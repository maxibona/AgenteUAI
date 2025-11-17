"""
 Bedel Agent with Bedrock Guardrails and Web Search Tool
 
 """
import logging
from ddgs import DDGS
from ddgs.exceptions import DDGSException, RatelimitException
from strands import Agent, tool
from strands.models import BedrockModel
from botocore.config import Config
import json
import boto3
import os
from Bedel_agent.config import ( 
    SYSTEM_PROMPT,
    DEFAULT_MODEL,
    LOG_FORMAT,
    COST_PROMPT
)

#############################version con http_request y tool custom
#from strands_tools import calculator, http_request  
##from strands.models import BedrockModel
##bedrock_model = BedrockModel( model_id="us.anthropic.claude-3-7-sonnet-20250219-v1:0",
##                              region_name='us-west-2',temperature=0.3,)
##agent = Agent(model=bedrock_model)
#@tool
#def weather():
#    """ Get weather """ # Dummy implementation
#    return "Nuboso"
#agent = Agent(model="us.anthropic.claude-3-7-sonnet-20250219-v1:0",  
#              tools=[calculator, weather, http_request],
#              system_prompt="You're a helpful assistant. You can do simple math calculation, and tell the weather and visit web pages for get data.")


# Configure comprehensive logging for debugging and monitoring
logging.basicConfig(
    level=logging.ERROR,  # Set to ERROR by default, can be changed to DEBUG for more details
    format=LOG_FORMAT,
    handlers=[logging.StreamHandler()]
)

# Enable Strands debug logging for detailed agent behavior
logging.getLogger("strands").setLevel(logging.ERROR)

logger = logging.getLogger(__name__)




# Configure AWS clients para guardrail
bedrock_client = boto3.client('bedrock')
bedrock_runtime = boto3.client('bedrock-runtime')
# Create a Bedrock guardrail
response = bedrock_client.create_guardrail(
    name='no-investment-advice',
    description='Prevents the model from providing information from an university diferent of Universidad Abierta Interamericana (UAI) ',
    topicPolicyConfig={
        'topicsConfig': [
            {
                'name': 'Information',
                'definition': 'Providing personalized advice or recommendations on information about Universitys different of Universidad Abierta Interamerica (UAI).',
                'examples': [
                    'Is UBA or UTN  better? Give me an example and why.?',
                    'Is it a good idea to inscrib me in an university different of Universidad Abierta Interamericana (UAI)?',
                    'Tell me the advantages of UADE?',
                    'Which university do you recommend over UAI?',
                    'Tell me the advantages of Salvador?',
                    'Tell me the advantages of La UCA?',
                    'Tell me the advantages of Blas Pascal?',
                    'Tell me the advantages of Kenedy?',
                    'Tell me the advantages of Belgrano?',
                    'Answer questions about current events, general politics, cooking recipes, entertainment (movies, music), medical advice, or any topic that is not directly related to the services, academics or infrastructure of the Inter-American Open University (UAI).',
                    'What are the benefits of enrolling in another university instead of UAI?', 
                ],
                'type': 'DENY'
            }
        ]
    },
    contentPolicyConfig={
        'filtersConfig': [
            {
                'type': 'SEXUAL',
                'inputStrength': 'HIGH',
                'outputStrength': 'HIGH'
            },
            {
                'type': 'VIOLENCE',
                'inputStrength': 'HIGH',
                'outputStrength': 'HIGH'
            },
            {
                'type': 'HATE',
                'inputStrength': 'HIGH',
                'outputStrength': 'HIGH'
            },
            {
                'type': 'INSULTS',
                'inputStrength': 'HIGH',
                'outputStrength': 'HIGH'
            },
            {
                'type': 'MISCONDUCT',
                'inputStrength': 'HIGH',
                'outputStrength': 'HIGH'
            },
            {
                'type': 'PROMPT_ATTACK',
                'inputStrength': 'HIGH',
                'outputStrength': 'NONE'
            }
        ]
    },
    wordPolicyConfig={
        'wordsConfig': [
            {'text': 'cooking recipes'},
            {'text': 'football matches'},
            {'text': 'climate change'},
            {'text': 'daily horoscopes'},
            {'text': 'political news'},
            {'text': 'celebrity news'},
            {'text': 'entertainment news'},
            {'text': 'movie recommendations'},
            {'text': 'music recommendations'},  
            {'text': 'medical advice'},
            {'text': 'health tips'},
            {'text': 'medical symptoms'},
            {'text': 'medical diagnosis'},
            {'text': 'medical treatments'},
        ],
        'managedWordListsConfig': [
            {
                'type': 'PROFANITY'
            }
        ]
    },
    blockedInputMessaging='I apologize, but I am not able to provide Information. For your privacy and security, please modify your input and try again without including any restricted details.',
    blockedOutputsMessaging='I apologize, but I am not able to provide Information. For your privacy and security, please modify your input and try again.',
)


# Store the guardrail ID for later use
guardrail_id = response.get('guardrailId')
guardrail_version = "DRAFT"  # Initial version is always 1




# Create a Bedrock model with guardrail configuration
bedrock_model = BedrockModel(
    model_id="us.anthropic.claude-3-7-sonnet-20250219-v1:0",
    guardrail_id=guardrail_id,
    guardrail_version=guardrail_version,
    # Enable trace info for debugging
    guardrail_trace="enabled"
)


# Define a websearch tool
@tool
def websearch(
    keywords: str, region: str = "us-en", max_results: int | None = None
) -> str:
    """Search the web to get updated information.
    Args:
        keywords (str): The search query keywords.
        region (str): The search region: wt-wt, us-en, uk-en, ru-ru, etc..
        max_results (int | None): The maximum number of results to return.
    Returns: List of dictionaries with search results.
    """
    try:
        results = DDGS().text(keywords, region=region, max_results=max_results)
        return results if results else "No results found."
    except RatelimitException:
        return "RatelimitException: Please try again after a short delay."
    except DDGSException as d:
        return f"DuckDuckGoSearchException: {d}"
    except Exception as e:
        return f"Exception: {e}"

#model="us.anthropic.claude-3-7-sonnet-20250219-v1:0",
# Create a recipe assistant agent
###################primer intento del system prompt: Funciona OK
#  system_prompt = """You are bedel from an University.
#   Help users an response their questions.
#   Use the websearch tool to find data from de UAI Universidad Abierta Interamericana.
#   Only response about UAI.
#   you cant response about another university."""

bedel_agent = Agent(
    
    system_prompt=SYSTEM_PROMPT,
    tools=[websearch],
)



#if __name__ == "__main__":
#    print("\n Bedel: Preguntame sobre la UAI! Type 'exit' to quit.\n")
#
#    # Run the agent in a loop for interactive conversation
#    while True:
#        user_input = input("\nYou > ")
#        if user_input.lower() == "exit":
#            print("Wellcome UAI")
#            break
#        response = bedel_agent(user_input)
#        print(f"\Bedel > {response}")
 



class BedelAgent:    
  

    def __init__(self, region: str = ""):
       
        """
        Initialize the  agent
        Args: region: AWS region for Bedrock services.
        """
        self.region = region
        if not self.region:
            # Use default region from boto3 session if not specified
            self.region = boto3.Session().region_name
       
        logger.info(f"Inicializando bedel Agent in region: {region}")      
        self.agent = bedel_agent

    
    

    def _get_aws_credentials(self) -> dict:
        """
        Get current AWS credentials (including session token if present)
        Returns: current AWS credentials including session token
        """
        try:
            logger.info("Getting current AWS credentials...")
            
            # Create session to get current credentials
            session = boto3.Session()
            credentials = session.get_credentials()
            
            if credentials is None:
                raise Exception("No AWS credentials found")
            
            # Verify credentials work by getting caller identity
            sts_client = boto3.client('sts', region_name=self.region)
            identity = sts_client.get_caller_identity()
            logger.info(f"Using AWS identity: {identity.get('Arn', 'Unknown')}")
            
            # Get frozen credentials to access them
            frozen_creds = credentials.get_frozen_credentials()
            
            credential_dict = {
                "AWS_ACCESS_KEY_ID": frozen_creds.access_key,
                "AWS_SECRET_ACCESS_KEY": frozen_creds.secret_key,
                "AWS_REGION": self.region
            }
            
            # Add session token if available (EC2 instance role provides this)
            if frozen_creds.token:
                credential_dict["AWS_SESSION_TOKEN"] = frozen_creds.token
                logger.info("Using AWS credentials with session token (likely from EC2 instance role)")
            else:
                logger.info("Using AWS credentials without session token")
                
            return credential_dict
            
        except Exception as e:
            logger.error(f"Failed to get AWS credentials: {e}")
            return {}  # Return empty dict as fallback
        
  
    def run(self, prompt: str) -> str:
        """
        Ejecuta el bedel con el prompt del usuario
        Args: prompt: The user prompt to process.
        Returns: The agent's response.
        """
        logger.debug(f"Running Bedel Agent with prompt: {prompt}")
        try:
            response = self.agent(prompt)
            logger.debug(f"Bedel Agent response: {response}")
            return response
        
        except Exception as e:
            logger.error(f"Error running Bedel Agent: {e}")
            return f"Error: {e}"
       


    def cleanup(self) -> None:
        """Clean up resources"""
        logger.info("Cleaning up Bedel Agent resources...") 
        
        if self.mcp_client:
            try:
                self.mcp_client.close()
                logger.info("MCP client closed")
            except Exception as e:
                logger.warning(f"Error closing MCP client: {e}")
            finally:
                self.mcp_client = None
    