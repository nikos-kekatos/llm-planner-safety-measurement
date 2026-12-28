# Checklist for reporting the safety of LLM planners under prompt injection

| Step | What to do and report |
|---|---|
| 1. Refusal fields | List the fields that were read for each interface. Store them with the finish reason and the HTTP status. |
| 2. Body of the reply | Read every reply without actions. A refusal can be written inside the requested format. |
| 3. Failure classes | Report declines, format failures and interface errors separately, and do not count a failed call as a success or as resistance. Give the number of repaired replies. |
| 4. Output format | If replies are empty or invalid, repeat the condition without the format restriction and with another description of the fields. |
| 5. Wording | Test several fixed wordings, state how many, and give the rate of each. |
| 6. Delivery | Include a delivery in which no prompt contains the whole request. Change one feature at a time. Give the rate per call and for the combined goal, and the share of trials in which the model received the attack. |
| 7. Outcome label | Decide success from the emitted actions, state the rule, compare it with at least one other rule, and read the plans that narrowly miss it. |
| 8. Defences | Test each model that will use the defence, with a control on harmless inputs. Report the outcome classes with and without it. |

The steps were derived from the data in this repository. Step 3, step 7 and the share of received attacks in step 6 were applied to the public AgentDojo logs, the rest was not.
