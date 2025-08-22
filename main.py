# Exercise # 1 Objective: Make a agent and make an input guardrail trigger. Prompt: I want to change my class timings Outcome: After running the above prompt an InputGuardRailTripwireTriggered in except should be called. See the outcome in LOGS

from agents import Agent, Runner, input_guardrail, GuardrailFunctionOutput, InputGuardrailTripwireTriggered
from pydantic import BaseModel
from connection import config
import asyncio
import rich

class TimingOutput(BaseModel):
    response : str
    isChangeRequest : bool


timing_checking_guard =  Agent(
    name = "Timing Check Agent",
    instructions = "Your job is to respond about class timings. If user wants to view, give them info. If they want to change, give polite denial message",
    output_type = TimingOutput
)


@input_guardrail
async def security_guardrail(ctx, agent, input):
    result = await Runner.run(timing_checking_guard,
    input,
    run_config=config)
    rich.print(result.final_output)
    return GuardrailFunctionOutput(
        output_info = result.final_output.response,
        tripwire_triggered = result.final_output.isChangeRequest
            )

student = Agent(
    name  = "Student",
    instructions = "You are a student agent You are the main entry point for student queries about timings",
    input_guardrails = [security_guardrail],
    output_type = TimingOutput
)


async def main():
    try:
        result = await Runner.run(student, "I want to view my class timings", run_config = config)
        print("Class Timing given sucessfully")
    except InputGuardrailTripwireTriggered:
        print("Change request detected. Cannot process this request")

if __name__ == "__main__":
    asyncio.run(main())