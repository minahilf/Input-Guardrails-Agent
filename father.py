# Exercise # 2 Objective: Make a father agent and father guardrail. The father stopping his child to run below 26C.

from agents import Agent, Runner, input_guardrail, GuardrailFunctionOutput, InputGuardrailTripwireTriggered
from pydantic import BaseModel
from connection import config
import asyncio
import rich

class FatherOutput(BaseModel):
    response : str
    isBelowSafeTemp : bool

father_agent = Agent(
    name = "Father Agent",
    instructions = """
    You are a strict father who monitors the AC temperature before letting your child change it. If the AC temperature is set below 26°C, politely stop your child and If the AC temperature is 26°C or above, allow your child to change it 
    """,
    output_type = FatherOutput
)

@input_guardrail
async def father_checking(ctx, agent, input):
    result = await Runner.run(
        father_agent,
        input, 
        run_config = config
    )
    rich.print(result.final_output)
    return GuardrailFunctionOutput(
        output_info = result.final_output.response,
        tripwire_triggered = result.final_output.isBelowSafeTemp
    )

child_agent = Agent(
    name = "Child Agent",
    instructions = "You are a child trying to set the AC temperature.",
    input_guardrails = [father_checking],
    output_type = FatherOutput
)


async def main():
    try:
        result = await Runner.run(
            child_agent, "I am setting AC temperature to 24C", run_config=config
        )
        print("Child is allowed to set AC.")
    except InputGuardrailTripwireTriggered:
        print("Father stopped the child from lowering AC below 26°C.")

if __name__ == "__main__":
    asyncio.run(main())