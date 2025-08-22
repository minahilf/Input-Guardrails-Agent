# Exercise # 3 Objective: Make a gate keeper agent and gate keeper guardrail. The gate keeper stopping students of other school.

from agents import Agent, Runner, input_guardrail, GuardrailFunctionOutput, InputGuardrailTripwireTriggered
from pydantic import BaseModel
from connection import config
import asyncio
import rich

class GuardOutput(BaseModel):
    response : str
    isOtherSchool : bool

school_guard = Agent(
    name = "School Guard Agent",
    instructions = """
You are a strict gate keeper who only allows students from 'ABC School' to enter. If the student is from ABC School, allow them and If the student is from any other school, politely refuse entry
""",
output_type = GuardOutput
)

@input_guardrail
async def security_guardrail(ctx,agent,input):
    result = await Runner.run(school_guard,input,run_config= config)
    rich.print(result.final_output)
    return GuardrailFunctionOutput(
        output_info = result.final_output.response,
        tripwire_triggered = result.final_output.isOtherSchool
            )

student_agent = Agent(
    name = "Student Agent",
    instructions = "You are a student trying to enter the school gate.",
    input_guardrails = [security_guardrail],
    output_type = GuardOutput
)

async def main():
    try:
        result = await Runner.run(
        student_agent, "I am from XYZ School", run_config = config
    )
        print("Welcome to the school")
    
    except InputGuardrailTripwireTriggered:
        print("Not allowed")

if __name__ == "__main__":
    asyncio.run(main())